"""Run a dedicated ModKit fixture, never a personal save."""
import argparse
import json
import subprocess

def call(exe, *args, timeout=240):
    p = subprocess.run([exe, *args], capture_output=True, text=True,
                       encoding="utf-8", errors="replace", timeout=timeout)
    result = json.loads(p.stdout)
    if p.returncode or not result.get("ok"):
        raise RuntimeError(f"{args[0]} failed (exit {p.returncode}): {result.get('error', 'see tool report')}")
    return result

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("exe")
    parser.add_argument("fixture")
    a = parser.parse_args()
    call(a.exe, "validate", a.fixture)
    try:
        call(a.exe, "play", "start", a.fixture, "--speed", "1", "--seed", "1729")
        first = call(a.exe, "play", "state", "store")
        call(a.exe, "play", "speed", "4")
        call(a.exe, "play", "wait", "30")
        second = call(a.exe, "play", "state")
        print(json.dumps({"game_seconds_start": first["game_seconds"], "game_seconds_end": second["game_seconds"], "speed": second.get("speed"), "world_keys": sorted(second["world"])}))
        if second.get("speed") != 4:
            raise RuntimeError("Simulation speed did not change")
        if first["world"]["player"]["id"] != second["world"]["player"]["id"]:
            raise RuntimeError("Player identity changed")
        for state in (first, second):
            if not state.get("world", {}).get("player"):
                raise RuntimeError("No player ship in play state")
        if second["game_seconds"] <= first["game_seconds"]:
            raise RuntimeError("Simulation did not advance")
    finally:
        report = call(a.exe, "play", "stop")
        print(json.dumps({"stop_passed": report.get("passed")}))
        if report.get("passed") is not True:
            raise RuntimeError("ModKit stop report did not pass")

if __name__ == "__main__":
    main()
