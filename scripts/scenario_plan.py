"""Print experimental scenario arguments; never launch the game."""
import argparse
import json

def plan(seed=1729, sectors=8):
    if not 1 <= seed <= 2147483647 or not 1 <= sectors <= 32:
        raise ValueError("seed or sector count outside lab limits")
    return ["-SFNewGame", f"-SFSandboxSeed={seed}", f"-SFSandboxSectors={sectors}"]

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--seed", type=int, default=1729)
    p.add_argument("--sectors", type=int, default=8)
    a = p.parse_args()
    print(json.dumps(plan(a.seed, a.sectors)))
