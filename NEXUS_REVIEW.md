# Nexus Mods source review — 1.18.5-beta

Creator: **Crazy Metal with Codex/GPT**.

- Source: https://github.com/ekibanu4/CCL_CURRENCY_Studio/tree/v1.18.5-beta
- Build instructions: [README.md](README.md).
- Changes: [RELEASE_NOTES.md](RELEASE_NOTES.md).
- Archive: `CurrencyStudio-1.18.5-beta-Standalone.zip` (32,402,663 bytes).
- ZIP SHA-256: `00c668439b0b808a517f53c8ccfcc9484de41c0c0dcea5329d0905b7c70b28ac`.
- EXE SHA-256: `6cd0b5cd13c1e98376affdc43fae44757feeb66aa9ff5a74e56df629486e5c82`.
- Application: 32 Python modules compiled with Nuitka;15 Lua runtime files; Framework 0.11.3-alpha.

## Build the reviewed code

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-build.txt
# Build/provide repak and retoc in ThirdParty/bin as described in README.md.
.\.venv\Scripts\python.exe -B Tools/prepare_resources.py --tools-dir ThirdParty/bin
.\.venv\Scripts\python.exe -B Tools/test_review_source.py
.\.venv\Scripts\python.exe -B Tools/test_coin_editor.py
.\.venv\Scripts\python.exe -B Tools/test_coin_relief.py
.\.venv\Scripts\python.exe -B Tools/test_coin_roll_artwork.py
.\.venv\Scripts\python.exe -B Tools/build.py --tools-dir ThirdParty/bin --mode standalone
.\.venv\Scripts\python.exe -B Tools/test_coin_editor_exe.py
.\.venv\Scripts\python.exe -B Tools/test_coin_roll_artwork_exe.py
```

The submitted artifact was compiled as a development snapshot, then verified and
bound to this exact source/resource tree. No byte-identical independent compiler
rebuild is claimed. Output: Build/standalone/CurrencyStudio and its complete folder.

## New in 1.18.5

Adds the native coin-sorter adapter in CFMachines.lua: normal currency-button
selection, custom currency icons and four locked denomination outlets. Empty
outlets can be reassigned; only full 20-coin rolls are automatically emitted.
Other denominations use the stock reject outlet while all channels are occupied.
Native intake/timers/money/paper/roll functions remain in charge. No pile scans,
virtual money storage, downloads or extra publisher dependencies are introduced.
Only CFMachines.lua differs among 15 runtime Lua files from 1.18.4; Python behavior
is unchanged apart from the release/runtime version constants.

Focused native random 500-coin test balanced 12 full rolls, 52 coins in outlets and
208 returned, totaling 500 coins/74.22 UAH. Native USD, foreign rejection, locked
partial slots, icons, pool restoration, GC and clean exit passed. Actual button/
screen render targets were reviewed. Older material/story/cold-save evidence is
historical and was not rerun wholesale; no new full save-file cold-reload claim.

## Changes and behavior

Adds native monetary coin registration,15 mesh/artwork templates, offline UV and
normal-map composition, optional grayscale face heights, labelled rolls, coin pile
resources, package checkboxes and coin quest support. No per-coin network work or
per-pile Lua composition scan. Heights derived from pictures are approximate.

The application has no updater, telemetry, credential collection, service,
scheduled task or elevation mechanism. Imported Lua currency files are parsed as
literal data. GitHub publishing scripts used by the maintainer are not bundled in
the application. Runtime uses UE4SS and local game resources.

Distribution has one actual top-level CurrencyStudio.exe, adjacent DLLs, ordinary
support files under CashStudioData/App and separate Documents. No startup
self-extraction, appended EXE payload or nested core ZIP. The outer ZIP is transport.
Local child processes are repak.exe, retoc.exe and Windows tasklist; building the
source also uses Python, pip, Nuitka and MSVC. No tool downloads occur at runtime.

User-selected game installation backs up/replaces only CurrencyFramework and its
named native containers, with rollback and a closed-game check. Settings, caches,
projects and backups use CashStudioData beside the EXE unless another folder is
chosen. Saves and other mods are not installation targets. No antivirus
certification or guarantee of Nexus approval is claimed.

## Validation scope

See [VALIDATION.md](VALIDATION.md) and [validation-summary.json](validation-summary.json).
Focused native coin/story checks, saved-phone cold reload and compiled builds
passed. Full random-quest completion and a full automated release suite were not
performed. Original source tags and hashes remain available for previous releases.
