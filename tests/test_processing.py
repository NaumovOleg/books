import unittest

from PIL import Image

from src.config import BookConfig
from src.processing import hollow_large_fills, process_image, solid_black_fraction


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

    def test_line_art_enhance_snaps_grays_to_black_and_white(self):
        config = make_config(
            line_art={
                "enhance": True,
                "threshold": 170,
                "unsharp_radius": 1.0,
                "unsharp_percent": 150,
                "unsharp_threshold": 3,
                "upscale_filter": "lanczos",
            }
        )
        # A small page of mid-gray becomes pure black with enhancement off
        # (grayscale) but pure black or white with it on.
        src = Image.new("RGB", (500, 500), (200, 200, 200))
        plain = process_image(src, make_config()).image.getpixel((1200, 1600))
        sharp = process_image(src, config).image.getpixel((1200, 1600))
        self.assertEqual(plain, (200, 200, 200))
        self.assertEqual(sharp, (255, 255, 255))
        self.assertEqual(sharp[0], sharp[1])

    def test_antialias_blur_softens_thresholded_stair_steps(self):
        base = dict(
            enhance=True,
            threshold=170,
            unsharp_radius=1.0,
            unsharp_percent=0,
            unsharp_threshold=3,
            upscale_filter="nearest",
        )
        src = Image.new("RGB", (100, 100), (255, 255, 255))
        for x in range(50):
            for y in range(100):
                src.putpixel((x, y), (0, 0, 0))

        sharp = process_image(
            src, make_config(width_in=1, height_in=1, line_art={**base, "antialias_blur": 0.0})
        ).image.convert("L")
        smooth = process_image(
            src, make_config(width_in=1, height_in=1, line_art={**base, "antialias_blur": 2.0})
        ).image.convert("L")
        sharp_row = [sharp.getpixel((x, 150)) for x in range(140, 160)]
        smooth_row = [smooth.getpixel((x, 150)) for x in range(140, 160)]
        self.assertEqual(set(sharp_row), {0, 255})
        self.assertGreater(len(set(smooth_row)), 2)

    def test_safe_margin_keeps_artwork_away_from_trim_edge(self):
        config = make_config(safe_margin_in=0.25, extra_safe_margin_in=0.0)
        src = Image.new("RGB", (100, 100), (0, 0, 0))
        result = process_image(src, config)
        black = result.image.convert("L").point(lambda p: 255 if p < 250 else 0)
        bbox = black.getbbox()
        self.assertIsNotNone(bbox)
        margin_px = round(0.25 * config.dpi)
        self.assertGreaterEqual(bbox[0], margin_px)
        self.assertGreaterEqual(bbox[1], margin_px)
        self.assertLessEqual(bbox[2], config.width_px - margin_px)
        self.assertLessEqual(bbox[3], config.height_px - margin_px)

    def test_extra_safe_margin_adds_build_time_inset(self):
        config = make_config(safe_margin_in=0.25, extra_safe_margin_in=0.05)
        src = Image.new("RGB", (100, 100), (0, 0, 0))
        result = process_image(src, config)
        black = result.image.convert("L").point(lambda p: 255 if p < 250 else 0)
        bbox = black.getbbox()
        self.assertIsNotNone(bbox)
        margin_px = round(config.content_margin_in * config.dpi)
        self.assertEqual(margin_px, round(0.30 * config.dpi))
        self.assertGreaterEqual(bbox[0], margin_px)
        self.assertGreaterEqual(bbox[1], margin_px)
        self.assertLessEqual(bbox[2], config.width_px - margin_px)
        self.assertLessEqual(bbox[3], config.height_px - margin_px)

    def test_blank_page_detected(self):
        config = make_config()
        src = Image.new("RGB", (500, 500), (255, 255, 255))
        result = process_image(src, config)
        self.assertLess(result.nonwhite_fraction, config.blank_page_min_nonwhite_fraction)


class TestSolidBlackFraction(unittest.TestCase):
    def test_large_filled_blob_detected(self):
        img = Image.new("L", (400, 400), 255)
        # Filled black square covering ~25% of the page.
        for x in range(100, 300):
            for y in range(100, 300):
                img.putpixel((x, y), 0)
        self.assertGreater(solid_black_fraction(img), 0.20)

    def test_thin_outline_not_flagged(self):
        img = Image.new("L", (400, 400), 255)
        # Large but hollow rectangle outline (2px thick): low fill ratio.
        for x in range(50, 350):
            for t in (50, 51, 348, 349):
                img.putpixel((x, t), 0)
        for y in range(50, 350):
            for t in (50, 51, 348, 349):
                img.putpixel((t, y), 0)
        self.assertEqual(solid_black_fraction(img), 0.0)

    def test_blank_page_returns_zero(self):
        self.assertEqual(solid_black_fraction(Image.new("L", (200, 200), 255)), 0.0)


class TestHollowLargeFills(unittest.TestCase):
    def _filled_square(self):
        img = Image.new("L", (200, 200), 255)
        for x in range(70, 130):
            for y in range(70, 130):
                img.putpixel((x, y), 0)
        return img

    def test_filled_blob_becomes_hollow_outline(self):
        out = hollow_large_fills(
            self._filled_square(), fill_radius=10, outline=5, downscale=1
        ).convert("L")
        # Center of the 60px filled square is now white...
        self.assertEqual(out.getpixel((100, 100)), 255)
        # ...but a pixel inside the kept border is still black.
        self.assertEqual(out.getpixel((72, 100)), 0)

    def test_thin_stroke_is_left_untouched(self):
        img = Image.new("L", (200, 60), 255)
        for x in range(20, 180):
            for y in range(27, 33):  # 6px-tall bold stroke
                img.putpixel((x, y), 0)
        out = hollow_large_fills(
            img, fill_radius=10, outline=5, downscale=1
        ).convert("L")
        # A stroke narrower than 2*fill_radius must survive completely.
        self.assertEqual(out.getpixel((100, 28)), 0)
        self.assertEqual(out.getpixel((100, 30)), 0)

    def test_zero_radius_is_noop(self):
        out = hollow_large_fills(
            self._filled_square(), fill_radius=0, outline=5, downscale=1
        ).convert("L")
        self.assertEqual(out.getpixel((100, 100)), 0)


if __name__ == "__main__":
    unittest.main()
