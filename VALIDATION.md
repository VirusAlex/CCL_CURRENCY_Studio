# Validation — Currency Studio 1.16.2 Beta

Focused PR #2 Lua tests passed: manual Ctrl+F7 registration, no automatic spawns,
two currencies, ordinary/rare same-value identity, genuine-only output, empty
registry/no collectible notes, missing world, placement and unchanged F8/F9 keys.
The isolated native check spawned two authored same-value rare variants from two
copied packs, verified actual collectible tags, native variant identity, genuine
status and the exact rare artwork texture. The private game exited with code 0.
The initial installed fixture had no rare notes; that failed fixture is retained
locally, followed by an explicitly authored private-only two-currency fixture.

Source/UI and actual EXE checks passed. External Python was blocked and source
resources hidden for 8/12/native-8 builds; emitted Lua hashes match this source.
64 reserve inputs, GUI process/clean exit, local Temp, zero overlay and ZIP
CRC/hashes were checked. CFStory.lua and all other runtime files remain identical
to 1.16.1. Native assets, machinery, generation and existing hotkeys are unchanged.
No full game suite or real game installation was performed. No antivirus approval
or byte-identical compiler rebuild is claimed. See release-provenance.json.
