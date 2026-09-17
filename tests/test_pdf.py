import tempfile
import unittest
from pathlib import Path

from PIL import Image

from src.pdf import build_pdf, validate_pdf


class TestPdf(unittest.TestCase):
    def test_build_and_validate_page_size_and_count(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            page_paths = []
            for i in range(3):
                p = tmp / f"{i:03d}.png"
                Image.new("RGB", (2550, 3300), (255, 255, 255)).save(p, dpi=(300, 300))
                page_paths.append(p)

            out_pdf = tmp / "interior.pdf"
            build_pdf(page_paths, out_pdf, dpi=300)

            result = validate_pdf(out_pdf, expected_page_count=3, expected_width_in=8.5, expected_height_in=11)
            self.assertTrue(result.exists)
            self.assertTrue(result.opens)
            self.assertEqual(result.page_count, 3)
            self.assertTrue(result.page_count_matches)
            self.assertTrue(result.all_pages_match_size)

    def test_validate_missing_pdf(self):
        result = validate_pdf(Path("/nonexistent/interior.pdf"), 5, 8.5, 11)
        self.assertFalse(result.exists)

    def test_page_count_mismatch_detected(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            p = tmp / "001.png"
            Image.new("RGB", (2550, 3300), (255, 255, 255)).save(p, dpi=(300, 300))
            out_pdf = tmp / "interior.pdf"
            build_pdf([p], out_pdf, dpi=300)

            result = validate_pdf(out_pdf, expected_page_count=5, expected_width_in=8.5, expected_height_in=11)
            self.assertFalse(result.page_count_matches)

    def test_deterministic_rebuild(self):
        # Same output filename in two separate dirs: Pillow embeds the
        # filename as the PDF /Title, so different names would legitimately
        # produce different bytes even though nothing else changed.
        with tempfile.TemporaryDirectory() as tmp1, tempfile.TemporaryDirectory() as tmp2:
            tmp1, tmp2 = Path(tmp1), Path(tmp2)
            p1, p2 = tmp1 / "001.png", tmp2 / "001.png"
            Image.new("RGB", (2550, 3300), (255, 255, 255)).save(p1, dpi=(300, 300))
            Image.new("RGB", (2550, 3300), (255, 255, 255)).save(p2, dpi=(300, 300))

            out1, out2 = tmp1 / "interior.pdf", tmp2 / "interior.pdf"
            build_pdf([p1], out1, dpi=300)
            build_pdf([p2], out2, dpi=300)
            self.assertEqual(out1.read_bytes(), out2.read_bytes())


if __name__ == "__main__":
    unittest.main()
