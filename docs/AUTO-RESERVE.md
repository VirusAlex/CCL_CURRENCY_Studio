# Automatic build-time pile reserve — 1.16.0-beta

The builder regenerates the three native pile/dryer resource containers using
exactly the number of enabled denomination identities in the final package,
with a hard maximum of64. This is a one-time authoring operation. Reserve selection adds no per-pile scanning, backend selection, counter-control
changes or external currency-mod dependency. Version 1.16.1 separately fixes
saved story shipments in CFStory.lua; the pile runtime is unchanged.

## Counting and imports

- Count the selected base content plus enabled new content, after all exclusions.
- Currency + denomination is one slot; ordinary/collectible versions share it.
- Authored native-currency artwork also consumes a slot under the existing runtime
  material-override scheme. Native currencies with no authored rows consume none.
- A package with reserve8 can be imported and expanded to12, or reduced to3.
  Its old resource capacity does not cap the current editor; the next build
  regenerates the resources from the complete selected contents.
- Manifest pile_capacity records the actual reserve; pile_capacity_limit remains64;
  pile_reserve_mode is automatic. Disabled notes do not consume reserve slots.
- Rebuild the complete package after changing denominations. Editing currency.lua
  alone does not rebuild its native renderer resource.

## Resource inputs and reproducible app builds

Source/AuthorTools/Studio/PileTemplate contains exact reserves1..64. Each contains
the three cooked legacy uasset/uexp pairs. The complete library is about21.5MB;
it is ordinary application data under CashStudioData/App, not an archive in the
main executable. Only the selected IoStore containers enter the game package.
Each numbered folder contains six flat files, keeping Windows paths short;
manifest paths describe their virtual destinations in the game package.

reserves.json records all input hashes. The64-slot inputs equal the released
Resources/Visuals files byte-for-byte. These data inputs use the same native baker
as the benchmark; no additional native executable/DLL is required by the editor.
The developer-only Tools/prepare_pile_templates.py can regenerate them using the
existing CCS_MODDING project/retained Asset-tool extraction. Provided inputs are
sufficient for users to rebuild Currency Studio with the normal README dependencies.

```powershell
python -B Tools/build.py --mode standalone --tools-dir '<repak-retoc-folder>'
```

The released source hashes are recorded in release-provenance.json. Build/Logs
retains the actual source snapshot for each compilation. The optional --development
flag is only for modified, unreleased sources; old release tags remain unchanged.
Use standalone mode: one top-level CurrencyStudio.exe, DLLs beside it, supporting
files under CashStudioData/App, documents under Documents, and no self-extraction.

## Performance information in the editor

Build folder shows the exact reserve, an FPS reference and the difference from
the8-slot test. The measured points come from the retained12-run experiment:
8→113.1FPS,16→95.9,64→50.3,128→31.5,256→16.6,512→8.7. Sizes above64 are displayed
only in benchmark details and cannot be built. Intermediate values interpolate
mean frame time between8/16/64, not FPS. Below8 no measurement is invented; the
8-slot reference is identified as a comparison only.

The conditions are displayed:16 stationary30k-bill piles, eight active
denominations,1280×720 DX11, i7-14700KF/RTX4070Ti, two runs per size. This measures
reserve overhead, not an additional-currency penalty or guaranteed player FPS.

## Focused checks

```powershell
python -B Tools/prepare_resources.py --tools-dir '<repak-retoc-folder>'
python -B Tools/test_auto_reserve.py --ui
python -B Tools/audit_repository.py
```

The source check exercises exact8, imported expansion12, exclusion3, re-expansion7,
ordinary/collectible sharing, disabled notes,1/64 boundaries, rejection65, merged
ZIPs, native artwork, resource corruption with preserved good output, existing
1.15 collectible/story checks and the live Build page. Fixtures/results and
screenshots stay under ignored Build/Tests. Native focused checks and compiled
application checks are recorded there separately; no full release suite is implied.

```powershell
python -B Tools/test_auto_reserve_native.py --project '<local-CurrencyFramework-project>'
python -B Tools/test_auto_reserve_exe.py
```

The native check uses only the established private game/profile: twelve authored
denominations, exact renderer counts36/24/12 for bills/packs/dryer, live material
bindings and a1,536-bill native pile with all twelve indices across120frames.
The compiled check blocks external Python and temporarily hides only the dev
checkout's source Template/PileTemplate folders (restored in finally), proving
the EXE uses its bundled resources. It builds8/12/native8-slot packages, verifies
all64 bundled variants, a single GUI process and zero EXE overlay bytes.
