import argparse
import contextlib
import io
import tempfile
import unittest
import zipfile
from pathlib import Path

from PIL import Image

from kdp import cmd_build
from src import pdf as pdfmod


class TestBuildCoverPdf(unittest.TestCase):
    def test_build_produces_cover_pdf_and_packages_it(self):
        with tempfile.TemporaryDirectory() as tmp:
            book_dir = Path(tmp)
            (book_dir / "book.yaml").write_text(
                """\
title: "Test Book"
trim_size:
  width_in: 8.5
  height_in: 11
dpi: 300
page_count:
  min: 1
  max: 1
cover: cover.png
cover_spine_in: 0.09
""",
                encoding="utf-8",
            )
            input_dir = book_dir / "input"
            input_dir.mkdir()
            Image.new("RGB", (100, 100), (255, 255, 255)).save(input_dir / "001.png")
            Image.new("RGB", (100, 100), (200, 190, 180)).save(input_dir / "cover.png")

            with contextlib.redirect_stdout(io.StringIO()):
                rc = cmd_build(argparse.Namespace(book_dir=str(book_dir)))
            self.assertEqual(rc, 0)

            output_dir = book_dir / "output"
            interior = output_dir / "interior.pdf"
            cover_pdf = output_dir / "cover.pdf"
            self.assertTrue(interior.exists())
            self.assertTrue(cover_pdf.exists())

            # 1 page, white paper: 2*8.5 + 0.09 spine + 2*0.125 bleed.
            check = pdfmod.validate_pdf(cover_pdf, 1, 17.34, 11.25)
            self.assertTrue(check.exists)
            self.assertTrue(check.opens)
            self.assertTrue(check.page_count_matches)
            self.assertTrue(check.all_pages_match_size)
            import pymupdf

            with pymupdf.open(cover_pdf) as doc:
                self.assertAlmostEqual(doc[0].rect.width, 17.34 * 72, places=2)
                self.assertAlmostEqual(doc[0].rect.height, 11.25 * 72, places=2)

            with zipfile.ZipFile(output_dir / "interior.zip") as zf:
                self.assertEqual(set(zf.namelist()), {"interior.pdf", "cover.pdf"})

            import json

            manifest = json.loads((output_dir / "manifest.json").read_text())
            self.assertEqual(manifest["cover"]["output_pdf"], "cover.pdf")


class TestCoverBleed(unittest.TestCase):
    """The cover wrap must have bleed on the outside edges only and its pixel
    dimensions must match the cover PDF page size exactly (no squishing)."""

    def _make_book(self, tmp: Path) -> Path:
        book_dir = Path(tmp)
        (book_dir / "book.yaml").write_text(
            """\
title: "Test Book"
trim_size:
  width_in: 8.5
  height_in: 11
dpi: 300
page_count:
  min: 1
  max: 1
cover: cover.png
cover_back: cover_back.png
cover_spine_in: 0.09
""",
            encoding="utf-8",
        )
        input_dir = book_dir / "input"
        input_dir.mkdir()
        Image.new("RGB", (100, 100), (255, 255, 255)).save(input_dir / "001.png")
        Image.new("RGB", (100, 100), (70, 130, 180)).save(input_dir / "cover.png")
        Image.new("RGB", (100, 100), (200, 190, 180)).save(input_dir / "cover_back.png")
        return book_dir

    def test_wrap_matches_pdf_page_and_bleed_is_filled(self):
        with tempfile.TemporaryDirectory() as tmp:
            book_dir = self._make_book(Path(tmp))
            with contextlib.redirect_stdout(io.StringIO()):
                rc = cmd_build(argparse.Namespace(book_dir=str(book_dir)))
            self.assertEqual(rc, 0)

            output_dir = book_dir / "output"
            cover_pdf = output_dir / "cover.pdf"
            wrap_path = book_dir / "work" / "cover_wrap.png"

            check = pdfmod.validate_pdf(cover_pdf, 1, 17.34, 11.25)
            self.assertTrue(check.exists)
            self.assertTrue(check.opens)
            self.assertTrue(check.page_count_matches)
            self.assertTrue(check.all_pages_match_size)

            # PDF page size (in inches) -> pixels at 300 dpi.
            dpi = 300
            page_w_px = round(17.34 * dpi)
            page_h_px = round(11.25 * dpi)

            # The wrap image must be the same size as the PDF page (within a
            # sub-pixel rounding of the 0.125" bleed): no squishing of the
            # bleed artwork.
            with Image.open(wrap_path) as wrap:
                self.assertLessEqual(abs(wrap.size[0] - page_w_px), 1,
                                     f"wrap width {wrap.size[0]} != {page_w_px}")
                self.assertLessEqual(abs(wrap.size[1] - page_h_px), 1,
                                     f"wrap height {wrap.size[1]} != {page_h_px}")
                # Outer edges must be filled with artwork (non-white), proving
                # the background extends into the bleed area on all sides.
                px = wrap.convert("RGB")
                for x, y in ((0, 0), (wrap.size[0] - 1, 0), (0, wrap.size[1] - 1),
                             (wrap.size[0] - 1, wrap.size[1] - 1)):
                    self.assertNotEqual(px.getpixel((x, y)), (255, 255, 255))


if __name__ == "__main__":
    unittest.main()
