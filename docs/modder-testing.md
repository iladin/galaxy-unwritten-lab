# GU Modder 6.1 testing

Verified from installed CLI help on January 1, 2027.

```text
gu_modder play start <Folder> --speed 1 --seed 1729
gu_modder play state [store]
gu_modder play wait <seconds> [until]
gu_modder play log [since]
gu_modder play stop
```

The CLI also exposes `test <Folder> [minutes]`, `validate <Folder>`, `docs [topic]`, and play Lua, event, input and screenshot commands. `play --help` is not a help command; use top-level `--help`. `mcp --help` starts a server, so do not use it for discovery.

Before executing play start, establish documented save isolation, folder resolution and background behavior. The command syntax is verified, but scenario execution is not yet verified.
