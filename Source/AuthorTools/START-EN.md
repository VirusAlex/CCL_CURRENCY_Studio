# Currency Studio1.18.3 Beta

See COINS.md for coin artwork, templates, optional heights and200–2,000 coin quests.
Open your existing package/project, review Package contents, rebuild the complete
mod and install with the game closed. Keep stable currency IDs/chapter numbers.
Do not copy a partial update over old framework containers.

# Currency Studio

## 1.18.0 development build - coin artwork

Coins now has15 native shapes, Front/Back/optional Rim images and exact UV atlas
export. View template / Save opens original drawing contours and masks with zoom
and PNG saving. All templates are included beside the application. Save project
keeps copies of your coin images. See COINS.md for sizes and the current boundary:
coin game materials and registration are still pending in this authoring stage.

## 1.17.0 Beta — custom collection frames

Use Collection Frame to keep automatic generation or create/join a custom frame
set. Supply artwork, optional store icons and banknote positions. Custom regular
frames take two notes per denomination (front and back); custom collectible frames
take one rare note. Automatic frames keep their existing one-note behavior.
Rebuild your package and install it with the game closed. See CUSTOM-FRAMES.md.

## 1.16.2 Beta — collectible preview

Rebuild/install your package with the updated Studio, load a game and press
Ctrl+F7 to spawn one genuine note of each enabled collectible variant. This is
a manual test shortcut that creates real money. Ctrl+F8/Ctrl+F9 are unchanged.

## 1.16.1 Beta — saved story deliveries

After updating Studio, open your existing project/installed package, rebuild it
and install it through Studio with the game closed. Saved story offers waiting
on your phone can then restore their money after restarting. Their IDs, goals
and progress are retained. Already delivered empty containers are not refilled.

## 1.16 Beta — automatic pile reserve

The build uses exactly the enabled denomination count for its native pile reserve,
up to 64. Ordinary and collectible artwork of the same currency/value share one
slot. Imported small packages can expand again; excluding notes shrinks the next
build. Rebuild the complete package after adding or removing denominations.
The game keeps its normal pile processing; this adds no per-pile Lua selection.

The Build folder page shows the selected reserve and a benchmark reference.
The measurements used 16 stationary piles of 30,000 bills, eight active
denominations, DX11 at 1280×720 on an i7-14700KF / RTX 4070 Ti. They compare
reserve sizes, not the cost of adding each currency or guaranteed FPS on your PC.
Intermediate values are estimated from frame time; below eight slots there is
no direct measurement. Benchmark details includes the full measured table.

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

In Quests, enable a chain and choose its length. Automatic amounts use the
5,000–350,000 pool in steps of 5,000. One quest draws randomly from its upper
half (180,000–350,000). A longer chain divides the pool into equal bands from
low to high; each chapter draws from its own band. The rightmost Chain # column
shows its position, for example 1 / 10. With more than 70 chapters,
neighboring bands share amounts. Manual amounts override these bands. Only the
first chapter has a minimum level by default (14 for every currency); later chapters unlock after
completing the previous one, with no extra level gate. Select Automatic in the
chapter level field to use this behavior, or choose a manual level for any
chapter. Explicit level thresholds cannot decrease along the chain. Randomize
keeps manual level thresholds. Packs require groups of 100 bills; plastic blocks require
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

Collectible variants (Studio 1.15): add a banknote, set its denomination and
enable Collectible. The same value may occur once as regular and once as
collectible within a currency. Supply each version's own Front, Back and optional
UV images; ribbon color/artwork is independent too. A star marks collectible
notes in the editor and Package contents labels them explicitly. Existing
imported banknote identities are retained; add a new note to create the other
variant. Rebuild and install your package to apply the changes.

Both versions share the game's currency/denomination tag. Rarity uses the native
Collectible property, so T3 does not gain a second denomination filter. Regular
and collectible collection frames are separate shop products. The collectible
frame is generated only if at least one included banknote has Collectible set;
it contains only those included collectible values. Each frame accepts one bill
per value and rejects the opposite rarity. Excluding all collectible notes also
removes their generated frame from the new package. Ordinary story shipments
use regular notes; collectible-only notes are excluded from regular quest filler.

Coins: choose a currency, open Coins, add a native shape and Front/Back pictures.
Height Front / Height Back accept optional grayscale pictures below each side;
light=raised, dark=recessed. No height on a side means flat. Generate heights from
pictures is next to the artwork. Studio creates the required game atlas and normal
map automatically. Save your project and build the complete package. See COINS.md.
