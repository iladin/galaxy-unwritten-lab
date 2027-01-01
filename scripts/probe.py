"""Read-only native bridge health check; never print raw game data."""
import json
import os
import sys
from pathlib import Path

def probe(folder):
    try:
        ready = json.loads((folder / "ready.json").read_text(encoding="utf-8-sig"))
    except FileNotFoundError:
        return {"status": "not_ready"}
    except (OSError, ValueError):
        return {"status": "unreadable"}
    if not isinstance(ready, dict) or ready.get("protocol") != 1:
        return {"status": "unsupported_protocol"}
    pid = ready.get("pid")
    if type(pid) is not int or not 0 < pid < 2**32:
        return {"status": "invalid_pid"}
    if os.name != "nt":
        return {"status": "windows_required"}
    import ctypes
    from ctypes import wintypes
    k = ctypes.WinDLL("kernel32", use_last_error=True)
    k.OpenProcess.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.DWORD]
    k.OpenProcess.restype = wintypes.HANDLE
    k.WaitForSingleObject.argtypes = [wintypes.HANDLE, wintypes.DWORD]
    k.WaitForSingleObject.restype = wintypes.DWORD
    k.CloseHandle.argtypes = [wintypes.HANDLE]
    handle = k.OpenProcess(0x100000, False, pid)
    if not handle:
        return {"status": "stale_or_inaccessible"}
    try:
        result = k.WaitForSingleObject(handle, 0)
        return {"status": "ready" if result == 258 else "stale_or_inaccessible"}
    finally:
        k.CloseHandle(handle)

if __name__ == "__main__":
    folder = Path(os.environ.get("GU_PILOT_DIR") or Path.home() / "Saved Games" / "Galaxy Unwritten" / "AiPilot")
    report = probe(folder)
    print(json.dumps(report))
    sys.exit(0 if report["status"] == "ready" else 1)
