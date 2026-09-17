import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from src.envfile import load_dotenv


class TestEnvfile(unittest.TestCase):
    def test_loads_key_value_pairs(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / ".env"
            path.write_text("FOO=bar\n# comment\n\nBAZ=qux\n")
            with patch.dict(os.environ, {}, clear=True):
                load_dotenv(path)
                self.assertEqual(os.environ["FOO"], "bar")
                self.assertEqual(os.environ["BAZ"], "qux")

    def test_does_not_override_existing_env(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / ".env"
            path.write_text("FOO=fromfile\n")
            with patch.dict(os.environ, {"FOO": "fromshell"}, clear=True):
                load_dotenv(path)
                self.assertEqual(os.environ["FOO"], "fromshell")

    def test_missing_file_is_noop(self):
        with patch.dict(os.environ, {}, clear=True):
            load_dotenv(Path("/nonexistent/.env"))


if __name__ == "__main__":
    unittest.main()
