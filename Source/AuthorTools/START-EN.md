# Currency Studio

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

Public beta: back up game saves. Created by Crazy Metal with Codex/GPT.
