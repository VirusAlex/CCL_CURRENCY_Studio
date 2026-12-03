"""Sequential private-game runs; reuse Test-Currency.ps1 with a saved fixture adapter.

Never installs into the real game. All script adaptations are retained before
execution. Run this from the standalone dev checkout, not the PR merge branch.
"""
import argparse
import ast
import ctypes
import hashlib
import json
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path

DEV = Path(__file__).resolve().parents[1]
p = argparse.ArgumentParser(description=__doc__)
p.add_argument('--project', required=True, type=Path)
p.add_argument('--prepared', required=True, type=Path)
p.add_argument('--slots', nargs='+', type=int, default=[8, 16, 64, 128, 256, 512])
p.add_argument('--rounds', type=int, default=2)
p.add_argument('--timeout', type=int, default=600)
p.add_argument('--pilot', action='store_true')
p.add_argument('--lua', required=True, type=Path)
a = p.parse_args()
root = a.project.resolve()
prepared = a.prepared.resolve()
plan = json.loads((prepared / 'prepared.json').read_text())
executions = prepared / 'Executions'
executions.mkdir(exist_ok=True)
shutil.copy2(__file__, executions / Path(__file__).name)
hardware_script = executions / 'hardware.ps1'
hardware_script.write_text("$ErrorActionPreference='Stop'\n[pscustomobject]@{CPU=(Get-CimInstance Win32_Processor | Select-Object -ExpandProperty Name);GPU=(Get-CimInstance Win32_VideoController | Select-Object -ExpandProperty Name);Memory=(Get-CimInstance Win32_OperatingSystem | Select-Object TotalVisibleMemorySize,FreePhysicalMemory);OS=[Environment]::OSVersion.VersionString} | ConvertTo-Json -Depth 4\n")
if not (executions / 'hardware.json').exists():
    hardware = subprocess.run(['pwsh', '-NoProfile', '-File', str(hardware_script)], capture_output=True)
    (executions / 'hardware.stdout.log').write_bytes(hardware.stdout)
    (executions / 'hardware.stderr.log').write_bytes(hardware.stderr)
    if hardware.returncode == 0:
        (executions / 'hardware.json').write_bytes(hardware.stdout)
for file in (DEV / 'Tools').glob('*reserve*py'):
    ast.parse(file.read_text(encoding='utf-8'))
syntax = executions / 'syntax.lua'
syntax.write_text('\n'.join('assert(loadfile(' + json.dumps(str(file).replace('\\', '/')) + '))'
    for file in (DEV / 'Tools').glob('pile-reserve-*.lua')))
syntax_result = subprocess.run([str(a.lua), str(syntax)], capture_output=True)
(executions / 'syntax.log').write_bytes(syntax_result.stdout + syntax_result.stderr)
assert syntax_result.returncode == 0, 'Benchmark Lua syntax failed'
tools = root / 'Tools'
history = root / 'Diagnostics/TestScripts/History' / (datetime.now().strftime('%Y%m%d-%H%M%S') + '-reserve-runner')
history.mkdir(parents=True)
for name in ('pile-reserve-probe.lua', 'pile-reserve-check.lua'):
    dest = tools / name
    if dest.exists():
        shutil.copy2(dest, history / name)
    shutil.copy2(DEV / 'Tools' / name, dest)
    shutil.copy2(DEV / 'Tools' / name, executions / name)
seed = tools / 'Test-Currency.ps1'
shutil.copy2(seed, history / seed.name)
code = seed.read_text(encoding='utf-8-sig')
assert code.startswith('param(')
code = code.replace('param(', 'param([string]$ReserveFixture,[string]$ReserveVisuals,[string]$ReserveConfig,', 1)
anchor = ' [IO.File]::WriteAllText($ini,'
assert code.count(anchor) == 1
stage = r'''
 if(-not $ReserveFixture -or -not $ReserveVisuals -or -not $ReserveConfig){throw 'Missing reserve benchmark fixture'}
 if($WithRuntime -or $WithTags -or $WithNewBanknotes -or $NewCurrencyReview){throw 'Standalone reserve fixture cannot mix runtime/foreign staging modes'}
 foreach($file in Get-ChildItem -LiteralPath "$install/Content/Paks/~mods" -File | Where-Object {$_.Name -match '^(CurrencyFramework|NewCurrency|NewBanknotes|NewDenoms).*\.(pak|utoc|ucas)$'}){
  if(-not $file.FullName.StartsWith($installPrefix,[StringComparison]::OrdinalIgnoreCase)){throw 'Unsafe benchmark namespace path'}
  if(-not $backups.ContainsKey($file.FullName)){$backups[$file.FullName]=[IO.File]::ReadAllBytes($file.FullName)}
  Remove-Item -LiteralPath $file.FullName -Force
 }
 $fixtureRuntime=Join-Path $ReserveFixture 'Binaries/Win64/ue4ss/Mods/CurrencyFramework'
 foreach($file in Get-ChildItem -LiteralPath "$fixtureRuntime/Scripts" -File){
  $name=if($file.Name -eq 'main.lua'){'CFMain.lua'}else{$file.Name}
  Copy-Item -LiteralPath $file.FullName -Destination "$mods/CurrencyProbe/Scripts/$name" -Force
 }
 Copy-Item -LiteralPath "$fixtureRuntime/CurrencyPacks" -Destination "$mods/CurrencyProbe" -Recurse -Force
 foreach($file in Get-ChildItem -LiteralPath "$ReserveFixture/Content/Paks/~mods" -File | Where-Object {$_.Name -notlike 'CurrencyFrameworkVisuals_*'}){
  $dest="$install/Content/Paks/~mods/$($file.Name)"
  if(-not $backups.ContainsKey($dest) -and -not $temporary.Contains($dest)){$temporary.Add($dest)}
  Copy-Item -LiteralPath $file.FullName -Destination $dest -Force
 }
 foreach($file in Get-ChildItem -LiteralPath $ReserveVisuals -Filter 'CurrencyFrameworkVisuals_*' -File){
  $dest="$install/Content/Paks/~mods/$($file.Name)"
  if(-not $backups.ContainsKey($dest) -and -not $temporary.Contains($dest)){$temporary.Add($dest)}
  Copy-Item -LiteralPath $file.FullName -Destination $dest -Force
 }
 Copy-Item -LiteralPath $ReserveConfig -Destination "$run/reserve-config.lua"
 Get-ChildItem -LiteralPath "$install/Content/Paks/~mods" -File | Select-Object Name,Length | ConvertTo-Json | Set-Content "$run/private-container-inventory.json"
'''
code = code.replace(anchor, stage + '\n' + anchor, 1)
code = code.replace("if($Probe -eq 'currency-t3-feed-probe.lua'){", "if($Probe -eq 'pile-reserve-probe.lua'){")
# Sixteen 30k piles exceed the older single-pile probe's 8GiB guard transiently.
# Large reserves also increase committed renderer memory. The host has 64GB RAM;
# retain a bounded 24GiB process limit for the 512-slot case, not an unlimited run.
code = code.replace('-gt 8GB', '-gt 24GB').replace('8 GB private memory', '24 GB private memory')
runner = tools / 'Test-ReserveBenchmark.ps1'
if runner.exists():
    shutil.copy2(runner, history / runner.name)
runner.write_text(code, encoding='utf-8-sig')
shutil.copy2(runner, executions / runner.name)

sys.path.insert(0, str(DEV / 'Source/AuthorTools/Studio'))
from currency_data import load_lua
sha = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
expected_runtime = {file.name: sha(file) for file in (DEV / 'Source/Scripts').glob('*.lua')}
expected_probe = {name: sha(DEV / 'Tools' / name) for name in ('pile-reserve-probe.lua', 'pile-reserve-check.lua')}
fixture_runtime = Path(plan['fixture']) / 'Binaries/Win64/ue4ss/Mods/CurrencyFramework/Scripts'
assert {file.name: sha(file) for file in fixture_runtime.glob('*.lua')} == expected_runtime
all_results = []
index_file = executions / ('pilot-index.json' if a.pilot else 'index.json')
if index_file.exists():
    all_results = json.loads(index_file.read_text())
completed = {(r['capacity'], r['repetition']) for r in all_results if r.get('exit_code') == 0}
order = [(slot, rep) for rep in range(1, a.rounds + 1)
         for slot in (a.slots if rep % 2 else list(reversed(a.slots)))]
if a.pilot:
    order = [(a.slots[0], 0)]
for capacity, repetition in order:
    if (capacity, repetition) in completed and not a.pilot:
        prior = next(row for row in all_results if row.get('exit_code') == 0 and row['capacity'] == capacity and row['repetition'] == repetition)
        assert prior.get('probe_sha256') == expected_probe, 'Probe changed; start a new series rather than mixing timings'
        continue
    label = f'{"pilot-" if a.pilot else ""}reserve-{capacity}-round-{repetition}'
    retained = executions / (datetime.now().strftime('%Y%m%d-%H%M%S') + '-' + label)
    retained.mkdir()
    config = retained / 'config.lua'
    variant = plan['variants'][str(capacity)]
    config.write_text('return {capacity=%d,bill_renderers=%d,repetition=%d}\n' % (
        capacity, variant['renderer_counts']['NS_MoneyPile'], repetition))
    command = ['pwsh', '-NoProfile', '-File', str(runner), '-ReserveFixture', plan['fixture'],
        '-ReserveVisuals', variant['folder'], '-ReserveConfig', str(config),
        '-QuestCheck', '-GracefulExit', '-NoNewBanknotes', '-Probe', 'pile-reserve-probe.lua',
        '-TimeoutSeconds', str(a.timeout)]
    (retained / 'command.json').write_text(json.dumps(command, indent=2))
    print('RESERVE_RUN_START ' + label, flush=True)
    started = datetime.now().timestamp()
    r = subprocess.run(command, capture_output=True)
    (retained / 'runner.stdout.log').write_bytes(r.stdout)
    (retained / 'runner.stderr.log').write_bytes(r.stderr)
    run = Path((root / 'Diagnostics/latest-runtime.txt').read_text(encoding='utf-8-sig').strip())
    entry = dict(capacity=capacity, repetition=repetition, run=str(run), runner_exit=r.returncode,
                 duration_seconds=datetime.now().timestamp() - started, runtime_sha256=expected_runtime,
                 probe_sha256=expected_probe)
    if r.returncode:
        entry['failed'] = True
        all_results.append(entry)
        index_file.write_text(json.dumps(all_results, indent=2))
        print('RESERVE_RUN_FAILED ' + json.dumps(entry), flush=True)
        raise RuntimeError(f'Private benchmark failed; inspect {run} and {retained}')
    exit_info = json.loads((run / 'process-exit.json').read_text(encoding='utf-8-sig'))
    assert exit_info['Clean'] and exit_info['ExitCode'] == 0
    text = (run / 'result.txt').read_text()
    assert f'RESERVE_BENCHMARK_PASS capacity={capacity} piles=16 totalBills=480000' in text
    for name, digest in expected_runtime.items():
        staged = run / 'Mods/CurrencyProbe/Scripts' / ('CFMain.lua' if name == 'main.lua' else name)
        assert sha(staged) == digest, 'Runtime differs from main baseline: ' + name
    entry.update(exit_code=0, measurements=load_lua((run / 'reserve-results.lua').read_text()))
    # Retain native CSV profiler files as supplemental render/game/GPU evidence.
    profile = root / 'Diagnostics/RuntimeProfile/Saved'
    csvfiles = [file for file in profile.rglob('*.csv') if file.stat().st_mtime >= started]
    if csvfiles:
        dest = run / 'NativeCSV'
        dest.mkdir(exist_ok=True)
        for file in csvfiles:
            shutil.copy2(file, dest / file.name)
        entry['native_csv'] = [str(file) for file in dest.iterdir()]
    all_results.append(entry)
    index_file.write_text(json.dumps(all_results, indent=2))
    row = entry['measurements']['visible']
    print(f'RESERV_RUN_PASS {label} fps={row["fps"]:.2f} mean_ms={row["mean_ms"]:.3f} p95_ms={row["p95_ms"]:.3f}', flush=True)
print(index_file)
