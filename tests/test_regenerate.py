import tempfile
import unittest
from pathlib import Path

from PIL import Image

from kdp import _normalize_generated_png, _resolve_prompt_names


class TestRegenerate(unittest.TestCase):
    def test_resolves_padded_numbers_and_cover(self):
        with tempfile.TemporaryDirectory() as tmp:
            prompts = Path(tmp)
            (prompts / "001.md").write_text("a", encoding="utf-8")
            (prompts / "025.md").write_text("b", encoding="utf-8")
            (prompts / "cover.md").write_text("c", encoding="utf-8")
            self.assertEqual(
                _resolve_prompt_names(prompts, ["1", "25", "cover"]),
                ["001", "025", "cover"],
            )

    def test_missing_prompt_returns_none(self):
        with tempfile.TemporaryDirectory() as tmp:
            prompts = Path(tmp)
            (prompts / "001.md").write_text("a", encoding="utf-8")
            self.assertIsNone(_resolve_prompt_names(prompts, ["999"]))

    def test_normalizes_jpeg_to_png_and_removes_stale(self):
        with tempfile.TemporaryDirectory() as tmp:
            input_dir = Path(tmp)
            stale_png = input_dir / "025.png"
            stale_png.write_bytes(b"old broken png")
            jpg = input_dir / "025.jpg"
            Image.new("RGB", (20, 20), "red").save(jpg, format="JPEG")

            result = _normalize_generated_png(jpg, input_dir, "025")
            self.assertEqual(result, stale_png)
            self.assertTrue(stale_png.is_file())
            self.assertFalse(jpg.exists())
            with Image.open(stale_png) as im:
                self.assertEqual(im.format, "PNG")


if __name__ == "__main__":
    unittest.main()
