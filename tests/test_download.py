import tempfile
import unittest
from pathlib import Path

from PIL import Image

from src.download import force_monochrome


class ForceMonochromeTests(unittest.TestCase):
    def test_pixels_are_pure_black_and_white(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "page.png"
            image = Image.new("RGB", (4, 2), "red")
            image.putpixel((0, 0), (255, 255, 255))
            image.putpixel((1, 1), (0, 0, 0))
            image.save(path)

            result = force_monochrome(path, threshold=170)

            self.assertEqual(result, path)
            with Image.open(result) as mono:
                self.assertEqual(mono.mode, "1")
                self.assertEqual(mono.size, (4, 2))
                values = set(mono.get_flattened_data())
            self.assertTrue(values <= {0, 255})

    def test_threshold_controls_gray_split(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "page.png"
            image = Image.new("L", (2, 1))
            image.putpixel((0, 0), 100)
            image.putpixel((1, 0), 200)
            image.save(path)

            with Image.open(force_monochrome(path, threshold=150)) as mono:
                self.assertEqual(mono.getpixel((0, 0)), 0)
                self.assertEqual(mono.getpixel((1, 0)), 255)


if __name__ == "__main__":
    unittest.main()
