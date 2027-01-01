"""Compare file fingerprints without copying or printing personal save names."""
import argparse
import hashlib
import json
from pathlib import Path

def snapshot(root):
    root = Path(root)
    result = {}
    if root.exists():
        for path in root.rglob("*"):
            if path.is_file():
                key = hashlib.sha256(str(path.relative_to(root)).encode()).hexdigest()
                digest = hashlib.sha256()
                with path.open("rb") as stream:
                    for block in iter(lambda: stream.read(1024 * 1024), b""):
                        digest.update(block)
                result[key] = digest.hexdigest()
    return result

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("mode", choices=["capture", "verify"])
    p.add_argument("root")
    p.add_argument("baseline")
    a = p.parse_args()
    current = snapshot(a.root)
    baseline = Path(a.baseline)
    if a.mode == "capture":
        baseline.write_text(json.dumps(current))
        print("Baseline files:", len(current))
    else:
        old = json.loads(baseline.read_text())
        changed = sum(old.get(k) != current.get(k) for k in old.keys() | current.keys())
        print("Changed files:", changed)
        raise SystemExit(bool(changed))
