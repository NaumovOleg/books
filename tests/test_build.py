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


if __name__ == "__main__":
    unittest.main()
