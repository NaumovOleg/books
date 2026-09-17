"""Write output/manifest.json: one entry per source page with dimensions,
status, warnings, and content hash."""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class PageEntry:
    source: str
    page: int
    status: str
    source_dimensions: tuple[int, int]
    output_dimensions: tuple[int, int]
    file_hash: str
    content_hash: str
    warnings: list[str] = field(default_factory=list)


def write_manifest(path: Path, pages: list[PageEntry], cover: dict | None = None) -> None:
    data = {
        "cover": cover,
        "pages": [
            {
                "source": p.source,
                "page": p.page,
                "status": p.status,
                "source_dimensions": list(p.source_dimensions),
                "output_dimensions": list(p.output_dimensions),
                "file_hash": p.file_hash,
                "content_hash": p.content_hash,
                "warnings": p.warnings,
            }
            for p in pages
        ]
    }
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
