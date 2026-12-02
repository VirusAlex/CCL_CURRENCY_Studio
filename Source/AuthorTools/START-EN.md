# Currency Studio

## Large-pile update — 1.13.1 Beta

Rebuild an existing project/package with this version and install it with the game
closed to receive the T3 pile-feeding fix. Custom material indices are resolved
once at startup; the game handles pile arrays and automatic input refilling.
Focused checks used real random 30,000-bill piles with a frozen stationary T3,
native contact-driven feeding and forced garbage collection. The 64-note reserve
and existing currency IDs/artwork are retained. This is not a hardware-crash guarantee.

Studio 1.13.0: story quests use the game's full GenerateStartingMoney pipeline
for their starting shipment; their authored identity, chain and progress stay
unchanged. Set Incoming delivery container separately from Required return
container, or leave either random. All ten listed container types are supported.
Include trash to remove adds a native trash-removal requirement and trash filler.
The game chooses notes, loose money and packs at runtime. Contamination follows
the task. Adapter checks preserve enough genuine value plus 5–15%, extra fake/
marked notes and a modest small-note share. Exact preview counts are estimates.
No goo defaults to a barrel; an explicit incoming choice overrides that default.

Extract the complete CurrencyStudio folder and run CurrencyStudio.exe.
Keep the complete folder together:

- CurrencyStudio.exe — the actual compiled editor, running in this same process.
- The adjacent DLLs — native dependencies loaded by Windows.
- Documents — instructions and third-party notices.
- CashStudioData — App contains extension modules, tools and resources; the other
  folders contain settings, temporary files, builds, working copies and backups.

There is no launcher, second editor EXE, extraction or download. Python is not required.
The existing CacheStudioFiles folder is copied into CashStudioData on first start.
Existing destination files are kept; old files are not deleted. Temporary/runtime
extraction folders are not migrated. Keep your previous folder until you have checked
the migrated settings and projects.

Select the game folder in Settings. Create/import a project, add banknote images,
then build a folder, export a ZIP or install with the game closed. Edit game currency...
supports stock USD/EUR/GBP/JPY. New Banknotes is a separate optional mod.

Banknotes & ribbons has a narrow, full-height denomination-only list with the
Add button on the left. Select a value to edit its details on the right. Remove
is at the upper right; ribbon selection and color controls are above the images.
The upper settings use two aligned columns: Denomination/value on the left,
Ribbon/Color selectors on the right. Color has a live swatch and an Auto hint;
Game color clears the custom override. Remove has clearance from the scrollbar.
Artwork cards have space around their borders. The currency sidebar is narrower,
uses the editor background for its heading/buttons and gives list rows more padding.
Banknote artwork is arranged as a 2 x 2 grid: Front / Back on the top row,
UV Front / UV Back below. Each image field has its own live preview underneath.
Prepared normal/UV atlases are also supported. Package contents has a resizable
currency/denomination list on the left and a scrollable image column on the right:
Front, Back, UV Front, UV Back. UV appears when available; original game UV is
identified by a text placeholder. Click an image in either tab to open its viewer.
Use the mouse wheel or +/- to zoom, drag to pan, Fit to fit the window and 100%
for original size. Escape closes the viewer.

An optional Ribbon image can replace the perfect-pack ribbon artwork. Recommended
PNG size: 341 x 114 pixels (3:1), black/white or grayscale. This is a mask: the
game applies the selected ribbon color. Browse loads it; Clear restores the
original atlas ribbon when front/back images are available. It is baked into
the normal atlas, so no additional runtime image is needed. The native pack mesh
uses atlas pixels x=627..967, y=891..1004 in the 1024 x 1024 atlas.

In Quests, enable a chain and choose its length. Automatic amounts start at
5,000 and increase by chapter, up to 350,000 where the included denominations
can form the amount. Packs require groups of 100 bills; plastic blocks require
groups of 1,000. If an explicit amount cannot be formed, choose another amount
or include smaller notes. Randomize selected/all saves new random choices in
the project. Every chapter also supports manual amount, type, minimum level,
denomination, container, additional plastic packaging and marked/fake percentages.

Shipment genuine value covers the complete requirement plus a random 5–15% extra
in assorted denominations. Marked and counterfeit bills are added on top; their
percentages are by bill count relative to the primary genuine shipment. No
counterfeit and No marked jobs automatically add many corresponding special
bills. Clean jobs arrive dirty/wet; Bound packs jobs arrive with loose bills and
some packs to sort and bind. No goo arrives in a goo-contaminated barrel; No ink
arrives ink stained. Plastic blocks are an independent delivery requirement.
Choose a small/medium/large/XXL box, L/XXL barrel, backpack, case, suitcase or
pallet, or let Studio pick. Existing saved quests retain their original progress
and requirements; these authoring choices apply to generated chapters.

Studio 1.12.1: mixed story shipments favor large and medium notes by count;
small denominations form a modest random share. This applies to primary money,
the genuine buffer and additional fake/marked bills. Exact-sum remainders favor
larger notes instead of filling with the smallest value. Single-denomination
chapters keep their previous generation. Rebuild an existing package to update
future shipments; already delivered money stays in the save.

Studio 1.12.2: story containers hold loose banknotes and native packs, following
the original quests' CompositionGenerator_Universal setup. MoneyPile wrappers
are no longer generated. The old pile label in imported plans is flattened,
and known one-pile wrappers in saved owned quest requests are repaired without
changing their money generators, objective or progress. Outer content and pack
contents use native shuffling. Existing already spawned money is not replaced.

Public beta: back up game saves. Created by Crazy Metal with Codex/GPT.
