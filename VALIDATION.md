# Local rebuild validation — 30 November 2026

The review build instructions were exercised in a new isolated virtual
environment, without system-site packages, in this independent repository.
Python 3.12.14, Pillow 13.0.0, Nuitka 4.3.4 and zstandard 0.25.0 were used.

The application source was not changed for these checks. External repak/retoc
binaries were supplied from the original release's toolchain, with the exact
hashes in `release-provenance.json`. Those external Rust tools were not themselves
rebuilt during this local validation; source-build commands and pinned upstream
revisions are provided separately in README.md.

| Check | Result |
| --- | --- |
| All 16 Python modules match the submitted release source hashes | PASS |
| All 12 Lua runtime files and all resource input hashes match | PASS |
| Rebuild startup-tag PAK and all three visual-container files | PASS; byte hashes match the original native payload with the supplied tools |
| Build a custom currency with normal/UV atlases, a story quest and a frame | PASS |
| Build an inspectable standalone distribution from the clean environment | PASS |
| Build a single-file EXE from the clean environment | PASS |
| Both rebuilt EXEs build a mod folder with external Python discovery blocked | PASS |
| Both rebuilt GUIs start and close successfully in a normal Windows user session | PASS |
| Mode-specific temporary/cache directories are local, not the supplied system TEMP | PASS |
| Git snapshot contains no EXE/DLL/ZIP/PAK/IoStore outputs, saves or caches | PASS |
| Original application source bytes remain unchanged in Git | PASS |

Generated executables, logs, compilation reports, test outputs and failed probes
remain local under ignored `Build`; they are not published in this repository.
The application did not install into or clean a real game during these checks.

This is build/functional validation. No independent antivirus scan or Nexus
manual-review approval is claimed.
