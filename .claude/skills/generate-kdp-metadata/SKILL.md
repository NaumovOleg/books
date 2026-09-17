---
name: generate-kdp-metadata
description: Fills in book.yaml's kdp section (subtitle, author, description, keywords, categories, reading age, etc.) and generates metadata.md, a copy-paste-ready crib sheet matching Amazon KDP's Paperback Details setup page. Use when the user asks to prepare KDP metadata, fill out the Amazon listing, write keywords or a book description for KDP, or generate metadata.md for a book under books/. Never submits anything to Amazon; never invents the author's name or copyright status.
---

Read and follow `skills/generate-kdp-metadata.md` at the project root. That
file is the full, tool-agnostic recipe — it works the same whether it's
followed from Claude Code, OpenAI Codex CLI, or OpenCode, since it's just a
plain markdown recipe plus one deterministic CLI command
(`python kdp.py metadata <book_dir>`), not a Claude-Code-specific
mechanism.

This SKILL.md file exists only so Claude Code's own `/skills` picker and
Skill tool can find and invoke it by name. It intentionally does not
duplicate the recipe — `skills/generate-kdp-metadata.md` is the single
source of truth; edit that file, not this one, when the recipe changes.
