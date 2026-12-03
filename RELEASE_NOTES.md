# Currency Studio 1.16.0 Beta

Changes since **1.15.0 Beta**. Includes the unchanged Framework **0.9.0-alpha** Lua runtime.

## Automatic pile reserve

- Builds now use exactly the enabled denomination count, from 1 to 64, instead
  of always reserving 64. Counts include selected base/new content and authored
  native-currency artwork; regular/collectible variants of one value share a slot.
- Imported packages can grow or shrink when rebuilt. Excluded banknotes do not
  consume slots. The maximum remains 64; no runtime pile scanning is added.
- Matching native resources for loose piles, pack piles and the dryer are
  selected once at build time. Rebuild and reinstall your complete package to
  apply the new reserve to an existing currency pack.

## Build-page performance guide

- Shows the current reserve, benchmark reference FPS and estimated difference
  from the 8-slot reference, with full conditions and a detailed table.
- Two runs per size used 16 stationary piles of 30,000 bills and eight active
  denominations, at 1280x720 DX11 on an i7-14700KF / RTX 4070 Ti.
  Measured means: 8 slots 113.1 FPS; 16 slots 95.9; 64 slots 50.3.
- Intermediate estimates interpolate frame time. Below eight slots there is no
  direct measurement. Results are a heavy-scene reference, not guaranteed FPS.

## Verification and compatibility

- Focused source/UI checks cover exact reserves, exclusions, import expansion,
  ZIP merging, ordinary/collectible sharing, native artwork and the 64-slot limit.
- The compiled standalone app is checked with external Python blocked and its
  source resource folders hidden, including builds with 8/12/native-8 slots.
- Prior focused native validation confirmed 12 slots, 36/24/12 added renderers
  for loose piles/pack piles/dryer, 96 material bindings and all 12 visual indices.
- All 13 runtime Lua files remain byte-identical to 1.15. The game's three pile
  emitters, T3 controls and collectible behavior are unchanged. No external core
  is required. No full automated game release suite was rerun for this release.
- Same portable standalone layout: one actual top-level editor EXE, adjacent DLLs,
  Documents and CashStudioData/App. No startup self-extraction or appended archive.
