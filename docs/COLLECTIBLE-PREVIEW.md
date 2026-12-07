# Collectible preview — Ctrl+F7

Currency Studio 1.16.2 packages Framework 0.9.2 with the manually triggered
collectible banknote preview from [PR #2](https://github.com/ekibanu4/CCL_CURRENCY_Studio/pull/2).
Rebuild/install your currency package, load a game and press **Ctrl+F7**.
One genuine note of every enabled authored collectible variant appears in front
of the player. Normal versions sharing the same currency/value are not selected.
No notes are created automatically. Without collectible variants, the shortcut
only logs that none are registered. Ctrl+F8/Ctrl+F9 keep their prior behavior.

These are real banknotes, so use a test save if you do not want preview money in
normal play. This shortcut requires the Currency Framework runtime from the
rebuilt package; merely updating the editor folder does not update the game.

## Focused checks

With Lua 5.4, run from the repository:

```powershell
lua Tools/test_collectible_spawn.lua Source/Scripts/CFSpawn.lua
```

The isolated test covers no collectible variants, multiple currencies, ordinary
and rare versions of the same value, genuine-only output, placement, key bindings,
no startup spawning, unloaded world/unready registry and unchanged F8/F9 keys.
It never starts or modifies the game.

The separately retained private-game check spawned two rare variants from two
copied currency packs and verified real native collectible tags, exact authored
variant lookup, genuine status and the rare texture. The native denomination
query intentionally returns the shared tag; rarity is checked separately through
GameplayTags.HasTag and CFRegistry.variant, rather than expecting fromState to
return the rare variant automatically. The game exited cleanly with code 0.
No diagnostics or user currency artwork are included in source/release archives.
