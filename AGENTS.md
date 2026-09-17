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
kdp.py            CLI entry point: build / validate / status / clean
src/config.py      book.yaml loading + defaults (all tunables live here)
src/images.py      file discovery, natural sort, safe decode, hashing
src/processing.py  per-image transform: flatten transparency, grayscale,
                   contain-fit onto a white canvas of exact pixel size
src/pdf.py         build the multi-page PDF; validate an existing PDF's
                   page count and physical page size
src/validation.py  page-count bounds, duplicate detection, blank-page
                   detection, overall PASS/WARNING/FAILED status
src/manifest.py    output/manifest.json writer
src/reporting.py   qa/report.json and qa/report.html writers
tests/             unittest suite for the above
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
python -m unittest discover tests     # test suite
```

## Rules for agents modifying this repo

- **Never modify files under any `books/*/input/`.** Those are the user's
  source artwork. The pipeline only ever reads them.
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
  commands.** This pipeline must work with zero network access. An AI layer
  (title/keyword/description generation, cover prompts) may be added later
  as a clearly separate, optional command — never a dependency of building
  the interior PDF.
- **Do not introduce MCP-server or agent-framework dependencies.** Any
  coding agent, or a plain terminal, must be able to run
  `python kdp.py build books/my-book` with nothing beyond `requirements.txt`.
- When adding a new image-processing behavior, add it as a `book.yaml`
  option with a sane default (see `src/config.py`'s `DEFAULTS`), not as a
  hardcoded branch.

## Where things go

- User's source images: `books/<name>/input/`
- Generated intermediate pages: `books/<name>/work/pages/`
- Final deliverables: `books/<name>/output/interior.pdf`,
  `output/interior.zip`, `output/manifest.json`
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
