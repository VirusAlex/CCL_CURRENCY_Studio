# Local rebuild validation — 1 December 2026, version 1.11.0-alpha

The review build instructions were exercised in a new isolated virtual
environment, without system-site packages, in this independent repository.
Python 3.12.14, Pillow 13.0.0, Nuitka 4.3.4 and zstandard 0.25.0 were used.
The path-free results and rebuilt executable hashes are recorded in
[validation-summary.json](validation-summary.json). The earlier validation for
1.10 remains available in tag `v1.10.0-alpha`.

The application source was not changed for these checks. External repak/retoc
binaries were supplied from the original release's toolchain, with the exact
hashes in `release-provenance.json`. Those external Rust tools were not themselves
rebuilt during this local validation; source-build commands and pinned upstream
revisions are provided separately in README.md.

| Check | Result |
| --- | --- |
| All 18 Python modules match the submitted 1.11 release source hashes | PASS |
| All 12 Lua runtime files and all resource input hashes match | PASS |
| Rebuild startup-tag PAK and all three visual-container files | PASS; final run matches the original native payload with the supplied tools |
| Extract and compare the three raw visual chunks with the original release | PASS; exact SHA-256 matches |
| Build a custom currency with normal/UV atlases, a story quest and a frame | PASS |
| Build USD/EUR/JPY/GBP modifications, eight changed/new notes, native UV and frames | PASS |
| Reject duplicate native currencies, missing native mode and invalid UV inheritance | PASS |
| Build an inspectable standalone distribution from the clean environment | PASS |
| Build a single-file EXE from the clean environment | PASS |
| Both rebuilt EXEs build a mod folder with external Python discovery blocked | PASS |
| Both rebuilt EXEs build all four native modifications and retain exact runtime bytes | PASS |
| Both rebuilt GUIs start and close successfully in a normal Windows user session | PASS |
| Mode-specific temporary/cache directories are local, not the supplied system TEMP | PASS |
| Git snapshot contains no EXE/DLL/ZIP/PAK/IoStore outputs, saves or caches | PASS |
| Original application source bytes remain unchanged in Git | PASS |

Generated executables, logs, compilation reports, test outputs and failed probes
remain local under ignored `Build`; they are not published in this repository.
The application did not install into or clean a real game during these checks.

The extracted raw visual chunks are also recorded in release-provenance.json.
Some retoc runs produced different packed container hashes with identical raw
chunks; do not require container, ZIP or whole-EXE byte equality as a condition for
source correspondence. The submitted EXE/ZIP hashes are recorded separately in
NEXUS_REVIEW.md. The rebuilt EXEs are local verification artifacts, not replacements
for that submitted release. No application source was changed during rebuilding.

This is build/functional validation. No independent antivirus scan or Nexus
manual-review approval is claimed.
