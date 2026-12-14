import json
import os
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

from src.recraft import (
    DEFAULT_MODEL,
    NO_SOLID_FILLS_INSTRUCTION,
    build_payload,
    choose_size,
    extract_image_url,
    extract_upscale_url,
    generate_book,
    require_token,
    resolve_model,
    resolve_size,
    resolve_style_id,
    resolve_upscale,
    settings_from_config,
    upscale_image_url,
)


class TestRecraft(unittest.TestCase):
    def test_extract_image_url(self):
        response = {"data": [{"url": "https://example.com/a.png"}]}
        self.assertEqual(extract_image_url(response), "https://example.com/a.png")

    def test_extract_image_url_raises_when_missing(self):
        with self.assertRaises(ValueError):
            extract_image_url({"data": []})

    def test_build_payload_defaults(self):
        body, content_type = build_payload("a cat", model="recraftv4_1", size="3:4")
        self.assertEqual(content_type, "application/json")
        self.assertEqual(
            json.loads(body),
            {
                "prompt": "a cat",
                "model": "recraftv4_1",
                "size": "3:4",
                "image_format": "png",
                "response_format": "url",
            },
        )

    def test_build_payload_includes_style_id(self):
        body, content_type = build_payload(
            "a cat", model="recraftv4_1", size="3:4", style_id="style-123"
        )
        self.assertEqual(content_type, "application/json")
        self.assertEqual(json.loads(body)["style_id"], "style-123")

    def test_build_payload_style_reference_is_multipart(self):
        import tempfile
        with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as tf:
            tf.write(b"\x89PNG\r\n\x1a\n" + b"0" * 100)
            ref_path = tf.name
        try:
            body, content_type = build_payload(
                "a cat",
                model="recraftv4_styles",
                size="3:4",
                style_reference_paths=[Path(ref_path)],
                style_match="precise",
            )
            self.assertTrue(content_type.startswith("multipart/form-data"))
            self.assertIn(b'name="style_references"', body)
            self.assertIn(b'name="style_match"', body)
            self.assertIn(b"precise", body)
        finally:
            Path(ref_path).unlink(missing_ok=True)

    def test_build_payload_style_reference_drops_style_id(self):
        import tempfile
        with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as tf:
            tf.write(b"\x89PNG\r\n\x1a\n" + b"0" * 100)
            ref_path = tf.name
        try:
            body, content_type = build_payload(
                "a cat",
                model="recraftv4_styles",
                size="3:4",
                style_id="style-123",
                style_reference_paths=[Path(ref_path)],
            )
            # style_id wins over style references — plain JSON, no multipart
            self.assertEqual(content_type, "application/json")
            self.assertEqual(json.loads(body)["style_id"], "style-123")
        finally:
            Path(ref_path).unlink(missing_ok=True)

    def test_choose_size_matches_portrait_trim(self):
        self.assertEqual(choose_size(8.5, 11), "3:4")

    def test_choose_size_matches_square_trim(self):
        self.assertEqual(choose_size(8.5, 8.5), "1:1")

    def test_choose_size_prefers_configured_ratio(self):
        self.assertEqual(choose_size(8.5, 11, "16:9 landscape"), "16:9")

    def test_choose_size_rounds_unsupported_configured_ratio(self):
        self.assertEqual(choose_size(8.5, 11, "8.5:11 portrait"), "3:4")

    def test_default_model_is_cheap_1k_with_crisp_upscale(self):
        # Print quality comes from RECRAFT_UPSCALE=crisp, not the pricey Pro model.
        self.assertEqual(DEFAULT_MODEL, "recraftv4_1")

    @patch.dict(os.environ, {}, clear=True)
    def test_resolve_model_defaults(self):
        self.assertEqual(resolve_model(), DEFAULT_MODEL)
        self.assertEqual(resolve_model("recraftv4_1_pro"), "recraftv4_1_pro")

    @patch.dict(os.environ, {"RECRAFT_MODEL": "recraftv4_1_flash_v2"}, clear=True)
    def test_resolve_model_reads_env(self):
        self.assertEqual(resolve_model(), "recraftv4_1_flash_v2")

    @patch.dict(os.environ, {}, clear=True)
    def test_resolve_style_id_optional(self):
        self.assertIsNone(resolve_style_id())

    @patch.dict(os.environ, {"RECRAFT_STYLE_ID": "style-123"}, clear=True)
    def test_resolve_style_id_reads_env(self):
        self.assertEqual(resolve_style_id(), "style-123")

    @patch.dict(os.environ, {}, clear=True)
    def test_resolve_size_derives_from_trim(self):
        self.assertEqual(resolve_size(8.5, 11), "3:4")

    @patch.dict(os.environ, {"RECRAFT_IMAGE_SIZE": "16:9"}, clear=True)
    def test_resolve_size_reads_env(self):
        self.assertEqual(resolve_size(8.5, 11), "16:9")

    @patch.dict(os.environ, {"RECRAFT_IMAGE_SIZE": "16:9"}, clear=True)
    def test_resolve_size_cli_wins(self):
        self.assertEqual(resolve_size(8.5, 11, explicit="2:3"), "2:3")

    def test_extract_upscale_url(self):
        response = {"image": {"url": "https://example.com/big.png"}}
        self.assertEqual(extract_upscale_url(response), "https://example.com/big.png")

    def test_extract_upscale_url_raises_when_missing(self):
        with self.assertRaises(ValueError):
            extract_upscale_url({"data": []})

    def test_upscale_image_url_posts_to_crisp_endpoint(self):
        response = MagicMock()
        response.read.return_value = json.dumps(
            {"image": {"url": "https://example.com/big.png"}}
        ).encode()
        context = MagicMock()
        context.__enter__.return_value = response

        with patch("src.recraft.urllib.request.urlopen", return_value=context) as mock_open:
            url, did_upscale = upscale_image_url(
                "001", "https://example.com/small.png", {"Authorization": "Bearer x"}
            )

        self.assertTrue(did_upscale)
        self.assertEqual(url, "https://example.com/big.png")
        request = mock_open.call_args.args[0]
        self.assertEqual(request.full_url, "https://external.api.recraft.ai/v1/images/crispUpscale")
        self.assertIn(b"https://example.com/small.png", request.data)

    @patch.dict(os.environ, {}, clear=True)
    def test_resolve_upscale_defaults_to_crisp(self):
        self.assertEqual(resolve_upscale(), "crisp")
        self.assertEqual(resolve_upscale("none"), "none")

    @patch.dict(os.environ, {"RECRAFT_UPSCALE": "none"}, clear=True)
    def test_resolve_upscale_reads_env(self):
        self.assertEqual(resolve_upscale(), "none")

    @patch.dict(os.environ, {"RECRAFT_UPSCALE": "creative"}, clear=True)
    def test_resolve_upscale_rejects_unknown(self):
        with self.assertRaises(SystemExit):
            resolve_upscale()

    @patch.dict(
        os.environ,
        {
            "RECRAFT_MODEL": "recraftv4_1_flash_v2",
            "RECRAFT_IMAGE_SIZE": "1:1",
            "RECRAFT_UPSCALE": "none",
        },
        clear=True,
    )
    def test_settings_from_config_reads_env_not_book_yaml(self):
        config = SimpleNamespace(
            generate={
                "provider": "recraft",
                "model": "recraftv4_1_pro",  # stale value in book.yaml is ignored
                "size": "9:16",
                "style_id": "ignored",
            },
            consistency={},
            width_in=8.5,
            height_in=11,
        )
        settings = settings_from_config(config)
        self.assertEqual(
            settings,
            {
                "model": "recraftv4_1_flash_v2",
                "size": "1:1",
                "style_id": None,
                "upscale": "none",
            },
        )

    def test_generate_book_skips_existing_pages(self):
        with tempfile.TemporaryDirectory() as tmp:
            book_dir = Path(tmp)
            prompts_dir = book_dir / "prompts"
            prompts_dir.mkdir()
            (prompts_dir / "001.md").write_text("A girl and a dog.", encoding="utf-8")
            (prompts_dir / "002.md").write_text("A girl and a cat.", encoding="utf-8")
            input_dir = book_dir / "input"
            input_dir.mkdir()
            (input_dir / "001.png").write_bytes(b"existing")

            calls = []

            def fake_generate_one(name, prompt, dest_dir, **kwargs):
                calls.append(name)
                return dest_dir / f"{name}.png"

            with patch("src.recraft.generate_one", side_effect=fake_generate_one), \
                 patch("src.recraft.auth_headers", return_value={}), \
                 patch("src.recraft.time.sleep"):
                done = generate_book(
                    book_dir,
                    include_cover=False,
                    monochrome=False,
                    skip_existing=True,
                )

            self.assertEqual(done, 1)
            self.assertEqual(calls, ["002"])

    def test_generate_book_regenerates_all_when_skip_disabled(self):
        with tempfile.TemporaryDirectory() as tmp:
            book_dir = Path(tmp)
            prompts_dir = book_dir / "prompts"
            prompts_dir.mkdir()
            (prompts_dir / "001.md").write_text("A girl and a dog.", encoding="utf-8")
            input_dir = book_dir / "input"
            input_dir.mkdir()
            (input_dir / "001.png").write_bytes(b"existing")

            calls = []

            def fake_generate_one(name, prompt, dest_dir, **kwargs):
                calls.append(name)
                return dest_dir / f"{name}.png"

            with patch("src.recraft.generate_one", side_effect=fake_generate_one), \
                 patch("src.recraft.auth_headers", return_value={}), \
                 patch("src.recraft.time.sleep"):
                done = generate_book(
                    book_dir,
                    include_cover=False,
                    monochrome=False,
                    skip_existing=False,
                )

            self.assertEqual(done, 1)
            self.assertEqual(calls, ["001"])

    def test_no_solid_fills_instruction_text(self):
        self.assertIn("line art", NO_SOLID_FILLS_INSTRUCTION)
        self.assertIn("solid black", NO_SOLID_FILLS_INSTRUCTION)
        self.assertIn("white", NO_SOLID_FILLS_INSTRUCTION)

    @patch.dict(os.environ, {"RECRAFT_API_TOKEN": "canonical"}, clear=True)
    def test_require_token_prefers_canonical_name(self):
        self.assertEqual(require_token(), "canonical")

    @patch.dict(os.environ, {"recraft-token": "legacy"}, clear=True)
    def test_require_token_accepts_legacy_env_key(self):
        self.assertEqual(require_token(), "legacy")

    @patch.dict(os.environ, {}, clear=True)
    def test_require_token_raises_when_missing(self):
        with self.assertRaises(SystemExit):
            require_token()


if __name__ == "__main__":
    unittest.main()
