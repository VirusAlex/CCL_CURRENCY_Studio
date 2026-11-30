# Nexus Mods manual-review information

## Submitted artifact

- Application: Currency Studio, Nexus display version **1.10.0**; internal version **1.10.0-alpha**.
- Author credit: Crazy Metal with Codex/GPT.
- Original archive: `CurrencyStudio-1.10.0-alpha.zip` (16,542,330 bytes).
- ZIP SHA-256: `61e945256d08317b95cbe5c18bfa20ea40462240d646068d97a6e0d5549bc462`.
- EXE SHA-256: `8133d198fe6b31371a609c017e4612201199e2ee7edb1b0614ccf7387ba8733a`.
- Source: https://github.com/ekibanu4/CCL_CURRENCY_Studio
- Build instructions: [README.md](README.md).

The Nexus screenshot states that the upload was quarantined by automated safety
checks. It does not identify a detection, scanner verdict or affected embedded
component. This repository is provided to support manual source and build review;
it is not a claim that an antivirus investigation has already been completed.

## Packaging and behavior

The distributed application is a Nuitka-compiled Python/Tk desktop editor. Its
single-file build includes the Python/Tk/Pillow runtime, repak/retoc helper
executables and native Unreal data templates. It contains an internal empty-core
ZIP used as a mod-building template. These explain the presence of an executable,
embedded helper executables, self-extraction and a nested archive; the specific
reason for the quarantine is not known.

The application parses literal Lua **data** for currency definitions; it does not
evaluate imported currency definitions as Python or Lua code. The Lua runtime
under `Source/Scripts` is separately installed into UE4SS as the actual game mod.

There is no first-party runtime network client, telemetry, credential collection,
browser/account access, auto-update, startup registration or privilege elevation
mechanism in the Python application. A selected game folder is required for
deployment. Installation/cleaning checks that the game is closed. No Windows
service or scheduled task is created.

External build-tool installation and Nuitka compilation can use the network to
obtain dependencies; those are explicit developer/reviewer build steps. Third-party
repak/retoc source and license information is in THIRD_PARTY_NOTICES.md.

## Review map: important code paths

| Area | File | Behavior |
| --- | --- | --- |
| GUI / entry point | `Source/AuthorTools/Studio/CurrencyStudio.py` | Tk UI, explicit project/image file pickers, local portable cache, build actions |
| CLI | `Source/AuthorTools/Studio/studio_cli.py` | Explicit build/install/clean commands and JSON reports |
| Deployment | `Source/AuthorTools/Studio/game_install.py` | Validates game path/package, backs up, replaces owned files, verifies writes, rolls back on error |
| UI controls | `Source/AuthorTools/Studio/game_ui.py` | Selected game path/settings, currency inventory, auto-install toggle off by default, cleanup confirmation |
| Folder / ZIP inputs | `Source/AuthorTools/Studio/package_io.py` | Package input/output and independent working copies |
| Literal parser | `Source/AuthorTools/Studio/currency_data.py` | Data-only Lua parser and schema/path validation |
| Mod builder | `Source/AuthorTools/Studio/builder.py` | Atlas creation, tags, folder/ZIP output, hash checks |
| Native resources | `story_assets.py`, `frame_assets.py` | Relocates non-executable Unreal data seeds and invokes retoc |
| External tool paths | `Source/AuthorTools/Studio/build_tools.py` | Resolves bundled/local repak and retoc, never arbitrary downloaded Python code |
| Runtime mod | `Source/Scripts/*.lua` | Currency registration/rendering, piles/packs, quests, T3 controls, frames |
| Build wrapper | `Tools/build.py`, `Tools/prepare_resources.py` | Rebuilds resources and compiles the reviewed source |

Deployment ownership is the complete
`Binaries/Win64/ue4ss/Mods/CurrencyFramework` directory and files whose names start
with `CurrencyFramework` and end in `.pak`, `.utoc` or `.ucas` within `Content/Paks`.
This includes obsolete duplicate containers in subfolders. These are removed
during clean deployment after a verified backup. Cleanup does not intentionally
target player saves, other mod namespaces, projects or artwork. The code implementing
these boundaries and rollback is included for inspection.

Runtime child processes are the local `repak.exe`, `retoc.exe` and Windows
`tasklist` (used only to check whether the game process is running). The application
does not attach to a running game process or inject a DLL; UE4SS loads the Lua mod.
Build-time processes additionally include pip/Nuitka/MSVC when a reviewer chooses
to compile it.

## Validation and review request

The original 1.10.0 build was checked locally for standalone execution without
external Python discovery, source/resource correspondence, currency/story/frame
generation, folder and ZIP installs into a fake game, stale-file replacement and
cleanup while preserving an unrelated mod sentinel. Source-level checks also
covered automatic deployment, rollback after an injected copy error and preservation
of a working project after cleaning. This is functional validation, not an
independent malware certification.

Please manually review the linked source and rebuild steps for the quarantined
CurrencyStudio upload. If additional scanner details or a different review build
format are needed, please specify the required artifact. No review request is
automatically sent by this repository or by the application.
