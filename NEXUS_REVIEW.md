# Nexus Mods manual-review information — 1.11.2-beta

## Artifact for review

- Author: Crazy Metal with Codex/GPT.
- Source tag: `v1.11.2-beta`; distribution: **Nuitka standalone folder**.
- Archive: `CurrencyStudio-1.11.2-beta-Standalone.zip` (24,572,774 bytes).
- ZIP SHA-256: `6ae2bb2ed3ed586a227272ed111223bfc0c7ffd8657a92c5fa2f7b49f03f26c3`.
- EXE SHA-256: `41755126a7874cb350f460d726138e670233e7323fbd42d3405cb430fe8827d7`.
- Source: https://github.com/ekibanu4/CCL_CURRENCY_Studio/tree/v1.11.2-beta
- Build instructions: [README.md](README.md).

## Packaging change

Version 1.11.2-beta distributes a normal Windows launcher with separate Python/Tk/Pillow
libraries, repak/retoc tools and Unreal resource inputs. It does not use Nuitka
onefile packaging or extract an application runtime at startup. The currency-free
core is an ordinary directory. No nested ZIP is present in the distributed folder.
The outer ZIP is only a transport archive: extract the complete folder once.
The released EXE has zero bytes appended after its PE sections (no overlay payload).

The root contains only CurrencyStudio.exe, Documents and CashStudioData.
Source/Launcher/CurrencyStudioLauncher.c implements the transparent launcher:
it forwards arguments and exit status to CashStudioData/App/CurrencyStudioApp.exe.
It performs no extraction, downloads or installation. The application libraries,
tools and resources stay as ordinary files inside App.

Settings, temporary files, builds and backups use CashStudioData. The former
CacheStudioFiles directory is copied once, preserving the original and existing
destination files; Runtime/Temp are excluded. Source/AuthorTools/Studio/studio_paths.py
implements the migration. Focused tests cover copies, conflicts and idempotence.
Features from 1.11 are retained:
custom currencies, stock USD/EUR/GBP/JPY editing, UV artwork, T3 filters, random/story
quests, ribbons and collection frames. New Banknotes remains a separate optional mod.
Lua game runtime files are unchanged from 1.11.0.

This packaging change is for an inspectable ordinary distribution. No antivirus
certification, scanner evasion or guaranteed Nexus approval is claimed. The previous
1.11.0 onefile release and its source snapshot remain at their original tag.

## File and process behavior

The source contains no first-party runtime updater, network client, telemetry,
credential collection, browser/account access, service, scheduled task or privilege
elevation mechanism. Imported Lua currency definitions are parsed as literal data.
The runtime mod is installed as readable Lua for UE4SS.

The user selects the game folder. Deployment backs up/replaces the complete
`Binaries/Win64/ue4ss/Mods/CurrencyFramework` directory and CurrencyFramework-prefixed
PAK/UTOC/UCAS files under Content/Paks. Cleaning uses the same namespace. Other mods
and player saves are not intended targets. Installation is blocked while the game runs.
Local child processes are CurrencyStudioApp.exe, repak.exe, retoc.exe and Windows tasklist. Explicit build
steps additionally use pip, Nuitka and MSVC. Runtime code does not download tools.

## Review map

| Area | Source |
| --- | --- |
| GUI, cache setup, explicit user actions | Source/AuthorTools/Studio/CurrencyStudio.py |
| Transparent Windows launcher | Source/Launcher/CurrencyStudioLauncher.c |
| CashStudioData paths and legacy migration | studio_paths.py |
| Folder/ZIP core resolution and local tools | Source/AuthorTools/Studio/build_tools.py |
| Builder and literal data validation | builder.py, currency_data.py |
| Folder/ZIP reads and deployment | package_io.py, game_install.py, game_ui.py |
| Stock-currency editor | native_ui.py, native_currencies.py |
| CLI entry point | studio_cli.py |
| Game integration | Source/Scripts/*.lua |
| Portable build steps | Tools/prepare_resources.py, Tools/build.py |

## Verification

The release was checked for ZIP CRC/file hashes, no nested archives, ordinary PE
layout, GUI start/close, no runtime extraction, local temporary files, builds without
external Python discovery, native/custom currencies, story/frame assets, old ZIP
imports, and deployment/cleanup in a fake game folder. Source and package inputs are
bound by release-provenance.json. The independent review checkout also rebuilt and
tested standalone mode. See VALIDATION.md and validation-summary.json.

No real game was started or modified for this packaging change. Existing focused
1.11 game results remain applicable to the unchanged Lua runtime. No new full game
release suite or cold save/reload validation is claimed.
