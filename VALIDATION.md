# Validation — Currency Studio 1.15.0 Beta, 3 December 2026

The delivered standalone EXE was compiled and checked. This separate source
checkout regenerated the empty core from checked-in Lua and Unreal inputs,
verified their hashes and rebuilt ordinary/custom/native/collectible test packages.
All 20 application modules and 13 Lua files match the delivered build's source.
Native visual chunk contents match; freshly packed container byte hashes differ.
The original pinned repak/retoc binaries were supplied locally; Rust tools were
not independently rebuilt. An independent EXE compilation was not repeated here.

Passed in the delivered EXE: same-value collectible/regular variants, distinct
atlas pixels, one slot per value, story bands and level overrides, fresh/imported
package builds, stock-currency mode, frame/ribbon resources, GUI start/close,
blocked external Python discovery, folder/ZIP output, deployment/cleanup in a
test folder and unrelated-mod preservation. ZIP CRC/hashes, zero EXE overlay,
one actual main EXE and no startup extraction/nested ZIP were checked.

The source checkout checks normal/UV images, four stock currency modifications,
invalid native projects, duplicate rarity rejection, independent variant
selection, conditional frame creation, ascending bands and default entry level 14.
Real Tk checks covered the checkbox/star, project/image copies, import/edit/build
roundtrip, independent ribbon settings and omission of an excluded rare frame.

Focused native checks used an isolated game/profile: UAH seven values/nine
variants, CFT without collectibles and a rare-only USD 10 override. Five frame
classes/shop products, real insertion/rejection/duplicates, retained composition,
live bill materials, a native 100-bill collectible pack, real T3 filter cycling
without duplicate values, ordinary USD bill/pile preservation and exit code 0
passed. No player saves were used. Story arithmetic/mixed/pinned regressions passed.

No full game release suite, new cold save/reload or 30,000-bill stress check was
run for 1.15. Mixed Niagara piles still select by denomination rather than rarity.
Historical stress checks belong to v1.13.1-beta. Existing received money and saved
quest objectives/progress are retained. Unknown EUR 200 rejection and dryer/full
XXL appearance reports are not newly certified resolved. No antivirus certification,
Nexus approval or byte-identical whole-EXE rebuild is claimed. Build logs and failed
checks remain in ignored local diagnostics, outside the public source/release ZIP.

See release-provenance.json, validation-summary.json and ui-validation-summary.json.
