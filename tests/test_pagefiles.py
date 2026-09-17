import tempfile
import unittest
from pathlib import Path

from src.pagefiles import load_pages, select_pages


class TestPagefiles(unittest.TestCase):
    def test_load_pages_skips_cover_by_default(self):
        with tempfile.TemporaryDirectory() as tmp:
            book_dir = Path(tmp)
            prompts = book_dir / "prompts"
            prompts.mkdir()
            (prompts / "001.md").write_text("a dog\n")
            (prompts / "002.md").write_text("a cat\n")
            (prompts / "cover.md").write_text("a cover\n")

            pages = load_pages(book_dir, include_cover=False)
            self.assertEqual([n for n, _ in pages], ["001", "002"])

            pages = load_pages(book_dir, include_cover=True)
            self.assertEqual([n for n, _ in pages], ["001", "002", "cover"])

    def test_select_pages_start_and_limit(self):
        pages = [("001", "a"), ("002", "b"), ("003", "c")]
        self.assertEqual(select_pages(pages, start=2, limit=None), [("002", "b"), ("003", "c")])
        self.assertEqual(select_pages(pages, start=1, limit=1), [("001", "a")])


if __name__ == "__main__":
    unittest.main()
