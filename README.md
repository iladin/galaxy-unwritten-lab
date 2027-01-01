# Galaxy Unwritten Lab

Open-source Windows integration testing for Galaxy Unwritten and Squadron. Public CI must use GitHub-hosted runners only. Never register a personal runner here.

## Local setup
Install Python 3.11+, Steam and Galaxy Unwritten. Use a dedicated Windows account and disposable game save. Run `python scripts/probe.py` to inspect the native companion bridge without sending commands or changing game state. Set GU_PILOT_DIR if using a non-default bridge directory.

For real-game CI, create a separate private orchestration repository, register an interactive Windows runner labeled `galaxy-unwritten`, and checkout a reviewed, immutable revision of this project. Never execute unreviewed pull requests on that runner. Do not upload saves, raw companion messages, environment dumps or credentials.

The initial probe is read-only; automated game launching and companion recovery tests are future work.

## Native 1.1.3 testing

Direct executable launch with `-nullrhi -unattended -nosound -nosplash` has passed headless process smoke checks on Windows. This does not establish simulation readiness. The installed Sandbox and Schema directories describe data tables, not a confirmed automatic scenario launcher. The native bridge remains unavailable at menu-only startup in our tests.

Use a dedicated test bridge via the game's `-SFAiPilotDir=` argument. Once a disposable game session initializes it, run:

    python scripts/native_smoke.py --bridge <test-directory> --pid <engine-pid>

This validates the session marker and sends a read-only pilots request. It never takes a companion or issues orders. Run `python -m unittest discover -s tests -v` for fake-bridge tests without the game. Automatic scenario bootstrap is not yet supported or verified. Keep private runner configuration and personal saves out of this repository.

### Native bootstrap research (1.1.3, Steam build 27793903)

Executable inspection found candidate identifiers `SFNewGame`, `SFNewGameStep`, `SFNewGameKeep`, `SFSandboxSeed=`, `SFSandboxSectors=`, `SFSandboxStart=`, and `SFSandboxLoad=`. These are not verified CLI contracts. Do not use Keep or Load against personal saves. Next experiment: inspect nearby diagnostic format strings to establish syntax and save behavior before launching a new galaxy. A separate bridge directory alone does not isolate game saves.
