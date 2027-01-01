import json
import tempfile
import threading
import time
import unittest
from pathlib import Path
from scripts.native_smoke import pilots

class NativeSmoke(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        for name in ("in", "out"):
            (self.root / name).mkdir()
        (self.root / "ready.json").write_text(json.dumps({"protocol": 1, "pid": 42}))

    def test_round_trip(self):
        def respond():
            deadline = time.monotonic() + 3
            while time.monotonic() < deadline:
                for request in (self.root / "in").glob("*.json"):
                    data = json.loads(request.read_text())
                    (self.root / "out" / request.name).write_text(json.dumps({"ok": data["command"] == "pilots", "pilots": []}))
                    return
                time.sleep(.02)
        worker = threading.Thread(target=respond)
        worker.start()
        try:
            self.assertEqual(pilots(self.root, 42, 3), 0)
        finally:
            worker.join()
        self.assertEqual(list((self.root / "in").iterdir()), [])
        self.assertEqual(list((self.root / "out").iterdir()), [])

    def test_wrong_session(self):
        with self.assertRaises(RuntimeError):
            pilots(self.root, 43)

    def test_timeout(self):
        with self.assertRaises(TimeoutError):
            pilots(self.root, 42, .1)
        self.assertEqual(list((self.root / "in").iterdir()), [])
