import unittest

from src.config import BookConfig
from src.validation import (
    check_blank_page,
    check_page_count,
    detect_duplicates,
    overall_status,
)


def make_config(**overrides):
    defaults = dict(
        title="Test",
        width_in=8.5,
        height_in=11,
        dpi=300,
        page_count_min=5,
        page_count_max=10,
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


class TestValidation(unittest.TestCase):
    def test_page_count_within_bounds_no_issues(self):
        self.assertEqual(check_page_count(7, make_config()), [])

    def test_page_count_too_low(self):
        issues = check_page_count(2, make_config())
        self.assertEqual(len(issues), 1)
        self.assertEqual(issues[0].level, "ERROR")

    def test_page_count_too_high(self):
        issues = check_page_count(20, make_config())
        self.assertEqual(len(issues), 1)
        self.assertEqual(issues[0].level, "ERROR")

    def test_duplicate_detection(self):
        pairs = [("a.png", "hash1"), ("b.png", "hash1"), ("c.png", "hash2")]
        issues = detect_duplicates(pairs)
        self.assertEqual(len(issues), 1)
        self.assertEqual(issues[0].level, "WARNING")
        self.assertIn("a.png", issues[0].message)
        self.assertIn("b.png", issues[0].message)

    def test_no_duplicates(self):
        pairs = [("a.png", "hash1"), ("b.png", "hash2")]
        self.assertEqual(detect_duplicates(pairs), [])

    def test_blank_page_warning_by_default(self):
        issues = check_blank_page("x.png", 0.0, make_config())
        self.assertEqual(issues[0].level, "WARNING")

    def test_blank_page_fail_when_configured(self):
        issues = check_blank_page("x.png", 0.0, make_config(blank_page_action="fail"))
        self.assertEqual(issues[0].level, "ERROR")

    def test_overall_status_pass(self):
        self.assertEqual(overall_status([]), "PASS")

    def test_overall_status_warning_then_fail_precedence(self):
        from src.validation import Issue

        self.assertEqual(overall_status([Issue("WARNING", "x", "y")]), "WARNING")
        self.assertEqual(
            overall_status([Issue("WARNING", "x", "y"), Issue("ERROR", "z", "w")]),
            "FAILED",
        )


if __name__ == "__main__":
    unittest.main()
