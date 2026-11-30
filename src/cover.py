"""Deterministic title text overlay for generated cover artwork.

Image generators are unreliable at spelling, so ``prompts/cover.md`` asks for
a wordless illustration and this module draws the title (plus optional
subtitle/author) onto ``output/cover.png`` at build time. Everything is
driven by ``book.yaml``'s ``cover_text`` section — no fonts or colors are
hardcoded per book.
"""
from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageColor, ImageDraw, ImageFont

from .config import BookConfig

# Ordered by preference: a storybook serif first, then widely available
# sans-serifs. Only used when cover_text.font is left blank.
_FONT_NAMES = (
    "Georgia Bold",
    "Arial Bold",
    "DejaVuSans-Bold",
    "LiberationSans-Bold",
    "Arial",
)
_FONT_PATHS = (
    "/System/Library/Fonts/Supplemental/Georgia Bold.ttf",
    "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
    "/System/Library/Fonts/Supplemental/Arial.ttf",
    "/Library/Fonts/Arial Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    "C:/Windows/Fonts/georgiab.ttf",
    "C:/Windows/Fonts/arialbd.ttf",
)


def resolve_font(explicit: str = "", size: int = 32):
    """Load a TrueType font at ``size``, falling back through system fonts."""
    if explicit:
        path = Path(explicit).expanduser()
        if not path.is_file():
            raise FileNotFoundError(f"cover_text.font not found: {explicit}")
        return ImageFont.truetype(str(path), size)
    for name in _FONT_NAMES:
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    for path in _FONT_PATHS:
        if Path(path).is_file():
            return ImageFont.truetype(path, size)
    try:
        return ImageFont.load_default(size=size)
    except TypeError:  # Pillow < 10.1
        return ImageFont.load_default()


def _author_name(config: BookConfig) -> str:
    author = config.kdp.get("author") or {}
    if not isinstance(author, dict):
        return ""
    return " ".join(
        str(author.get(key) or "").strip()
        for key in ("first_name", "last_name")
    ).strip()


def _resolved_value(opts: dict, key: str, fallback: str) -> str:
    # Explicit `false` in book.yaml disables an otherwise automatic fallback.
    value = opts.get(key)
    if value is False:
        return ""
    return str(value or fallback or "").strip()


def cover_text_values(config: BookConfig) -> tuple[str, str, str]:
    """(title, subtitle, author) after applying book.yaml fallbacks."""
    opts = config.cover_text or {}
    return (
        _resolved_value(opts, "title", config.title),
        _resolved_value(opts, "subtitle", config.kdp.get("subtitle", "")),
        _resolved_value(opts, "author", _author_name(config)),
    )


def _wrap(text: str, font, draw: ImageDraw.ImageDraw, max_width: int) -> list[str]:
    lines: list[str] = []
    current = ""
    for word in text.split():
        candidate = f"{current} {word}".strip()
        if not current or draw.textbbox((0, 0), candidate, font=font)[2] <= max_width:
            current = candidate
        else:
            lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def add_cover_text(image: Image.Image, config: BookConfig) -> Image.Image:
    """Return a copy of ``image`` with the configured cover text drawn on it.

    No-op when cover_text.enabled is false or there is no text to draw.
    """
    opts = config.cover_text or {}
    if not opts.get("enabled", True):
        return image

    title, subtitle, author = cover_text_values(config)
    if not (title or subtitle or author):
        return image

    width, height = image.size
    margin = max(16, round(width * 0.06))
    text_width = max(width - 2 * margin, 1)
    size = int(opts.get("size") or 0)
    if size <= 0:
        size = max(20, round(width / 13))
    small_size = max(14, round(size * 0.42))

    font_path = str(opts.get("font") or "")
    title_font = resolve_font(font_path, size)
    sub_font = resolve_font(font_path, small_size)
    author_font = resolve_font(font_path, max(12, round(small_size * 0.85)))

    base = image.convert("RGBA")
    scratch = ImageDraw.Draw(base)

    blocks: list[tuple[list[str], ImageFont.FreeTypeFont | object, int]] = []
    if title:
        blocks.append((_wrap(title, title_font, scratch, text_width), title_font, size))
    if subtitle:
        blocks.append((_wrap(subtitle, sub_font, scratch, text_width), sub_font, max(12, round(size * 0.3))))
    if author:
        blocks.append((_wrap(author, author_font, scratch, text_width), author_font, max(10, round(size * 0.22))))

    def line_height(line: str, font) -> int:
        box = scratch.textbbox((0, 0), line, font=font)
        return max(1, box[3] - box[1])

    line_gap = max(2, round(size * 0.12))
    block_gap = max(4, round(size * 0.35))
    content_height = 0
    for lines, font, _ in blocks:
        content_height += sum(line_height(line, font) for line in lines)
        content_height += line_gap * max(len(lines) - 1, 0)
    content_height += block_gap * max(len(blocks) - 1, 0)

    padding = max(8, round(size * 0.45))
    panel_height = content_height + 2 * padding
    panel_height = min(panel_height, height - 2 * margin)
    panel_x = margin
    panel_y = margin if str(opts.get("position") or "top").lower() == "top" \
        else max(margin, height - margin - panel_height)

    overlay = Image.new("RGBA", base.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    try:
        panel_rgb = ImageColor.getrgb(str(opts.get("panel_color") or "black"))
        text_rgb = ImageColor.getrgb(str(opts.get("text_color") or "white"))
    except ValueError as e:
        raise ValueError(f"Invalid cover_text color: {e}") from e
    opacity = max(0.0, min(1.0, float(opts.get("panel_opacity", 0.55))))
    panel_alpha = round(255 * opacity)
    draw.rounded_rectangle(
        (panel_x, panel_y, width - margin, panel_y + panel_height),
        radius=max(4, round(size * 0.18)),
        fill=panel_rgb + (panel_alpha,),
    )

    y = panel_y + padding
    for i, (lines, font, _) in enumerate(blocks):
        for line in lines:
            box = draw.textbbox((0, 0), line, font=font)
            line_w = box[2] - box[0]
            draw.text(
                ((width - line_w) / 2, y - box[1]),
                line,
                font=font,
                fill=text_rgb + (255,),
            )
            y += line_height(line, font) + line_gap
        if i < len(blocks) - 1:
            y += block_gap - line_gap

    return Image.alpha_composite(base, overlay).convert("RGB")
