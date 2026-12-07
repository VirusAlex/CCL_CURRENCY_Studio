"""Prepare/finalize the reviewed PR #2 build without reverting 1.16.1 provenance."""
import argparse,hashlib,json,re,shutil
from datetime import datetime
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];VERSION='1.16.2-beta';RUNTIME='0.9.2-alpha'
p=argparse.ArgumentParser();p.add_argument('--proof',required=True,type=Path);p.add_argument('--finalize',action='store_true');a=p.parse_args()
read=lambda f:json.loads(f.read_text(encoding='utf-8-sig'))
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
def write(f,v):f.write_text(json.dumps(v,indent=2)+'\n',encoding='utf-8')
proof_file=a.proof
if proof_file.suffix=='.txt':proof_file=Path(proof_file.read_text(encoding='utf-8-sig').strip())/'validation.json'
proof=read(proof_file);assert proof['result']=='PASS'and not proof['real_game_modified']
runtime={f.name:sha(f)for f in(ROOT/'Source/Scripts').glob('*.lua')};assert proof['runtime_sha256']==runtime
native=read(Path(proof['native_run'])/'collectible-spawn.json');assert native['result']=='PASS'and native['notes']>=2 and native['currencies']>=2
h=ROOT/'Build/History'/(datetime.now().strftime('%Y%m%d-%H%M%S-%f')+'-collectible-release');h.mkdir(parents=True);shutil.copy2(__file__,h/Path(__file__).name)
for n in ('release-provenance.json','README.md','RELEASE_NOTES.md','CHANGELOG.md','NEXUS_REVIEW.md','AGENTS.md','VALIDATION.md','validation-summary.json','ui-validation-summary.json','Source/AuthorTools/START-EN.md','Source/AuthorTools/Studio/studio_version.py'):
 f=h/n;f.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(ROOT/n,f)
v=read(ROOT/'release-provenance.json')
if not a.finalize:
 assert v['version']=='1.16.1-beta'
 changed=[n for n,d in v['runtime_sha256'].items()if sha(ROOT/n)!=d];assert changed==['Source/Scripts/CFSpawn.lua'],changed
 f=ROOT/'Source/AuthorTools/Studio/studio_version.py';f.write_bytes(f.read_bytes().replace(b"VERSION='1.16.1-beta'",b"VERSION='1.16.2-beta'"))
 v.update(version=VERSION,runtime_version=RUNTIME,previous_public_release='v1.16.1-beta',release_archive='CurrencyStudio-'+VERSION+'-Standalone.zip')
 v['source_sha256']={f.relative_to(ROOT).as_posix():sha(f)for f in(ROOT/'Source/AuthorTools/Studio').glob('*.py')}
 v['runtime_sha256']={f.relative_to(ROOT).as_posix():sha(f)for f in(ROOT/'Source/Scripts').glob('*.lua')}
 for n in ('release_archive_bytes','release_exe_bytes','release_archive_sha256','release_exe_sha256','app_exe_sha256','release_core_sha256'):v.pop(n,None)
 write(ROOT/'release-provenance.json',v)
 notes='''# Currency Studio 1.16.2 Beta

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
'''
 (ROOT/'RELEASE_NOTES.md').write_text(notes,encoding='utf-8')
 f=ROOT/'CHANGELOG.md';f.write_text('# Currency Studio changelog\n\n'+notes+'\n'+f.read_text(encoding='utf-8').removeprefix('# Currency Studio changelog\n\n'),encoding='utf-8')
 f=ROOT/'README.md';s=f.read_text(encoding='utf-8').replace('1.16.1','1.16.2').replace('0.9.1-alpha','0.9.2-alpha')
 section='''## Changes in 1.16.2 Beta

- Ctrl+F7 manually spawns genuine collectible preview notes from enabled currencies.
- Ordinary and collectible versions of the same value keep their own artwork.
- Retains the saved-story delivery fix and existing Ctrl+F8 / Ctrl+F9 previews.
- Rebuild/install your currency package through the updated Studio to get the shortcut.

See [RELEASE_NOTES.md](RELEASE_NOTES.md) for upgrade instructions and
[NEXUS_REVIEW.md](NEXUS_REVIEW.md) for source review and submitted hashes.

'''
 s=re.sub(r'## Changes in .*?(?=## What it does)',section,s,flags=re.S);f.write_text(s,encoding='utf-8')
 f=ROOT/'AGENTS.md';f.write_text(f.read_text().replace('1.16.1-beta',VERSION))
 f=ROOT/'Source/AuthorTools/START-EN.md';s=f.read_text(encoding='utf-8');s=s.replace('# Currency Studio\n\n','# Currency Studio\n\n## 1.16.2 Beta — collectible preview\n\nRebuild/install your package with the updated Studio, load a game and press\nCtrl+F7 to spawn one genuine note of each enabled collectible variant. This is\na manual test shortcut that creates real money. Ctrl+F8/Ctrl+F9 are unchanged.\n\n',1);f.write_text(s,encoding='utf-8')
else:
 build=read(ROOT/'Build/latest-standalone.json');export=read(ROOT/'Build/latest-auto-reserve-export.json');execheck=read(ROOT/'Build/latest-auto-reserve-exe.json')
 assert build['version']==export['version']==v['version']==VERSION
 assert build['source_sha256']==v['source_sha256']
 exe=Path(export['folder'])/'CurrencyStudio.exe';archive=Path(export['zip'])
 assert sha(exe)==execheck['exe_sha256']==build['sha256']==export['exe_sha256'];assert sha(archive)==export['zip_sha256']
 v.update(release_archive_bytes=archive.stat().st_size,release_exe_bytes=exe.stat().st_size,release_archive_sha256=sha(archive),release_exe_sha256=sha(exe),app_exe_sha256=sha(exe),release_core_sha256=build['core_sha256']);write(ROOT/'release-provenance.json',v)
 old=(h/'NEXUS_REVIEW.md').read_text(encoding='utf-8');tail=old[old.index('## Distribution and build'):]
 (ROOT/'NEXUS_REVIEW.md').write_text(f'''# Nexus Mods source review — {VERSION}

Creator: **Crazy Metal with Codex/GPT**.

- Source: https://github.com/ekibanu4/CCL_CURRENCY_Studio/tree/v{VERSION}
- Build instructions: [README.md](README.md).
- Changes since 1.16.1: [RELEASE_NOTES.md](RELEASE_NOTES.md).
- Archive: `{archive.name}` ({archive.stat().st_size:,} bytes).
- ZIP SHA-256: `{sha(archive)}`.
- EXE SHA-256: `{sha(exe)}`.
- Application: 22 readable Python modules; compiled with Nuitka.
- Runtime: 13 readable Lua files; Framework {RUNTIME}.

## Changes for this review

Only CFSpawn.lua changes among runtime files from 1.16.1. Ctrl+F7 is an explicit
in-game preview shortcut that reuses the existing native banknote spawn path for
authored collectible variants. It creates no startup spawns, new network behavior,
machine hooks or per-pile processing. The previously tested saved-story fix and
native visual inputs are retained. Contribution metadata was corrected to identify
this actual build. No player saves, personal currency artwork or diagnostics are
included in the review archive. No antivirus/Nexus approval is claimed.

'''+tail,encoding='utf-8')
 summary=dict(version=VERSION,validation_date='2026-12-07',distribution_mode='standalone',release_archive_sha256=sha(archive),release_exe_sha256=sha(exe),source_modules=22,runtime_files=13,changed_runtime_files=['CFSpawn.lua'],pr_number=2,pr_head='6ec84065314fe23af537045e57aa1556960d20ea',collectible_spawn_unit=True,collectible_native=native,story_fix_byte_identical_to_1161=True,compiled_runtime_hashes=True,compiled_external_python_blocked=True,source_resources_hidden=True,compiled_reserves=[8,12,8],overlay_bytes=0,full_game_suite=False,installed=False,antivirus_certification=False,whole_exe_byte_reproducibility_claimed=False)
 write(ROOT/'validation-summary.json',summary)
 ui=read(ROOT/'Build/latest-auto-reserve-test.json')['ui'].copy();ui.pop('screenshot',None);write(ROOT/'ui-validation-summary.json',dict(version=VERSION,validation_date='2026-12-07',checks=ui,source_sha256=v['source_sha256']))
 (ROOT/'VALIDATION.md').write_text('''# Validation — Currency Studio 1.16.2 Beta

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
''',encoding='utf-8')
print('Finalized'if a.finalize else'Prepared',VERSION,RUNTIME)
