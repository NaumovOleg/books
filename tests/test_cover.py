import tempfile
import unittest
from pathlib import Path

from PIL import Image

from src.config import BookConfig
from src.cover import add_cover_text, cover_text_values


def make_config(**overrides):
    defaults = dict(
        title="Cozy Bakery Coloring Book",
        width_in=8.5,
        height_in=11,
        dpi=300,
        page_count_min=1,
        page_count_max=1,
        color_mode="rgb",
        image_fit="contain",
        background="white",
        blank_page_action="warning",
        blank_page_min_nonwhite_fraction=0.001,
        output_pdf=True,
        output_zip=True,
        kdp={"subtitle": "Bold & Easy Scenes", "author": {"first_name": "Oleg", "last_name": "Naumov"}},
        cover_text={"enabled": True},
    )
    defaults.update(overrides)
    return BookConfig(**defaults)


class TestCoverText(unittest.TestCase):
    def test_fallbacks_from_title_kdp_and_author(self):
        config = make_config()
        self.assertEqual(
            cover_text_values(config),
            ("Cozy Bakery Coloring Book", "Bold & Easy Scenes", "Oleg Naumov"),
        )

    def test_explicit_false_disables_fallback(self):
        config = make_config(
            cover_text={"enabled": True, "subtitle": False, "author": False}
        )
        self.assertEqual(cover_text_values(config)[1:], ("", ""))

    def test_disabled_returns_original_image(self):
        image = Image.new("RGB", (300, 400), "white")
        config = make_config(cover_text={"enabled": False})
        self.assertIs(add_cover_text(image, config), image)

    def test_draws_text_and_preserves_size(self):
        image = Image.new("RGB", (300, 400), "white")
        config = make_config(cover_text={"enabled": True, "size": 32})
        result = add_cover_text(image, config)
        self.assertEqual(result.size, image.size)
        self.assertNotEqual(result.tobytes(), image.tobytes())

    def test_bottom_position_changes_placement(self):
        image = Image.new("RGB", (300, 400), "white")
        top = add_cover_text(image, make_config(cover_text={"enabled": True, "size": 32}))
        bottom = add_cover_text(
            image, make_config(cover_text={"enabled": True, "size": 32, "position": "bottom"})
        )
        self.assertNotEqual(top.tobytes(), bottom.tobytes())


if __name__ == "__main__":
    unittest.main()
