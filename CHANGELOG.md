# Currency Studio changelog

# 1.13.1 Beta / Framework 0.7.1-alpha

- Large-pile T3 feeding: let the game's native denomination-array code process
  the pile. Removed the second Lua pass over every bill after each top-up.
- Resolve custom renderer IDs from the native bill palette once at startup,
  keeping machine denomination settings separate. Remap conflicting donor IDs
  without changing the cooked renderer topology; retain the 64-slot reserve.
- Keep registered function objects, Lua wrappers and callbacks alive together.
- Focused native checks: random 30,000-bill stock and custom piles, frozen stationary
  T3, full 1,000-bill input, actual physical-overlap refilling over 600 frames per
  pile, rendered indices, forced Lua/Unreal GC, stable retained assets and clean
  exit, with and without New Banknotes. The final run added no profiling hooks.
- Custom pile refresh measured about 0–1 ms versus 71 ms in the earlier probe.
  This is a focused operation measurement, not a general FPS benchmark or proof
  that every game/hardware crash is resolved. Failed exploratory probes are retained.

# 1.13.0 Beta / Framework 0.7.0-alpha

## Changes since 1.11.7 Beta

### Story quest authoring and deliveries
- Seven task types: denomination sorting, clean/dry, bound packs, no counterfeit
  bills, no marked bills, no goo and no ink. Plastic-wrapped blocks can be an
  additional requirement.
- Edit or randomize each chapter's amount, task, minimum reputation, required
  denomination, containers and extra counterfeit/marked bills. Default amounts
  begin at 5,000 and increase; manual amounts use 5,000 steps up to 350,000.
- Independent incoming and required return containers: small/medium/large/XXL
  box, Barrel L/XXL, backpack, case, suitcase or pallet. Optional trash to remove.
- New authored story shipments call the game's GenerateStartingMoney method for
  denomination selection, packing, container capacity and contamination. These
  remain finite story quests with their own identity, progression and rewards;
  they are not converted into random jobs. Shared generator settings are restored.
- Genuine, unmarked money covers the requested amount plus a 5–15% buffer.
  Counterfeit and marked bills are added separately. Dirty, goo and ink tasks
  arrive with the corresponding contamination. A pinned denomination retains
  enough eligible bills to satisfy its objective.
- Mixed shipments favor large and medium denominations with a small randomized
  share of small notes. Explicit single-denomination objectives are retained.
- Loose bills are placed directly in containers using native spawn requests,
  alongside native packs when chosen by the game; no MoneyPile wrapper.
- Existing received money and quest progress are preserved. Newly constructed
  story quests use the new generation path; pending legacy recipes are normalized.

### Banknotes and equipment
- Optional user-supplied ribbon image per denomination, with preview, zoom and
  project/ZIP import/export. Use a grayscale or black-and-white mask, recommended
  341 x 114 px (about 3:1); the game applies the selected ribbon color.
- Shorter story titles and compact map summaries prevent the full requirements
  from crowding the requester/reward area.
- Custom-currency pack/block objectives no longer inherit the USD-only pack rule;
  saved custom quest rules are repaired without resetting their progress.
- Random coin/roll objectives exclude currencies without coins, preventing blank
  coin fillers for banknote-only currencies.
- Extended custom-banknote dryer rendering and independent stack materials for
  T3/XXL inputs address disappearing bills and stack reset/flicker reports.
- T3 currency/denomination button icons now follow the same custom currency as
  the screen. Removed permanent rooting of completed story quest objects.

### Validation and limits
- Delivered standalone EXE, source hashes, ZIP integrity, old-package upgrades,
  stock-currency editing, ribbons, frames, folder/ZIP builds and deployment checks
  passed. A separate source checkout rebuilt the core resources and test packages.
- Focused native checks covered 13 deliveries across all 10 incoming containers,
  independent return requirements, genuine buffers, contamination, trash, no
  pile/coin wrappers, preserved story identity and restored generator settings.
- Added EUR 200 was checked with native objectives/value aggregation as loose
  bills, 100-bill packs and plastic blocks, including alongside New Banknotes.
  The reported rejection could not be reproduced without the original quest.
- Dryer animation appearance and completely full mixed XXL inputs still need
  gameplay confirmation. No full automated in-game release suite was run.
