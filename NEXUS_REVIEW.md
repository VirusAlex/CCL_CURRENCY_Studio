# Nexus Mods source review — 1.16.2-beta

Creator: **Crazy Metal with Codex/GPT**.

- Source: https://github.com/ekibanu4/CCL_CURRENCY_Studio/tree/v1.16.2-beta
- Build instructions: [README.md](README.md).
- Changes since 1.16.1: [RELEASE_NOTES.md](RELEASE_NOTES.md).
- Archive: `CurrencyStudio-1.16.2-beta-Standalone.zip` (27,889,157 bytes).
- ZIP SHA-256: `d22002570889c04724061f800a0ba8b7d9513c40bd36f5ebd583fcc5380e04c3`.
- EXE SHA-256: `c5dad609dbc39737d13b00981760115af4ead4e7efd3ab3d37c97083e2e60cd5`.
- Application: 22 readable Python modules; compiled with Nuitka.
- Runtime: 13 readable Lua files; Framework 0.9.2-alpha.

## Changes for this review

Only CFSpawn.lua changes among runtime files from 1.16.1. Ctrl+F7 is an explicit
in-game preview shortcut that reuses the existing native banknote spawn path for
authored collectible variants. It creates no startup spawns, new network behavior,
machine hooks or per-pile processing. The previously tested saved-story fix and
native visual inputs are retained. Contribution metadata was corrected to identify
this actual build. No player saves, personal currency artwork or diagnostics are
included in the review archive. No antivirus/Nexus approval is claimed.

## Distribution and build

One actual top-level CurrencyStudio.exe, adjacent DLLs, Documents and support
files in CashStudioData/App. No launcher, startup extraction, appended EXE payload
or nested core ZIP. The outer ZIP is a transport archive.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-build.txt
# Build/provide repak and retoc in ThirdParty/bin as described in README.md.
.\.venv\Scripts\python.exe -B Tools/prepare_resources.py --tools-dir ThirdParty/bin
.\.venv\Scripts\python.exe -B Tools/test_review_source.py
.\.venv\Scripts\python.exe -B Tools/test_auto_reserve.py --ui
.\.venv\Scripts\python.exe -B Tools/build.py --tools-dir ThirdParty/bin --mode standalone
.\.venv\Scripts\python.exe -B Tools/test_auto_reserve_exe.py
```

Output: Build/standalone/CurrencyStudio/CurrencyStudio.exe and its complete folder.
The readable Nuitka layout patch changes only the build virtual environment;
logs/backups remain in ignored Build. Whole-EXE byte equality across independent
compiler environments is not promised.

## Application behavior

First-party application/runtime code contains no updater, network client,
telemetry, credential collection, browser/account access, service, scheduled task
or elevation mechanism. Imported Lua definitions are parsed as literal data.
Settings, temporary files, projects and backups use CashStudioData beside the EXE
unless the user selects another project/output path. Legacy CacheStudioFiles data
is copied without overwriting existing destination files or deleting the original.

The user selects a game folder in Settings. Installation backs up/replaces the
complete Binaries/Win64/ue4ss/Mods/CurrencyFramework directory and framework-named
PAK/UTOC/UCAS files under Content/Paks. Cleanup targets the same namespace. Other
mods and player saves are not intended targets. Installation is blocked while
the game runs. Local child processes are repak.exe, retoc.exe and Windows tasklist;
explicit compilation additionally uses pip, Nuitka and MSVC. The application does
not download tools at runtime.

## Review map

| Area | Source |
| --- | --- |
| GUI and explicit actions | CurrencyStudio.py, native_ui.py, game_ui.py |
| Variant identity and parsing | banknotes.py, currency_data.py, base_edit.py |
| Images, ZIPs and native assets | builder.py, pile_assets.py, pile_budget.py, frame_assets.py, story_assets.py, zip_import.py |
| Paths and deployment | studio_paths.py, build_tools.py, package_io.py, game_install.py |
| Story ranges and reputation | story_data.py, Source/Scripts/CFStory.lua |
| Native rarity, materials, frames | Source/Scripts/CFRegistry.lua, CFVisuals.lua, CFFrames.lua |
| Native pile processing | Source/Scripts/CFPiles.lua |
| Portable build and source checks | Tools/prepare_resources.py, build.py, test_review_source.py |

Python filenames above are under Source/AuthorTools/Studio unless fully qualified.
See VALIDATION.md and validation-summary.json for measured checks and limitations.
No antivirus certification, guaranteed scanner result or Nexus approval is claimed.
