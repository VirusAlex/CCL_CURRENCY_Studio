# Currency Studio 1.16.2 Beta

Changes since **1.16.1 Beta**. Includes Framework **0.9.2-alpha**.

- Added **Ctrl+F7**: spawn one genuine collectible banknote for every authored
  collectible variant across enabled currencies. Useful for checking rare artwork
  and collection-frame compatibility. Regular notes of the same value are skipped.
- Spawning is manual and requires a loaded game. Nothing is spawned at startup.
  With no collectible variants enabled, the shortcut only reports that fact.
- Existing Ctrl+F8 genuine / Ctrl+F9 counterfeit preview shortcuts are unchanged.
- Retains the 1.16.1 fix for empty saved story-quest deliveries. No changes to
  money-processing machinery, quests, pile reserves or currency-provider dependencies.
- Merged [PR #2](https://github.com/ekibanu4/CCL_CURRENCY_Studio/pull/2)
  by **chri1852**. Corrected stale release metadata from the contribution rather
  than reverting the current release/version/hash records.

## Upgrade

Extract the complete updated Studio folder. Open your existing project or installed
package, rebuild it, and install it through Studio with the game closed. Then load
your game and press Ctrl+F7 only when you want collectible preview notes. This
shortcut creates real banknotes; use a test save if you do not want preview money
in your normal game. Currencies and artwork do not need to be recreated.

## Verification

Focused Lua contracts cover empty/multiple currencies, ordinary and rare variants
sharing a value, genuine-only output, placement, manual key binding, unloaded game
and unready registry, plus unchanged F8/F9 behavior. The private native check
verifies real collectible tags, exact variant identity, genuine status and rare
texture for two same-value collectible variants from two copied currency packs.
The actual EXE and source/package checks are recorded in VALIDATION.md. The story
fix remains byte-identical to 1.16.1; no new full game suite was run.
