import os
import unittest
from unittest.mock import patch

from src.firefly import _extract_image_url, _image_size, _require_env


class TestFirefly(unittest.TestCase):
    def test_extract_image_url_prefers_url_field(self):
        response = {"outputs": [{"image": {"url": "https://example.com/a.png"}}]}
        self.assertEqual(_extract_image_url(response), "https://example.com/a.png")

    def test_extract_image_url_falls_back_to_presigned_url(self):
        response = {"outputs": [{"image": {"presignedUrl": "https://example.com/b.png"}}]}
        self.assertEqual(_extract_image_url(response), "https://example.com/b.png")

    def test_extract_image_url_raises_when_missing(self):
        with self.assertRaises(ValueError):
            _extract_image_url({"outputs": [{"image": {}}]})

    @patch.dict(os.environ, {}, clear=True)
    def test_require_env_raises_when_missing(self):
        with self.assertRaises(SystemExit):
            _require_env("FIREFLY_CLIENT_ID")

    @patch.dict(os.environ, {"FIREFLY_IMAGE_WIDTH": "1024", "FIREFLY_IMAGE_HEIGHT": "1536"}, clear=True)
    def test_image_size_reads_env(self):
        self.assertEqual(_image_size(), {"width": 1024, "height": 1536})

    @patch.dict(os.environ, {}, clear=True)
    def test_image_size_defaults(self):
        self.assertEqual(_image_size(), {"width": 2048, "height": 2048})


if __name__ == "__main__":
    unittest.main()
