# Nexus Mods source review — 1.13.0-beta

Creator: **Crazy Metal with Codex/GPT**.

- Source: https://github.com/ekibanu4/CCL_CURRENCY_Studio/tree/v1.13.0-beta
- Build instructions: [README.md](README.md).
- Changes since the previous public release: [CHANGELOG.md](CHANGELOG.md).
- Archive: `CurrencyStudio-1.13.0-beta-Standalone.zip` (24,639,432 bytes).
- ZIP SHA-256: `c00de968ce6c7789b5a2c65504c457dc44be6af111fd9f3cc697c911932d0373`.
- EXE SHA-256: `bf28578a44cf19ea605621a214d69fc8ba46465136b1bfe095723e667cc45990`.
- Application: 19 readable Python source modules, compiled with Nuitka.
- Game runtime: 13 readable Lua modules, Framework 0.7.0-alpha.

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
