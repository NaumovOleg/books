"""Load and validate book.yaml, resolve pixel canvas from trim size + DPI."""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

import yaml

DEFAULTS = {
    "title": "Untitled Coloring Book",
    "trim_size": {"width_in": 8.5, "height_in": 11},
    "dpi": 300,
    "page_count": {"min": 24, "max": 100},
    "background": "white",
    "color_mode": "grayscale",
    "image_fit": "contain",
    "blank_page": {"action": "warning", "min_nonwhite_fraction": 0.001},
    "output": {"pdf": True, "zip": True},
}

SUPPORTED_COLOR_MODES = {"grayscale", "rgb"}
SUPPORTED_IMAGE_FIT = {"contain"}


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
    def trim_label(self) -> str:
        def fmt(n: float) -> str:
            return f"{n:g}"
        return f"{fmt(self.width_in)}x{fmt(self.height_in)}"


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

    return BookConfig(
        title=cfg["title"],
        width_in=float(cfg["trim_size"]["width_in"]),
        height_in=float(cfg["trim_size"]["height_in"]),
        dpi=int(cfg["dpi"]),
        page_count_min=int(cfg["page_count"]["min"]),
        page_count_max=int(cfg["page_count"]["max"]),
        color_mode=cfg["color_mode"],
        image_fit=cfg["image_fit"],
        background=cfg["background"],
        blank_page_action=cfg["blank_page"]["action"],
        blank_page_min_nonwhite_fraction=float(
            cfg["blank_page"]["min_nonwhite_fraction"]
        ),
        output_pdf=bool(cfg["output"]["pdf"]),
        output_zip=bool(cfg["output"]["zip"]),
        raw=cfg,
    )


def write_default_config(book_dir: Path, title: str | None = None) -> Path:
    path = book_dir / "book.yaml"
    if path.exists():
        return path
    cfg = dict(DEFAULTS)
    if title:
        cfg["title"] = title
    with open(path, "w", encoding="utf-8") as f:
        yaml.safe_dump(cfg, f, sort_keys=False)
    return path
