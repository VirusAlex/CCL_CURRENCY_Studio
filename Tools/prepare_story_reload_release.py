"""Prepare/finalize 1.16.1 beta using the focused saved-offer regression evidence."""
import argparse,hashlib,json,re,shutil
from datetime import datetime
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];VERSION='1.16.1-beta';RUNTIME='0.9.1-alpha'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
def write(p,value):p.write_text(json.dumps(value,indent=2)+'\n',encoding='utf-8')
p=argparse.ArgumentParser();p.add_argument('--proof',required=True,type=Path);p.add_argument('--finalize',action='store_true');a=p.parse_args()
proof=read(a.proof);assert proof['result']=='PASS'and proof['original_unchanged']
assert proof['fixed_runtime_sha256']=={f.name:sha(f)for f in(ROOT/'Source/Scripts').glob('*.lua')}
history=ROOT/'Build/History'/(datetime.now().strftime('%Y%m%d-%H%M%S-%f')+'-story-reload-release');history.mkdir(parents=True)
shutil.copy2(__file__,history/Path(__file__).name)
for name in ('release-provenance.json','README.md','NEXUS_REVIEW.md','VALIDATION.md','CHANGELOG.md','RELEASE_NOTES.md','AGENTS.md','validation-summary.json','ui-validation-summary.json','Source/AuthorTools/Studio/studio_version.py','Source/AuthorTools/START-EN.md','docs/AUTO-RESERVE.md'):
 dest=history/name;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(ROOT/name,dest)
provenance=read(ROOT/'release-provenance.json')
if not a.finalize:
 assert provenance['version']=='1.16.0-beta'
 changed=[n for n,digest in provenance['runtime_sha256'].items()if sha(ROOT/n)!=digest]
 assert changed==['Source/Scripts/CFStory.lua'],changed
 path=ROOT/'Source/AuthorTools/Studio/studio_version.py'
 path.write_bytes(path.read_bytes().replace(b"VERSION='1.16.0-beta'",b"VERSION='1.16.1-beta'"))
 provenance.update(version=VERSION,runtime_version=RUNTIME,previous_public_release='v1.16.0-beta',release_archive='CurrencyStudio-'+VERSION+'-Standalone.zip')
 provenance['source_sha256']={f.relative_to(ROOT).as_posix():sha(f)for f in(ROOT/'Source/AuthorTools/Studio').glob('*.py')}
 provenance['runtime_sha256']={f.relative_to(ROOT).as_posix():sha(f)for f in(ROOT/'Source/Scripts').glob('*.lua')}
 for key in ('release_archive_bytes','release_exe_bytes','release_archive_sha256','release_exe_sha256','app_exe_sha256'):provenance.pop(key,None)
 write(ROOT/'release-provenance.json',provenance)
 changes='''# Currency Studio 1.16.1 Beta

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
'''
 (ROOT/'RELEASE_NOTES.md').write_text(changes,encoding='utf-8')
 path=ROOT/'CHANGELOG.md';old=path.read_text(encoding='utf-8');path.write_text('# Currency Studio changelog\n\n'+changes+'\n'+old.removeprefix('# Currency Studio changelog\n\n'),encoding='utf-8')
 path=ROOT/'README.md';s=path.read_text(encoding='utf-8').replace('1.16.0','1.16.1').replace('0.9.0-alpha','0.9.1-alpha')
 section='''## Changes in 1.16.1 Beta

- Fixed empty containers from saved Studio-generated story offers after restarting.
- Preserves quest IDs/goals/progress and the genuine-money buffer.
- Rebuild and install your existing currency package once through the updated Studio.
- Active/completed deliveries are not duplicated; existing empty deliveries stay unchanged.

See [RELEASE_NOTES.md](RELEASE_NOTES.md) for upgrade steps and
[NEXUS_REVIEW.md](NEXUS_REVIEW.md) for build instructions and submitted hashes.

'''
 s=re.sub(r'## Changes in .*?(?=## What it does)',section,s,flags=re.S);path.write_text(s,encoding='utf-8')
 path=ROOT/'AGENTS.md';path.write_text(path.read_text().replace('1.16.0-beta',VERSION))
 path=ROOT/'Source/AuthorTools/START-EN.md';s=path.read_text(encoding='utf-8')
 intro='''## 1.16.1 Beta — saved story deliveries

After updating Studio, open your existing project/installed package, rebuild it
and install it through Studio with the game closed. Saved story offers waiting
on your phone can then restore their money after restarting. Their IDs, goals
and progress are retained. Already delivered empty containers are not refilled.

'''
 path.write_text(s.replace('# Currency Studio\n\n','# Currency Studio\n\n'+intro,1),encoding='utf-8')
 path=ROOT/'docs/AUTO-RESERVE.md';s=path.read_text(encoding='utf-8')
 s=s.replace('The13 game Lua\nfiles remain byte-identical to main1.15: no per-pile scanning, backend selection,\ncounter control changes or external currency-mod dependency is introduced.',
 'Reserve selection adds no per-pile scanning, backend selection, counter-control\nchanges or external currency-mod dependency. Version 1.16.1 separately fixes\nsaved story shipments in CFStory.lua; the pile runtime is unchanged.')
 path.write_text(s,encoding='utf-8')
else:
 build=read(ROOT/'Build/latest-standalone.json');export=read(ROOT/'Build/latest-auto-reserve-export.json');compiled=read(ROOT/'Build/latest-auto-reserve-exe.json')
 assert build['version']==export['version']==provenance['version']==VERSION
 assert compiled['exe_sha256']==export['exe_sha256']==build['sha256']
 assert build['source_sha256']==provenance['source_sha256']
 archive=Path(export['zip']);exe=Path(export['folder'])/'CurrencyStudio.exe'
 assert sha(archive)==export['zip_sha256']and sha(exe)==export['exe_sha256']
 provenance.update(release_archive_bytes=archive.stat().st_size,release_exe_bytes=exe.stat().st_size,release_archive_sha256=sha(archive),release_exe_sha256=sha(exe),app_exe_sha256=sha(exe),release_core_sha256=build['core_sha256'])
 write(ROOT/'release-provenance.json',provenance)
 old=(history/'NEXUS_REVIEW.md').read_text(encoding='utf-8');tail=old[old.index('## Distribution and build'):]
 current=f'''# Nexus Mods source review — {VERSION}

Creator: **Crazy Metal with Codex/GPT**.

- Source tag intended for this release: https://github.com/ekibanu4/CCL_CURRENCY_Studio/tree/v{VERSION}
- Build instructions: [README.md](README.md).
- Changes since 1.16.0: [RELEASE_NOTES.md](RELEASE_NOTES.md).
- Archive: `{archive.name}` ({archive.stat().st_size:,} bytes).
- ZIP SHA-256: `{sha(archive)}`.
- EXE SHA-256: `{sha(exe)}`.
- Application: {len(provenance['source_sha256'])} readable Python modules, compiled with Nuitka.
- Runtime: 13 Lua files, Framework {RUNTIME}; only CFStory.lua changes from 1.16.0.

## Changes for this review

Repairs missing generation objects on saved, unaccepted story offers. The native
random-quest generator still prepares the money; no per-bill processing loop or
new network behavior is added. Repairs run on reconciliation, details display
and before native StartQuest. Active/completed deliveries are not reissued.
The editor embeds the updated, hash-verified empty core. No player saves are
included in the source or distribution. Native visual inputs remain unchanged.

'''
 (ROOT/'NEXUS_REVIEW.md').write_text(current+tail,encoding='utf-8')
 summary=dict(version=VERSION,validation_date='2026-12-05',distribution_mode='standalone',
  release_archive_sha256=sha(archive),release_exe_sha256=sha(exe),source_modules=len(provenance['source_sha256']),runtime_files=13,
  changed_runtime_files=['CFStory.lua'],saved_story_reproduced=True,cold_saved_offer_delivery=True,
  immediate_native_StartQuest=True,quest_identity_goal_progress_preserved=True,original_save_unchanged=True,
  required_value=120000,reload_genuine_value=128688,accept_genuine_value=126367,
  compiled_external_python_blocked=True,source_resources_hidden=True,compiled_reserves=[8,12,8],
  runtime_payload_hashes_checked=True,overlay_bytes=0,full_game_suite=False,installed=False,
  antivirus_certification=False,whole_exe_byte_reproducibility_claimed=False)
 write(ROOT/'validation-summary.json',summary)
 ui=read(ROOT/'Build/latest-auto-reserve-test.json')['ui'].copy();ui.pop('screenshot',None)
 write(ROOT/'ui-validation-summary.json',dict(version=VERSION,validation_date='2026-12-05',checks=ui,source_sha256=provenance['source_sha256']))
 (ROOT/'VALIDATION.md').write_text('''# Validation — Currency Studio 1.16.1 Beta

Focused private-game reproduction, saved-offer repair, process exit/restart and
immediate native StartQuest passed using the tested CFStory.lua hash. A 120000
UAH goal received 128688 genuine UAH after restart and 126367 upon immediate
acceptance. Quest identity/goals/progress and the original save were preserved.
The runtime rebuilds missing offer payloads from the saved contract; exact bill
mix persistence is not claimed. Already delivered empty containers are not refilled.

The exact rebuilt EXE was checked with external Python blocked and source resource
folders hidden, including 8/12/native-8 package builds. Every emitted Lua file
matches the checked-in runtime, including the story fix. All 64 bundled reserve
inputs, one GUI process/clean exit, local Temp, zero EXE overlay and ZIP hashes/CRC
passed. No new full game suite was run. Native visual inputs and pile processing
are unchanged. No antivirus approval or reproducible whole-EXE hash is claimed.

Private saves, paths, logs and failed experiments remain outside public sources.
See release-provenance.json and validation-summary.json for submitted hashes.
''',encoding='utf-8')
print('Prepared'if not a.finalize else'Finalized',VERSION,RUNTIME)
