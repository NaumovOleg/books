"""Turn one source image into one print-ready page: white canvas, contain-fit,
correct color mode, exact pixel size, 300 DPI metadata. Deterministic."""
from __future__ import annotations

from dataclasses import dataclass

from PIL import Image, ImageFilter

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

    fraction = nonwhite_fraction(page)

    return ProcessedPage(image=page, warnings=warnings, nonwhite_fraction=fraction)
