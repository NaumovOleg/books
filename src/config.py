"""Load and validate book.yaml, resolve pixel canvas from trim size + DPI."""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

import yaml

DEFAULT_PROMPT_STYLE = (
    "Black-and-white line art, coloring book page, thick clean bold outlines, "
    "no shading, no gradients, no color, no text, no watermark, white "
    "background, centered composition, kid-friendly, high detail line work."
)

DEFAULT_COVER_STYLE = (
    "Full-color children's book cover illustration, vibrant colors, polished "
    "digital illustration style, friendly and inviting, professional book "
    "cover composition, no text, no watermark."
)

DEFAULTS = {
    "title": "Untitled Coloring Book",
    "description": "",
    "style": DEFAULT_PROMPT_STYLE,
    "cover_style": DEFAULT_COVER_STYLE,
    "prompt_max_chars": 1000,
    "trim_size": {"width_in": 8.5, "height_in": 11},
    "dpi": 300,
    "page_count": {"min": 24, "max": 100},
    "background": "white",
    "color_mode": "grayscale",
    "image_fit": "contain",
    # KDP asks for interior content at least 0.25 in from the trim edge.
    "safe_margin_in": 0.25,
    # Extra inset on top of safe_margin_in. KDP's checker can reject artwork
    # that lands exactly on 0.25 in, so keep a small additional gap by default.
    "extra_safe_margin_in": 0.05,
    # Full-bleed cover = trim size + this much on each side (KDP: 0.125 in).
    "cover_bleed_in": 0.125,
    # Optional back-cover image in input/. Empty = plain white back.
    "cover_back": "",
    # 0 = derive the spine from kdp.paper_type and the page count.
    "cover_spine_in": 0.0,
    # Optional crisp-line enhancement for black-and-white line art. Off by
    # default: it changes the pixels, so existing books stay byte-identical
    # unless a book explicitly opts in.
    "line_art": {
        "enhance": False,
        "threshold": 170,
        "unsharp_radius": 1.0,
        "unsharp_percent": 150,
        "unsharp_threshold": 3,
        "upscale_filter": "lanczos",
        "antialias_blur": 0.0,
        # Hollow out solid-black fills at build time so coloring pages keep
        # only outlines. Runs on the in-memory page; input/ is untouched.
        # Both radii are in inches and converted to pixels via the book DPI.
        "hollow_fills": False,
        "hollow_fill_in": 0.07,
        "hollow_outline_in": 0.04,
        # Require closed outlines — no gaps in linework, so the page stays
        # colorable (paint won't leak through an open contour).
        "closed_outlines": True,
        # Border frame added programmatically at build time (input/ is never
        # modified). When enabled, the generator draws only the coloring scene
        # and the build step draws an identical rounded-corner frame on every
        # page, shrinking the artwork to fit inside it with padding.
        "border": {
            "enabled": False,
            "width_in": 0.06,
            "padding_in": 0.15,
            "corner_radius_in": 0.20,
        },
    },
    "blank_page": {"action": "warning", "min_nonwhite_fraction": 0.001},
    # Coloring pages must be outlines-only. A single near-black blob larger
    # than this fraction of the page is flagged as a likely solid fill (the
    # generator ignored "no solid black fills"). Warning by default.
    "solid_fill": {"action": "warning", "max_fraction": 0.02},
    # Minimum effective resolution of a source image on the printable area
    # (trim size minus safe margins). 200 DPI is a realistic floor for 2K
    # generator output; KDP recommends 300 DPI, but that needs >3150 px on the
    # long side, which Recraft's 2K models do not emit.
    "source_resolution": {"min_dpi": 200, "action": "warning"},
    "output": {"pdf": True, "zip": True},
    "cover": "",
    # Which optional image generator `kdp.py generate` / `kdp.py regenerate`
    # uses. This is the single source of truth — no --recraft/--firefly flag.
    # Recraft quality knobs (model/size/style/upscale) live in .env, not here.
    "generate": {
        "provider": "recraft",
        # When true, generated interior pages are thresholded to pure
        # black-and-white PNGs at download time. Covers stay full color.
        "monochrome": False,
        # Append an explicit "no solid black fills" instruction to prompts
        # at generation time. Keeps line art colorable (outlines only).
        "no_solid_fills": True,
        # Prompt quality controls — added to every scaffolded page prompt.
        "prompt_anatomy_guardrails": True,   # correct anatomy: two hands, proper fingers, no extra limbs
        "prompt_quality_boost": True,        # quality keywords: clean bold closed outlines, crisp line art
        "prompt_negative": "",               # optional negative prompt (generators that support it)
        # Cover title rendering. When true, the cover prompt asks the image
        # generator to draw the book title stylized on the cover art. When
        # false (default), the cover is generated without words and kdp.py
        # build draws the title deterministically via cover_text.
        "cover_title_text": False,           # ask generator to render title on cover
        "cover_title_style": "",             # optional typography hint
    },
    # Text drawn onto output/cover.png at build time. Image generators are
    # unreliable at spelling, so the title is added programmatically instead.
    "cover_text": {
        "enabled": True,
        "title": "",      # "" = fall back to the book's `title`
        "subtitle": "",   # "" = fall back to `kdp.subtitle`
        "author": "",     # "" = fall back to `kdp.author`
        "font": "",       # "" = auto-detect a bold system font
        "size": 0,        # pixels; 0 = auto-scale to the cover width
        "position": "top",  # top | bottom
        "text_color": "white",
        "panel_color": "black",
        "panel_opacity": 0.55,
    },
    "consistency": {
        "character_style": "",
        "line_style": "",
        "complexity": "",
        "target_age": "",
        "aspect_ratio": "",
    },
    "kdp": {
        "language": "english",
        "subtitle": "",
        "author": {"first_name": "", "last_name": ""},
        "contributors": [],
        "series": {"title": "", "number": ""},
        "edition_number": "",
        "description": "",
        "paper_type": "white",
        "is_public_domain": False,
        "is_adult_content": False,
        "reading_age": {"min": "", "max": ""},
        "primary_marketplace": "us",
        "categories": [],
        "keywords": [],
        "low_content_book": False,
        "large_print": False,
    },
}

# The template written for every new book.yaml. Comments explain each field
# so a book only ever needs page_count (and optionally cover) touched.
BOOK_YAML_TEMPLATE = """\
# KDP coloring book configuration.
# This book inherits its printing and generation settings (trim size, DPI,
# margins, line art, output, image generator, cover text, etc.) from the
# shared house defaults at config/defaults.yaml (the cozy-bakery basis).
#
# In day-to-day use only the book-specific fields below need changing:
# title, description, style, page_count, cover, kdp. Anything inherited
# from config/defaults.yaml can be overridden by setting it here directly.
# Remove or edit the `inherit` line to stop inheriting.

inherit: config/defaults.yaml

# Shown as the book title in generated QA reports. Not sent to KDP directly
# (you still fill in the real title/subtitle in KDP's own dashboard).
title: "{title}"

# One or two sentences describing the book's theme, e.g. "Cute baby animals
# in everyday situations." Used by `python kdp.py prompts` to seed each
# page's image-generation prompt — the more specific, the better the
# prompts.
description: ""

# The art-style/technical instructions appended to every generated page
# prompt (line-art vs. mandala vs. cartoon, outline thickness, shading,
# etc.) — this is what keeps every page visually consistent.
style: "{style}"

# Many image-generation tools reject prompts longer than this many
# characters. `python kdp.py prompts` trims the generated prompt to fit —
# it drops from the end (the generic `Style:` text first) rather than
# cutting off the `[SUBJECT]`/`Theme:`. Set to 0 to disable the cap.
prompt_max_chars: 1000

# *** The setting you'll actually change per book. ***
# min/max are a sanity check on how many interior pages this book has
# (the cover, if set below, does not count toward this). KDP paperbacks
# need a minimum page count; 24 is a safe floor for a black/grayscale
# interior. Raise max to whatever your book actually has, or the build
# will fail with "page_count_too_high"/"page_count_too_low".
# `python kdp.py prompts` also uses `max` as the exact number of page
# prompts to generate — set min and max to the same number once you know
# exactly how many pages this book will have.
page_count:
  min: 24
  max: 100

# Optional: the exact filename (as it appears in input/) of the image that
# is this book's front cover, e.g. cover: "cover.png". Leave as "" if all
# files in input/ are interior pages and you don't have a separate cover
# image yet — you'll design the cover in KDP directly in that case.
cover: ""

# Art style for the front-cover prompt that `python kdp.py prompts`
# generates (only used when `cover` above is set).
cover_style: "{cover_style}"

# Extra consistency hints that `python kdp.py prompts` labels and appends
# to every generated prompt (interior pages AND the cover). All optional.
consistency:
  character_style: ""
  line_style: ""
  complexity: ""
  target_age: ""
  aspect_ratio: ""

# Amazon KDP listing fields, matching KDP's own "Paperback Details" setup
# page field-for-field. `python kdp.py metadata <book_dir>` reads this
# section and writes metadata.md. None of this is required to build the
# interior PDF — it only matters when you list the book on Amazon.
kdp:
  language: english
  paper_type: white
  subtitle: ""
  author:
    first_name: ""
    last_name: ""
  contributors: []
  series:
    title: ""
    number: ""
  edition_number: ""
  description: ""
  is_public_domain: false
  is_adult_content: false
  reading_age:
    min: ""
    max: ""
  primary_marketplace: us
  categories: []
  keywords: []
  low_content_book: false
  large_print: false
"""

SUPPORTED_COLOR_MODES = {"grayscale", "rgb"}
SUPPORTED_IMAGE_FIT = {"contain"}
SUPPORTED_PROVIDERS = {"recraft"}
SUPPORTED_COVER_TEXT_POSITIONS = {"top", "bottom"}
SUPPORTED_UPSCALE_FILTERS = {"lanczos", "bicubic", "nearest"}
SUPPORTED_SOURCE_RESOLUTION_ACTIONS = {"warning", "fail"}


def _merge(defaults: dict, override: dict) -> dict:
    out = dict(defaults)
    for k, v in (override or {}).items():
        if isinstance(v, dict) and isinstance(out.get(k), dict):
            out[k] = _merge(out[k], v)
        else:
            out[k] = v
    return out


@dataclass
class BookConfig:
    title: str
    width_in: float
    height_in: float
    dpi: int
    page_count_min: int
    page_count_max: int
    color_mode: str
    image_fit: str
    background: str
    blank_page_action: str
    blank_page_min_nonwhite_fraction: float
    output_pdf: bool
    output_zip: bool
    solid_fill_action: str = "warning"
    solid_fill_max_fraction: float = 0.02
    source_min_dpi: float = 200
    source_resolution_action: str = "warning"
    safe_margin_in: float = 0.25
    extra_safe_margin_in: float = 0.05
    cover_bleed_in: float = 0.125
    cover_spine_in: float = 0.0
    line_art: dict = field(default_factory=dict)
    cover_filename: str | None = None
    cover_back_filename: str | None = None
    description: str = ""
    style: str = DEFAULT_PROMPT_STYLE
    cover_style: str = DEFAULT_COVER_STYLE
    prompt_max_chars: int = 1000
    consistency: dict = field(default_factory=dict)
    kdp: dict = field(default_factory=dict)
    generate: dict = field(default_factory=dict)
    cover_text: dict = field(default_factory=dict)
    # Prompt quality defaults (overridden by book.yaml's generate.*).
    prompt_anatomy_guardrails: bool = True
    prompt_quality_boost: bool = True
    prompt_negative: str = ""
    cover_title_text: bool = False
    cover_title_style: str = ""
    # Border frame defaults (overridden by book.yaml's line_art.border.*).
    border_enabled: bool = False
    border_margin_in: float = 0.10
    border_width_in: float = 0.08
    border_padding_in: float = 0.20
    border_corner_radius_in: float = 0.25
    raw: dict = field(default_factory=dict)

    @property
    def width_px(self) -> int:
        return round(self.width_in * self.dpi)

    @property
    def height_px(self) -> int:
        return round(self.height_in * self.dpi)

    @property
    def canvas_size(self) -> tuple[int, int]:
        return (self.width_px, self.height_px)

    @property
    def content_margin_in(self) -> float:
        """Total inset from the trim edge for interior artwork.

        ``safe_margin_in`` is KDP's 0.25 in minimum; the extra margin keeps
        artwork clearly inside it so a strict checker can't flag edge ink.
        """
        return self.safe_margin_in + self.extra_safe_margin_in

    @property
    def spine_width_in(self) -> float:
        """KDP paperback spine width. Explicit config wins; otherwise derive
        it from the paper stock and the final interior page count."""
        if self.cover_spine_in > 0:
            return self.cover_spine_in
        factor = {"white": 0.002252, "cream": 0.0025, "color": 0.002347}
        paper = str((self.kdp.get("paper_type") or "white")).strip().lower()
        return round(self.page_count_max * factor.get(paper, factor["white"]), 2)

    @property
    def trim_label(self) -> str:
        def fmt(n: float) -> str:
            return f"{n:g}"
        return f"{fmt(self.width_in)}x{fmt(self.height_in)}"

    @property
    def generator_provider(self) -> str:
        """Provider selected in book.yaml (never a CLI flag)."""
        return (self.generate.get("provider") or "recraft").strip().lower()


PROJECT_ROOT = Path(__file__).resolve().parent.parent
SHARED_DEFAULTS_FILENAME = "config/defaults.yaml"


def _load_inherited_defaults(inherit: str, book_dir: Path) -> dict:
    """Resolve and load an ``inherit:`` target from book.yaml.

    A relative path is resolved against the project root (where
    config/defaults.yaml lives); an absolute path is used as-is. Missing
    files fall back to an empty dict so the book still builds.
    """
    candidate = Path(inherit)
    if not candidate.is_absolute():
        candidate = PROJECT_ROOT / candidate
    if not candidate.exists():
        print(
            f"Note: inherited defaults file not found: {candidate} "
            f"(using built-in defaults only)"
        )
        return {}
    with open(candidate, "r", encoding="utf-8") as f:
        data = yaml.safe_load(f) or {}
    return data if isinstance(data, dict) else {}


def load_config(book_dir: Path) -> BookConfig:
    path = book_dir / "book.yaml"
    if not path.exists():
        raise FileNotFoundError(f"Missing book.yaml in {book_dir}")

    with open(path, "r", encoding="utf-8") as f:
        user_cfg = yaml.safe_load(f) or {}

    # A book may inherit its printing + generation settings from a shared
    # defaults file (e.g. config/defaults.yaml, the cozy-bakery basis). The
    # inherited layer sits between the built-in DEFAULTS and the book's own
    # values, so book.yaml only needs book-specific fields (title,
    # description, style, page_count, cover, kdp) and can omit everything
    # inherited. Values set directly in book.yaml win.
    inherit = user_cfg.pop("inherit", None) if isinstance(user_cfg, dict) else None
    base = DEFAULTS
    if inherit is not None:
        inherited = _load_inherited_defaults(str(inherit), book_dir)
        if inherited:
            base = _merge(DEFAULTS, inherited)

    cfg = _merge(base, user_cfg)

    if cfg["color_mode"] not in SUPPORTED_COLOR_MODES:
        raise ValueError(
            f"Unsupported color_mode '{cfg['color_mode']}'. "
            f"Supported: {sorted(SUPPORTED_COLOR_MODES)}"
        )
    if cfg["image_fit"] not in SUPPORTED_IMAGE_FIT:
        raise ValueError(
            f"Unsupported image_fit '{cfg['image_fit']}'. "
            f"Supported: {sorted(SUPPORTED_IMAGE_FIT)}"
        )

    provider = str(cfg["generate"].get("provider") or "recraft").strip().lower()
    if provider not in SUPPORTED_PROVIDERS:
        raise ValueError(
            f"Unsupported generate.provider '{cfg['generate'].get('provider')}'. "
            f"Supported: {sorted(SUPPORTED_PROVIDERS)}"
        )
    cfg["generate"]["provider"] = provider

    position = str(cfg["cover_text"].get("position") or "top").strip().lower()
    if position not in SUPPORTED_COVER_TEXT_POSITIONS:
        raise ValueError(
            f"Unsupported cover_text.position '{cfg['cover_text'].get('position')}'. "
            f"Supported: {sorted(SUPPORTED_COVER_TEXT_POSITIONS)}"
        )
    cfg["cover_text"]["position"] = position

    upscale_filter = str(cfg["line_art"].get("upscale_filter") or "lanczos").strip().lower()
    if upscale_filter not in SUPPORTED_UPSCALE_FILTERS:
        raise ValueError(
            f"Unsupported line_art.upscale_filter '{cfg['line_art'].get('upscale_filter')}'. "
            f"Supported: {sorted(SUPPORTED_UPSCALE_FILTERS)}"
        )
    cfg["line_art"]["upscale_filter"] = upscale_filter

    try:
        antialias_blur = float(cfg["line_art"].get("antialias_blur") or 0.0)
    except (TypeError, ValueError):
        raise ValueError("line_art.antialias_blur must be a number >= 0")
    if antialias_blur < 0:
        raise ValueError("line_art.antialias_blur must be a number >= 0")
    cfg["line_art"]["antialias_blur"] = antialias_blur

    cfg["line_art"]["hollow_fills"] = bool(cfg["line_art"].get("hollow_fills", False))
    for key, default in (("hollow_fill_in", 0.07), ("hollow_outline_in", 0.04)):
        value = cfg["line_art"].get(key, default)
        try:
            value = float(value)
        except (TypeError, ValueError):
            raise ValueError(f"line_art.{key} must be a number > 0 (inches)")
        if value <= 0:
            raise ValueError(f"line_art.{key} must be a number > 0 (inches)")
        cfg["line_art"][key] = value

    def _pixels_in(value: object, name: str) -> float:
        try:
            number = float(value if value is not None else 0.0)
        except (TypeError, ValueError):
            raise ValueError(f"{name} must be a number >= 0")
        if number < 0:
            raise ValueError(f"{name} must be a number >= 0")
        return number

    safe_margin_in = _pixels_in(cfg.get("safe_margin_in"), "safe_margin_in")
    extra_safe_margin_in = _pixels_in(
        cfg.get("extra_safe_margin_in"), "extra_safe_margin_in"
    )
    cover_bleed_in = _pixels_in(cfg.get("cover_bleed_in"), "cover_bleed_in")
    cover_spine_in = _pixels_in(cfg.get("cover_spine_in"), "cover_spine_in")

    solid_fill = cfg["solid_fill"]
    solid_fill_action = str(solid_fill.get("action") or "warning").strip().lower()
    if solid_fill_action not in SUPPORTED_SOURCE_RESOLUTION_ACTIONS:
        raise ValueError(
            f"Unsupported solid_fill.action '{solid_fill.get('action')}'. "
            f"Supported: {sorted(SUPPORTED_SOURCE_RESOLUTION_ACTIONS)}"
        )
    solid_fill_max_fraction = _pixels_in(
        solid_fill.get("max_fraction"), "solid_fill.max_fraction"
    )
    solid_fill["action"] = solid_fill_action
    solid_fill["max_fraction"] = solid_fill_max_fraction

    source_res = cfg["source_resolution"]
    source_min_dpi = _pixels_in(source_res.get("min_dpi"), "source_resolution.min_dpi")
    source_action = str(source_res.get("action") or "warning").strip().lower()
    if source_action not in SUPPORTED_SOURCE_RESOLUTION_ACTIONS:
        raise ValueError(
            f"Unsupported source_resolution.action '{source_res.get('action')}'. "
            f"Supported: {sorted(SUPPORTED_SOURCE_RESOLUTION_ACTIONS)}"
        )
    source_res["min_dpi"] = source_min_dpi
    source_res["action"] = source_action

    paper_type = str(cfg["kdp"].get("paper_type") or "white").strip().lower()
    if paper_type not in {"white", "cream", "color"}:
        raise ValueError(
            f"Unsupported kdp.paper_type '{paper_type}'. Supported: white, cream, color"
        )
    cfg["kdp"]["paper_type"] = paper_type
    content_margin_in = safe_margin_in + extra_safe_margin_in
    if content_margin_in * 2 >= min(float(cfg["trim_size"]["width_in"]), float(cfg["trim_size"]["height_in"])):
        raise ValueError("safe_margin_in + extra_safe_margin_in is too large for this trim size")
    if cover_bleed_in * 2 >= min(float(cfg["trim_size"]["width_in"]), float(cfg["trim_size"]["height_in"])):
        raise ValueError("cover_bleed_in is too large for this trim size")

    # Border settings live under line_art.border in book.yaml.
    _border_cfg = cfg.get("line_art", {}).get("border", {}) if isinstance(cfg.get("line_art"), dict) else {}
    return BookConfig(
        title=cfg["title"],
        description=cfg.get("description") or "",
        style=cfg.get("style") or DEFAULT_PROMPT_STYLE,
        cover_style=cfg.get("cover_style") or DEFAULT_COVER_STYLE,
        prompt_max_chars=int(cfg["prompt_max_chars"]),
        width_in=float(cfg["trim_size"]["width_in"]),
        height_in=float(cfg["trim_size"]["height_in"]),
        dpi=int(cfg["dpi"]),
        page_count_min=int(cfg["page_count"]["min"]),
        page_count_max=int(cfg["page_count"]["max"]),
        color_mode=cfg["color_mode"],
        image_fit=cfg["image_fit"],
        line_art=cfg["line_art"],
        background=cfg["background"],
        blank_page_action=cfg["blank_page"]["action"],
        blank_page_min_nonwhite_fraction=float(
            cfg["blank_page"]["min_nonwhite_fraction"]
        ),
        solid_fill_action=solid_fill_action,
        solid_fill_max_fraction=solid_fill_max_fraction,
        output_pdf=bool(cfg["output"]["pdf"]),
        output_zip=bool(cfg["output"]["zip"]),
        source_min_dpi=source_min_dpi,
        source_resolution_action=source_action,
        safe_margin_in=safe_margin_in,
        extra_safe_margin_in=extra_safe_margin_in,
        cover_bleed_in=cover_bleed_in,
        cover_spine_in=cover_spine_in,
        cover_filename=(cfg.get("cover") or "").strip() or None,
        cover_back_filename=(cfg.get("cover_back") or "").strip() or None,
        consistency=cfg.get("consistency") or {},
        kdp=cfg.get("kdp") or {},
        generate=cfg["generate"],
        cover_text=cfg["cover_text"],
        prompt_anatomy_guardrails=bool(
            cfg["generate"].get("prompt_anatomy_guardrails", True)
        ),
        prompt_quality_boost=bool(cfg["generate"].get("prompt_quality_boost", True)),
        prompt_negative=str(cfg["generate"].get("prompt_negative") or ""),
        cover_title_text=bool(cfg["generate"].get("cover_title_text", False)),
        cover_title_style=str(cfg["generate"].get("cover_title_style") or ""),
        border_enabled=bool(_border_cfg.get("enabled", False)),
        border_margin_in=_pixels_in(
            _border_cfg.get("margin_in", 0.10), "line_art.border.margin_in"
        ),
        border_width_in=_pixels_in(
            _border_cfg.get("width_in", 0.08), "line_art.border.width_in"
        ),
        border_padding_in=_pixels_in(
            _border_cfg.get("padding_in", 0.20), "line_art.border.padding_in"
        ),
        border_corner_radius_in=_pixels_in(
            _border_cfg.get("corner_radius_in", 0.25), "line_art.border.corner_radius_in"
        ),
        raw=cfg,
    )


def write_default_config(book_dir: Path, title: str | None = None) -> Path:
    path = book_dir / "book.yaml"
    if path.exists():
        return path
    with open(path, "w", encoding="utf-8") as f:
        f.write(
            BOOK_YAML_TEMPLATE.format(
                title=title or DEFAULTS["title"],
                style=DEFAULT_PROMPT_STYLE,
                cover_style=DEFAULT_COVER_STYLE,
            )
        )
    return path
