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
        "provider": "recraft",  # recraft | firefly
        # When true, generated interior pages are thresholded to pure
        # black-and-white PNGs at download time. Covers stay full color.
        "monochrome": False,
        # Append an explicit "no solid black fills" instruction to prompts
        # at generation time. Keeps line art colorable (outlines only).
        "no_solid_fills": True,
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
# In day-to-day use, the only field you should need to change per book is
# page_count (how many pages this specific book has).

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
# etc.) — this is what keeps every page visually consistent. Change it if
# your book isn't a plain black-and-white line-art coloring book.
style: "{style}"

# Many image-generation tools reject prompts longer than this many
# characters. `python kdp.py prompts` trims the generated prompt to fit —
# it drops from the end (the generic `Style:` text first, since that's the
# least essential part) rather than cutting off the `[SUBJECT]`/`Theme:`.
# Set to 0 to disable the cap entirely.
prompt_max_chars: 1000

# Physical page size in inches. 8.5 x 11 is the standard KDP coloring-book
# trim size. Only change this if you are deliberately targeting a different
# KDP trim size (e.g. 8.5 x 8.5 for a square book).
trim_size:
  width_in: 8.5
  height_in: 11

# Print resolution. 300 is the standard KDP requirement for crisp line art.
# Do not lower this.
dpi: 300

# *** The setting you'll actually change per book. ***
# min/max are a sanity check on how many interior pages this book has
# (the cover, if set below, does not count toward this). KDP paperbacks
# need a minimum page count; 24 is a safe floor for a black/grayscale
# interior. Raise max to whatever your book actually has, or the build
# will fail with "page_count_too_high"/"page_count_too_low".
# `python kdp.py prompts` also uses `max` as the exact number of page
# prompts to generate — set min and max to the same number if you know
# exactly how many pages this book will have.
page_count:
  min: 24
  max: 100

# Page background behind the artwork. KDP coloring books use plain white.
background: white

# grayscale = convert every page to black/gray/white (standard for KDP
# coloring-book interiors, and cheaper to print).
# rgb = keep full color.
color_mode: grayscale

# contain = scale each image to fit inside the page while preserving its
# aspect ratio, padding any leftover space with white. Never crops, never
# stretches/distorts the artwork. This is currently the only supported mode.
image_fit: contain

# KDP prints can't reach the trim edge: keep every interior page's artwork
# this far inside it. 0.25 in is KDP's minimum; raise it if you want more air.
safe_margin_in: 0.25

# Additional inset for the build step, added to safe_margin_in. KDP's checker
# can reject artwork sitting exactly on the 0.25 in boundary, so 0.05 in of
# extra space is used by default (total: 0.30 in). Set to 0 to use only
# safe_margin_in. Covers are full-bleed and ignore this setting.
extra_safe_margin_in: 0.05

# Full-bleed cover PDF size = trim size + bleed on each side. KDP asks for
# 0.125 in (about 3 mm) on top, bottom and the outer edge.
cover_bleed_in: 0.125

# KDP paperback covers are a single wrap: back + spine + front. If you have a
# back-cover image, put its filename here; otherwise the back is plain white.
# The spine width is derived from kdp.paper_type and page_count, or you can
# set cover_spine_in explicitly (0 = auto).
cover_back: ""
cover_spine_in: 0.0

# Optional: crisp up black-and-white line art before scaling it to the print
# canvas. Useful when the source is low-res and its anti-aliased edges look
# soft in print: threshold removes the blur, LANCZOS scales cleanly, and a
# light UnsharpMask tightens the final edges. Off by default.
#   enhance: false leaves all pixels untouched.
#   threshold: 1..254 (grays below become pure black, above pure white); 0
#     disables thresholding.
#   upscale_filter: lanczos | bicubic | nearest
#   antialias_blur: radius in final-page pixels applied after scaling to
#     smooth the stair-steps left by thresholding; 0 disables it.
line_art:
  enhance: false
  threshold: 170
  unsharp_radius: 1.0
  unsharp_percent: 150
  unsharp_threshold: 3
  upscale_filter: lanczos
  antialias_blur: 0.0

  # Coloring pages must be outlines only — a shape the AI filled solid black
  # can't be colored in. hollow_fills: true removes those fills at BUILD time
  # (it never touches the source files in input/). Only 2D blobs are hollowed,
  # so ordinary bold strokes survive: a black area must be at least
  # ~2*hollow_fill_in wide in every direction to count as a fill. The fill is
  # replaced by an outline hollow_outline_in thick. Both values are in INCHES;
  # raise hollow_fill_in if bold lines are getting hollowed, lower it to catch
  # thinner fills; raise hollow_outline_in for a bolder kept outline.
  hollow_fills: false
  hollow_fill_in: 0.07
  hollow_outline_in: 0.04

# What to do with a page that is (almost) entirely blank/white.
# action: "warning" reports it in qa/report.json but still builds the PDF.
#         "fail" makes the whole build fail so you must fix/remove it first.
# min_nonwhite_fraction: the fraction of non-white pixels below which a page
#   counts as blank. 0.001 = 0.1% — only trips on pages that are truly empty
#   or near-empty; raise it if you want stricter blank detection.
blank_page:
  action: warning
  min_nonwhite_fraction: 0.001

# Coloring pages must be outlines-only — a big solid black filled shape can't
# be colored in, so it's a generation mistake. This flags a page whose largest
# connected near-black blob is bigger than max_fraction of the page.
# action: "warning" reports it in qa/ but still builds; "fail" stops the build.
# Thin outlines (even large ones) are ignored; only blobby filled areas trip it.
# max_fraction: 0.02 means a single filled blob covering >2% of the page.
solid_fill:
  action: warning
  max_fraction: 0.02

# Minimum effective resolution of each source image on the printable area
# (trim size minus safe_margin_in minus extra_safe_margin_in). Below this,
# build/validate report a resolution issue so low-res AI pages can't silently
# ship in a printed book. 200 DPI is achievable with Recraft's cheap 1K model
# plus crisp upscaling; KDP's 300 DPI ideal needs even more pixels.
source_resolution:
  min_dpi: 200
  action: warning   # warning | fail

# Which deliverables to produce in output/.
output:
  pdf: true   # output/interior.pdf — required for KDP upload
  zip: true   # output/interior.zip — same PDF, zipped, for easy transfer

# Optional: the exact filename (as it appears in input/) of the image that
# is this book's front cover, e.g. cover: "cover.png".
# When set, that file is pulled OUT of the interior page sequence (it does
# not become a numbered page and is not counted toward page_count), is
# processed in full color, and is written separately to output/cover.png.
# Leave as "" if all files in input/ are interior pages and you don't have
# a separate cover image yet — you'll upload/design the cover in KDP
# directly in that case.
cover: ""

# Art style for the front-cover prompt that `python kdp.py prompts`
# generates (only used when `cover` above is set). Usually full color and
# more polished/illustrative than the interior `style` above, since KDP
# covers are typically full color even for a black-and-white interior.
cover_style: "{cover_style}"

# Image generator used by `python kdp.py generate` and `python kdp.py
# regenerate`. Set it here — there is no --recraft/--firefly flag.
#   recraft — needs RECRAFT_API_TOKEN in .env
#   firefly — needs FIREFLY_CLIENT_ID / FIREFLY_CLIENT_SECRET in .env
# Recraft's model/size/style/upscale are configured in .env (see .env.example),
# not here: the default cheap combo is 1K generation + crisp upscale (~$0.039
# per page), which reaches ~377 DPI on an 8.5x11 print area. Pro 2K is ~6x
# pricier and available via RECRAFT_MODEL=recraftv4_1_pro.
# monochrome: true thresholds every generated INTERIOR page to pure black and
# white at download time (the cover is left full color). Models sometimes add
# color despite a "no color" prompt; this makes the source files reliably
# black-and-white before the build pipeline ever sees them.
# no_solid_fills: true appends an explicit "outlines only, no solid black fills"
# instruction to every interior prompt at generation time, so pages stay
# colorable (white interiors, thin black lines/details). Covers are exempt.
generate:
  provider: recraft
  monochrome: false
  no_solid_fills: true

# Text drawn onto output/cover.png at build time. Image models can't be
# trusted to spell the title correctly, so the cover image is generated
# without words and the title is added here, deterministically, in full
# color. Set enabled: false to keep the artwork untouched.
# Blank title/subtitle/author fall back to `title`, `kdp.subtitle` and
# `kdp.author` respectively. font: "" picks a bold system font automatically.
cover_text:
  enabled: true
  title: ""
  subtitle: ""
  author: ""
  font: ""
  size: 0              # 0 = auto-scale to cover width
  position: top        # top | bottom
  text_color: white
  panel_color: black
  panel_opacity: 0.55  # 0 = invisible panel, 1 = solid

# Extra consistency hints that `python kdp.py prompts` labels and appends
# to every generated prompt (interior pages AND the cover), on top of
# `description`/`style` above. All optional — a blank field is simply left
# out of the generated prompt text.
consistency:
  # A recurring main character/art style to keep identical across every
  # page, e.g. "same kawaii cat illustration style throughout the book".
  character_style: ""

  # How outlines should look, e.g. "consistent thick smooth outlines on
  # every page".
  line_style: ""

  # Coloring difficulty, e.g. "simple", "medium", "detailed".
  complexity: ""

  # Who this book is for, e.g. "kids and families", "adults", "toddlers".
  target_age: ""

  # Leave blank to auto-derive from trim_size (e.g. "8.5:11 portrait").
  # Set explicitly only if you want different wording in prompts.
  aspect_ratio: ""

# Amazon KDP listing fields, matching KDP's own "Paperback Details" setup
# page field-for-field. `python kdp.py metadata <book_dir>` reads this
# section and writes metadata.md, a copy-paste-ready crib sheet for that
# page. None of this is required to build the interior PDF — it only
# matters when you're ready to actually list the book on Amazon.
kdp:
  # As shown in KDP's language dropdown, e.g. english, german, french.
  language: english

  # Paper stock drives the spine width KDP expects: white | cream | color.
  paper_type: white

  # Optional. KDP inserts a colon between title and subtitle automatically.
  subtitle: ""

  # Required by KDP before publishing. This is a legal/attribution fact —
  # never invent or guess a name for this field.
  author:
    first_name: ""
    last_name: ""

  # Optional, up to 9. role is one of: author, editor, foreword,
  # illustrator, introduction, narrator, photographer, preface, translator,
  # contributor.
  contributors: []
    # - role: illustrator
    #   first_name: ""
    #   last_name: ""

  # Optional. Leave title blank if this book isn't part of a series.
  series:
    title: ""
    number: ""

  # Optional. Leave blank for a first edition.
  edition_number: ""

  # The actual KDP product-description / back-cover copy shown on the
  # Amazon listing (up to 4000 characters; KDP's editor supports basic
  # bold/italic/list formatting). This is separate from the short
  # `description` field above, which only seeds image-generation prompts.
  description: ""

  # true only if this book's content is public domain. Otherwise leave
  # false, meaning you hold the necessary publishing rights.
  is_public_domain: false

  # Does the cover or interior contain sexually explicit images, or does
  # the title contain sexually explicit language? Almost always false for
  # a coloring book.
  is_adult_content: false

  # Recommended for children's/YA books; leave both blank for anything
  # else. Values are integers 0 ("Baby") through 17.
  reading_age:
    min: ""
    max: ""

  # Which Amazon marketplace you expect most sales from, e.g. us, uk, de,
  # fr, es, it, nl, pl, se, be, ie, jp, ca, au.
  primary_marketplace: us

  # Up to 3. KDP's actual category picker is a manual dropdown on the
  # site (it isn't scriptable), so list full category paths here as a
  # reference to pick from those dropdowns, e.g.
  # "Children's Books > Animals > Elephants".
  categories: []

  # Up to 7, each 50 characters or less. Specific search phrases a shopper
  # would type — not words already in the title, not other authors' names
  # or trademarks, no subjective claims like "bestselling".
  keywords: []

  # Low-content books (journals, notebooks, planners) and large-print
  # books (16pt+ font) have different KDP requirements. Almost always
  # false for an illustrated coloring book.
  low_content_book: false
  large_print: false
"""

SUPPORTED_COLOR_MODES = {"grayscale", "rgb"}
SUPPORTED_IMAGE_FIT = {"contain"}
SUPPORTED_PROVIDERS = {"recraft", "firefly"}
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


def load_config(book_dir: Path) -> BookConfig:
    path = book_dir / "book.yaml"
    if not path.exists():
        raise FileNotFoundError(f"Missing book.yaml in {book_dir}")

    with open(path, "r", encoding="utf-8") as f:
        user_cfg = yaml.safe_load(f) or {}

    cfg = _merge(DEFAULTS, user_cfg)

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
