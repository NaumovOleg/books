"""Turn one source image into one print-ready page: white canvas, contain-fit,
correct color mode, exact pixel size, 300 DPI metadata. Deterministic."""
from __future__ import annotations

from dataclasses import dataclass

from PIL import Image, ImageChops, ImageFilter

from .config import BookConfig

_UPSCALE_FILTERS = {
    "lanczos": Image.LANCZOS,
    "bicubic": Image.BICUBIC,
    "nearest": Image.NEAREST,
}


@dataclass
class ProcessedPage:
    image: Image.Image
    warnings: list[str]
    nonwhite_fraction: float
    solid_black_fraction: float = 0.0


def _flatten_to_white(img: Image.Image) -> Image.Image:
    """Composite any transparency onto a white background."""
    if img.mode in ("RGBA", "LA") or (img.mode == "P" and "transparency" in img.info):
        rgba = img.convert("RGBA")
        white_bg = Image.new("RGBA", rgba.size, (255, 255, 255, 255))
        white_bg.alpha_composite(rgba)
        return white_bg.convert("RGB")
    return img.convert("RGB")


def nonwhite_fraction(img: Image.Image, threshold: int = 250) -> float:
    """Fraction of pixels that are not near-white. Cheap blank-page signal."""
    gray = img.convert("L")
    hist = gray.histogram()
    total = sum(hist)
    if total == 0:
        return 0.0
    nonwhite = sum(hist[: threshold + 1])
    return nonwhite / total


def _erode_black(mask: Image.Image, kernel: int) -> Image.Image:
    """Shrink black regions with a MaxFilter of the given odd kernel size.

    A black pixel survives only if every pixel in its ``kernel``-sized window
    is black, so black is eroded by ``(kernel - 1) // 2`` pixels.
    """
    return mask.filter(ImageFilter.MaxFilter(kernel))


def hollow_large_fills(
    img: Image.Image,
    *,
    fill_radius: int,
    outline: int,
    threshold: int = 170,
    downscale: int = 2,
) -> Image.Image:
    """Turn solid-black *filled shapes* into outlines; leave line work alone.

    A coloring page must stay colorable: a hat, scarf or mitten the generator
    filled solid black can't be coloured in. A naive thickness threshold is
    wrong for this art — its bold outlines are nearly as thick as the fills —
    so this uses a two-scale morphological opening to isolate only areas that
    are thick in *both* dimensions (2D blobs), not long thin strokes:

    1. Erode the black by ``fill_radius`` then dilate back by the same amount
       (an opening). Only black regions at least ``~2*fill_radius`` wide in
       every direction survive; ordinary strokes thinner than that vanish.
    2. Erode that fill mask by ``outline`` and paint the result white. The
       shape keeps an ``outline``-thick border, so a filled hat/scarf/mitten
       becomes a hollow outline exactly like the rest of the artwork.

    Runs on the in-memory page only — source files in ``input/`` are never
    modified. The morphology is done on a downscaled copy (deterministic,
    NEAREST) purely for speed; that is within <0.1% of the full-resolution
    result.

    ``fill_radius`` and ``outline`` are in pixels of the passed image (i.e. the
    final page canvas), so callers convert from inches using the book's DPI.
    """
    if fill_radius <= 0 or outline <= 0:
        return img
    bw = img.convert("L").point(lambda v: 0 if v < threshold else 255)
    width, height = bw.size
    factor = max(1, int(downscale))
    small_w, small_h = max(1, width // factor), max(1, height // factor)
    small = bw.resize((small_w, small_h), Image.NEAREST)

    d = max(1, round(fill_radius / factor))
    t = max(1, round(outline / factor))
    core = _erode_black(small, 2 * d + 1)               # erode black by d
    fill = core.filter(ImageFilter.MinFilter(2 * d + 1))  # dilate back = opening
    interior = _erode_black(fill, 2 * t + 1)            # erode fill by t → core
    interior = interior.point(lambda v: 255 if v < 128 else 0)
    interior = interior.resize((width, height), Image.NEAREST)
    # Lighter() takes the brighter of the two: the hollow core becomes white.
    hollowed = ImageChops.lighter(bw, interior)
    return hollowed.convert("RGB")


def solid_black_fraction(
    img: Image.Image,
    *,
    max_side: int = 200,
    dark_threshold: int = 60,
    min_area_frac: float = 0.015,
    min_fill_ratio: float = 0.55,
) -> float:
    """Largest solid-black blob as a fraction of the page (0.0 if none).

    A coloring page must be outlines-only: big filled black shapes are a sign
    the generator ignored the "no solid black fills" instruction. This finds
    connected near-black regions on a downscaled copy (fast + deterministic)
    and returns the largest one that is both big enough and "blobby" enough
    (high area / bounding-box ratio) to be a fill rather than a thin outline.
    A large outline — even a whole-page circle — has a low fill ratio and is
    correctly ignored.
    """
    thumb = img.convert("L")
    thumb.thumbnail((max_side, max_side), Image.NEAREST)
    w, h = thumb.size
    if w == 0 or h == 0:
        return 0.0
    data = thumb.tobytes()  # mode L: one byte (0-255) per pixel
    total = w * h
    visited = bytearray(total)
    best = 0.0
    for start in range(total):
        if visited[start] or data[start] >= dark_threshold:
            continue
        visited[start] = 1
        stack = [start]
        area = 0
        minx = maxx = start % w
        miny = maxy = start // w
        while stack:
            idx = stack.pop()
            area += 1
            x = idx % w
            y = idx // w
            if x < minx:
                minx = x
            elif x > maxx:
                maxx = x
            if y < miny:
                miny = y
            elif y > maxy:
                maxy = y
            if x > 0:
                n = idx - 1
                if not visited[n] and data[n] < dark_threshold:
                    visited[n] = 1
                    stack.append(n)
            if x < w - 1:
                n = idx + 1
                if not visited[n] and data[n] < dark_threshold:
                    visited[n] = 1
                    stack.append(n)
            if y > 0:
                n = idx - w
                if not visited[n] and data[n] < dark_threshold:
                    visited[n] = 1
                    stack.append(n)
            if y < h - 1:
                n = idx + w
                if not visited[n] and data[n] < dark_threshold:
                    visited[n] = 1
                    stack.append(n)
        area_frac = area / total
        if area_frac < min_area_frac:
            continue
        bbox_area = max(1, (maxx - minx + 1) * (maxy - miny + 1))
        if area / bbox_area >= min_fill_ratio and area_frac > best:
            best = area_frac
    return best


def process_image(img: Image.Image, config: BookConfig) -> ProcessedPage:
    warnings: list[str] = []

    flattened = _flatten_to_white(img)
    line_art = getattr(config, "line_art", {}) or {}
    enhance = bool(line_art.get("enhance"))

    if config.color_mode == "grayscale":
        artwork = flattened.convert("L")
        # Line art has no gray tones to preserve: snapping the generator's
        # soft edges to pure black/white removes the blur before scaling,
        # so the printed lines look crisp instead of interpolated.
        threshold = int(line_art.get("threshold", 170))
        if enhance and 0 < threshold < 255:
            artwork = artwork.point(lambda p: 0 if p < threshold else 255)
        artwork = artwork.convert("RGB")
    else:
        artwork = flattened

    canvas_w, canvas_h = config.canvas_size

    # contain: scale to fit inside the canvas, preserve aspect ratio, never
    # upscale beyond native resolution unless the source is smaller than the
    # page (then we scale up and warn, since print quality will suffer).
    src_w, src_h = artwork.size
    # Artwork is contained inside a smaller "content" rectangle. The final
    # page canvas is unchanged; the white border keeps content away from the
    # trim edge so a printer's cut can't eat into the illustration. Use the
    # combined KDP safe margin + extra build-time margin for interiors; cover
    # processing can pass a config with extra_safe_margin_in=0.
    margin_px = round(float(config.content_margin_in) * config.dpi)
    usable_w = max(1, canvas_w - 2 * margin_px)
    usable_h = max(1, canvas_h - 2 * margin_px)
    scale = min(usable_w / src_w, usable_h / src_h)
    new_w = max(1, round(src_w * scale))
    new_h = max(1, round(src_h * scale))

    if scale > 1.0:
        warnings.append(
            f"Source image ({src_w}x{src_h}) is smaller than the page's "
            f"printable area and was upscaled {scale:.2f}x; print quality "
            f"may be reduced."
        )

    if enhance:
        resample = _UPSCALE_FILTERS[str(line_art.get("upscale_filter") or "lanczos")]
    else:
        resample = Image.LANCZOS if scale < 1.0 else Image.BICUBIC
    resized = artwork.resize((new_w, new_h), resample)

    if enhance:
        # Thresholding loses the source's anti-aliasing, so scaled-up edges
        # show stair-steps. A sub-pixel blur restores smooth transitions, then
        # a (gentler than before) UnsharpMask tightens them back up.
        blur_radius = float(line_art.get("antialias_blur", 0.0))
        if blur_radius > 0:
            resized = resized.filter(ImageFilter.GaussianBlur(blur_radius))
        resized = resized.filter(
            ImageFilter.UnsharpMask(
                radius=float(line_art.get("unsharp_radius", 1.0)),
                percent=int(line_art.get("unsharp_percent", 150)),
                threshold=int(line_art.get("unsharp_threshold", 3)),
            )
        )

    page = Image.new("RGB", (canvas_w, canvas_h), (255, 255, 255))
    offset = ((canvas_w - new_w) // 2, (canvas_h - new_h) // 2)
    page.paste(resized, offset)

    # Optional: hollow out solid-black fills so the page stays colorable.
    # Only for grayscale interiors; covers (rgb) are left untouched. The
    # radii are configured in inches and converted to page pixels via DPI.
    if config.color_mode == "grayscale" and bool(line_art.get("hollow_fills")):
        page = hollow_large_fills(
            page,
            fill_radius=max(1, round(float(line_art.get("hollow_fill_in", 0.07)) * config.dpi)),
            outline=max(1, round(float(line_art.get("hollow_outline_in", 0.04)) * config.dpi)),
            threshold=int(line_art.get("threshold", 170)),
        )

    fraction = nonwhite_fraction(page)

    return ProcessedPage(
        image=page,
        warnings=warnings,
        nonwhite_fraction=fraction,
        solid_black_fraction=solid_black_fraction(page),
    )
