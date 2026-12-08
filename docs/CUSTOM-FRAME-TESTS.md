# Focused custom-frame checks

Run from the source checkout with the documented Python environment:

```powershell
python Tools/prepare_resources.py --tools-dir ThirdParty/bin
python Tools/test_pr3_custom_frames.py
python Tools/test_pr3_ui.py
python Tools/build.py --tools-dir ThirdParty/bin --mode standalone
python Tools/test_pr3_exe.py
python Tools/test_review_exe.py --mode standalone
python Tools/test_auto_reserve_exe.py
```

The source fixture checks default frames, shared regular/collectible artwork,
no-collectible sets, relative project images, pack import/rebuild and slot bounds.
It retains tiny generated images and project/package fixtures in Build/Tests.
The UI check uses its own workspace and verifies coordinate edits, callback errors
and scroll reachability at standard/minimum sizes. Screenshot capture is optional
and its availability is recorded; layout measurements are not a screenshot review.

The compiled custom-frame check runs Existing/Shared/Native cases through the
actual EXE, blocks external Python discovery and temporarily hides only this
checkout's Source/Scripts and Template/PileTemplate resources, restoring them in
finally. Do not run resource-hiding checks concurrently. It verifies every emitted
Lua hash and the presence of bundled FrameRuntime files.

Private gameplay evidence for this release is summarized in VALIDATION.md. The
local developer harness reuses the existing isolated runtime fixture and adds
CollectionFrames staging. It does not install into the real game or use player
saves. Keep failed probes and earlier script versions under ignored Build/History
or project Diagnostics/TestScripts/History; do not include them in releases.
