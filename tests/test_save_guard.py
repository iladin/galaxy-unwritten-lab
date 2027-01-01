import tempfile
import unittest
from pathlib import Path
from scripts.save_guard import snapshot

class SaveGuard(unittest.TestCase):
    def test_changes(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            path = root / "personal.sav"
            path.write_bytes(b"original")
            before = snapshot(root)
            self.assertEqual(before, snapshot(root))
            self.assertNotIn(path.name, str(before))
            path.write_bytes(b"modified")
            self.assertNotEqual(before, snapshot(root))
            path.unlink()
            self.assertEqual(snapshot(root), {})
    def test_missing_root(self):
        with tempfile.TemporaryDirectory() as folder:
            self.assertEqual(snapshot(Path(folder) / "missing"), {})
