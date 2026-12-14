# AGENTS.md

Instructions for AI coding agents (Claude Code, OpenAI Codex CLI, OpenCode,
or any other CLI agent) working on this repository.

## What this project is

A deterministic, CLI-only pipeline that turns a folder of finished
coloring-book page images into a print-ready interior PDF for Amazon KDP.
It is plain Python + Pillow + PyMuPDF. It has no dependency on any specific
AI coding tool, no MCP server, and no AI API calls in the production path.

## Architecture

```
kdp.py            CLI entry point: build / validate / status / clean / prompts / metadata /
                   generate / regenerate (Recraft, provider from book.yaml)
src/config.py      book.yaml loading + defaults (book tunables live here;
                   Recraft model/size/style/upscale live in .env)
src/cover.py       deterministic title text overlay on output/cover.png
src/images.py      file discovery, natural sort, safe decode, hashing
src/processing.py  per-image transform: flatten transparency, grayscale,
                   contain-fit onto a white canvas of exact pixel size
src/pdf.py         build the multi-page PDF; validate an existing PDF's
                   page count and physical page size
src/validation.py  page-count bounds, duplicate detection, blank-page
                   detection, overall PASS/WARNING/FAILED status
src/manifest.py    output/manifest.json writer
src/reporting.py   qa/report.json and qa/report.html writers
src/prompts.py     <book>/prompts/*.md scaffolding (see below)
src/metadata.py    <book>/metadata.md scaffolding (see below)
src/pagefiles.py   shared prompt-file iteration for the image generators
src/download.py    shared download of temporary provider image URLs
src/recraft.py     optional Recraft text-to-image generation (default and
                   only provider). Supports style references: all images in
                   the book's references/ folder are uploaded to Recraft's
                   /v1/styles via `python kdp.py create-style`, which saves
                   the style id to style.json next to book.yaml. Later
                   generate/regenerate runs pass style_id (no per-request
                   reference upload, no extra style creation charge). When
                   references are used and RECRAFT_MODEL is not set in .env,
                   the model switches to recraftv4_styles (Recraft's
                   dedicated style-consistent model).
src/style.py       style creation (/v1/styles) from all images in
                   references/ and style.json loading
tests/             unittest suite for the above
skills/            markdown recipes for AI agents (tool-agnostic, not a
                   Claude Code plugin — see skills/generate-page-prompts.md
                   and skills/generate-kdp-metadata.md)
```

`kdp.py` is the only thing a human or agent should invoke to run the
pipeline. The modules under `src/` are implementation detail — do not add a
second CLI entry point or separate scripts that duplicate `kdp.py`'s
orchestration.

## Commands

```
python kdp.py build books/<name>      # full pipeline, primary workflow
python kdp.py validate books/<name>   # check inputs + existing output, no rebuild
python kdp.py status books/<name>     # config + last QA summary
python kdp.py clean books/<name>      # wipe work/, output/, qa/ only
python kdp.py prompts books/<name>    # scaffold books/<name>/prompts/*.md (see skill below)
python kdp.py metadata books/<name>   # scaffold books/<name>/metadata.md (see skill below)
python kdp.py generate books/<name>   # optional: provider from book.yaml's generate.provider, into input/
python kdp.py regenerate books/<name> 025 cover  # redo specific images from their prompts
python kdp.py create-style books/<name>  # create Recraft style from style_reference, save to style.json
python -m unittest discover tests     # test suite
```

`<book>` may be given either as `books/<name>` or just `<name>`: a bare name
always resolves to `books/<name>` (whether or not it exists yet), so
`python kdp.py build my-book` works from the repo root. Pass an explicit path
(`books/other`, `./elsewhere`, an absolute path) to use a directory outside
`books/`.

`generate` only sends prompts for pages not already present in `input/`
(`--no-skip-existing` forces all). It also appends a "line art only, no solid
black fills" instruction to interior prompts (`generate.no_solid_fills`,
default on), and `build`/`validate` flag any page with an oversized solid
black blob (`solid_fill` config, `solid_black_fill` QA issue) so pages stay
colorable. For pages already filled black, `line_art.hollow_fills` turns those
fills into outlines at build time via a two-scale morphological opening —
never editing `input/` — leaving ordinary bold strokes intact.

## Skill: generate-page-prompts

`skills/generate-page-prompts.md` is the tool-agnostic recipe (plain
markdown, no vendor-specific format) for turning
`python kdp.py prompts books/<name>`'s scaffolded `prompts/*.md` files into
real, distinct per-page image-generation prompts using `book.yaml`'s
`title`/`description`. Read that file when asked to "generate page prompts"
or "write image prompts" for a book. It never touches `input/` or calls an
image-generation API itself — it only produces text prompts for the user to
feed into whatever image generator they use.

There is no single "skill registry" shared by Claude Code, Codex CLI, and
OpenCode — each tool that has a skills/commands concept looks in its own
location. `skills/generate-page-prompts.md` plus this AGENTS.md file (which
every one of those tools reads automatically) is what makes the recipe
discoverable everywhere. `.claude/skills/generate-page-prompts/SKILL.md` is
an additional, optional shim that exists only so Claude Code's own `/skills`
picker lists it by name — it just points back at
`skills/generate-page-prompts.md` and adds nothing Codex/OpenCode need. If
you add a similar convenience shim for another tool, keep the actual recipe
in `skills/generate-page-prompts.md` as the single source of truth and make
the shim a pointer, not a copy.

## Skill: generate-kdp-metadata

`skills/generate-kdp-metadata.md` is the same pattern applied to Amazon's
listing form: `python kdp.py metadata books/<name>` deterministically
scaffolds `metadata.md` from `book.yaml`'s `kdp:` section, and the skill
tells an agent how to fill in the parts that need actual content (product
description, keywords, category suggestions) — while explicitly requiring
it to ask the user for facts it must never guess (author name, copyright
status, adult-content flag). `.claude/skills/generate-kdp-metadata/SKILL.md`
is the same kind of Claude-Code-only pointer shim described above.

## Recommended order of operations (for a book, not the codebase)

`book.yaml` (title/description/style, `page_count.min == max`,
`generate.provider`, `cover_text`) → `prompts` → `generate` (provider from
`book.yaml`) or generate images externally → `input/` → `regenerate` for any
bad page → `build` until QA is `PASS` → `metadata`. Writing
`metadata.md` before a clean build describes content that isn't final yet;
`kdp.py status` flags this, and `validation.check_prompt_coverage` flags a
prompt-count vs. image-count mismatch. See README.md's "Recommended order of
operations" for the user-facing version of this.

## Rules for agents modifying this repo

- **Never modify files under any `books/*/input/` from build/validate/status/
  clean.** Those are the user's source artwork; the pipeline only reads them.
  The explicit `generate` / `regenerate` commands are the only writers, and
  `regenerate` overwrites only the specific image(s) the user asked to redo.
- **Never hardcode trim size, DPI, color mode, or page-count bounds** in
  `src/` or `kdp.py`. Every book-specific value comes from that book's
  `book.yaml` via `src/config.py`.
- **Generated directories are `work/`, `output/`, `qa/`.** They are wiped
  and regenerated on every `build`. Do not add code that treats them as
  persistent state.
- **Keep the pipeline deterministic.** No `datetime.now()`, no random IDs,
  no non-deterministic iteration order in anything that ends up in
  `output/` or `work/`. If you touch `src/pdf.py`, re-run
  `tests/test_pdf.py::test_deterministic_rebuild` — Pillow and PyMuPDF both
  have footguns here (embedded timestamps, random PDF `/ID`).
- **A corrupted or undecodable source image must stop the build**, not be
  silently skipped. See the `ImageDecodeError` handling in `kdp.py`'s
  `cmd_build`.
- **Do not add an AI API call to the `build`/`validate`/`status`/`clean`
  commands.** This pipeline must work with zero network access. Image
  generation lives only in the separate, explicitly invoked `generate` and
  `regenerate` commands (provider from book.yaml's `generate.provider`); it
  must never become a dependency of building the interior PDF.
- **Do not introduce MCP-server or agent-framework dependencies.** Any
  coding agent, or a plain terminal, must be able to run
  `python kdp.py build books/my-book` with nothing beyond `requirements.txt`.
- When adding a new image-processing behavior, add it as a `book.yaml`
  option with a sane default (see `src/config.py`'s `DEFAULTS`), not as a
  hardcoded branch.
- **Shared printing/generation defaults live in `config/defaults.yaml`**, not
  hardcoded in `src/`. A new `book.yaml` written by `write_default_config`
  declares `inherit: config/defaults.yaml` so it inherits cozy-bakery's trim
  size, DPI, margins, line art, output, cover text and generator settings;
  `book.yaml` only needs book-specific fields (title, description, style,
  page_count, cover, kdp). Values set directly in `book.yaml` win over the
  inherited layer. Existing books without an `inherit:` line are unaffected.

## Where things go

- Shared printing/generation defaults: `config/defaults.yaml` (inherited by
  new books via `book.yaml`'s `inherit:` line).
- User's source images: `books/<name>/input/`
- Generated intermediate pages: `books/<name>/work/pages/`
- Final deliverables: `books/<name>/output/interior.pdf` (trim size, safe
  margins), `output/cover.pdf` (KDP wrap: back + spine + front + bleed),
  `output/cover_front.pdf` (front only), `output/cover.png`,
  `output/interior.zip` (manuscript + wrap cover), `output/manifest.json`
- QA reports: `books/<name>/qa/report.json`, `qa/report.html`

## Running a build

```
python kdp.py build books/example-book
```

Exit code `0` means the build completed with status PASS or WARNING (a PDF
was produced — check `qa/report.html` if WARNING before uploading). Exit
code `1` means FAILED: either a source image was invalid, page count was
out of the configured bounds, or the generated PDF itself failed
validation. Never treat a non-zero exit as success.

## Running validation only

```
python kdp.py validate books/example-book
```

Read-only: checks source images and, if present, the existing
`output/interior.pdf`. Does not regenerate anything.
