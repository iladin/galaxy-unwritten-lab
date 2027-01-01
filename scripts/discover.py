"""Find candidate native launch flags without executing them or exposing binary contents."""
import argparse
import re
from pathlib import Path

PATTERN = re.compile(rb"(?i)(?:SF[A-Za-z0-9_]{2,70}|-[A-Za-z][A-Za-z0-9_]{2,70})(?:=)?")
RELEVANT = re.compile(rb"(?i)headless|sandbox|newgame|loadsave|scenario|testgame|autoplay|autostart|pilotdir|savedir|userdir|benchmark")
def candidates(data):
    return sorted({m.group().decode("ascii") for m in PATTERN.finditer(data) if RELEVANT.search(m.group())})

def scan(path):
    found = set()
    with Path(path).open("rb") as stream:
        tail = b""
        while True:
            block = stream.read(4 * 1024 * 1024)
            if not block:
                break
            data = tail + block
            found.update(candidates(data))
            for offset in (0, 1):
                found.update(candidates(data[offset:].decode("utf-16-le", errors="replace").encode("ascii", errors="replace")))
            tail = data[-256:]
    return sorted(found)

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("executable")
    args = p.parse_args()
    for flag in scan(args.executable):
        print(flag)
