"""Prepare/finalize the 1.16 beta source-review release from retained evidence."""
import argparse,hashlib,json,re,shutil
from datetime import datetime
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
VERSION='1.16.0-beta'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def write(p,value):p.write_text(json.dumps(value,indent=2)+'\n',encoding='utf-8')
p=argparse.ArgumentParser();p.add_argument('--finalize',action='store_true');a=p.parse_args()
history=ROOT/'Build/History'/(datetime.now().strftime('%Y%m%d-%H%M%S-%f')+'-116-release')
history.mkdir(parents=True);shutil.copy2(__file__,history/Path(__file__).name)
names=['README.md','NEXUS_REVIEW.md','VALIDATION.md','CHANGELOG.md','RELEASE_NOTES.md','AGENTS.md',
       'release-provenance.json','validation-summary.json','ui-validation-summary.json',
       'Source/AuthorTools/Studio/studio_version.py','docs/AUTO-RESERVE.md','Source/AuthorTools/START-EN.md',
       'Source/AuthorTools/AUTHORING-RU.md']
for name in names:
 if (ROOT/name).exists():
  target=history/name;target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(ROOT/name,target)
provenance=read(ROOT/'release-provenance.json')
if not a.finalize:
 assert provenance['version'] in ('1.15.0-beta',VERSION)
 for name,digest in provenance['runtime_sha256'].items():assert sha(ROOT/name)==digest,name
 path=ROOT/'Source/AuthorTools/Studio/studio_version.py'
 path.write_text(path.read_text().replace("VERSION='1.16.0-dev'","VERSION='"+VERSION+"'"))
 provenance.update(version=VERSION,previous_public_release='v1.15.0-beta',
                   release_archive='CurrencyStudio-'+VERSION+'-Standalone.zip')
 for key in ('release_archive_bytes','release_exe_bytes','release_archive_sha256','release_exe_sha256','app_exe_sha256'):
  provenance.pop(key,None)
 provenance['source_sha256']={p.relative_to(ROOT).as_posix():sha(p)for p in sorted((ROOT/'Source/AuthorTools/Studio').glob('*.py'))}
 for path in sorted((ROOT/'Source/AuthorTools/Studio/PileTemplate').rglob('*')):
  if path.is_file():provenance['resource_inputs'][path.relative_to(ROOT).as_posix()]=sha(path)
 provenance['pile_capacity_limit']=64;provenance['pile_reserve_mode']='automatic'
 write(ROOT/'release-provenance.json',provenance)
 changes='''# Currency Studio 1.16.0 Beta

Changes since **1.15.0 Beta**. Includes the unchanged Framework **0.9.0-alpha** Lua runtime.

## Automatic pile reserve

- Builds now use exactly the enabled denomination count, from 1 to 64, instead
  of always reserving 64. Counts include selected base/new content and authored
  native-currency artwork; regular/collectible variants of one value share a slot.
- Imported packages can grow or shrink when rebuilt. Excluded banknotes do not
  consume slots. The maximum remains 64; no runtime pile scanning is added.
- Matching native resources for loose piles, pack piles and the dryer are
  selected once at build time. Rebuild and reinstall your complete package to
  apply the new reserve to an existing currency pack.

## Build-page performance guide

- Shows the current reserve, benchmark reference FPS and estimated difference
  from the 8-slot reference, with full conditions and a detailed table.
- Two runs per size used 16 stationary piles of 30,000 bills and eight active
  denominations, at 1280x720 DX11 on an i7-14700KF / RTX 4070 Ti.
  Measured means: 8 slots 113.1 FPS; 16 slots 95.9; 64 slots 50.3.
- Intermediate estimates interpolate frame time. Below eight slots there is no
  direct measurement. Results are a heavy-scene reference, not guaranteed FPS.

## Verification and compatibility

- Focused source/UI checks cover exact reserves, exclusions, import expansion,
  ZIP merging, ordinary/collectible sharing, native artwork and the 64-slot limit.
- The compiled standalone app is checked with external Python blocked and its
  source resource folders hidden, including builds with 8/12/native-8 slots.
- Prior focused native validation confirmed 12 slots, 36/24/12 added renderers
  for loose piles/pack piles/dryer, 96 material bindings and all 12 visual indices.
- All 13 runtime Lua files remain byte-identical to 1.15. The game's three pile
  emitters, T3 controls and collectible behavior are unchanged. No external core
  is required. No full automated game release suite was rerun for this release.
- Same portable standalone layout: one actual top-level editor EXE, adjacent DLLs,
  Documents and CashStudioData/App. No startup self-extraction or appended archive.
'''
 (ROOT/'RELEASE_NOTES.md').write_text(changes,encoding='utf-8')
 old=(ROOT/'CHANGELOG.md').read_text(encoding='utf-8')
 if '# Currency Studio 1.16.0 Beta' not in old:
  (ROOT/'CHANGELOG.md').write_text('# Currency Studio changelog\n\n'+changes+'\n'+old.removeprefix('# Currency Studio changelog\n\n'),encoding='utf-8')
 path=ROOT/'README.md';s=path.read_text(encoding='utf-8')
 s=re.sub(r'> \*\*Development branch:.*?\n\n','',s,count=1,flags=re.S)
 s=s.replace('1.15.0','1.16.0')
 short='''## Changes in 1.16.0 Beta

- Native pile reserves now match the enabled denomination count, up to 64.
- Existing packages can expand or shrink when rebuilt; excluded notes use no slots.
- Build folder shows a measured performance reference and the full benchmark table.
- The game Lua runtime and three native pile emitters remain unchanged.

See [CHANGELOG.md](CHANGELOG.md), [automatic reserves](docs/AUTO-RESERVE.md),
[benchmark results](docs/RESERVE-BENCHMARK-RESULTS.md) and
[NEXUS_REVIEW.md](NEXUS_REVIEW.md) for artifact hashes and build instructions.

'''
 s=re.sub(r'## Changes in .*?(?=## What it does)',short,s,flags=re.S)
 s=s.replace('with a reserve of 64 distinct custom denomination values.','with an automatic reserve of 1-64 distinct authored denomination values, selected once during each package build.')
 s=s.replace('See [CHANGELOG.md](CHANGELOG.md) for all changes since 1.13.1','See [CHANGELOG.md](CHANGELOG.md) for all changes since 1.15')
 s=s.replace('An independent EXE rebuild was not repeated for 1.16.0.','The release was compiled from this checkout and the actual EXE passed focused checks.')
 s=s.replace('.\\.venv\\Scripts\\python.exe -B Tools/test_review_exe.py --mode standalone','.\\.venv\\Scripts\\python.exe -B Tools/test_auto_reserve.py --ui\n.\\.venv\\Scripts\\python.exe -B Tools/test_auto_reserve_exe.py')
 path.write_text(s,encoding='utf-8')
 for name in ('docs/AUTO-RESERVE.md','Source/AuthorTools/START-EN.md','Source/AuthorTools/AUTHORING-RU.md'):
  path=ROOT/name;s=path.read_text(encoding='utf-8').replace('1.16.0-dev',VERSION).replace('Development build 1.16','1.16 Beta').replace('--development --mode','--mode').replace('audit_repository.py --development','audit_repository.py')
  s=s.replace('The --development flag creates a separate actual source snapshot in Build/Logs.\nIt does not relabel the old1.15 release hashes as a new certified executable.','The released source hashes are recorded in release-provenance.json. Build/Logs\nretains the actual source snapshot for each compilation. The optional --development\nflag is only for modified, unreleased sources; old release tags remain unchanged.')
  path.write_text(s,encoding='utf-8')
 path=ROOT/'AGENTS.md';path.write_text(path.read_text().replace('1.15.0-beta','1.16.0-beta'))
 print('Prepared 1.16 beta identity, documentation and input hashes; artifact hashes pending compilation.')
else:
 build=read(ROOT/'Build/latest-standalone.json');export=read(ROOT/'Build/latest-auto-reserve-export.json')
 tests={n:read(ROOT/'Build'/('latest-'+n+'.json'))for n in ('auto-reserve-test','auto-reserve-native','auto-reserve-exe')}
 assert build['version']==export['version']==provenance['version']==VERSION
 assert all(t['result']=='PASS'for t in tests.values())
 assert build['source_sha256']==provenance['source_sha256']
 assert export['exe_sha256']==build['sha256']==tests['auto-reserve-exe']['exe_sha256']
 archive=Path(export['zip']);exe=Path(export['folder'])/'CurrencyStudio.exe'
 assert sha(archive)==export['zip_sha256']and sha(exe)==export['exe_sha256']
 provenance.update(release_archive_bytes=archive.stat().st_size,release_exe_bytes=exe.stat().st_size,
                   release_archive_sha256=sha(archive),release_exe_sha256=sha(exe),app_exe_sha256=sha(exe))
 write(ROOT/'release-provenance.json',provenance)
 old=(history/'NEXUS_REVIEW.md').read_text(encoding='utf-8')
 tail=old[old.index('## Application behavior'):]
 tail=tail.replace('builder.py, frame_assets.py, story_assets.py, zip_import.py','builder.py, pile_assets.py, pile_budget.py, frame_assets.py, story_assets.py, zip_import.py')
 nexus=f'''# Nexus Mods source review — {VERSION}

Creator: **Crazy Metal with Codex/GPT**.

- Exact source: https://github.com/ekibanu4/CCL_CURRENCY_Studio/tree/v{VERSION}
- Build instructions: [README.md](README.md).
- Changes since 1.15: [RELEASE_NOTES.md](RELEASE_NOTES.md).
- Archive: `{archive.name}` ({archive.stat().st_size:,} bytes).
- ZIP SHA-256: `{sha(archive)}`.
- EXE SHA-256: `{sha(exe)}`.
- Application: {len(provenance['source_sha256'])} readable Python modules, compiled with Nuitka.
- Runtime: 13 Lua files, Framework 0.9.0-alpha; unchanged from 1.15.

## Changes for this review

Build-time native reserve selection (1-64) and a Build-page benchmark reference.
The 64 variants are ordinary non-executable Unreal resource files, hash-bound in
release-provenance.json. No additional runtime Lua processing or external mod
dependency is introduced. Original pile emitter structure is retained.

## Distribution and build

One actual top-level CurrencyStudio.exe, adjacent DLLs, Documents and support
files in CashStudioData/App. No launcher, startup extraction, appended EXE payload
or nested core ZIP. The outer ZIP is a transport archive.

```powershell
py -3.12 -m venv .venv
.\\.venv\\Scripts\\python.exe -m pip install -r requirements-build.txt
# Build/provide repak and retoc in ThirdParty/bin as described in README.md.
.\\.venv\\Scripts\\python.exe -B Tools/prepare_resources.py --tools-dir ThirdParty/bin
.\\.venv\\Scripts\\python.exe -B Tools/test_review_source.py
.\\.venv\\Scripts\\python.exe -B Tools/test_auto_reserve.py --ui
.\\.venv\\Scripts\\python.exe -B Tools/build.py --tools-dir ThirdParty/bin --mode standalone
.\\.venv\\Scripts\\python.exe -B Tools/test_auto_reserve_exe.py
```

Output: Build/standalone/CurrencyStudio/CurrencyStudio.exe and its complete folder.
The readable Nuitka layout patch changes only the build virtual environment;
logs/backups remain in ignored Build. Whole-EXE byte equality across independent
compiler environments is not promised.

'''
 (ROOT/'NEXUS_REVIEW.md').write_text(nexus+tail,encoding='utf-8')
 summary=dict(version=VERSION,validation_date='2026-12-03',previous_public_release='v1.15.0-beta',
  distribution_mode='standalone',release_archive_sha256=sha(archive),release_exe_sha256=sha(exe),
  source_modules=len(provenance['source_sha256']),runtime_files=13,release_source_hashes_match=True,
  exact_reserves=True,import_expansion=True,maximum=64,compiled_external_python_blocked=True,
  source_resources_hidden=True,bundled_variants=64,compiled_reserves=[8,12,8],
  native_validation_reused_from_same_runtime=True,native_reserve=12,native_bills=1536,
  native_added_renderers=[36,24,12],native_exit_code=0,game_Lua_unchanged_from_115=True,
  full_automated_game_suite=False,benchmark_piles=16,benchmark_bills_per_pile=30000,
  benchmark_runs=12,antivirus_certification=False,whole_exe_byte_reproducibility_claimed=False)
 write(ROOT/'validation-summary.json',summary)
 write(ROOT/'ui-validation-summary.json',dict(version=VERSION,validation_date='2026-12-03',checks=tests['auto-reserve-test']['ui'],source_sha256=provenance['source_sha256']))
 # Remove the local screenshot path from the public summary.
 ui=read(ROOT/'ui-validation-summary.json');ui['checks'].pop('screenshot',None);write(ROOT/'ui-validation-summary.json',ui)
 (ROOT/'VALIDATION.md').write_text('''# Validation — Currency Studio 1.16.0 Beta

The published EXE was compiled from this checkout and checked directly. Source
and input hashes are recorded in release-provenance.json. The exact input files
for all 64 reserves were verified before compiling and inside the distribution.

Focused source/UI checks passed: exact 8, expansion 12, exclusion 3, expansion 7,
merged ZIPs, normal/collectible shared slots, native art, boundaries 1/64 and
rejection 65, damaged inputs preserving a prior build, 1.15 collectible/story
regressions, live reserve/FPS updates and small-window scrolling.

The actual standalone EXE built 8/12/native-8 packages with external Python
blocked and source Template/PileTemplate folders hidden, restored in finally.
All 64 bundled variants, portable temporary files, one GUI process, clean GUI
exit and zero EXE overlay bytes passed. ZIP CRC and all included hashes passed.

Earlier focused native evidence for these unchanged runtime and native inputs
confirmed 12 denominations, 36/24/12 added bill/pack/dryer renderers, 96 material
bindings, 1,536 bill states and all twelve visual indices across 120 frames,
with exit code 0. It is reused evidence, not a newly run complete game suite.
The 12-run benchmark used 16 stationary 30k piles and eight active denominations;
see docs/RESERVE-BENCHMARK-RESULTS.md for its conditions and limitations.

No full automated game release suite was run. Existing unknown EUR 200 rejection,
dryer and XXL appearance reports are not newly certified resolved. Mixed-pile
artwork still selects by denomination, not rarity. No antivirus/Nexus approval
or whole-EXE byte reproducibility is claimed. Local diagnostics, failed attempts,
private paths, save files and build outputs are excluded from public sources.
''',encoding='utf-8')
 print('Finalized release provenance, Nexus review and path-free validation summaries.')
