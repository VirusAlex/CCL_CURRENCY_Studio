# Currency Studio 1.16.1 Beta

Changes since **1.16.0 Beta**. Includes Framework **0.9.1-alpha**.

- Fixed empty incoming containers when accepting Studio-generated story quests
  that were already waiting on the phone before saving and restarting the game.
- Restores missing shipment generators from the saved currency, amount,
  denomination and incoming-container type before accepting the offer, including
  immediate acceptance after loading. Quest IDs, goals and progress are retained.
- Keeps the native money-generation pipeline and the 5–15% genuine-money buffer.
  A broken saved offer can receive a newly randomized bill mix when restored.
- Active/completed quests are not issued money again. An empty container already
  delivered before this update is not retroactively filled.

## Upgrade

Extract the complete updated Studio folder. Open your existing project or
installed package, rebuild it, and install the rebuilt package through Studio
with the game closed. This updates the shared runtime for your enabled currencies.
No manual Lua editing or recreating your currencies/artwork is required.

## Verification

The bug was reproduced in an isolated copy of an authorized saved game: a saved
UAH offer produced an empty container while a fresh offer produced money.
Focused checks passed after saving, closing the process, reloading and accepting
immediately via native StartQuest. A 120,000 UAH goal received 128,688 genuine UAH
after restart and 126,367 on immediate acceptance. The original save was unchanged.
No full automated game suite was run. Pile reserves, T3 controls and native assets
are unchanged; only CFStory.lua changes among the 13 runtime Lua files.
