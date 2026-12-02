# Release validation — 2 December 2026

Currency Studio **1.13.1-beta**, Framework **0.7.1-alpha**.
All 19 Python modules and 13 Lua modules match release-provenance.json.
The delivered EXE was compiled and tested before publication. This separate
source-review checkout rebuilt the core resources, verified native visual chunk
bytes and built custom/native currency test packages. Its IoStore metadata differs;
the native chunk content matches. An independent EXE rebuild here was not repeated.

## Focused large-pile checks

Two isolated game configurations were tested: with and without New Banknotes.
Each used a random 30,000-bill native USD control and a seven-denomination
30,000-bill UAH pile. The T3 stayed frozen; its position was asserted every frame.
The pile filled the 1,000-bill input by physical contact before the full-input
timing sample. During the following 600 gameplay frames per pile, no direct
HandleIncoming calls were made: refilling used the game's normal overlap path.
Remaining bill counts proved continued automatic refilling. About 7,250 visual
entries after initial loading had valid native denomination indices. Lua/Unreal
GC was forced midway; retained asset counts stabilized; both game processes
exited with code 0. The final run added no profiling hooks. The without-New-Banknotes
run used diagnostic counters. Real player saves were not touched.

The custom pile refresh operation measured approximately 0–1 ms, compared with
71 ms in an earlier probe. This is not a standardized FPS or whole-game benchmark.
Failed exploratory runs and crash dumps remain in local ignored diagnostics;
the original reported PC crash cause has not been established. Passing these
focused runs does not establish that every game/hardware crash is resolved.

## Delivered EXE and package checks

Passed: GUI start/close, one main EXE, local temporary files, no external Python
discovery, fresh/imported package builds, exact embedded runtime, native currencies,
story/ribbon/frame resources, folder/ZIP output, fake-game install/clean, unrelated
mod preservation, ZIP CRC/hashes, no nested ZIP and zero EXE overlay. The installed
user mod/editor were separately updated with backups, preserving four currency
packs, artwork and quest identities. The compiled GUI implementation is unchanged
from 1.13.0 except its version; historical source UI checks are labelled as such.

No full automated in-game release suite or new cold save/reload check was run.
Previous feature-specific checks belong to their original release; no new claims
are made for the unknown EUR 200 rejection or dryer/full XXL visual appearance.
See validation-summary.json and README.md. Whole-EXE byte equality across build
paths/compilers is not promised; no antivirus certification or Nexus approval
is claimed. Build/test logs and failed checks stay under ignored Build/Diagnostics.
