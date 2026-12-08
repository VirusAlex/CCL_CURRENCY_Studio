# Currency Studio 1.17.0 Beta

Changes since **1.16.2 Beta**. Includes Framework **0.10.0-alpha**.

- Added a **Collection Frame** editor: keep automatic frames or choose custom PNG artwork and banknote positions.
- Create named frame sets and share a frame between multiple enabled currencies.
- Custom regular frames display front and back and accept **two regular notes per denomination**. Custom collectible frames accept **one collectible note per denomination**. Automatic frames retain their one-note behavior.
- Set per-side vertical orientation and pixel positions, with previews and slot bounds validation.
- Generate store icons from frame artwork or supply your own icons. Frame artwork uses a 2048 x 2048 coordinate canvas; its top 98 px strip is outside the visible panel.
- Save/import/rebuild custom frame artwork, layouts and shared sets with projects and mod packages.
- Added scrolling to keep the new editor accessible at standard and minimum window sizes. Rebuilds always refresh both frame runtime modules, including automatic-only packages.
- Retains saved-story delivery fixes, Ctrl+F7/F8/F9 previews and automatic 1-64 pile reserves. No coin authoring or additional coin runtime is introduced.

Contribution: [PR #3](https://github.com/ekibanu4/CCL_CURRENCY_Studio/pull/3) by **chri1852**, plus the UI/runtime-packaging corrections above. The cached contributor icon preview is excluded from source releases; Paint.NET authoring projects remain under docs/CollectionFrameBuilders.

## Upgrade

Extract the complete new Studio folder. Open your project or existing package, select **Collection Frame** for a currency, then keep **Existing generation** or create/join a **Custom generation** set. Supply regular/collectible artwork only for the variants that are included. Build the complete mod and install it through Studio with the game closed. No hand editing of Lua is needed. Custom frames are optional.

## Verification

Focused source/package checks cover automatic/custom/shared sets, saved project paths, package reopen/rebuild and slot bounds. An isolated playable game accepted 11 notes into three native frames: one automatic, one shared regular and one shared collectible; artwork, store products, duplicate rejection and visual counts were verified. It returned to the menu and exited with code 0. UI controls were checked at 1280x900 and 1120x790. Compiled EXE/package checks are recorded in VALIDATION.md. No full game release suite or real installation is implied.

Paint.NET source templates: [CollectionFrameBuilders](CollectionFrameBuilders). Slot coordinates refer to the top-left of the complete 2048-square canvas; regular slots contain front and back, rare slots front only.
