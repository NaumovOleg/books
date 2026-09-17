import unittest
from pathlib import Path

from src.images import natural_sort_key


class TestNaturalSort(unittest.TestCase):
    def sort(self, names):
        return [p.name for p in sorted((Path(n) for n in names), key=natural_sort_key)]

    def test_numeric_order_not_lexical(self):
        self.assertEqual(
            self.sort(["1.png", "10.png", "2.png", "3.png"]),
            ["1.png", "2.png", "3.png", "10.png"],
        )

    def test_prefixed_numbers(self):
        self.assertEqual(
            self.sort(["page_010.png", "page_2.png", "page_1.png"]),
            ["page_1.png", "page_2.png", "page_010.png"],
        )

    def test_word_prefix_variants(self):
        self.assertEqual(
            self.sort(["animal-10.png", "animal-2.png", "animal-1.png"]),
            ["animal-1.png", "animal-2.png", "animal-10.png"],
        )

    def test_deterministic_repeat(self):
        names = ["003.png", "1.png", "20.png", "2.png"]
        self.assertEqual(self.sort(names), self.sort(names))


if __name__ == "__main__":
    unittest.main()
