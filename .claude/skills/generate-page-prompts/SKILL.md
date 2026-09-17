---
name: generate-page-prompts
description: Generates one distinct AI-image-generation prompt per interior page of a KDP coloring book, from that book's book.yaml (title/description/style/consistency/prompt_max_chars/page_count). Use when the user asks to generate page prompts, write image prompts, keep a consistent character/style across pages, fix a prompt that's too long for their image generator, or fill in prompts for a book under books/. Scaffolds books/<name>/prompts/*.md via `python kdp.py prompts <book_dir>`, then fills in each page's [SUBJECT] placeholder with a distinct, on-theme idea.
---

Read and follow `skills/generate-page-prompts.md` at the project root. That
file is the full, tool-agnostic recipe — it works the same whether it's
followed from Claude Code, OpenAI Codex CLI, or OpenCode, since it's just a
plain markdown recipe plus one deterministic CLI command
(`python kdp.py prompts <book_dir>`), not a Claude-Code-specific mechanism.

This SKILL.md file exists only so Claude Code's own `/skills` picker and
Skill tool can find and invoke it by name. It intentionally does not
duplicate the recipe — `skills/generate-page-prompts.md` is the single
source of truth; edit that file, not this one, when the recipe changes.
