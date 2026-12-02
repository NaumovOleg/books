import tempfile
import unittest
from pathlib import Path

from src.config import BookConfig
from src.validation import (
    check_blank_page,
    check_page_count,
    check_prompt_coverage,
    check_solid_fill,
    check_source_resolution,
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

    def test_solid_fill_flagged_above_threshold(self):
        issues = check_solid_fill("x.png", 0.10, make_config())
        self.assertEqual(len(issues), 1)
        self.assertEqual(issues[0].code, "solid_black_fill")
        self.assertEqual(issues[0].level, "WARNING")

    def test_solid_fill_passes_below_threshold(self):
        self.assertEqual(check_solid_fill("x.png", 0.005, make_config()), [])

    def test_solid_fill_fail_when_configured(self):
        issues = check_solid_fill("x.png", 0.10, make_config(solid_fill_action="fail"))
        self.assertEqual(issues[0].level, "ERROR")

    def test_solid_fill_disabled_with_zero_threshold(self):
        self.assertEqual(
            check_solid_fill("x.png", 0.9, make_config(solid_fill_max_fraction=0.0)), []
        )

    def test_low_resolution_warns_by_default(self):
        # 8.5x11 in minus 0.30 in content margins = 7.9x10.4 in printable area.
        # 896x1216 px is ~113 DPI on that area.
        issues = check_source_resolution("001.png", 896, 1216, make_config())
        self.assertEqual(len(issues), 1)
        self.assertEqual(issues[0].code, "low_resolution")
        self.assertEqual(issues[0].level, "WARNING")
        self.assertIn("113 DPI", issues[0].message)

    def test_low_resolution_errors_when_configured(self):
        issues = check_source_resolution(
            "001.png", 896, 1216, make_config(source_resolution_action="fail")
        )
        self.assertEqual(issues[0].level, "ERROR")

    def test_high_resolution_passes(self):
        # Recraft 2K at 3:4 = 1792x2432 px, ~226 DPI on the printable area.
        self.assertEqual(check_source_resolution("001.png", 1792, 2432, make_config()), [])

    def test_resolution_check_can_be_disabled(self):
        config = make_config(source_min_dpi=0)
        self.assertEqual(check_source_resolution("001.png", 896, 1216, config), [])

    def test_prompt_coverage_no_prompts_dir(self):
        self.assertEqual(check_prompt_coverage(Path("/nonexistent/prompts"), 10), [])

    def test_prompt_coverage_matching_counts(self):
        with tempfile.TemporaryDirectory() as tmp:
            prompts_dir = Path(tmp) / "prompts"
            prompts_dir.mkdir()
            for i in range(3):
                (prompts_dir / f"{i:03d}.md").write_text("x")
            self.assertEqual(check_prompt_coverage(prompts_dir, 3), [])

    def test_prompt_coverage_mismatch_warns(self):
        with tempfile.TemporaryDirectory() as tmp:
            prompts_dir = Path(tmp) / "prompts"
            prompts_dir.mkdir()
            for i in range(5):
                (prompts_dir / f"{i:03d}.md").write_text("x")
            issues = check_prompt_coverage(prompts_dir, 3)
            self.assertEqual(len(issues), 1)
            self.assertEqual(issues[0].level, "WARNING")
            self.assertEqual(issues[0].code, "prompt_count_mismatch")

    def test_prompt_coverage_ignores_cover_md(self):
        with tempfile.TemporaryDirectory() as tmp:
            prompts_dir = Path(tmp) / "prompts"
            prompts_dir.mkdir()
            for i in range(3):
                (prompts_dir / f"{i:03d}.md").write_text("x")
            (prompts_dir / "cover.md").write_text("x")
            self.assertEqual(check_prompt_coverage(prompts_dir, 3), [])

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
