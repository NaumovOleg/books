import unittest

from src.colorbliss import _build_payload


class TestColorbliss(unittest.TestCase):
    def test_build_payload_shape(self):
        payload = _build_payload("a cat", "e@x.com", "uid-1", "3:4", "folder-1")
        self.assertEqual(payload["prompt"], "a cat")
        self.assertEqual(payload["email"], "e@x.com")
        self.assertEqual(payload["userId"], "uid-1")
        self.assertEqual(payload["dimension"], "3:4")
        self.assertEqual(payload["folderId"], "folder-1")
        self.assertEqual(payload["numImages"], 1)
        self.assertEqual(payload["characterIds"], [])


if __name__ == "__main__":
    unittest.main()
