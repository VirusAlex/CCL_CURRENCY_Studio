"""Create exact 1..64 reserve inputs with the previously verified native baker.

This authoring-time preparation uses the local modding project and Asset tool.
Currency Studio itself only copies these checked inputs and invokes retoc.
"""
import argparse
import hashlib
import json
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
p = argparse.ArgumentParser(description=__doc__)
p.add_argument('--project', required=True, type=Path)
p.add_argument('--reuse-benchmark', type=Path)
a = p.parse_args()
project = a.project.resolve()
run = ROOT / 'Build/PileTemplateBake' / datetime.now().strftime('%Y%m%d-%H%M%S')
run.mkdir(parents=True)
shutil.copy2(__file__, run / Path(__file__).name)
seed = project / 'Tools/build-pile-bridge.py'
shutil.copy2(seed, run / seed.name)
sha = lambda file: hashlib.sha256(file.read_bytes()).hexdigest()
code = seed.read_text(encoding='utf-8-sig')
library = ROOT / 'Source/AuthorTools/Studio/PileTemplate'
if library.exists():
    shutil.copytree(library, run / 'previous-library')
library.mkdir(parents=True, exist_ok=True)
manifest = dict(schema_version=1, maximum=64, reserve_mode='exact-at-build',
                seed_baker_sha256=sha(seed), variants={})
virtual = Path('CashCleanerSimulator/Content/Art/FX')
for capacity in range(1, 65):
    reused = a.reuse_benchmark and a.reuse_benchmark.resolve() / f'Reserve-{capacity}/Assets'
    if reused and reused.is_dir():
        assets = reused
    else:
        out = run / f'{capacity:02}'
        out.mkdir()
        script = code.replace('ROOT=Path(__file__).resolve().parents[1];GAME=ROOT.parents[1]',
                              f'ROOT=Path({str(project)!r});GAME=ROOT.parents[1]')
        assert 'SLOTS=64' in script and "out=ROOT/'Build/PileBridge'" in script
        script = script.replace('SLOTS=64', f'SLOTS={capacity}', 1)
        script = script.replace("out=ROOT/'Build/PileBridge'", f'out=Path({str(out)!r})', 1)
        script = script.replace("stamp=datetime.now().strftime('%Y%m%d-%H%M%S')", "stamp=datetime.now().strftime('%Y%m%d-%H%M%S-%f')+'-exact-'+str(SLOTS)", 1)
        # Only cooked legacy inputs are needed here; Studio does the IoStore build.
        script = script[:script.index("package=out/'Package/CurrencyFrameworkVisuals_1000_P.utoc'")]
        script += "\n(out/'bake-report.json').write_text(json.dumps(reports,indent=2))\n"
        saved = out / 'bake.py'
        saved.write_text(script, encoding='utf-8')
        r = subprocess.run([sys.executable, '-B', '-X', 'utf8', str(saved)], capture_output=True)
        (out / 'stdout.log').write_bytes(r.stdout)
        (out / 'stderr.log').write_bytes(r.stderr)
        if r.returncode:
            raise RuntimeError(f'Capacity {capacity} failed; retained {out}')
        proof = json.loads((out / 'bake-report.json').read_text())
        assert [len(s['renderers']) for s in proof] == [3*capacity, 2*capacity, capacity]
        assets = out / 'Assets'
    destination = library / f'{capacity:02}'
    destination.mkdir(exist_ok=True)
    files = []
    for file in sorted((assets / virtual).iterdir()):
        if file.suffix not in ('.uasset', '.uexp'):
            continue
        relative = virtual / file.name
        target = destination / file.name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(file, target)
        if capacity == 64:
            assert sha(target) == sha(ROOT / 'Resources/Visuals' / relative), file.name
        files.append(dict(path=relative.as_posix(), bytes=file.stat().st_size, sha256=sha(file)))
    assert len(files) == 6
    manifest['variants'][str(capacity)] = dict(files=files, renderer_counts=dict(Bill=3*capacity, Pack=2*capacity, Dryer=capacity))
    (run / 'progress.json').write_text(json.dumps(manifest, indent=2))
    if capacity % 8 == 0:
        print(f'EXACT_PILE_TEMPLATES {capacity}/64', flush=True)
(library / 'reserves.json').write_text(json.dumps(manifest, indent=2) + '\n')
(run / 'result.json').write_text(json.dumps(dict(result='PASS', variants=64,
    bytes=sum(row['bytes'] for variant in manifest['variants'].values() for row in variant['files'])), indent=2))
print(run)
