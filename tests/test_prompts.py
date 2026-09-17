import tempfile
import unittest
from pathlib import Path

from src.config import BookConfig
from src.prompts import generate_cover_prompt, generate_prompts, render_cover_prompt, render_prompt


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
        self.assertIn('theme of "Cute Animals"', text)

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


if __name__ == "__main__":
    unittest.main()
