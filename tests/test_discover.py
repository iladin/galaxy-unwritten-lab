import tempfile
import unittest
from pathlib import Path
from scripts.discover import scan

class Discovery(unittest.TestCase):
    def test_candidates(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "fixture.bin"
            path.write_bytes(b"\0-SFNewGame=\0unrelated\0" + "SFLoadSave".encode("utf-16-le"))
            found = scan(path)
            self.assertIn("-SFNewGame=", found)
            self.assertIn("SFLoadSave", found)
            self.assertNotIn("unrelated", found)
