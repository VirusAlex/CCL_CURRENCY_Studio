# Nexus Mods manual-review information

## Submitted artifact

- Application: Currency Studio, display version **1.11.0**; internal version **1.11.0-alpha**.
- Author credit: Crazy Metal with Codex/GPT.
- Original archive: `CurrencyStudio-1.11.0-alpha.zip` (16,565,780 bytes).
- ZIP SHA-256: `8bae49e55ae86f01d14c7ee825eb1186fca2eda4975fd96a5760ba900567ad48`.
- EXE SHA-256: `9b537dc9275bdcec57018077ecd886e627974b947a326958c07a78a4bb064784` (16,650,752 bytes).
- Source snapshot tag: `v1.11.0-alpha`; embedded framework core: `0.5.0-alpha`.
- Source: https://github.com/ekibanu4/CCL_CURRENCY_Studio
- Build instructions: [README.md](README.md).

The earlier Nexus screenshot for version 1.10.0 states that the upload was quarantined by automated safety
checks. It does not identify a detection, scanner verdict or affected embedded
component. This repository is provided to support manual source and build review;
it is not a claim that an antivirus investigation has already been completed.

## Changes since the 1.10.0 review snapshot

Version 1.11 adds an explicit stock-currency editing mode for USD/EUR/GBP/JPY:
replace selected artwork, add denominations, keep native UV artwork where available,
and integrate the result with T3 filters, piles/packs and collection frames. Native
currency identities, existing values and game exchange rates are preserved. The
runtime distinguishes stock modifications from new currencies to avoid duplicate
T3 entries. New Banknotes is an independent optional mod, not part of this release.

All **18 Python modules** and **12 Lua files** are copied byte-for-byte from the
released implementation and checked against release-provenance.json. Application
code has not been altered for this review or to change a scanner verdict. The
portable build/check wrappers are maintained separately under Tools. The previous
review snapshot and its artifact hashes remain in tag `v1.10.0-alpha`.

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
| Native currency editor | `native_ui.py`, `native_currencies.py` | Explicit stock-currency mode, fixed identities, existing-note UV option and denomination catalog |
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

The original 1.11.0 build was checked locally for standalone execution without
external Python discovery, source/resource correspondence, currency/story/frame
generation, folder and ZIP installs into a fake game, stale-file replacement and
cleanup while preserving an unrelated mod sentinel. Source-level checks also
covered automatic deployment, rollback after an injected copy error and preservation
of a working project after cleaning. This is functional validation, not an
independent malware certification.

Focused isolated-game checks of the released implementation also covered all three
T3 screens, 13 changed/added notes across four stock currencies, bank-state
roundtrip, native/custom UV, pile material bindings, four complete currency frames,
manual and T3 100-note USD1 packs, and normal process exit. Those checks passed
both without New Banknotes (14 original denominations) and with that separate mod
(18 original denominations). They did not run a full game release suite or claim
cold save/reload coverage for this change. This repository's rebuild checks do
not start or modify a real game; see VALIDATION.md for their narrower scope.

Please manually review the linked source and rebuild steps for the quarantined
CurrencyStudio upload. If additional scanner details or a different review build
format are needed, please specify the required artifact. No review request is
automatically sent by this repository or by the application.
