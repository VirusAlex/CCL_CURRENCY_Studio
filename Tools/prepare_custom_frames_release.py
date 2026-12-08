"""Prepare/finalize the PR3 release from focused retained evidence, not a full suite."""
import argparse,hashlib,json,shutil
from datetime import datetime
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];VERSION='1.17.0-beta';RUNTIME='0.10.0-alpha'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
def write(p,v):Path(p).write_text(json.dumps(v,indent=2)+'\n',encoding='utf-8')
p=argparse.ArgumentParser();p.add_argument('--native-proof',type=Path,required=True);p.add_argument('--finalize',action='store_true');a=p.parse_args()
proofpath=a.native_proof
if proofpath.suffix=='.txt':proofpath=Path(proofpath.read_text(encoding='utf-8-sig').strip())/'validation.json'
proof=read(proofpath);assert proof['result']=='PASS'and not proof['real_game_modified']
assert proof['runtime_sha256']=={f.name:sha(f)for f in(ROOT/'Source/Scripts').glob('*.lua')}
native=read(Path(proof['native_run'])/'custom-frames.json');assert native['frames']==3 and native['inserted_notes']==11
source=read(ROOT/'Build/latest-pr3-test.json');ui=read(ROOT/'Build/latest-pr3-ui.json');assert source['result']==ui['result']=='PASS'
h=ROOT/'Build/History'/(datetime.now().strftime('%Y%m%d-%H%M%S-%f')+'-custom-frame-release');h.mkdir(parents=True);shutil.copy2(__file__,h/Path(__file__).name)
for name in ['README.md','RELEASE_NOTES.md','CHANGELOG.md','NEXUS_REVIEW.md','VALIDATION.md','AGENTS.md','release-provenance.json','validation-summary.json','ui-validation-summary.json','Source/AuthorTools/START-EN.md','Source/AuthorTools/Studio/studio_version.py']:
 target=h/name;target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(ROOT/name,target)
v=read(ROOT/'release-provenance.json')
if not a.finalize:
 assert v['version']=='1.16.2-beta'
 f=ROOT/'Source/AuthorTools/Studio/studio_version.py';f.write_text(f.read_text().replace("VERSION='1.16.2-beta'",f"VERSION='{VERSION}'"))
 v.update(version=VERSION,runtime_version=RUNTIME,previous_public_release='v1.16.2-beta',release_archive=f'CurrencyStudio-{VERSION}-Standalone.zip')
 v['source_sha256']={f.relative_to(ROOT).as_posix():sha(f)for f in(ROOT/'Source/AuthorTools/Studio').glob('*.py')}
 v['runtime_sha256']={f.relative_to(ROOT).as_posix():sha(f)for f in(ROOT/'Source/Scripts').glob('*.lua')}
 for key in ['release_archive_bytes','release_exe_bytes','release_archive_sha256','release_exe_sha256','app_exe_sha256','release_core_sha256']:v.pop(key,None)
 write(ROOT/'release-provenance.json',v)
 notes='''# Currency Studio 1.17.0 Beta

Changes since **1.16.2 Beta**. Includes Framework **0.10.0-alpha**.

- Added a **Collection Frame** editor: keep automatic frames or choose custom PNG artwork and banknote positions.
- Create named frame sets and share a frame between multiple enabled currencies.
- Custom regular frames display front and back and accept **two regular notes per denomination**. Custom collectible frames accept **one collectible note per denomination**. Automatic frames retain their one-note behavior.
- Set per-side vertical orientation and pixel positions, with previews and slot bounds validation.
- Generate store icons from frame artwork or supply your own icons. Frame artwork uses a 2048 x 2048 coordinate canvas; its top 98 px strip is outside the visible panel.
- Save/import/rebuild custom frame artwork, layouts and shared sets with projects and mod packages.
- Added scrolling to keep the new editor accessible at standard and minimum window sizes. Rebuilds always refresh both frame runtime modules, including automatic-only packages.
- Retains saved-story delivery fixes, Ctrl+F7/F8/F9 previews and automatic 1-64 pile reserves. No coin authoring or additional coin runtime is introduced.

Contribution: [PR #3](https://github.com/ekibanu4/CCL_CURRENCY_Studio/pull/3) by **chri1852**, plus the UI/runtime-packaging corrections above. The cached contributor icon preview is excluded from source releases; Paint.NET authoring projects remain under docs/CollectionFrameBuilders.

## Upgrade

Extract the complete new Studio folder. Open your project or existing package, select **Collection Frame** for a currency, then keep **Existing generation** or create/join a **Custom generation** set. Supply regular/collectible artwork only for the variants that are included. Build the complete mod and install it through Studio with the game closed. No hand editing of Lua is needed. Custom frames are optional.

## Verification

Focused source/package checks cover automatic/custom/shared sets, saved project paths, package reopen/rebuild and slot bounds. An isolated playable game accepted 11 notes into three native frames: one automatic, one shared regular and one shared collectible; artwork, store products, duplicate rejection and visual counts were verified. It returned to the menu and exited with code 0. UI controls were checked at 1280x900 and 1120x790. Compiled EXE/package checks are recorded in VALIDATION.md. No full game release suite or real installation is implied.
'''
 (ROOT/'RELEASE_NOTES.md').write_text(notes)
 f=ROOT/'CHANGELOG.md';f.write_text('# Currency Studio changelog\n\n'+notes+'\n'+f.read_text().removeprefix('# Currency Studio changelog\n\n'))
 f=ROOT/'README.md';s=f.read_text().replace('1.16.2','1.17.0').replace('0.9.2-alpha',RUNTIME)
 start=s.index('## Changes in 1.17.0 Beta');end=s.index('See [RELEASE_NOTES.md]',start)
 s=s[:start]+'''## Changes in 1.17.0 Beta

- Optional custom collection-frame artwork, shared sets, note positions and vertical orientation.
- Custom regular frames take two notes per denomination; collectible frames take one rare note. Automatic frames stay unchanged.
- Project/package import and rebuilding preserve artwork and layouts; custom store icons are supported.
- The new frame editor scrolls at smaller window sizes. Rebuild/install packages to apply the runtime update.

'''+s[end:]
 s=s.replace('- Generates full-set regular frames and separate collectible frames when collectible notes are included.','- Generates full-set regular frames and separate collectible frames when collectible notes are included. Optional custom artwork and shared multi-currency frame sets are available in **Collection Frame**.')
 (ROOT/'README.md').write_text(s)
 for name in ['AGENTS.md']:
  f=ROOT/name;f.write_text(f.read_text().replace('1.16.2','1.17.0'))
 f=ROOT/'Source/AuthorTools/START-EN.md'
 f.write_text(f.read_text().replace('# Currency Studio\n\n','# Currency Studio\n\n## 1.17.0 Beta - custom collection frames\n\nUse Collection Frame to keep automatic frames or create a custom shared set. Custom regular frames accept two notes per denomination; collectible frames accept one rare note. Rebuild/install with the game closed. See CUSTOM-FRAMES.md.\n\n',1))
 (ROOT/'docs/CUSTOM-FRAMES.md').write_text(notes+'\nPaint.NET source templates: [CollectionFrameBuilders](CollectionFrameBuilders). Slot coordinates refer to the top-left of the complete 2048-square canvas; regular slots contain front and back, rare slots front only.\n')
else:
 build=read(ROOT/'Build/latest-standalone.json');exported=read(ROOT/'Build/latest-auto-reserve-export.json');compiled=read(ROOT/'Build/latest-pr3-exe.json')
 assert build['version']==exported['version']==VERSION and compiled['result']=='PASS'
 assert build['sha256']==compiled['exe_sha256']==exported['exe_sha256']
 archive=Path(exported['zip']);exe=Path(build['exe']);assert sha(archive)==exported['zip_sha256']
 v.update(release_archive_sha256=sha(archive),release_exe_sha256=sha(exe),app_exe_sha256=sha(exe),release_archive_bytes=archive.stat().st_size,release_exe_bytes=exe.stat().st_size,release_core_sha256=build['core_sha256'])
 write(ROOT/'release-provenance.json',v)
 old=(h/'NEXUS_REVIEW.md').read_text();tail=old[old.index('## Distribution and build'):]
 tail=tail.replace('CFVisuals.lua, CFFrames.lua','CFVisuals.lua, CFFrames.lua, CFCustomFrames.lua').replace('builder.py, pile_assets.py','builder.py, custom_frame_generation.py, custom_frame_layout.py, pile_assets.py')
 (ROOT/'NEXUS_REVIEW.md').write_text(f'''# Nexus Mods source review - {VERSION}

Creator: **Crazy Metal with Codex/GPT**.

- Source: https://github.com/ekibanu4/CCL_CURRENCY_Studio/tree/v{VERSION}
- Build instructions: [README.md](README.md).
- Changes: [RELEASE_NOTES.md](RELEASE_NOTES.md).
- Archive: `{archive.name}` ({archive.stat().st_size:,} bytes).
- ZIP SHA-256: `{sha(archive)}`.
- EXE SHA-256: `{sha(exe)}`.
- Application: {len(v['source_sha256'])} Python modules compiled with Nuitka.
- Runtime: {len(v['runtime_sha256'])} Lua files; Framework {RUNTIME}.

## Changes for this review

PR #3 adds optional custom collection-frame PNGs, positions, shared sets and store icons. Runtime changes are CFFrames.lua plus CFCustomFrames.lua; other Lua files and native pile inputs are unchanged. The new tab scrolls and packages always refresh the shared frame runtime. No new network operations or user-save editing are introduced. Contributor Paint.NET files are non-executable source artwork. No antivirus certification or byte-identical compiler rebuild is claimed.

'''+tail)
 summary=dict(version=VERSION,validation_date='2026-12-08',distribution_mode='standalone',source_modules=len(v['source_sha256']),runtime_files=len(v['runtime_sha256']),pr_number=3,pr_head='9c0f09efd8371980500e332ebe5c6eb737b55ffa',custom_frame_source=True,custom_frame_native=native,custom_frame_ui=True,compiled_custom_frames=compiled['cases'],compiled_external_python_blocked=True,source_resources_hidden=True,release_archive_sha256=sha(archive),release_exe_sha256=sha(exe),overlay_bytes=0,full_game_suite=False,installed=False,antivirus_certification=False)
 write(ROOT/'validation-summary.json',summary);write(ROOT/'ui-validation-summary.json',dict(version=VERSION,validation_date='2026-12-08',windows=[x['window']for x in ui['measures']],scrolling=True,callback_errors=ui['callback_errors']))
 (ROOT/'VALIDATION.md').write_text('''# Validation - Currency Studio 1.17.0 Beta

Focused source checks passed for automatic frames, shared custom frames, round-trip project/package artwork and layout preservation, ordinary-only sets and coordinate boundaries. Native gameplay verified three frames and 11 inserts, including double-sided regular and single-sided collectible frames, artwork material application, native product availability and excess-note rejection. The private process returned to the menu and exited with code 0.

The initial harness did not stage shared artwork; it was extended to copy CollectionFrames. A second initial check incorrectly expected transform anchors to be visible; the native frame intentionally hides them and displays SpawnedBills instead. These failed probes are retained locally. No user saves or real installation were changed.

The new frame editor initially clipped controls by 130/240 px at 1280x900/1120x790. Scrolling corrected this; final layout and callback tests passed. Screenshot capture was unavailable in the isolated desktop; geometry was checked rather than claiming a visual screenshot review.

Source builds and the actual compiled EXE were tested, including custom frames with external Python blocked and source resources hidden. Package hashes/CRC, zero EXE overlay, one main application EXE and no nested ZIP were verified. The 64 native reserve inputs and unrelated runtime are retained. No full automated game release suite or antivirus certification is claimed.
''')
print('Finalized'if a.finalize else'Prepared',VERSION,RUNTIME)
