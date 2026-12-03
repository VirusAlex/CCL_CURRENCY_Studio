"""Aggregate retained reserve tests, verify controls and export reusable evidence."""
import argparse
import csv
import hashlib
import json
import statistics
from pathlib import Path

DEV = Path(__file__).resolve().parents[1]
p = argparse.ArgumentParser(description=__doc__)
p.add_argument('--prepared', required=True, type=Path)
p.add_argument('--partial', action='store_true')
a = p.parse_args()
root = a.prepared.resolve()
plan = json.loads((root / 'prepared.json').read_text())
executions = json.loads((root / 'Executions/index.json').read_text())
rows = [row for row in executions if row.get('exit_code') == 0]
sha = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
assets = root / 'Reserve-64/Assets/CashCleanerSimulator/Content/Art/FX'
baseline = DEV / 'Resources/Visuals/CashCleanerSimulator/Content/Art/FX'
matched = {file.name: sha(file) == sha(baseline / file.name) for file in assets.iterdir() if file.is_file()}
assert len(matched) == 6 and all(matched.values()), 'Reserve64 must equal released assets byte-for-byte'
groups = {}
for row in rows:
    cfg = row['measurements']['config']
    assert cfg['piles'] == 16 and cfg['bills_per_pile'] == 30000 and cfg['denominations'] == 8
    run = Path(row['run'])
    assert not (run / 'cleanup-pending.txt').exists(), 'Private installation restore incomplete'
    log = (run / 'result.txt').read_text()
    assert log.count('RESERVE_PILE_VALID') == 32, 'All 16 piles must pass before and after measurement'
    expected_renderers = plan['variants'][str(row['capacity'])]['renderer_counts']['NS_MoneyPile']
    assert cfg['reserved_bill_renderers'] == expected_renderers
    memories = list(csv.reader((run / 'memory.csv').read_text().splitlines()))
    row['max_private_bytes'] = max(int(item[2]) for item in memories if item)
    row['max_working_set_bytes'] = max(int(item[1]) for item in memories if item)
    for phase in ('baseline', 'visible', 'hidden'):
        samples = [float(item['wall_ms']) for item in csv.DictReader((run / f'{phase}-frames.csv').open())]
        assert len(samples) == row['measurements'][phase]['frames']
        assert abs(statistics.mean(samples) - row['measurements'][phase]['mean_ms']) < .001
    groups.setdefault(row['capacity'], []).append(row)
if not a.partial:
    assert set(groups) == {8, 16, 64, 128, 256, 512}
    assert all({row['repetition'] for row in group} == {1, 2} for group in groups.values())
summary = []
for capacity, group in sorted(groups.items()):
    pooled = {}
    for phase in ('baseline', 'visible', 'hidden'):
        frames = []
        for row in group:
            frames += [float(item['wall_ms']) for item in csv.DictReader((Path(row['run']) / f'{phase}-frames.csv').open())]
        frames.sort()
        pooled[phase] = dict(frames=len(frames), mean_ms=statistics.mean(frames),
            median_ms=frames[(len(frames)-1)//2], p95_ms=frames[min(len(frames)-1, int(len(frames)*.95))],
            p99_ms=frames[min(len(frames)-1, int(len(frames)*.99))], max_ms=max(frames),
            fps=1000/statistics.mean(frames))
    summary.append(dict(capacity=capacity, runs=len(group), phases=pooled,
        visible_fps_runs=[row['measurements']['visible']['fps'] for row in group],
        visible_p95_runs=[row['measurements']['visible']['p95_ms'] for row in group],
        max_private_gib=max(row['max_private_bytes'] for row in group)/1024**3,
        renderer_counts=plan['variants'][str(capacity)]['renderer_counts']))
report = dict(complete=not a.partial, baseline_asset_match=matched, summary=summary,
              method=dict(denominations=8, piles=16, bills_per_pile=30000, total_bills=480000,
              visible_seconds=20, baseline_seconds=8, hidden_seconds=8,
              visible_warmup_seconds=15, resolution='1280x720', rhi='d3d11',
              cap_and_vsync=False, order='ascending first round, descending second round',
              timing='native GetRealTimeSeconds sampled each game frame; no GPU breakdown assumed',
              pilot_included=False), runs=rows)
(root / 'summary.json').write_text(json.dumps(report, indent=2))
lines = ['# Standalone renderer reserve benchmark', '',
    '16 native piles × 30,000 bills; eight generated denominations, 3,750 of each per pile.',
    'All runs use the unchanged main 1.15 runtime, DX11, 1280×720, uncapped, VSync off.',
    'Only the baked renderer reserve changes. Reserve64 assets match the released assets byte-for-byte.', '',
    '| Reserve | Runs | Visible FPS | FPS by run | Mean ms | p95 ms | p99 ms | Baseline FPS | Hidden FPS | Peak private GiB |',
    '|---:|---:|---:|:---|---:|---:|---:|---:|---:|---:|']
for row in summary:
    v = row['phases']['visible']
    fpsruns = ', '.join(f'{v:.1f}' for v in row['visible_fps_runs'])
    lines.append(f'| {row["capacity"]} | {row["runs"]} | {v["fps"]:.1f} | {fpsruns} | {v["mean_ms"]:.3f} | {v["p95_ms"]:.3f} | {v["p99_ms"]:.3f} | {row["phases"]["baseline"]["fps"]:.1f} | {row["phases"]["hidden"]["fps"]:.1f} | {row["max_private_gib"]:.2f} |')
lines += ['', 'Warmup and generation are excluded from the sample. Hidden means Niagara component visibility is off; it does not establish that all simulation work stops.',
    'Frame times are end-to-end game-frame wall intervals, not isolated GPU or renderer timings. Two repetitions expose run-to-run variation but are not a broad hardware study.',
    'This tests stationary rendered piles, not T3 feeding or all possible money mixtures. All 480,000 states and all eight rendered denomination indices are validated before and after visible sampling.',
    'Initial pilots are excluded. Native CSV profiler outputs, when available, are supplemental; their absence does not turn wall-frame timing into GPU timing.', '',
    '## Retained runs', '']
for row in rows:
    lines.append(f'- Reserve {row["capacity"]}, round {row["repetition"]}: `{Path(row["run"]).name}`; clean exit 0.')
(root / 'RESULTS.md').write_text('\n'.join(lines) + '\n', encoding='utf-8')
print('\n'.join(lines[:15]))
