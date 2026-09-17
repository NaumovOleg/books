"""Write qa/report.json (machine-readable) and qa/report.html (human-readable,
with inline page thumbnails)."""
from __future__ import annotations

import base64
import html
import json
from io import BytesIO
from pathlib import Path

from PIL import Image

from .validation import Issue

THUMB_MAX = 220


def write_report_json(
    path: Path,
    status: str,
    pages_found: int,
    pages_processed: int,
    pages_failed: int,
    issues: list[Issue],
    pdf_pages: int,
    expected_pdf_pages: int,
    trim_label: str,
    dpi: int,
) -> None:
    duplicates = [i.message for i in issues if i.code == "duplicate_image"]
    blank_pages = [i.message for i in issues if i.code == "blank_page"]
    invalid_images = [i.message for i in issues if i.code == "invalid_image"]
    other = [
        {"level": i.level, "code": i.code, "message": i.message}
        for i in issues
        if i.code not in ("duplicate_image", "blank_page", "invalid_image")
    ]

    data = {
        "status": status,
        "pages_found": pages_found,
        "pages_processed": pages_processed,
        "pages_failed": pages_failed,
        "duplicates": duplicates,
        "blank_pages": blank_pages,
        "invalid_images": invalid_images,
        "other_issues": other,
        "pdf_pages": pdf_pages,
        "expected_pdf_pages": expected_pdf_pages,
        "page_size": trim_label,
        "dpi": dpi,
    }
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


def _thumbnail_data_uri(image_path: Path) -> str:
    with Image.open(image_path) as im:
        im = im.convert("RGB")
        im.thumbnail((THUMB_MAX, THUMB_MAX))
        buf = BytesIO()
        im.save(buf, format="JPEG", quality=70)
        b64 = base64.b64encode(buf.getvalue()).decode("ascii")
        return f"data:image/jpeg;base64,{b64}"


def write_report_html(
    path: Path,
    title: str,
    status: str,
    pages_found: int,
    pages_processed: int,
    pages_failed: int,
    issues: list[Issue],
    pdf_pages: int,
    expected_pdf_pages: int,
    trim_label: str,
    dpi: int,
    page_thumbnails: list[tuple[str, Path]],
) -> None:
    status_color = {"PASS": "#1a7f37", "WARNING": "#9a6700", "FAILED": "#cf222e"}.get(
        status, "#555"
    )

    issue_rows = "".join(
        f"<tr><td class='level {i.level.lower()}'>{i.level}</td>"
        f"<td>{html.escape(i.code)}</td><td>{html.escape(i.message)}</td></tr>"
        for i in issues
    ) or "<tr><td colspan='3'>No issues found.</td></tr>"

    thumb_cells = "".join(
        f"<figure><img src='{_thumbnail_data_uri(p)}' alt='{html.escape(name)}'>"
        f"<figcaption>{html.escape(name)}</figcaption></figure>"
        for name, p in page_thumbnails
    )

    doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>QA Report — {html.escape(title)}</title>
<style>
  body {{ font-family: -apple-system, Helvetica, Arial, sans-serif; margin: 2rem; color: #1f2328; }}
  h1 {{ margin-bottom: 0.2rem; }}
  .status {{ display: inline-block; padding: 0.2rem 0.8rem; border-radius: 6px; color: white;
             background: {status_color}; font-weight: 600; }}
  table {{ border-collapse: collapse; margin: 1rem 0; width: 100%; max-width: 900px; }}
  th, td {{ border: 1px solid #d0d7de; padding: 0.4rem 0.6rem; text-align: left; font-size: 0.9rem; }}
  th {{ background: #f6f8fa; }}
  td.level.error {{ color: #cf222e; font-weight: 600; }}
  td.level.warning {{ color: #9a6700; font-weight: 600; }}
  .summary {{ display: flex; gap: 2rem; flex-wrap: wrap; margin: 1rem 0; }}
  .summary div {{ background: #f6f8fa; padding: 0.6rem 1rem; border-radius: 6px; }}
  .thumbs {{ display: flex; flex-wrap: wrap; gap: 0.8rem; margin-top: 1rem; }}
  .thumbs figure {{ margin: 0; text-align: center; font-size: 0.75rem; color: #57606a; }}
  .thumbs img {{ display: block; border: 1px solid #d0d7de; border-radius: 4px; }}
</style>
</head>
<body>
  <h1>{html.escape(title)}</h1>
  <p class="status">{status}</p>
  <div class="summary">
    <div>Pages found<br><strong>{pages_found}</strong></div>
    <div>Pages processed<br><strong>{pages_processed}</strong></div>
    <div>Pages failed<br><strong>{pages_failed}</strong></div>
    <div>PDF pages<br><strong>{pdf_pages} / {expected_pdf_pages}</strong></div>
    <div>Page size<br><strong>{html.escape(trim_label)} in @ {dpi} DPI</strong></div>
  </div>

  <h2>Issues</h2>
  <table>
    <tr><th>Level</th><th>Code</th><th>Message</th></tr>
    {issue_rows}
  </table>

  <h2>Pages</h2>
  <div class="thumbs">
    {thumb_cells}
  </div>
</body>
</html>
"""
    with open(path, "w", encoding="utf-8") as f:
        f.write(doc)
