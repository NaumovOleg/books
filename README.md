# KDP Coloring Book Pipeline

Turns a folder of finished coloring-page images into a validated, print-ready
interior PDF for Amazon KDP. The build step makes zero AI calls and is fully
deterministic. Optional `generate` / `regenerate` commands create the page
images with the provider chosen in `book.yaml` (`generate.provider`: recraft
or firefly).

```
books/my-book/input/001.png ... 050.png
        │
        ▼  python kdp.py build books/my-book
        │
books/my-book/output/interior.pdf   ← upload this to KDP
books/my-book/qa/report.html        ← human-readable QA report
```

## Recommended order of operations

Metadata should describe the *final* book, not a placeholder — do these in
order:

1. Set `title`, `description`, `style`, and pin `page_count.min == max` to
   the exact number of pages this book will have.
2. `python kdp.py prompts books/my-book` — scaffold page prompts (and a
   cover prompt, if `cover` is set).
3. Set `generate.provider` in `book.yaml`, then generate images from those
   prompts with `python kdp.py generate books/my-book` — or generate them in
   any other tool and drop the results into `input/` (one real image per
   prompt file). If a page comes out wrong, redo just that page with
   `python kdp.py regenerate books/my-book 025` instead of rerunning the
   whole batch.
4. `python kdp.py build books/my-book` — check `qa/report.html`, fix
   anything flagged, rebuild until status is `PASS`. The cover title is
   drawn onto `output/cover.png` here, from `book.yaml`.
5. `python kdp.py metadata books/my-book` — only now write the KDP listing
   copy, once the interior is final.

`kdp.py status` will call out when this order was skipped — e.g. when
`metadata.md` exists but the last build wasn't clean, or when the number of
prompt files doesn't match the number of interior images.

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

Only needed if you'll use `kdp.py generate` (or the legacy `kdp.py
firefly`) — see [Generating images
automatically](#generating-images-automatically):

```
cp .env.example .env
```
then fill in the credentials it asks for.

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

## All commands

`kdp.py` is the single entry point — every command below is a subcommand of
it (`python kdp.py --help`, or `python kdp.py <command> --help` for a
command's own flags). There's no separate scripts/task file: this table
*is* the script list.

| Command | What it does |
|---|---|
| `python kdp.py prompts books/my-book` | Scaffold per-page image-gen prompts from `book.yaml` |
| `python kdp.py generate books/my-book` | Send prompts to the provider from `book.yaml`, download into `input/` |
| `python kdp.py regenerate books/my-book 025 cover` | Re-do specific images from their prompts, overwriting `input/` |
| `python kdp.py firefly books/my-book` | Legacy alias; prefer `generate.provider: firefly` in `book.yaml` |
| `python kdp.py build books/my-book` | Build `output/interior.pdf` + QA report from `input/` |
| `python kdp.py validate books/my-book` | Check inputs + existing output, no rebuild |
| `python kdp.py status books/my-book` | Config summary + last QA status |
| `python kdp.py metadata books/my-book` | Generate `metadata.md`, the KDP listing crib sheet |
| `python kdp.py clean books/my-book` | Wipe `work/`, `output/`, `qa/` (`input/` untouched) |

See [Generating page prompts](#generating-page-prompts) and [Generating
images automatically](#generating-images-automatically) for the `prompts`
→ `generate` → `build` pipeline in detail.

## Generating page prompts

If you don't have artwork yet, `python kdp.py prompts books/my-book` reads
`title`, `description`, `style`, `consistency`, and `page_count.max` from
`book.yaml` and writes one markdown file per page to
`books/my-book/prompts/001.md ... NNN.md`, each with a ready-to-use,
clearly labeled base prompt and a `[SUBJECT]` placeholder:

```
[SUBJECT — ...].
Theme: <description>.
Character style: <consistency.character_style>.
Line style: <consistency.line_style>.
Complexity: <consistency.complexity>.
Target audience: <consistency.target_age>.
Aspect ratio: <consistency.aspect_ratio>.
Style: <style>.
```

One labeled field per line — easier for an image model (and a human) to
parse than the same facts buried in a run-on paragraph.

`consistency`'s fields are all optional and blank ones are simply left out
(`aspect_ratio` auto-derives from `trim_size` if you don't set one) — fill
them in when you want a specific recurring character/style locked in across
every page, e.g. `character_style: "same kawaii cat illustration style
throughout the book"`.

Many image-generation tools reject prompts over a certain length. Set
`prompt_max_chars` (default 1000) to whatever your tool requires — long
prompts get trimmed from the end (the generic `Style:` text goes first,
never the subject or theme), with headroom already reserved for the
`[SUBJECT]` text you'll fill in afterward. Set it to `0` to disable the cap.

It's deterministic and needs no AI API call. Reruns never overwrite a
prompt file you've already edited (pass `--force` to regenerate
everything).

To have an AI coding agent (Claude Code, Codex CLI, OpenCode) fill in each
page's `[SUBJECT]` with a distinct, on-theme idea, point it at
`skills/generate-page-prompts.md` — a plain-markdown recipe, not a
vendor-specific plugin, so it works the same in any of them.

## Generating images automatically

Once `prompts/*.md` are filled in (subjects written, no `[SUBJECT]`
placeholders left), `python kdp.py generate` sends them to an image
generator and drops the results straight into `input/` for you — no manual
copy-paste.

**The provider is selected in `book.yaml`, not by a CLI flag:**

```yaml
generate:
  provider: recraft   # or: firefly
  model: recraftv4_1  # Recraft only; "" = library default
  size: ""            # Recraft only; "" = derive from trim_size (8.5x11 -> 3:4)
  style_id: ""        # Recraft only; "" = no custom style
```

### Recraft

Recraft's official, documented API. Create a token at
[recraft.ai → API tokens](https://www.recraft.ai/app/api/api-keys) (the
account needs a positive API unit balance), copy `.env.example` to `.env`,
and fill in `RECRAFT_API_TOKEN`.

```
python kdp.py generate books/my-book --dry-run --limit 3   # sanity check first
python kdp.py generate books/my-book
```

`generate.model` defaults to `recraftv4_1`; set it to `recraftv4_1_pro` for
2K output (better for 300 DPI print, costs more) or
`recraftv4_1_flash_v2` for the cheapest/fastest option. `generate.size` sets
the aspect ratio (blank = closest Recraft ratio to `trim_size`).
`generate.style_id` reuses a custom Recraft style across every page.
Environment variables (`RECRAFT_MODEL`, `RECRAFT_IMAGE_SIZE`,
`RECRAFT_STYLE_ID`) are only fallbacks when the matching book.yaml value is
blank.

Recraft returns roughly 1K images by default, so `build` will warn that
pages were upscaled to the 300 DPI canvas. `recraftv4_1_pro` returns 2K
images, which reduces that upscale factor substantially (about 1.36x instead
of 2.85x at 8.5x11) but costs more per page.

### Firefly

Official, documented Adobe API. Set `generate.provider: firefly` in
`book.yaml`. Needs a Firefly Services credential from the [Adobe Developer
Console](https://developer.adobe.com/console): copy `.env.example` to
`.env` and fill in `FIREFLY_CLIENT_ID` / `FIREFLY_CLIENT_SECRET`.

```
python kdp.py generate books/my-book --dry-run --limit 3
python kdp.py generate books/my-book
```

`python kdp.py firefly books/my-book` still works as a legacy alias.

### Regenerating a single image

If one page (or the cover) came out wrong, redo just that prompt instead of
rerunning the whole book. It uses the same provider and settings from
`book.yaml`, and overwrites the corresponding file in `input/`:

```
python kdp.py regenerate books/my-book 25      # matches prompts/025.md
python kdp.py regenerate books/my-book cover
python kdp.py regenerate books/my-book 025 031 --dry-run
```

### Shared options

`--start N` resumes from page N if a run gets interrupted; `--delay`
controls seconds between requests (default 2). `prompts/cover.md` is
included by default — pass `--no-include-cover` to skip it. `--dry-run`
prints the requests without sending them or requiring credentials.

Neither `build` nor `validate` ever calls an image API: generation is a
separate, explicitly invoked step.

### Cover text

Image generators can't be relied on to spell the title, so the cover
illustration is generated without words and `build` draws the text onto
`output/cover.png` from `book.yaml`:

```yaml
cover_text:
  enabled: true
  title: ""        # "" = use the book's `title`
  subtitle: ""     # "" = use `kdp.subtitle`; false = omit
  author: ""       # "" = use `kdp.author`; false = omit
  font: ""         # "" = auto-detect a bold system font, or a path to a .ttf
  size: 0          # 0 = auto-scale to cover width
  position: top    # top | bottom
  text_color: white
  panel_color: black
  panel_opacity: 0.55
```

Set `enabled: false` to keep the generated artwork untouched. `input/cover.png`
is never modified — only `output/cover.png` gets the text.

## Generating KDP listing metadata

`python kdp.py metadata books/my-book` reads `book.yaml`'s `kdp:` section
and writes `books/my-book/metadata.md`: a field-by-field crib sheet
matching Amazon KDP's own Paperback Details setup page (title, subtitle,
author, description, keywords, categories, reading age, etc.), ready to
copy into the real KDP form. Deterministic, no AI call needed; blank
fields just render as placeholders. Reruns never overwrite an existing
`metadata.md` (pass `--force` to regenerate it).

To have an AI coding agent write the actual listing copy — a real
description, 7 keywords, category suggestions — point it at
`skills/generate-kdp-metadata.md`. It will ask you for facts it must never
guess (your author name, copyright/adult-content status) before writing
anything.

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
generate:
  provider: recraft   # recraft | firefly — no CLI flag needed
  model: ""
  size: ""
  style_id: ""
cover_text:
  enabled: true
  title: ""
  subtitle: ""
  author: ""
  font: ""
  size: 0
  position: top
  text_color: white
  panel_color: black
  panel_opacity: 0.55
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
