# KDP Coloring Book Pipeline

Turns a folder of finished coloring-page images into a validated, print-ready
interior PDF for Amazon KDP. The build step makes zero AI calls and is fully
deterministic. Optional `generate` / `regenerate` commands create the page
images with the provider chosen in `book.yaml` (`generate.provider`: recraft).

```
books/my-book/input/001.png ... 050.png
        │
        ▼  python kdp.py build books/my-book
        │
books/my-book/output/interior.pdf   ← upload this to KDP
books/my-book/qa/report.html        ← human-readable QA report
```

## Step-by-step flow (run each script manually, in this order)

This is the complete path from an empty book folder to a PDF you can upload.
Every step below is one command (or one edit). `books/my-book` is the example —
substitute your own folder.

### Step 0 — Install (once per machine)

```
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env               # only needed for generate / regenerate
```

Fill in `.env` with the credentials of the provider you picked in Step 3.

### Step 1 — Create the book and edit `book.yaml`

```
mkdir -p books/my-book
python kdp.py prompts books/my-book
```

That first `prompts` run auto-creates `book.yaml`, the `input/`, `work/`,
`output/`, `qa/` folders and placeholder prompt files. Now edit
`books/my-book/book.yaml`:

- `title`, `description`, `style` — the book's content and art direction
- `page_count.min` and `page_count.max` — set **both** to the exact number of
  interior pages, e.g. `40`
- `cover: "cover.png"` — if you want a separate full-color cover
- `cover_text:` — the title drawn onto the cover (see [Cover text](#cover-text))

Because the page count changed, regenerate the prompt files with the final
count:

```
python kdp.py prompts books/my-book --force
```

> `--force` overwrites prompts. Use it only here, before you write any
> page-specific subjects; later reruns without `--force` keep your edits.

### Step 2 — Fill in the prompts

Edit `books/my-book/prompts/001.md ... NNN.md` (and `cover.md`) — replace each
`[SUBJECT]` placeholder with a specific scene idea. A human can do it by hand;
an AI coding agent can follow `skills/generate-page-prompts.md`.

Check that nothing was missed:

```
grep -R '\[SUBJECT' books/my-book/prompts/     # no output = all filled in
```

Skip Steps 2–4 if you already have your own finished images — just put them in
`books/my-book/input/` and go to Step 6.

### Step 3 — Choose the generator in `book.yaml`

```
generate:
  provider: recraft
  monochrome: false       # true = force interior pages to pure black/white
  no_solid_fills: true    # outlines only; never fill shapes solid black
```

No CLI flag selects the provider (only `recraft` is supported). `monochrome: true`
thresholds every generated interior page to black-and-white at download time
(the cover stays full color); use it when the model adds color despite a "no
color" prompt. `no_solid_fills: true` appends an explicit "line art only, no
solid black fills, white interiors" instruction to every interior prompt so
pages stay colorable. Recraft needs `RECRAFT_API_TOKEN` in `.env`.
Recraft's model, size, style and upscale are set in `.env` (see
`.env.example`) — not in `book.yaml`.

`python kdp.py create-style` uploads every image in the book's
`references/` folder to Recraft's `/v1/styles` endpoint and saves the style
`id` to `style.json` next to `book.yaml`. Later `generate`/`regenerate`
requests pass that `style_id` instead of re-uploading the images — this
avoids the per-request style creation charge ($0.005 per image) and keeps
every page in one art style.

**Recommended workflow for style consistency:**

1. Drop your style reference images (PNG/JPG/WEBP) into
   `books/my-book/references/`. You can add as many as you like (up to 10,
   64 MB total) — they all shape the shared style.
2. Run `python kdp.py create-style books/my-book` once — this uploads all
   reference images to Recraft's `/v1/styles` and saves the style `id` to
   `style.json`.
3. Run `python kdp.py generate books/my-book` — every request passes the
   saved `style_id` instead of re-uploading the references.
4. If you add or remove reference images, re-run `create-style` to refresh
   `style.json`. If you want a different style match, pass
   `--match precise` (default is `flexible`).

When a style reference is set and `RECRAFT_MODEL` is not set in `.env`, the
pipeline automatically switches to `recraftv4_styles` — Recraft's dedicated
model for style-consistent generation (1K, $0.035/image). It always requires
a style, which the references supply. You can override the model in `.env`
if you prefer a different variant (e.g. `recraftv4_styles_pro` for 2K output).

### Step 4 — Generate the images

```
python kdp.py generate books/my-book --dry-run --limit 3   # sanity check first
python kdp.py generate books/my-book                       # full batch
```

By default `generate` only sends prompts for pages that aren't already in
`input/` — re-running it after an interruption or adding new pages never
re-does finished artwork. Pass `--no-skip-existing` to force every page to be
regenerated.

If a run is interrupted, resume from the last unfinished page:

```
python kdp.py generate books/my-book --start 25
```

`build`/`validate` also flag any page whose largest solid black blob is too
big to be line art (`solid_black_fill` in the QA report) — regenerate those so
the page stays colorable.

If a page already has shapes the model filled solid black (a hat, scarf or
mittens a child can't colour), you don't have to regenerate it: enable
`line_art.hollow_fills` and `build` will turn those fills into outlines in the
PDF only. It never edits the source images in `input/`. Only thick 2D blobs
are hollowed, so ordinary bold strokes are left exactly as they are.

### Step 5 — Fix a bad page (repeat as needed)

If a page or the cover came out wrong, redo **only** that prompt — no need to
rerun the whole batch (same provider and settings, overwrites `input/`):

```
python kdp.py regenerate books/my-book 25       # matches prompts/025.md
python kdp.py regenerate books/my-book cover
python kdp.py regenerate books/my-book 025 031 --dry-run
```

### Step 6 — Build the PDF

```
python kdp.py build books/my-book
```

Reads `input/`, writes `work/`, `output/` and `qa/` from scratch, and produces
`output/interior.pdf`, `output/cover.pdf`, `output/cover_front.pdf`,
`output/cover.png`, `output/interior.zip` (manuscript + cover) and
`output/manifest.json`. Interior pages are kept
`safe_margin_in + extra_safe_margin_in` (0.25 + 0.05 = 0.30 in by default)
away from the trim — the extra 0.05 in keeps a strict KDP edge check from
flagging artwork on the 0.25 in boundary. Covers are full-bleed and ignore the
extra margin. `cover.pdf` is a **wraparound** paperback cover:
back + spine + front, with 0.125 in bleed on the outside edges — for an
8.5×11 in / 40-page book on white paper that is **17.34×11.25 in**, which is
exactly the size KDP's cover checker expects. **Exit code 0** = PDFs produced
(PASS or WARNING); **1** = FAILED, no usable result.

### Step 7 — Check the result

```
python kdp.py status books/my-book              # config + last QA status
python kdp.py validate books/my-book            # read-only re-check of input + PDF
open books/my-book/qa/report.html               # thumbnails of every page
```

If QA says WARNING/FAILED, go back to Step 5 (fix the flagged page) or Step 1
(fix `page_count`), then rebuild. Repeat until status is **PASS**.

### Step 8 — Write the KDP listing (only after a clean build)

```
python kdp.py metadata books/my-book
```

Writes `books/my-book/metadata.md`, a copy-paste crib sheet for Amazon's
Paperback Details form. `kdp.py status` warns if you wrote it before a clean
build. To have an agent write the actual description/keywords, use
`skills/generate-kdp-metadata.md`.

### Step 9 — Upload

Upload `books/my-book/output/interior.pdf` as the manuscript and
`books/my-book/output/cover.pdf` as the cover on kdp.amazon.com — upload
`cover.pdf`, **not** `cover.png` and not `cover_front.pdf`. The cover is a
complete wrap: front artwork + computed spine + back. With no `cover_back`
image configured the back is plain white, which is fine for KDP's barcode
area. If you add a back-cover image to `input/` and set `cover_back` in
`book.yaml`, the wrap will use it instead. The spine width comes from
`kdp.paper_type` and the final page count (white paper: 0.002252 in/page).

### Cleanup and full rebuild

```
python kdp.py clean books/my-book      # wipe work/, output/, qa/ — input/ untouched
python kdp.py build books/my-book      # rebuild from the same input/
```

Metadata should always describe the final book. If you want to regenerate it
after changing `book.yaml`, use `python kdp.py metadata books/my-book --force`.

## Install

See Step 0 above. In short: create and activate a virtual environment, then
`pip install -r requirements.txt`. The `.env` file is only needed for
`generate` / `regenerate` — see [Generating images
automatically](#generating-images-automatically).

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
├── input/            (source images — build never modifies them)
├── work/pages/       (intermediate per-page PNGs)
├── output/
│   ├── interior.pdf  ← manuscript for KDP
│   ├── cover.pdf     ← KDP wrap cover (17.34×11.25 for 40 pages)
│   ├── cover_front.pdf  ← front only, for preview
│   ├── cover.png     ← the titled front artwork
│   ├── interior.zip  ← interior.pdf + cover.pdf
│   └── manifest.json
├── qa/
│   ├── report.json
│   └── report.html
└── book.yaml
```

## All scripts / commands (complete reference)

`kdp.py` is the single entry point — there are no other scripts. Every command
below is a subcommand: `python kdp.py --help` lists them all, and
`python kdp.py <command> --help` shows that command's flags.

| # | Command | What it does | Notes |
|---|---|---|---|
| 1 | `python kdp.py prompts <book> [--force]` | Scaffold `prompts/001.md ... NNN.md` and `cover.md` from `book.yaml` | Without `--force`, existing prompts are never overwritten; `--force` also drops numbered files above the new `page_count`. Creates `book.yaml` + folders if missing. |
| 2 | `python kdp.py create-style <book> [--model M] [--match flexible\|precise]` | Create a Recraft custom style from `references/`, save `style.json` | Uploads all images in `books/<name>/references/` to Recraft `/v1/styles`. Reuses saved `style_id` for all pages, no per-request upload. |
| 3 | `python kdp.py generate <book> [страница...] [--dry-run] [--limit N] [--start N] [--delay S] [--include-cover \| --no-include-cover] [--skip-existing \| --no-skip-existing] [--quiet] [--no-style]` | Send prompts to the provider from `book.yaml`, download into `input/` | Without pages: generates the whole book. With pages: only regenerates those pages into `input/` (same as `regenerate`). Provider/model/style come from `book.yaml`, not flags. Already-present pages are skipped by default (`--no-skip-existing` forces regeneration). `--start` resumes an interrupted run. `--quiet` writes requests to `request.json` instead of sending (also via `QUIET=true` env). `--no-style` ignores `style.json` and `references/` and generates without any style. |
| 4 | `python kdp.py regenerate <book> <page...> [--dry-run] [--quiet] [--no-style]` | Re-generate specific images from their prompts, overwriting `input/` | Same as `generate <book> <page...>`. `25` matches `025.md`; `cover` matches `cover.md`. Writes to `input/`, not `tmp/`. `--quiet` writes requests to `request.json` instead of sending. `--no-style` ignores `style.json` and `references/` and generates without any style. |
| 5 | `python kdp.py build <book> [страница...]` | Full pipeline → `output/interior.pdf`, `output/cover.pdf` (KDP wrap), `cover_front.pdf`, `cover.png`, `interior.zip`, `manifest.json`, `qa/` | Without pages: builds the whole book into `output/`. With pages: builds only those pages into `books/<book>/tmp/pages/` (leaves `output/`/`input/` untouched). Wipes `work/`, `output/`, `qa/` first; never touches `input/`. Exit 0 = PASS/WARNING, 1 = FAILED. |
| 6 | `python kdp.py validate <book>` | Check source images + existing PDF, no rebuild | Read-only; needs an existing `book.yaml`. |
| 7 | `python kdp.py status <book>` | Show config, page counts and last QA status | Read-only; useful before/after every step. |
| 8 | `python kdp.py metadata <book> [--force]` | Generate `books/<name>/metadata.md` for the KDP listing | Without `--force`, an existing file is kept. Run after a clean build. |
| 9 | `python kdp.py clean <book>` | Remove `work/`, `output/`, `qa/` | Never touches `input/`, prompts or config. |
| — | `python -m unittest discover tests` | Run the test suite | No API calls; ~1 second. |

Detailed explanations: [Generating page prompts](#generating-page-prompts),
[Generating images automatically](#generating-images-automatically),
[Generating KDP listing metadata](#generating-kdp-listing-metadata),
[Configuration](#configuration-bookyaml).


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
Layout: keep the top area clear for the title (cover prompt only).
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
  provider: recraft
  monochrome: true    # threshold interior pages to pure black/white; cover stays color
```

`monochrome` applies to Recraft generation only (`generate`/`regenerate`); the
build pipeline still just reads whatever is in `input/`. Recraft quality
controls live in `.env`:

```dotenv
RECRAFT_MODEL=recraftv4_1       # cheap 1K model
RECRAFT_UPSCALE=crisp           # cheap API upscale -> ~3018x4096 at 3:4
RECRAFT_IMAGE_SIZE=3:4          # blank = derive from trim_size
RECRAFT_STYLE_ID=               # optional custom style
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

The default is a **cheap print-quality combo**: `recraftv4_1` generates a 1K
image (896x1216 at 3:4, $0.035) and `RECRAFT_UPSCALE=crisp` asks Recraft's
crisp-upscale endpoint to cleanly enlarge it to ~3018x4096 for another $0.004.
That is ~382 effective DPI on an 8.5x11 page with 0.30 in content margins —
enough for publication — at ~$0.039/image instead of $0.21 for the 2K Pro model. The
`line_art` config then snaps the enlarged edges to crisp black/white.

Set `RECRAFT_UPSCALE=none` for drafts (raw 1K output, ~113 DPI), or
`RECRAFT_MODEL=recraftv4_1_pro` if you want native 2K generation at ~6x the
cost. `RECRAFT_IMAGE_SIZE` sets the aspect ratio (blank = closest Recraft
ratio to `trim_size`), and `RECRAFT_STYLE_ID` reuses a custom Recraft style
across pages. `build`/`validate` flag any source under
`source_resolution.min_dpi` (200 by default), so raw 1K pages can't silently
ship in a book.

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
is never modified — only `output/cover.png` gets the text. `build` then places
that artwork on the front panel of the full wrap `output/cover.pdf` (back +
spine + front + bleed).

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
safe_margin_in: 0.25    # KDP minimum inset from the trim edge
extra_safe_margin_in: 0.05  # extra build-time inset (total 0.30 in); covers ignore it
cover_bleed_in: 0.125   # bleed on the outside of the wrap cover (KDP)
cover_back: ""          # optional back-cover image in input/; "" = white back
cover_spine_in: 0.0     # 0 = derive from kdp.paper_type + page count

# Optional: crisp up low-res black-and-white line art before scaling it to
# the print canvas. Off by default. threshold=170 + LANCZOS + light UnsharpMask
# removes generator blur without adding detail (good for "bold & easy" pages).
# antialias_blur smooths the stair-steps left by thresholding — keep it above
# 0 if the printed lines look pixelated; raise it (e.g. 0.8) for softer edges.
line_art:
  enhance: false
  threshold: 170          # grays below -> black, above -> white; 0 disables
  unsharp_radius: 0.6
  unsharp_percent: 60
  unsharp_threshold: 3
  upscale_filter: lanczos # lanczos | bicubic | nearest
  antialias_blur: 1.0     # 0 = no anti-alias blur
  # Turn solid-black fills into outlines at BUILD time (source files untouched).
  # Only fills at least ~2*hollow_fill_in wide are hollowed; bold strokes stay.
  # Both values are in inches. Raise hollow_fill_in if lines get hollowed.
  hollow_fills: false
  hollow_fill_in: 0.07    # min fill width ~0.14in
  hollow_outline_in: 0.04 # thickness of the outline kept
  border:
    enabled: false        # draw a rounded-corner frame at build time
    margin_in: 0.10       # gap from page edge to outer edge of border
    width_in: 0.08        # border line thickness in inches
    padding_in: 0.20      # gap between inner edge of border and artwork
    corner_radius_in: 0.25  # corner radius of the frame

blank_page:
  action: warning        # warning | fail
  min_nonwhite_fraction: 0.001
solid_fill:
  action: warning        # warning | fail — flags big solid black fills
  max_fraction: 0.02     # largest allowed black blob (fraction of page)
source_resolution:
  min_dpi: 200           # effective DPI on the printable area; 0 disables
  action: warning        # warning | fail — flags low-res source images
output:
  pdf: true
  zip: true
generate:
  provider: recraft      # no CLI flag needed
  monochrome: false      # true = pure black/white interiors (cover stays color)
  no_solid_fills: true   # outlines only; never fill shapes solid black
                         # Recraft model/size/style/upscale live in .env
kdp:
  paper_type: white   # white | cream | color — drives the cover spine width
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
  pages, a near-blank page, or a source image under
  `source_resolution.min_dpi`). Output is still produced; check
  `qa/report.html` before uploading. Set `source_resolution.action: fail` if
  low-res pages should stop the build instead.
- **FAILED** — a source image was corrupt/unreadable, page count is outside
  the configured bounds, or the generated PDF itself failed validation. The
  terminal prints `BUILD FAILED` with the exact file and reason; fix the
  source and rerun.

A corrupted image always stops the build immediately — it is never silently
skipped.

## Supported input formats

PNG, JPG/JPEG, WEBP, TIFF. `build` and `validate` open files in `input/`
read-only and never modify them — only `generate` / `regenerate` write there.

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
