# Skill: generate-kdp-metadata

Fills in `book.yaml`'s `kdp:` section and generates `metadata.md`: a
field-by-field crib sheet matching Amazon KDP's "Paperback Details" setup
page (Language, Book Title, Subtitle, Series, Edition Number, Author,
Contributors, Description, Publishing Rights, Primary Audience, Primary
Marketplace, Categories, Keywords, Content Type).

This works the same from Claude Code, OpenAI Codex CLI, OpenCode, or a
plain terminal — a markdown recipe plus one deterministic CLI command. No
vendor-specific plugin format, no MCP server, no AI API call required to
run the scaffolding step, and nothing here ever submits anything to Amazon
— KDP's actual form still has to be filled in by hand on kdp.amazon.com.

## When to use this

The user asks to prepare KDP metadata, fill out the Amazon listing, write
keywords or a book description for KDP, or generate `metadata.md` for a
book under `books/`.

## Facts you must ask the user for — never guess

These are legal/attribution facts, not creative content. Never invent a
plausible-looking value:
- `kdp.author.first_name` / `last_name`
- `kdp.is_public_domain` (whether they hold the copyright, or it's public
  domain)
- `kdp.is_adult_content`

If any of these are still blank in `book.yaml`, ask before proceeding to
the content-generation steps below.

## Steps

1. **Scaffold `metadata.md` (deterministic, no AI call):**

   ```
   python kdp.py metadata <book_dir>
   ```

   Reads `book.yaml`'s `kdp:` section (and top-level `title`) and writes
   `<book_dir>/metadata.md`. Any field left blank in `book.yaml` renders as
   a placeholder in the output. Rerunning is safe — it never overwrites an
   existing `metadata.md`; pass `--force` only if the user explicitly wants
   it regenerated from scratch.

2. **Ask for the facts above** if not already set in `book.yaml`.

3. **Write the product description.** In `book.yaml`'s `kdp.description`,
   write ~150-400 words of back-cover-style copy based on the book's
   `title`/`description` (theme) — what's in the book, who it's for, why a
   shopper would buy it. KDP's editor supports basic bold/italic/paragraph
   HTML if useful, but plain text is fine too.

4. **Propose keywords.** Fill `kdp.keywords` with up to 7 entries, each 50
   characters or less. Rules:
   - Specific search phrases a shopper would actually type — not single
     generic words.
   - Don't repeat words already in the title (redundant, wastes a slot).
   - Never use another author's name or a trademark.
   - No subjective/unverifiable claims ("bestselling", "#1", "award
     winning").

5. **Propose categories.** Fill `kdp.categories` with up to 3 category
   paths appropriate to the book's genre/audience, e.g.
   `"Children's Books > Animals > Elephants"`. KDP's real category picker
   is a manual dropdown on the site — these are reference paths for the
   user to select there, not something this skill can submit for them.

6. **Reading age**, for a children's book: propose a sensible `min`/`max`
   in `kdp.reading_age` (e.g. 4 to 8) unless the user specifies otherwise.
   Leave both blank for anything that isn't a children's/YA book.

7. **Regenerate `metadata.md`:**

   ```
   python kdp.py metadata <book_dir> --force
   ```

8. **Report back** the finished `metadata.md` sections so the user can
   copy them straight into KDP's Paperback Details page.

## What this skill does NOT do

- It does not submit anything to Amazon or automate KDP's web form —
  `metadata.md` is a reference document the user copies from by hand.
- It does not touch `input/`, `output/`, or the interior PDF build.
- It never invents the author's legal name or copyright/adult-content
  status — those come from the user.
