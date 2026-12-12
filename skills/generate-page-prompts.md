# Skill: generate-page-prompts

Generates one distinct, ready-to-use AI-image-generation prompt per interior
page of a coloring book, plus one for the front cover if the book has one,
based on that book's `book.yaml`.

This works the same from Claude Code, OpenAI Codex CLI, OpenCode, or a plain
terminal — it's a markdown recipe plus one deterministic CLI command. No
vendor-specific plugin format, no MCP server, and no AI API call is required
to run the scaffolding step itself.

## When to use this

The user asks you to generate page prompts, write image prompts for a book,
or fill in prompts for a book under `books/`.

## Inputs you need

- `<book_dir>`: the book folder, e.g. `books/animals`.
- That book's `book.yaml` should have `title` and, ideally, `description`
  set (a sentence or two describing the book's theme).
- `style` in `book.yaml` holds the art-style/technical instructions applied
  to every page (line thickness, shading, color or not, etc.) — this is
  what keeps every page visually consistent. It defaults to a plain
  black-and-white coloring-book line-art style; edit it in `book.yaml` if
  the user wants a different look, not in the individual prompt files.
- `page_count.max` is used as the exact number of pages to generate prompts
  for. If `min` and `max` differ, the book doesn't have a pinned page count
  yet — ask the user how many pages they want and set both to that number
  before generating prompts.
- `cover` in `book.yaml` (a filename) means this book has a separate front
  cover. When it's set, also generate `prompts/cover.md` using `cover_style`
  instead of `style` — covers are typically full color and more polished
  even when the interior is plain black-and-white line art.
- `consistency` in `book.yaml` (`character_style`, `line_style`,
  `complexity`, `target_age`, `aspect_ratio`) holds extra hints that get
  labeled and appended to every generated prompt, keeping a recurring
  character/style/audience consistent across all pages. All optional —
  suggest filling these in when the user wants tighter visual consistency
  than `style` alone gives (e.g. a specific recurring character), but don't
  invent values for them yourself; ask what the user wants.
- `prompt_max_chars` in `book.yaml` (default 1000) caps the generated
  prompt's length — many image-generation tools reject longer prompts.
  Long text gets trimmed from the end; the **least-essential consistency
  hints are trimmed first**, while the critical quality sections
  (Theme, Style, Technical, Anatomy, Fills, Color, Negative) are kept.
  If the user's tool rejects a prompt as too long even so, lower this
  number in `book.yaml` and rerun with `--force`, don't hand-edit the
  generated files to shorten them.

## Prompt quality options (book.yaml `generate:`)

These options control what goes into every scaffolded page prompt. They live
in `book.yaml`'s `generate:` section (inherited from `config/defaults.yaml`):

| Option | Default | What it does |
|--------|---------|--------------|
| `generate.prompt_anatomy_guardrails` | `true` | Adds anatomy constraints: exactly two hands, proper fingers/toes, no extra limbs, no distorted faces. Prevents artifacts like three-handed characters. |
| `generate.prompt_quality_boost` | `true` | Adds quality keywords: clean bold closed outlines, crisp line art, etc. |
| `generate.prompt_negative` | `""` | Optional negative-prompt text (for generators that support it). |
| `generate.no_solid_fills` | `true` | When true, prompt says "outlines only — no solid black fills"; when false, fills are allowed. |
| `generate.monochrome` / `color_mode` | `grayscale` | Controls the Color section: black-and-white only vs full color. |

And `line_art.closed_outlines` (default `true`) adds "no gaps in linework"
to the Technical section so paint won't leak through open contours.

And `line_art.border` (default `enabled: false`) controls whether the
cover/page prompt asks the image generator to draw a rounded-corner border
frame around the coloring scene. When `true`, a `Border:` section is added
to every prompt (interior pages and cover) with the style hint from
`line_art.border.border_style` (e.g. "rounded corners, thick clean frame,
cozy Christmas style"). The generator draws the border itself — nothing is
applied programmatically at build time, so `input/` is never modified.

And `generate.cover_title_text` (default `false`) controls whether the
cover prompt asks the image generator to render the book title stylized on
the cover art. When `true`, the title is taken from `book.yaml`'s `title`
field and the prompt asks for it as "stylized, beautiful typography" —
optionally in a style given by `generate.cover_title_style` (e.g.
"playful Christmas lettering", "elegant serif", "hand-drawn chalk").
When `true`, set `cover_text.enabled: false` to avoid the title being
drawn twice (once by the generator, once by `kdp.py build`).

## Prompt format

Each scaffolded file contains labeled sections, one per line:

```
[SUBJECT — a specific scene or character idea for this page].
Theme: <description>.
Style: <style from book.yaml>.
Technical: clean bold closed outlines, no gaps in linework, pure white background, centered composition, fills whole page except margins, coloring book page, kid-friendly.
Anatomy: correct anatomy — exactly two hands, proper fingers and toes, no extra limbs, no distorted faces, no merged body parts.
Fills: outlines only — no solid black fills, no silhouettes; all interiors stay white and colorable.
Color: black-and-white line art only — no color, no gradients, no shading.
Negative: no text, no watermark, no signature, no logo, no frame[. or , no border if border disabled].
Border: draw a rounded-corner border frame around the coloring scene in a <border_style> style. The frame should be clean and bold, enclosing the artwork with rounded corners. Leave white space inside the frame for the coloring scene.  [only when line_art.border.enabled: true]
Character style: <consistency.character_style>.
Line style: <consistency.line_style>.
Complexity: <consistency.complexity>.
Target audience: <consistency.target_age>.
Aspect ratio: <consistency.aspect_ratio>.
```

Blank `consistency` fields are omitted. `aspect_ratio` auto-derives from
`trim_size` when blank (e.g. `8.5:11 portrait`).

If `generate.no_solid_fills` is `false`, the Fills line instead says
"filled areas allowed; black shapes and silhouettes permitted."
If `color_mode` is `rgb`, the Color line says "full color illustration."

## Steps

1. **Scaffold the files (deterministic, no AI call):**

   ```
   python kdp.py prompts <book_dir>
   ```

   This creates `<book_dir>/prompts/001.md ... NNN.md`, one file per page
   (`page_count.max` of them). Each file's entire content is the
   ready-to-paste prompt itself, nothing else (no headers, no HTML
   comments, no "Prompt:" label).

   Rerunning this command is safe — it never overwrites a `prompts/*.md`
   file that already exists. Use `--force` only if the user explicitly asks
   to wipe and regenerate every prompt file.

   If `cover` is set in `book.yaml`, this also creates `prompts/cover.md`,
   one file, using `cover_style` instead of `style` and a `[SUBJECT]`
   placeholder aimed at a front-cover composition rather than a single
   coloring page.

2. **Read the book's theme and style.** Open `<book_dir>/book.yaml` and read
   `title`, `description`, and `style`. If `description` is empty, ask the
   user for a short description of the book's theme before inventing
   subjects — don't guess a theme from nothing.

3. **Fill in each page's `[SUBJECT]`.** For every numbered file in
   `<book_dir>/prompts/`, replace only the `[SUBJECT — ...]` placeholder
   with a specific, concrete scene or character idea consistent with the
   book's theme, and leave everything else on that line untouched. Rules:

   - **No two pages get the same subject** — vary the character, activity,
     and setting across pages.
   - **Anatomy-safe subjects** — describe characters in poses where limbs
     and fingers are clearly visible and countable (e.g. "hands on lap"
     rather than "hands behind back"). Avoid overlapping bodies, foreshortening,
     or extreme angles that confuse image models and cause extra-hand
     artifacts.
   - Keep subjects appropriate for a children's coloring book: simple,
     recognizable shapes; nothing violent or too intricate to color inside
     the lines.
   - **Page-filling composition** — describe scenes that fill the frame:
     the main subject should be large and close, with minimal empty
     background. The prompt already tells the generator "fills whole page
     except margins", so choose subjects that work well zoomed in (e.g.
     "close-up of bear's face" rather than "bear far away in a forest").
   - Never add a header, comment, or label to the file — the whole file
     must stay exactly one paste-ready prompt, nothing more.
   - Edit each file in place; don't rename it or change its page number.

4. **Fill in `prompts/cover.md`'s `[SUBJECT]` too, if it exists.** Describe
   a front-cover composition (the book's main character(s) front and
   center, inviting, sellable at thumbnail size) rather than a single
   coloring scene — this is the one file in `prompts/` that isn't an
   interior page.

5. **Report back** a short page-number → subject list (and the cover
   subject, if any) so the user can sanity-check the set before generating
   any images from these prompts.

## What this skill does NOT do

- It does not call an image-generation API — the output is text prompts the
  user pastes into whatever image generator they use.
- It does not generate the actual coloring-page images or touch
  `<book_dir>/input/`. That is a separate, later step: generate images from
  these prompts, drop the results into `<book_dir>/input/`, then run
  `python kdp.py build <book_dir>`.
