# Galaxy Unwritten Lab

Open-source Windows integration testing for Galaxy Unwritten and Squadron. Public CI must use GitHub-hosted runners only. Never register a personal runner here.

## Local setup
Install Python 3.11+, Steam and Galaxy Unwritten. Use a dedicated Windows account and disposable game save. Run `python scripts/probe.py` to inspect the native companion bridge without sending commands or changing game state. Set GU_PILOT_DIR if using a non-default bridge directory.

For real-game CI, create a separate private orchestration repository, register an interactive Windows runner labeled `galaxy-unwritten`, and checkout a reviewed, immutable revision of this project. Never execute unreviewed pull requests on that runner. Do not upload saves, raw companion messages, environment dumps or credentials.

The initial probe is read-only; automated game launching and companion recovery tests are future work.
