import tempfile
import unittest
from pathlib import Path

from src.config import BookConfig
from src.metadata import generate_metadata, render_metadata


def make_config(kdp=None, **overrides):
    defaults = dict(
        title="Cute Animals",
        description="Baby animals, thick outlines",
        style="Simple line art, no shading.",
        cover_style="Full color illustration, no text.",
        cover_filename=None,
        kdp=kdp or {},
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


class TestMetadata(unittest.TestCase):
    def test_render_blank_kdp_uses_placeholders(self):
        text = render_metadata(make_config())
        self.assertIn("Cute Animals", text)
        self.assertIn("_(not part of a series)_", text)
        self.assertIn("kdp.author.first_name", text)
        self.assertIn("I own the copyright", text)
        self.assertIn("Sexually explicit images or title: No", text)

    def test_render_filled_kdp_fields(self):
        kdp = {
            "language": "english",
            "subtitle": "A Coloring Adventure",
            "author": {"first_name": "Jane", "last_name": "Doe"},
            "contributors": [{"role": "illustrator", "first_name": "Al", "last_name": "Artist"}],
            "series": {"title": "Animal Friends", "number": "1"},
            "description": "A delightful romp through the animal kingdom.",
            "is_public_domain": False,
            "is_adult_content": False,
            "reading_age": {"min": 4, "max": 8},
            "primary_marketplace": "us",
            "categories": ["Children's Books > Animals"],
            "keywords": ["baby animals coloring book", "toddler coloring pages"],
            "low_content_book": False,
            "large_print": False,
        }
        text = render_metadata(make_config(kdp=kdp))
        self.assertIn("A Coloring Adventure", text)
        self.assertIn("Jane Doe", text)
        self.assertIn("Illustrator: Al Artist", text)
        self.assertIn("Animal Friends", text)
        self.assertIn("A delightful romp through the animal kingdom.", text)
        self.assertIn("Reading age: 4 to 8", text)
        self.assertIn("Children's Books > Animals", text)
        self.assertIn("baby animals coloring book", text)

    def test_adult_content_suppresses_reading_age(self):
        kdp = {"is_adult_content": True}
        text = render_metadata(make_config(kdp=kdp))
        self.assertIn("Sexually explicit images or title: Yes", text)
        self.assertNotIn("Reading age", text)

    def test_generate_creates_then_skips_then_forces(self):
        with tempfile.TemporaryDirectory() as tmp:
            book_dir = Path(tmp)
            config = make_config()

            self.assertEqual(generate_metadata(book_dir, config), "created")
            path = book_dir / "metadata.md"
            self.assertTrue(path.exists())

            path.write_text("hand-edited metadata", encoding="utf-8")
            self.assertEqual(generate_metadata(book_dir, config), "skipped")
            self.assertEqual(path.read_text(encoding="utf-8"), "hand-edited metadata")

            self.assertEqual(generate_metadata(book_dir, config, force=True), "created")
            self.assertNotEqual(path.read_text(encoding="utf-8"), "hand-edited metadata")


if __name__ == "__main__":
    unittest.main()
