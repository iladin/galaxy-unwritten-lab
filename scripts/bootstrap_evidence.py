"""Report only printable strings containing specific bootstrap identifiers."""
import argparse
import re
from pathlib import Path

TOKENS = re.compile(r"SFNewGame|SFSandbox(?:Seed|Sectors|Start|Load)|SF\w*(?:SaveDir|UserDir)|SFAiPilotDir", re.I)
def evidence(data):
    for pattern, encoding in ((rb"[ -~]{4,512}", "ascii"), (rb"(?:[ -~]\x00){4,512}", "utf-16-le")):
        for match in re.finditer(pattern, data):
            value = match.group().decode(encoding)
            if TOKENS.search(value):
                yield value

def scan(path):
    found = set()
    with Path(path).open("rb") as stream:
        tail = b""
        while True:
            block = stream.read(4 * 1024 * 1024)
            if not block:
                break
            data = tail + block
            found.update(evidence(data))
            tail = data[-2048:]
    return sorted(found)

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("executable")
    args = p.parse_args()
    for line in scan(args.executable)[:120]:
        print(line)
