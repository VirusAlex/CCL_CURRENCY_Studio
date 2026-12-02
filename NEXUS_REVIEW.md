# Nexus Mods source review — 1.13.1-beta

Creator: **Crazy Metal with Codex/GPT**.

- Source: https://github.com/ekibanu4/CCL_CURRENCY_Studio/tree/v1.13.1-beta
- Build instructions: [README.md](README.md).
- Changes since the previous public release: [CHANGELOG.md](CHANGELOG.md).
- Archive: `CurrencyStudio-1.13.1-beta-Standalone.zip` (24,640,543 bytes).
- ZIP SHA-256: `b59ee46305953fcd6e57d760639ff20dca7245301798bc203f41a657eb1942c0`.
- EXE SHA-256: `9c9856713ea93239f04872dd79d09e562735d94891047995fe4caa09d6e5c231`.
- Application: 19 readable Python source modules, compiled with Nuitka.
- Game runtime: 13 readable Lua modules, Framework 0.7.1-alpha.

## Changes for this review

This hotfix moves bulk pile denomination processing back to native game code.
Lua links materials/renderer IDs once at startup instead of scanning every bill
on repeated T3 top-ups. Function objects and Lua wrappers/callbacks are retained
for the lifetime of their registration. The list is bounded by installed hooks,
not bill count. There is no new network/process/installation capability.
See RELEASE_NOTES.md and CHANGELOG.md for the change and validation limits.

## Distribution and build

The archive distributes one real main CurrencyStudio.exe, native DLLs beside it,
Documents, and CashStudioData/App containing ordinary modules, resources and tools.
There is no launcher, second editor EXE, startup runtime extraction, nested core
ZIP or appended EXE payload. The outer ZIP is a transport archive to extract once.
Unreal templates are non-executable build inputs. repak/retoc are separate local
tools, with upstream source/build commands and licenses documented in README.md.
Their original versions/hashes and application/resource hashes are recorded in
release-provenance.json. Neither tools nor application binaries are committed.

Tools/patch_nuitka_layout.py and cash_studio_layout_plugin.py apply a readable,
version-pinned compile-time adjustment to Nuitka in the active virtual environment
only, locating ordinary modules/resources under App. Native DLLs use normal
Windows loading. Compiler source backups and logs remain under ignored Build.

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
mods and actual player saves are not intended targets. Installation is blocked
while the game is running. Local child processes are repak.exe, retoc.exe and
Windows tasklist; explicit compilation also uses pip, Nuitka and MSVC.
The application does not download tools at runtime.

## Review map

- GUI/actions: Source/AuthorTools/Studio/CurrencyStudio.py, native_ui.py, game_ui.py.
- Data parsing/building: currency_data.py, builder.py, story_data.py, zip_import.py.
- Artwork/packaging: builder.py, base_edit.py, story_assets.py, frame_assets.py.
- Paths and deployment: studio_paths.py, build_tools.py, package_io.py, game_install.py.
- Runtime: Source/Scripts/*.lua; CFStoryNative.lua scopes native story money
  generation without replacing authored story quests with random jobs.
- Rebuild: Tools/prepare_resources.py and Tools/build.py.

## Verification

See [VALIDATION.md](VALIDATION.md), validation-summary.json and
ui-validation-summary.json for checks and limits. The delivered EXE was tested;
this source checkout rebuilt resources and source-generated test packages.
An independent EXE recompilation was not repeated here for this version.
No antivirus certification, guaranteed scanner result or Nexus approval is claimed.
