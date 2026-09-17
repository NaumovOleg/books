import unittest

from PIL import Image

from src.config import BookConfig
from src.processing import process_image


def make_config(**overrides):
    defaults = dict(
        title="Test",
        width_in=8.5,
        height_in=11,
        dpi=300,
        page_count_min=1,
        page_count_max=999,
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


class TestProcessImage(unittest.TestCase):
    def test_output_is_exact_canvas_size(self):
        config = make_config()
        src = Image.new("RGB", (1000, 1000), (0, 0, 0))
        result = process_image(src, config)
        self.assertEqual(result.image.size, (config.width_px, config.height_px))

    def test_transparency_composited_to_white(self):
        config = make_config()
        src = Image.new("RGBA", (500, 500), (255, 0, 0, 0))  # fully transparent
        result = process_image(src, config)
        corner = result.image.getpixel((5, 5))
        self.assertEqual(corner, (255, 255, 255))

    def test_grayscale_conversion(self):
        config = make_config(color_mode="grayscale")
        src = Image.new("RGB", (400, 400), (255, 0, 0))
        result = process_image(src, config)
        r, g, b = result.image.getpixel((200, 200))
        self.assertEqual(r, g)
        self.assertEqual(g, b)

    def test_aspect_ratio_preserved_no_distortion(self):
        config = make_config()
        src = Image.new("RGB", (100, 400), (0, 0, 0))  # tall thin image
        result = process_image(src, config)
        # scaled artwork keeps a 1:4 ratio; canvas itself must stay full size
        self.assertEqual(result.image.size, (config.width_px, config.height_px))
        # background corners must be white padding, not stretched artwork
        self.assertEqual(result.image.getpixel((5, 5)), (255, 255, 255))

    def test_blank_page_detected(self):
        config = make_config()
        src = Image.new("RGB", (500, 500), (255, 255, 255))
        result = process_image(src, config)
        self.assertLess(result.nonwhite_fraction, config.blank_page_min_nonwhite_fraction)


if __name__ == "__main__":
    unittest.main()
