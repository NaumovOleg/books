import tempfile
import unittest
from pathlib import Path

from src.config import load_config


YAML_BASE = """\
title: "Test Book"
trim_size:
  width_in: 8.5
  height_in: 11
dpi: 300
page_count:
  min: 1
  max: 1
"""


def write_config(tmp: Path, extra: str = "") -> Path:
    book_dir = Path(tmp)
    (book_dir / "book.yaml").write_text(YAML_BASE + extra, encoding="utf-8")
    return book_dir


class TestGenerateConfig(unittest.TestCase):
    def test_provider_defaults_to_recraft(self):
        with tempfile.TemporaryDirectory() as tmp:
            config = load_config(write_config(tmp))
            self.assertEqual(config.generator_provider, "recraft")
            self.assertEqual(config.generate["model"], "")

    def test_provider_read_from_book_yaml(self):
        with tempfile.TemporaryDirectory() as tmp:
            book_dir = write_config(
                tmp,
                "\ngenerate:\n  provider: firefly\n  model: recraftv4_1_pro\n  size: '3:4'\n",
            )
            config = load_config(book_dir)
            self.assertEqual(config.generator_provider, "firefly")
            self.assertEqual(config.generate["model"], "recraftv4_1_pro")
            self.assertEqual(config.generate["size"], "3:4")

    def test_invalid_provider_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            book_dir = write_config(tmp, "\ngenerate:\n  provider: midjourney\n")
            with self.assertRaises(ValueError):
                load_config(book_dir)

    def test_kdp_safe_defaults(self):
        with tempfile.TemporaryDirectory() as tmp:
            config = load_config(write_config(tmp))
            self.assertEqual(config.safe_margin_in, 0.25)
            self.assertEqual(config.cover_bleed_in, 0.125)

    def test_spine_width_from_paper_type(self):
        with tempfile.TemporaryDirectory() as tmp:
            config = load_config(write_config(tmp))
            self.assertEqual(config.kdp["paper_type"], "white")
            self.assertEqual(config.spine_width_in, 0.0)  # 1 page rounds to 0.00 in

            book_dir = write_config(tmp, "\ncover_spine_in: 0.3\n")
            self.assertEqual(load_config(book_dir).spine_width_in, 0.3)

    def test_negative_safe_margin_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            book_dir = write_config(tmp, "\nsafe_margin_in: -0.1\n")
            with self.assertRaises(ValueError):
                load_config(book_dir)

    def test_line_art_defaults_to_disabled(self):
        with tempfile.TemporaryDirectory() as tmp:
            config = load_config(write_config(tmp))
            self.assertFalse(config.line_art["enhance"])
            self.assertEqual(config.line_art["upscale_filter"], "lanczos")

    def test_antialias_blur_defaults_to_zero_and_rejects_negative(self):
        with tempfile.TemporaryDirectory() as tmp:
            config = load_config(write_config(tmp))
            self.assertEqual(config.line_art["antialias_blur"], 0.0)
            book_dir = write_config(tmp, "\nline_art:\n  antialias_blur: -1\n")
            with self.assertRaises(ValueError):
                load_config(book_dir)

    def test_invalid_upscale_filter_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            book_dir = write_config(tmp, "\nline_art:\n  upscale_filter: magic\n")
            with self.assertRaises(ValueError):
                load_config(book_dir)

    def test_cover_text_defaults(self):
        with tempfile.TemporaryDirectory() as tmp:
            config = load_config(write_config(tmp))
            self.assertTrue(config.cover_text["enabled"])
            self.assertEqual(config.cover_text["position"], "top")
            self.assertEqual(config.cover_text["panel_opacity"], 0.55)

    def test_invalid_cover_text_position_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            book_dir = write_config(tmp, "\ncover_text:\n  position: middle\n")
            with self.assertRaises(ValueError):
                load_config(book_dir)


if __name__ == "__main__":
    unittest.main()
