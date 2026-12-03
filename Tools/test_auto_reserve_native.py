"""Reuse the established isolated runner; never writes into the actual game."""
import argparse,json,shutil,subprocess
from datetime import datetime
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
p=argparse.ArgumentParser();p.add_argument('--project',required=True,type=Path);a=p.parse_args()
project=a.project.resolve()
fixture=json.loads((ROOT/'Build/latest-auto-reserve-test.json').read_text())['cases']['Expanded-Twelve']
run=ROOT/'Build/Tests'/(datetime.now().strftime('%Y%m%d-%H%M%S')+'-native-auto-reserve');run.mkdir(parents=True)
shutil.copy2(__file__,run/Path(__file__).name)
for name in('automatic-reserve-probe.lua','automatic-reserve-check.lua'):
 target=project/'Tools'/name
 if target.exists():shutil.copy2(target,run/('previous-'+name))
 shutil.copy2(ROOT/'Tools'/name,target)
 shutil.copy2(ROOT/'Tools'/name,run/name)
config=run/'config.lua';config.write_text('return {capacity=12,bill_renderers=36,repetition=0}\n')
runner=project/'Tools/Test-ReserveBenchmark.ps1'
assert runner.is_file(),'Prepare the retained private reserve runner first; see RESERVE-BENCHMARK.md'
command=['pwsh','-NoProfile','-File',str(runner),'-ReserveFixture',fixture['folder'],'-ReserveVisuals',str(Path(fixture['folder'])/'Content/Paks/~mods'),'-ReserveConfig',str(config),'-QuestCheck','-GracefulExit','-NoNewBanknotes','-Probe','automatic-reserve-probe.lua','-TimeoutSeconds','150']
(run/'command.json').write_text(json.dumps(command,indent=2))
r=subprocess.run(command,capture_output=True);(run/'stdout.log').write_bytes(r.stdout);(run/'stderr.log').write_bytes(r.stderr)
runtime=Path((project/'Diagnostics/latest-runtime.txt').read_text(encoding='utf-8-sig').strip())
if r.returncode:raise RuntimeError('Private native check failed; retained '+str(runtime)+' / '+str(run))
text=(runtime/'result.txt').read_text();assert 'AUTO_RESERVE_NATIVE_PASS capacity=12 denominations=12 atomic=1536 frames=120'in text
exit_info=json.loads((runtime/'process-exit.json').read_text(encoding='utf-8-sig'));assert exit_info['Clean']and exit_info['ExitCode']==0
assert not(runtime/'cleanup-pending.txt').exists()
result=dict(result='PASS',run=str(runtime),evidence=str(run),capacity=12,all_modes=True,bills=1536,exit_code=0,real_game_modified=False)
(run/'result.json').write_text(json.dumps(result,indent=2));(ROOT/'Build/latest-auto-reserve-native.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
