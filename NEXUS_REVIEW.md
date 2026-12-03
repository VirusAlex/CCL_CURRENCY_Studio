# Nexus Mods source review — 1.16.0-beta

Creator: **Crazy Metal with Codex/GPT**.

- Exact source: https://github.com/ekibanu4/CCL_CURRENCY_Studio/tree/v1.16.0-beta
- Build instructions: [README.md](README.md).
- Changes since 1.15: [RELEASE_NOTES.md](RELEASE_NOTES.md).
- Archive: `CurrencyStudio-1.16.0-beta-Standalone.zip` (27,885,745 bytes).
- ZIP SHA-256: `a922dada9eefcbe7f8be08efe3826ea0358f1c481663bc7d15de26b0fd8ea163`.
- EXE SHA-256: `cc9f3f1b78ba344aaa7467bd2aa57cbe634b71af5aae3ab7c7a52be5611bd46c`.
- Application: 22 readable Python modules, compiled with Nuitka.
- Runtime: 13 Lua files, Framework 0.9.0-alpha; unchanged from 1.15.

## Changes for this review

Build-time native reserve selection (1-64) and a Build-page benchmark reference.
The 64 variants are ordinary non-executable Unreal resource files, hash-bound in
release-provenance.json. No additional runtime Lua processing or external mod
dependency is introduced. Original pile emitter structure is retained.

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
