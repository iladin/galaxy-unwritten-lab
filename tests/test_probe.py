import json
import tempfile
import unittest
from pathlib import Path
from scripts.probe import probe

class ProbeTests(unittest.TestCase):
    def test_invalid_markers(self):
        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory)
            self.assertEqual(probe(folder)["status"], "not_ready")
            for value, expected in [(None, "unsupported_protocol"), ({"protocol": 2}, "unsupported_protocol"), ({"protocol": 1, "pid": True}, "invalid_pid"), ({"protocol": 1, "pid": -1}, "invalid_pid")]:
                (folder / "ready.json").write_text(json.dumps(value), encoding="utf-8")
                self.assertEqual(probe(folder)["status"], expected)
            (folder / "ready.json").write_text("{", encoding="utf-8")
            self.assertEqual(probe(folder)["status"], "unreadable")
