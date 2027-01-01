"""Read-only protocol smoke against an explicitly isolated test bridge."""
import argparse
import json
import time
import uuid
from pathlib import Path

def pilots(root, pid, timeout=20):
    root = Path(root)
    def check():
        marker = json.loads((root / "ready.json").read_text(encoding="utf-8-sig"))
        if marker.get("protocol") != 1 or type(marker.get("pid")) is not int or marker["pid"] != pid:
            raise RuntimeError("Unexpected bridge session")
    check()
    key = uuid.uuid4().hex
    request = root / "in" / (key + ".json")
    temp = request.with_suffix(".tmp")
    reply = root / "out" / request.name
    try:
        temp.write_text(json.dumps({"id": key, "command": "pilots", "args": {}}), encoding="utf-8")
        temp.replace(request)
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            check()
            if reply.is_file():
                try:
                    answer = json.loads(reply.read_text(encoding="utf-8-sig"))
                except (PermissionError, json.JSONDecodeError):
                    time.sleep(0.1)
                    continue
                if not isinstance(answer, dict) or answer.get("ok") is not True or not isinstance(answer.get("pilots"), list):
                    raise RuntimeError("Invalid pilots response")
                return len(answer["pilots"])
            time.sleep(0.1)
        raise TimeoutError("Native pilots request timed out")
    finally:
        for path in (temp, request, reply):
            path.unlink(missing_ok=True)

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--bridge", required=True)
    parser.add_argument("--pid", required=True, type=int)
    args = parser.parse_args()
    print(json.dumps({"status": "passed", "pilot_count": pilots(args.bridge, args.pid)}))
