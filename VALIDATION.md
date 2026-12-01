# Release validation — 2 December 2026

Currency Studio **1.13.0-beta**, Framework **0.7.0-alpha**.
The exact delivered EXE passed focused portable checks before publication.
All 19 Python modules and 13 Lua files match release-provenance.json.
The separate source-review checkout rebuilt its core from the checked-in assets,
verified original visual chunk bytes, and built custom/native currency test packages.
The rebuilt IoStore container metadata differs; its native chunk content matches.
An independent EXE rebuild in this checkout was not repeated for this version.

Passed release checks include GUI start/close; single main EXE; local temporary
files; external Python discovery blocked; new and imported packages; native
USD/EUR/GBP/JPY changes and UV inheritance; story/frame resources; exact embedded
runtime; folder/ZIP output; test-folder install/cleanup; unrelated mod preservation;
ZIP CRC/hashes; no nested ZIP or EXE overlay. Source UI checks cover chapter controls,
independent containers, ribbon preview/zoom and project/image roundtrips.

Focused in-game validation used isolated game/profile fixtures. It covered 13
actual native story deliveries, all ten incoming container types, independent
return containers, pinned denomination budgets, 5–15% genuine buffers, extra
counterfeit/marked bills, Dirty/Goo/Splatted contamination, native trash, no
MoneyPile/coin wrappers, unchanged story identity, restored generator settings and
clean game exit. Authoring checks covered 200 arithmetic cases, 256 preview mixes
and 72 single-denomination comparisons. The installed user package was separately
updated with backups, retaining its currency IDs/artwork; real saves were untouched.

Earlier focused fixes checked native pack validation, coin rules, dryer renderer
slots/materials, separate input stack materials/animation state and matching T3
button/screen icons. Added EUR 200 passed native value/objective aggregation as
loose bills, packs and blocks; this does not reproduce the unknown original quest.
Dryer animation appearance and a completely full mixed XXL input remain gameplay
checks. No full automated in-game release suite or new cold save/reload validation
is claimed. See [validation-summary.json](validation-summary.json).

Rebuild commands are in README.md. Keep failed runs under ignored Build/Tests or
Build/Logs. Whole-EXE byte equality across compilers/build paths is not promised.
No antivirus certification or Nexus approval is claimed.
