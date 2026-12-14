"""Turn one source image into one print-ready page: white canvas, contain-fit,
correct color mode, exact pixel size, 300 DPI metadata. Deterministic."""
from __future__ import annotations

from dataclasses import dataclass

from PIL import Image, ImageChops, ImageDraw, ImageFilter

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


def _draw_filled_rounded_rectangle(
    draw: ImageDraw.ImageDraw,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    radius: int,
    fill: tuple[int, int, int] = (0, 0, 0),
) -> None:
    """Draw a filled rounded rectangle.

    Pillow's ImageDraw has no rounded_rectangle in older versions, so the
    shape is built from a center rectangle, two side rectangles, and four
    corner pieslices. Deterministic — no randomness, no external assets.
    """
    radius = max(0, min(radius, (x1 - x0) // 2, (y1 - y0) // 2))
    if radius == 0:
        draw.rectangle([x0, y0, x1, y1], fill=fill)
        return
    # Center band
    draw.rectangle([x0 + radius, y0, x1 - radius, y1], fill=fill)
    # Side bands
    draw.rectangle([x0, y0 + radius, x0 + radius, y1 - radius], fill=fill)
    draw.rectangle([x1 - radius, y0 + radius, x1, y1 - radius], fill=fill)
    # Corners
    draw.pieslice([x0, y0, x0 + 2 * radius, y0 + 2 * radius], 180, 270, fill=fill)           # top-left
    draw.pieslice([x1 - 2 * radius, y0, x1, y0 + 2 * radius], 270, 360, fill=fill)           # top-right
    draw.pieslice([x0, y1 - 2 * radius, x0 + 2 * radius, y1], 90, 180, fill=fill)            # bottom-left
    draw.pieslice([x1 - 2 * radius, y1 - 2 * radius, x1, y1], 0, 90, fill=fill)              # bottom-right


def _draw_filled_rounded_rectangle(
    draw: ImageDraw.ImageDraw,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    radius: int,
    fill: tuple[int, int, int] = (0, 0, 0),
) -> None:
    """Draw a filled rounded rectangle.

    Pillow's ImageDraw has no rounded_rectangle in older versions, so the
    shape is built from a center rectangle, two side rectangles, and four
    corner pieslices. Deterministic — no randomness, no external assets.
    """
    radius = max(0, min(radius, (x1 - x0) // 2, (y1 - y0) // 2))
    if radius == 0:
        draw.rectangle([x0, y0, x1, y1], fill=fill)
        return
    # Center band
    draw.rectangle([x0 + radius, y0, x1 - radius, y1], fill=fill)
    # Side bands
    draw.rectangle([x0, y0 + radius, x0 + radius, y1 - radius], fill=fill)
    draw.rectangle([x1 - radius, y0 + radius, x1, y1 - radius], fill=fill)
    # Corners
    draw.pieslice([x0, y0, x0 + 2 * radius, y0 + 2 * radius], 180, 270, fill=fill)           # top-left
    draw.pieslice([x1 - 2 * radius, y0, x1, y0 + 2 * radius], 270, 360, fill=fill)           # top-right
    draw.pieslice([x0, y1 - 2 * radius, x0 + 2 * radius, y1], 90, 180, fill=fill)            # bottom-left
    draw.pieslice([x1 - 2 * radius, y1 - 2 * radius, x1, y1], 0, 90, fill=fill)              # bottom-right


def apply_border_to_image(
    img: Image.Image,
    config: BookConfig,
) -> Image.Image:
    """Draw a rounded-corner border frame around an image (page or cover).

    The border is drawn as a clean ring inset from the page edge by
    ``margin_in`` (white gap between page edge and border) with ``padding_in``
    white gap between border and artwork. Built using a mask so corners are
    perfectly rounded with no filled black sectors bleeding into the padding.

    Operates on the in-memory image only — input/ is never modified.

    Returns a new Image with the border drawn on it (or the same image if
    the border is disabled).
    """
    border_enabled = bool(getattr(config, "border_enabled", False))
    if not border_enabled:
        return img

    canvas_w, canvas_h = img.size
    border_margin_px = max(1, round(float(config.border_margin_in) * config.dpi))
    border_w_px = max(1, round(float(config.border_width_in) * config.dpi))
    corner_r_px = max(1, round(float(config.border_corner_radius_in) * config.dpi))
    # Cap the corner radius so it never exceeds half the image dimension.
    corner_r_px = min(corner_r_px, canvas_w // 2, canvas_h // 2)

    page = img.convert("RGB").copy()

    # Build a mask: white where the border should be drawn, black everywhere
    # else. Then paint black onto the page through this mask.
    mask = Image.new("L", (canvas_w, canvas_h), 0)
    mask_draw = ImageDraw.Draw(mask)

    # Outer edge of border (inset from page edge by margin)
    outer_x0 = border_margin_px
    outer_y0 = border_margin_px
    outer_x1 = canvas_w - border_margin_px - 1
    outer_y1 = canvas_h - border_margin_px - 1

    # Draw outer rounded rectangle (white in mask = "draw border here")
    _draw_filled_rounded_rectangle(
        mask_draw,
        outer_x0,
        outer_y0,
        outer_x1,
        outer_y1,
        corner_r_px,
        fill=255,
    )
    # Draw inner cutout (black in mask = "don't draw border here")
    inner_x0 = outer_x0 + border_w_px
    inner_y0 = outer_y0 + border_w_px
    inner_x1 = outer_x1 - border_w_px
    inner_y1 = outer_y1 - border_w_px
    inner_r = max(0, corner_r_px - border_w_px)
    if inner_x1 > inner_x0 and inner_y1 > inner_y0:
        _draw_filled_rounded_rectangle(
            mask_draw,
            inner_x0,
            inner_y0,
            inner_x1,
            inner_y1,
            inner_r,
            fill=0,
        )

    # Paint black border onto page through mask
    border_color = Image.new("RGB", (canvas_w, canvas_h), (0, 0, 0))
    page.paste(border_color, (0, 0), mask)

    return page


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

    # If a border frame is enabled, the artwork must fit inside the frame's
    # inner edge (border width + padding from each side). Otherwise use the
    # standard KDP safe margins.
    border_enabled = bool(getattr(config, "border_enabled", False))
    if border_enabled:
        border_margin_px = max(1, round(float(config.border_margin_in) * config.dpi))
        border_w_px = max(1, round(float(config.border_width_in) * config.dpi))
        padding_px = max(1, round(float(config.border_padding_in) * config.dpi))
        inset_px = border_margin_px + border_w_px + padding_px
        usable_w = max(1, canvas_w - 2 * inset_px)
        usable_h = max(1, canvas_h - 2 * inset_px)
        inner_x0 = inset_px
        inner_y0 = inset_px
    else:
        # Artwork is contained inside a smaller "content" rectangle. The final
        # page canvas is unchanged; the white border keeps content away from the
        # trim edge so a printer's cut can't eat into the illustration. Use the
        # combined KDP safe margin + extra build-time margin for interiors; cover
        # processing can pass a config with extra_safe_margin_in=0.
        margin_px = round(float(config.content_margin_in) * config.dpi)
        usable_w = max(1, canvas_w - 2 * margin_px)
        usable_h = max(1, canvas_h - 2 * margin_px)
        inner_x0 = margin_px
        inner_y0 = margin_px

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

    # Paste the artwork inside the inner content area (inside the frame when
    # border is enabled), centered with any leftover space as white padding.
    inner_w = max(1, usable_w)
    inner_h = max(1, usable_h)
    offset_x = inner_x0 + (inner_w - new_w) // 2
    offset_y = inner_y0 + (inner_h - new_h) // 2
    page.paste(resized, (offset_x, offset_y))

    # Optional: hollow out solid-black fills so the page stays colorable.
    # Only for grayscale interiors; covers (rgb) are left untouched.
    if config.color_mode == "grayscale" and bool(line_art.get("hollow_fills")):
        page = hollow_large_fills(
            page,
            fill_radius=max(1, round(float(line_art.get("hollow_fill_in", 0.07)) * config.dpi)),
            outline=max(1, round(float(line_art.get("hollow_outline_in", 0.04)) * config.dpi)),
            threshold=int(line_art.get("threshold", 170)),
        )

    # Draw the rounded-corner border frame LAST, after all other processing,
    # so hollow_fills or edge enhancement never erase it. input/ is untouched.
    if border_enabled:
        page = apply_border_to_image(page, config)

    fraction = nonwhite_fraction(page)

    return ProcessedPage(
        image=page,
        warnings=warnings,
        nonwhite_fraction=fraction,
        solid_black_fraction=solid_black_fraction(page),
    )
