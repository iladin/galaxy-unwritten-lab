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
        spawned = call(a.exe, "play", "lua", 'return game.spawn_ship{faction="RedJackals", class="Corsair", near="player", name="GU Lab Target"}')
        print(json.dumps({"spawn_result": spawned.get("result")}))
        encounter = call(a.exe, "play", "state")
        targets = [s for s in encounter["world"]["ships"] if s.get("class") == "Corsair"]
        before_ids = {s["id"] for s in first["world"]["ships"]}
        targets = [s for s in targets if s["id"] not in before_ids]
        targets = [s for s in targets if str(s["id"]) == str(spawned.get("result"))]
        if not targets:
            raise RuntimeError("Spawned Corsair not visible in world state")
        print(json.dumps({"corsair_count": len(targets)}))
        fleet = call(a.exe, "play", "lua", 'return game.give_ship("Lancer")')
        friendly_id = str(fleet.get("result"))
        friendly = call(a.exe, "play", "state")
        matches = [s for s in friendly["world"]["ships"] if str(s["id"]) == friendly_id and s.get("class") == "Lancer"]
        if not matches:
            raise RuntimeError("Granted Lancer missing from world")
        order = call(a.exe, "play", "lua", 'return game.order{ship=' + str(int(friendly_id)) + ',kind="follow",target="player"}')
        print(json.dumps({"friendly_id": friendly_id, "order_result": order.get("result")}))
        if str(order.get("result")).lower() != "true":
            raise RuntimeError("Follow order rejected")
        attack = call(a.exe, "play", "lua", 'return game.order{ship=' + str(int(friendly_id)) + ',kind="attack",target=' + str(int(spawned["result"])) + '}')
        if str(attack.get("result")).lower() != "true":
            raise RuntimeError("Attack order rejected")
        print(json.dumps({"attack_order_accepted": True}))
        ordered = call(a.exe, "play", "state")
        print(json.dumps({"orders_after_attack": [{k: s.get(k) for k in ("id", "order", "distance", "hull", "shield")} for s in ordered["world"]["ships"] if str(s["id"]) in {friendly_id, str(spawned["result"])}]}))
        call(a.exe, "play", "speed", "4")
        call(a.exe, "play", "wait", "30")
        second = call(a.exe, "play", "state")
        ids = {str(spawned["result"]), friendly_id}
        def combat_state(state):
            return [{k: s.get(k) for k in ("id", "class", "hull", "shield", "order", "km")} for s in state["world"]["ships"] if str(s["id"]) in ids]
        print(json.dumps({"combat_before": combat_state(friendly), "combat_after": combat_state(second)}))
        outcome = call(a.exe, "play", "lua", 'return game.ship(' + str(int(spawned["result"])) + ') ~= nil')
        print(json.dumps({"target_still_exists": outcome.get("result")}))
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
