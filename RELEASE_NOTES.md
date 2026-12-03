# Currency Studio 1.15.0 Beta

Changes since **1.13.1 Beta**. Includes Framework **0.9.0-alpha**.

## Collectible banknotes and frames

- New **Collectible** checkbox: one regular and one collectible version of the
  same denomination can coexist within a currency. Each has separate normal/UV
  artwork and ribbon settings, retained through project saves and ZIP imports.
- Uses the native collectible property with the same currency/denomination tag.
  T3 keeps one currency and denomination filter, without duplicate values.
- Collectible collection frames are separate shop products and appear only when
  at least one included banknote of that currency is collectible. Regular and
  collectible frames accept their own rarity only, one bill per included value.
- Editing only a collectible stock note preserves its ordinary stock artwork
  and ordinary pile renderer. Collectible-only notes are not ordinary quest filler.
- Native banknote, stack and pack material selection now respects rarity.

## Story chain progression

- Automatic amounts are random within ascending chapter bands of the
  5,000–350,000 pool, in steps of 5,000: smaller jobs first, larger jobs later.
- A chain containing only **one quest** uses the upper half, 180,000–350,000.
  With more than 70 chapters, neighboring bands share some available values.
- Default entry reputation is **14** for every currency chain. Later chapters
  unlock after completing the previous one, without an extra level gate.
- Per-chapter manual amount/level overrides remain available. Explicit level
  thresholds cannot decrease; randomization keeps manual level overrides.
- A rightmost **Chain #** column shows the chapter position, such as 1 / 10.
  The level column is wide enough to show After previous.

## Compatibility and verification

- Existing regular frame identities, installed currency artwork, quest IDs and
  saved quest progress are retained. Rebuild your existing package to include
  the new runtime and any authored variants; already received money is retained.
- Focused checks cover the real editor, project/import roundtrips, native bill
  materials, a 100-bill collectible pack, T3 filtering, shop/frame insertion and
  rejection, ordinary USD preservation and clean exit. The delivered EXE and a
  separate source-checkout resource/package build passed verification.
- The standalone layout is unchanged: one top-level EXE, adjacent DLLs and
  ordinary support files under CashStudioData; no startup self-extraction.
- Native Niagara pile palettes remain per denomination; this update does not
  add rarity-specific rendering inside mixed piles. No new full game suite,
  cold save/reload or 30,000-bill stress test was run for 1.15. Historical 1.13.1
  stress results remain documented at that tag. No antivirus or Nexus approval
  is claimed.
