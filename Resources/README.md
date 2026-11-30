# Resource build inputs

- `Tags`: text startup-tag configuration for the empty currency-free core.
- `Visuals`: legacy Unreal asset inputs for the 64 reserved custom-denomination
  Niagara renderers. `retoc to-zen` builds the distributable visual container.
- `Source/AuthorTools/Studio/StoryTemplate`: quest-preset source data, layout table
  and notes. `story_assets.py` relocates identifiers and text for selected quests.
- `Source/AuthorTools/Studio/FrameTemplate`: collection-frame source data and notes.
  `frame_assets.py` relocates the seed for each selected currency.
- `Source/Scripts`: readable Lua implementation of the installed framework.

Unreal `.uasset`/`.uexp` source templates are binary **data**, not PE executables,
Python bytecode or helper programs. Their exact hashes are recorded in
`release-provenance.json`. Packed `.pak/.utoc/.ucas` files and the unpacked core
folder are generated locally and ignored by Git.

The templates do not include playable game maps, banknote image libraries, saves,
user currencies or a game executable. Compilation does not need a game path.
