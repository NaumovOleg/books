# KDP Coloring Book Pipeline

Turns a folder of finished coloring-page images into a validated, print-ready
interior PDF for Amazon KDP. One command, zero AI calls, fully deterministic.

```
books/my-book/input/001.png ... 050.png
        │
        ▼  python kdp.py build books/my-book
        │
books/my-book/output/interior.pdf   ← upload this to KDP
books/my-book/qa/report.html        ← human-readable QA report
```

## Install

```
python -m venv .venv
```

macOS / Linux:
```
source .venv/bin/activate
```

Windows:
```
.venv\Scripts\activate
```

```
pip install -r requirements.txt
```

## Build a book

1. Create a book folder and put your finished page images in `input/`:

   ```
   books/my-book/input/001.png
   books/my-book/input/002.png
   ...
   ```

   Filenames sort naturally (`1, 2, ..., 10`, not `1, 10, 2`) and can use any
   scheme: `1.png`, `page_001.png`, `animal-1.png`.

2. Edit `books/my-book/book.yaml` (auto-created on first run if missing) to
   set trim size, DPI, color mode, and page-count bounds.

3. Build:

   ```
   python kdp.py build books/my-book
   ```

That's it. Every image is validated, converted, resized/padded onto a white
canvas at the exact configured trim size and DPI, assembled into
`output/interior.pdf`, and checked again after the PDF is written (page
count, physical page size). Results land in:

```
books/my-book/
├── input/            (yours — never modified)
├── work/pages/       (intermediate per-page PNGs)
├── output/
│   ├── interior.pdf  ← upload this to KDP
│   ├── interior.zip
│   └── manifest.json
├── qa/
│   ├── report.json
│   └── report.html
└── book.yaml
```

## Other commands

```
python kdp.py validate books/my-book   # check inputs + existing output, no rebuild
python kdp.py status   books/my-book   # config summary + last QA status
python kdp.py clean    books/my-book   # wipe work/, output/, qa/ (input/ untouched)
```

## Configuration (`book.yaml`)

```yaml
title: "Cute Animals Coloring Book"
trim_size:
  width_in: 8.5
  height_in: 11
dpi: 300
page_count:
  min: 24
  max: 100
background: white
color_mode: grayscale   # grayscale | rgb
image_fit: contain      # preserves aspect ratio, pads with white, never crops/stretches
blank_page:
  action: warning        # warning | fail
  min_nonwhite_fraction: 0.001
output:
  pdf: true
  zip: true
```

Nothing in `src/` hardcodes trim size, DPI, or color mode — it all flows
from this file.

## Build status

- **PASS** — no issues, ready to upload.
- **WARNING** — build succeeded but something needs a human look (duplicate
  pages, a near-blank page, an upscaled low-res source). Output is still
  produced; check `qa/report.html` before uploading.
- **FAILED** — a source image was corrupt/unreadable, page count is outside
  the configured bounds, or the generated PDF itself failed validation. The
  terminal prints `BUILD FAILED` with the exact file and reason; fix the
  source and rerun.

A corrupted image always stops the build immediately — it is never silently
skipped.

## Supported input formats

PNG, JPG/JPEG, WEBP, TIFF. Originals in `input/` are opened read-only and
never modified.

## Determinism

Rebuilding an unchanged `input/` twice produces byte-identical
`interior.pdf` and `manifest.json` — no timestamps, no random IDs embedded
in generated content.

## Tests

```
python -m unittest discover tests
```

## Multiple books

Each folder under `books/` is independent (`input/`, `work/`, `output/`,
`qa/`, `book.yaml`). `python kdp.py build books/book-02` only touches
`book-02`.

## Limitations

- `image_fit` only implements `contain` (pad to fit, preserve aspect ratio).
  No `cover`/crop mode.
- Duplicate and blank-page detection are exact/pixel-threshold heuristics,
  not perceptual similarity — near-duplicate (not identical) pages won't be
  flagged.
- PNG's DPI chunk stores an integer pixels-per-meter value, so tools that
  read it back may report e.g. `299.9994` instead of exactly `300` — a PNG
  format rounding artifact, not a defect; the pixel canvas is exactly
  `width_in * dpi` x `height_in * dpi`.
- `build_pdf` holds all processed pages in memory for the save() call
  (Pillow's multi-page API). Fine for a few hundred pages at 300 DPI; a
  very large book may need a streaming/merge-based PDF writer instead.
