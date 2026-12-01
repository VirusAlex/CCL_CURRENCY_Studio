# Rebuild validation — 1 December 2026, 1.11.7-beta

The published application uses Nuitka standalone mode. Release source correspondence
was verified for all 19 Python modules, 12 unchanged Lua runtime files and resource
inputs. A separate review checkout rebuilt this source with Python 3.12.14,
Pillow 13.0.0, Nuitka 4.3.4 and zstandard 0.25.0 in its isolated virtual environment.
The original pinned repak/retoc binaries were supplied; Rust tools were not rebuilt.

Checks passed:
- Empty unpacked core; original native visual chunks match the release data.
- Normal/UV custom currency with a story quest and collection frame.
- Four stock-currency modifications with eight changed/new notes; native UV/frame
  composition and rejection of invalid native identities/UV inheritance.
- Rebuilt standalone CLI and GUI, external Python discovery blocked, local temp,
  no runtime extraction and no nested ZIP resources.
- The delivered release additionally passed old-ZIP upgrade, complete folder/ZIP
  generation, install/clean in a fake game, and unrelated-mod preservation checks.
- Release ZIP CRC and all payload hashes; EXE overlay is zero bytes.
- Focused application-source GUI checks: editor/package split panels, 2 x 2 artwork,
  normal/UV atlas crops, save/reopen, original-resolution viewer zoom/pan, aligned
  controls, automatic/custom ribbon color, spacing and minimum window width.
- One real root EXE owning the GUI window (same process ID), adjacent native DLLs,
  modules/resources in App, CLI arguments/exit codes and legacy migration without
  overwriting/deleting data. No Runtime extraction or second application EXE.

[validation-summary.json](validation-summary.json) records the independent review
build's hashes/results. The original submitted EXE/ZIP hashes are in NEXUS_REVIEW.md.
Whole-EXE or ZIP byte equality across different build paths/timestamps is not
promised. Only standalone mode was rebuilt for this version; previous onefile
checks belong to tag v1.11.0-alpha. Logs and failed checks stay in ignored Build.
No real game was launched, installed or cleaned. No antivirus certification or
Nexus approval is claimed.
