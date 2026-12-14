import tempfile
import unittest
from pathlib import Path

from src.config import BookConfig
from src.prompts import (
    _resolved_consistency,
    generate_cover_prompt,
    generate_prompts,
    load_page_subjects,
    regenerate_prompt_pages,
    render_cover_prompt,
    render_prompt,
    write_prompts,
)


def make_config(**overrides):
    defaults = dict(
        title="Cute Animals",
        description="Baby animals, thick outlines",
        style="Simple line art, no shading.",
        cover_style="Full color illustration, no text.",
        cover_filename=None,
        width_in=8.5,
        height_in=11,
        dpi=300,
        page_count_min=3,
        page_count_max=3,
        color_mode="grayscale",
        image_fit="contain",
        background="white",
        blank_page_action="warning",
        blank_page_min_nonwhite_fraction=0.001,
        output_pdf=True,
        output_zip=True,
        line_art={"closed_outlines": True},
        generate={
            "provider": "recraft",
            "monochrome": False,
            "no_solid_fills": True,
            "prompt_anatomy_guardrails": True,
            "prompt_quality_boost": True,
            "prompt_negative": "",
        },
        prompt_anatomy_guardrails=True,
        prompt_quality_boost=True,
        prompt_negative="",
    )
    defaults.update(overrides)
    return BookConfig(**defaults)


class TestPrompts(unittest.TestCase):
    def test_render_includes_description_style_and_subject_placeholder(self):
        text = render_prompt("Cute Animals", "Baby animals, thick outlines", "Simple line art.")
        self.assertIn("Baby animals, thick outlines", text)
        self.assertIn("Simple line art.", text)
        self.assertIn("[SUBJECT", text)

    def test_falls_back_to_title_when_no_description(self):
        text = render_prompt("Cute Animals", "", "Simple line art.")
        self.assertIn("Theme: Cute Animals.", text)

    def test_render_includes_consistency_fields_when_set(self):
        consistency = {
            "character_style": "same kawaii cat illustration style throughout the book",
            "line_style": "consistent thick smooth outlines on every page",
            "complexity": "medium",
            "target_age": "kids and families",
            "aspect_ratio": "8.5:11 portrait",
        }
        text = render_prompt("Cats", "Kawaii cats", "Line art.", consistency)
        self.assertIn("Character style: same kawaii cat illustration style throughout the book.", text)
        self.assertIn("Line style: consistent thick smooth outlines on every page.", text)
        self.assertIn("Complexity: medium.", text)
        self.assertIn("Target audience: kids and families.", text)
        self.assertIn("Aspect ratio: 8.5:11 portrait.", text)

    def test_render_omits_blank_consistency_fields(self):
        text = render_prompt("Cats", "Kawaii cats", "Line art.", {"complexity": "medium"})
        self.assertIn("Complexity: medium.", text)
        self.assertNotIn("Character style:", text)
        self.assertNotIn("Line style:", text)
        self.assertNotIn("Target audience:", text)

    def test_output_is_pure_content_no_header_or_comment(self):
        text = render_prompt("Cute Animals", "Baby animals", "Simple line art.")
        self.assertNotIn("#", text)
        self.assertNotIn("<!--", text)
        self.assertNotIn("Prompt:", text)

    def test_generates_one_file_per_page_count_max(self):
        with tempfile.TemporaryDirectory() as tmp:
            book_dir = Path(tmp)
            config = make_config(page_count_max=3)
            created, skipped, total = generate_prompts(book_dir, config)
            self.assertEqual((created, skipped, total), (3, 0, 3))
            files = sorted((book_dir / "prompts").glob("*.md"))
            self.assertEqual(len(files), 3)
            self.assertEqual(files[0].name, "001.md")

    def test_rerun_skips_existing_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            book_dir = Path(tmp)
            config = make_config(page_count_max=2)
            generate_prompts(book_dir, config)

            custom = (book_dir / "prompts" / "001.md")
            custom.write_text("hand-edited content", encoding="utf-8")

            created, skipped, total = generate_prompts(book_dir, config)
            self.assertEqual((created, skipped, total), (0, 2, 2))
            self.assertEqual(custom.read_text(encoding="utf-8"), "hand-edited content")

    def test_force_overwrites_existing_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            book_dir = Path(tmp)
            config = make_config(page_count_max=1)
            generate_prompts(book_dir, config)
            (book_dir / "prompts" / "001.md").write_text("stale", encoding="utf-8")

            created, skipped, total = generate_prompts(book_dir, config, force=True)
            self.assertEqual((created, skipped, total), (1, 0, 1))
            self.assertNotEqual(
                (book_dir / "prompts" / "001.md").read_text(encoding="utf-8"), "stale"
            )

    def test_force_removes_numbered_prompts_past_new_page_count(self):
        with tempfile.TemporaryDirectory() as tmp:
            book_dir = Path(tmp)
            config = make_config(page_count_max=4)
            generate_prompts(book_dir, config)
            self.assertTrue((book_dir / "prompts" / "004.md").exists())

            small = make_config(page_count_max=2)
            generate_prompts(book_dir, small, force=True)
            self.assertTrue((book_dir / "prompts" / "002.md").exists())
            self.assertFalse((book_dir / "prompts" / "004.md").exists())

    def test_render_cover_prompt_uses_cover_style(self):
        text = render_cover_prompt("Cute Animals", "Baby animals", "Full color, no text.")
        self.assertIn("Baby animals", text)
        self.assertIn("Full color, no text.", text)
        self.assertIn("[SUBJECT", text)
        self.assertIn("cover", text.lower())

    def test_generate_cover_prompt_none_when_no_cover_configured(self):
        with tempfile.TemporaryDirectory() as tmp:
            book_dir = Path(tmp)
            config = make_config(cover_filename=None)
            result = generate_cover_prompt(book_dir, config)
            self.assertIsNone(result)
            self.assertFalse((book_dir / "prompts" / "cover.md").exists())

    def test_generate_cover_prompt_created_then_skipped_then_forced(self):
        with tempfile.TemporaryDirectory() as tmp:
            book_dir = Path(tmp)
            config = make_config(cover_filename="cover.png")

            self.assertEqual(generate_cover_prompt(book_dir, config), "created")
            cover_path = book_dir / "prompts" / "cover.md"
            self.assertTrue(cover_path.exists())

            cover_path.write_text("hand-edited cover prompt", encoding="utf-8")
            self.assertEqual(generate_cover_prompt(book_dir, config), "skipped")
            self.assertEqual(cover_path.read_text(encoding="utf-8"), "hand-edited cover prompt")

            self.assertEqual(generate_cover_prompt(book_dir, config, force=True), "created")
            self.assertNotEqual(cover_path.read_text(encoding="utf-8"), "hand-edited cover prompt")

    def test_aspect_ratio_auto_derived_from_trim_size_when_blank(self):
        config = make_config(width_in=8.5, height_in=11, consistency={})
        self.assertEqual(_resolved_consistency(config)["aspect_ratio"], "8.5:11 portrait")

    def test_aspect_ratio_landscape_when_wider_than_tall(self):
        config = make_config(width_in=11, height_in=8.5, consistency={})
        self.assertEqual(_resolved_consistency(config)["aspect_ratio"], "11:8.5 landscape")

    def test_aspect_ratio_explicit_value_not_overridden(self):
        config = make_config(consistency={"aspect_ratio": "1:1 square"})
        self.assertEqual(_resolved_consistency(config)["aspect_ratio"], "1:1 square")

    def test_generate_prompts_includes_consistency_from_config(self):
        with tempfile.TemporaryDirectory() as tmp:
            book_dir = Path(tmp)
            config = make_config(
                page_count_max=1, consistency={"character_style": "same kawaii cat"}
            )
            generate_prompts(book_dir, config)
            text = (book_dir / "prompts" / "001.md").read_text(encoding="utf-8")
            self.assertIn("Character style: same kawaii cat.", text)
            self.assertIn("Aspect ratio: 8.5:11 portrait.", text)

    def test_long_prompt_truncated_to_max_chars(self):
        long_style = "Very detailed style descriptor. " * 40  # way over 1000 chars
        text = render_prompt("Cats", "Kawaii cats", long_style, max_chars=1000)
        self.assertLessEqual(len(text), 1000)
        self.assertTrue(text.startswith("[SUBJECT"))

    def test_truncation_drops_style_before_theme(self):
        long_style = "Very detailed style descriptor. " * 40
        text = render_prompt("Cats", "A short theme", long_style, max_chars=400)
        self.assertIn("Theme: A short theme.", text)

    def test_anatomy_guardrails_included_by_default(self):
        text = render_prompt("Cats", "Kawaii cats", "Line art.", max_chars=2000)
        self.assertIn("Anatomy:", text)
        self.assertIn("exactly two hands", text)
        self.assertIn("no extra limbs", text)
        self.assertIn("no distorted faces", text)

    def test_anatomy_guardrails_omitted_when_disabled(self):
        text = render_prompt(
            "Cats", "Kawaii cats", "Line art.", max_chars=2000,
            anatomy_guardrails=False,
        )
        self.assertNotIn("Anatomy:", text)

    def test_fills_section_says_outlines_only_when_no_solid_fills(self):
        text = render_prompt(
            "Cats", "Kawaii cats", "Line art.", max_chars=2000,
            no_solid_fills=True,
        )
        self.assertIn("Fills:", text)
        self.assertIn("outlines only", text)
        self.assertIn("no solid black fills", text)

    def test_fills_section_allows_fills_when_disabled(self):
        text = render_prompt(
            "Cats", "Kawaii cats", "Line art.", max_chars=2000,
            no_solid_fills=False,
        )
        self.assertIn("Fills:", text)
        self.assertIn("filled areas allowed", text)

    def test_color_section_grayscale(self):
        text = render_prompt(
            "Cats", "Kawaii cats", "Line art.", max_chars=2000,
            color_mode="grayscale",
        )
        self.assertIn("Color:", text)
        self.assertIn("black-and-white line art only", text)

    def test_color_section_rgb(self):
        text = render_prompt(
            "Cats", "Kawaii cats", "Line art.", max_chars=2000,
            color_mode="rgb",
        )
        self.assertIn("Color:", text)
        self.assertIn("full color illustration", text)

    def test_negative_section_present(self):
        text = render_prompt("Cats", "Kawaii cats", "Line art.", max_chars=2000)
        self.assertIn("Negative:", text)
        self.assertIn("no text", text)
        self.assertIn("no watermark", text)

    def test_technical_section_includes_closed_outlines(self):
        text = render_prompt(
            "Cats", "Kawaii cats", "Line art.", max_chars=2000,
            closed_outlines=True,
        )
        self.assertIn("Technical:", text)
        self.assertIn("no gaps in linework", text)

    def test_critical_sections_come_before_consistency(self):
        text = render_prompt(
            "Cats", "Kawaii cats", "Line art.",
            {"character_style": "same cat", "line_style": "bold"},
            max_chars=2000,
        )
        anatomy_idx = text.find("Anatomy:")
        character_idx = text.find("Character style:")
        self.assertGreater(character_idx, anatomy_idx)

    def test_max_chars_zero_disables_cap(self):
        long_style = "Very detailed style descriptor. " * 40
        text = render_prompt("Cats", "Kawaii cats", long_style, max_chars=0)
        self.assertGreater(len(text), 1000)
        self.assertIn(long_style.strip().rstrip("."), text)

    def test_short_prompt_untouched_by_cap(self):
        text = render_prompt("Cats", "Kawaii cats", "Simple line art.", max_chars=1000)
        self.assertEqual(text, render_prompt("Cats", "Kawaii cats", "Simple line art.", max_chars=0))

    def test_generate_prompts_respects_config_prompt_max_chars(self):
        with tempfile.TemporaryDirectory() as tmp:
            book_dir = Path(tmp)
            config = make_config(
                page_count_max=1,
                style="Very detailed style descriptor. " * 40,
                prompt_max_chars=200,
            )
            generate_prompts(book_dir, config)
            text = (book_dir / "prompts" / "001.md").read_text(encoding="utf-8")
            self.assertLessEqual(len(text), 200)

    def test_render_prompt_fills_subject_instead_of_placeholder(self):
        text = render_prompt(
            "Cats", "Kawaii cats", "Line art.", max_chars=2000, subject="A cute cat on a mat"
        )
        self.assertTrue(text.startswith("A cute cat on a mat.\n"))
        self.assertNotIn("[SUBJECT", text)
        self.assertIn("Theme: Kawaii cats.", text)

    def test_render_prompt_subject_respected_by_max_chars(self):
        # A short subject that fits inside the cap; a long style forces the
        # body to be trimmed while the subject line stays verbatim.
        text = render_prompt(
            "Cats", "Kawaii cats", "Very detailed style descriptor. " * 20,
            max_chars=200, subject="A cat on a mat",
        )
        self.assertTrue(text.startswith("A cat on a mat.\n"))
        self.assertLessEqual(len(text), 200)

    def test_write_prompts_fills_subjects_and_returns_counts(self):
        with tempfile.TemporaryDirectory() as tmp:
            book_dir = Path(tmp)
            config = make_config(page_count_max=3)
            created, skipped, total = write_prompts(
                book_dir,
                config,
                page_subjects={1: "A bear", 2: "A fox", 3: "A hare"},
            )
            self.assertEqual((created, skipped, total), (3, 0, 3))
            self.assertEqual(
                (book_dir / "prompts" / "001.md").read_text(encoding="utf-8").split("\n", 1)[0],
                "A bear.",
            )
            self.assertEqual(
                (book_dir / "prompts" / "002.md").read_text(encoding="utf-8").split("\n", 1)[0],
                "A fox.",
            )
            self.assertTrue((book_dir / "prompts" / "003.md").read_text(encoding="utf-8").startswith("A hare."))

    def test_write_prompts_skips_existing_unless_force(self):
        with tempfile.TemporaryDirectory() as tmp:
            book_dir = Path(tmp)
            config = make_config(page_count_max=2)
            write_prompts(book_dir, config, page_subjects={1: "first", 2: "second"})
            (book_dir / "prompts" / "001.md").write_text("hand-edited", encoding="utf-8")

            created, skipped, total = write_prompts(
                book_dir, config, page_subjects={1: "overwrite", 2: "overwrite"}
            )
            self.assertEqual((created, skipped, total), (0, 2, 2))
            self.assertEqual((book_dir / "prompts" / "001.md").read_text(encoding="utf-8"), "hand-edited")

            created, skipped, total = write_prompts(
                book_dir, config, page_subjects={1: "Overwrite", 2: "Overwrite"}, force=True
            )
            self.assertEqual((created, skipped, total), (2, 0, 2))
            self.assertEqual((book_dir / "prompts" / "001.md").read_text(encoding="utf-8").split("\n", 1)[0], "Overwrite.")

    def test_load_page_subjects_returns_filled_only(self):
        with tempfile.TemporaryDirectory() as tmp:
            book_dir = Path(tmp)
            config = make_config(page_count_max=3)
            write_prompts(
                book_dir,
                config,
                page_subjects={1: "A bear", 3: "A hare"},
            )
            # Page 2 stays a placeholder; page 1 and 3 are filled.
            subjects = load_page_subjects(book_dir)
            self.assertEqual(subjects, {1: "A bear.", 3: "A hare."})

    def test_load_page_subjects_empty_when_no_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            book_dir = Path(tmp)
            self.assertEqual(load_page_subjects(book_dir), {})

    def test_regenerate_prompt_pages_overwrites_only_requested(self):
        with tempfile.TemporaryDirectory() as tmp:
            book_dir = Path(tmp)
            config = make_config(page_count_max=3, cover_filename="cover.png")
            write_prompts(
                book_dir,
                config,
                page_subjects={1: "A bear", 2: "A fox", 3: "A hare"},
            )
            generate_cover_prompt(book_dir, config, cover_subject="Old cover")
            # Regenerate only pages 1 and the cover, leaving 2 and 3 untouched.
            result = regenerate_prompt_pages(
                book_dir,
                config,
                page_subjects={1: "New bear"},
                cover_subject="New cover",
            )
            self.assertEqual(result["written"], 1)
            self.assertTrue(result["cover"])
            self.assertEqual(
                (book_dir / "prompts" / "001.md").read_text(encoding="utf-8").split("\n", 1)[0],
                "New bear.",
            )
            # Page 2 and 3 were not requested, so they keep their original subjects.
            self.assertEqual(
                (book_dir / "prompts" / "002.md").read_text(encoding="utf-8").split("\n", 1)[0],
                "A fox.",
            )
            self.assertEqual(
                (book_dir / "prompts" / "003.md").read_text(encoding="utf-8").split("\n", 1)[0],
                "A hare.",
            )
            self.assertEqual(
                (book_dir / "prompts" / "cover.md").read_text(encoding="utf-8").split("\n", 1)[0],
                "New cover.",
            )

    def test_regenerate_prompt_pages_creates_missing_numbered_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            book_dir = Path(tmp)
            config = make_config(page_count_max=2)
            write_prompts(book_dir, config)  # placeholders only
            result = regenerate_prompt_pages(
                book_dir, config, page_subjects={1: "Only page one"}
            )
            self.assertEqual(result["written"], 1)
            self.assertFalse(result["cover"])
            self.assertTrue((book_dir / "prompts" / "001.md").read_text(encoding="utf-8").startswith("Only page one."))


if __name__ == "__main__":
    unittest.main()
