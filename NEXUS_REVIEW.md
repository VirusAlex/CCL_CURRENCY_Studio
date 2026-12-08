# Nexus Mods source review - 1.17.0-beta

Creator: **Crazy Metal with Codex/GPT**.

- Source: https://github.com/ekibanu4/CCL_CURRENCY_Studio/tree/v1.17.0-beta
- Build instructions: [README.md](README.md).
- Changes: [RELEASE_NOTES.md](RELEASE_NOTES.md).
- Archive: `CurrencyStudio-1.17.0-beta-Standalone.zip` (28,122,881 bytes).
- ZIP SHA-256: `f145daa7a5ef25a7fd76fbb58f7c675b181df99cbcfcc04f02a9e945d4376992`.
- EXE SHA-256: `09176fccaadbbfc5462219bcb3df6289486771d6251d2c3f20b4c4a665f8040d`.
- Application: 24 Python modules compiled with Nuitka.
- Runtime: 14 Lua files; Framework 0.10.0-alpha.

## Changes for this review

PR #3 adds optional custom collection-frame PNGs, positions, shared sets and store icons. Runtime changes are CFFrames.lua plus CFCustomFrames.lua; other Lua files and native pile inputs are unchanged. The new tab scrolls and packages always refresh the shared frame runtime. No new network operations or user-save editing are introduced. Contributor Paint.NET files are non-executable source artwork. No antivirus certification or byte-identical compiler rebuild is claimed.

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
| Images, ZIPs and native assets | builder.py, custom_frame_generation.py, custom_frame_layout.py, pile_assets.py, pile_budget.py, frame_assets.py, story_assets.py, zip_import.py |
| Paths and deployment | studio_paths.py, build_tools.py, package_io.py, game_install.py |
| Story ranges and reputation | story_data.py, Source/Scripts/CFStory.lua |
| Native rarity, materials, frames | Source/Scripts/CFRegistry.lua, CFVisuals.lua, CFFrames.lua, CFCustomFrames.lua, CFCustomFrames.lua |
| Native pile processing | Source/Scripts/CFPiles.lua |
| Portable build and source checks | Tools/prepare_resources.py, build.py, test_review_source.py |

Python filenames above are under Source/AuthorTools/Studio unless fully qualified.
See VALIDATION.md and validation-summary.json for measured checks and limitations.
No antivirus certification, guaranteed scanner result or Nexus approval is claimed.
