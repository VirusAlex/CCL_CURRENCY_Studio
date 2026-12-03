"""Prepare isolated renderer-reserve experiments from the existing native baker.

The production runtime and assets remain untouched. Requires the local modding
project's existing Tools/build-pile-bridge.py and retained extraction inputs.
"""
import argparse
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
p.add_argument('--base-core', required=True, type=Path)
p.add_argument('--slots', nargs='+', type=int, default=[8, 16, 64, 128, 256, 512])
p.add_argument('--output', type=Path)
a = p.parse_args()
root = a.project.resolve()
run = (a.output or root / 'Diagnostics/ReserveBenchmark' / datetime.now().strftime('%Y%m%d-%H%M%S')).resolve()
run.mkdir(parents=True, exist_ok=True)
shutil.copy2(__file__, run / Path(__file__).name)
sha = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
template = DEV / 'Source/AuthorTools/Studio/Template/CurrencyFramework-Core'
if not template.exists():
    shutil.copytree(a.base_core.resolve(), template)
bins = DEV / 'Source/AuthorTools/Bin'
bins.mkdir(exist_ok=True)
for name in ('repak.exe', 'retoc.exe'):
    shutil.copy2(root / 'Tools/Bin' / name, bins / name)
sys.path.insert(0, str(DEV / 'Source/AuthorTools/Studio'))
import builder
from PIL import Image, ImageDraw, ImageFont

art = run / 'Artwork'
art.mkdir(exist_ok=True)
colors = ['#ae492b', '#398664', '#366eac', '#9266bb', '#cba339', '#388d9a', '#b64577', '#65705f']
notes = []
for value, color in zip([1, 2, 5, 10, 20, 50, 100, 200], colors):
    files = {}
    for side in ('front', 'back', 'uv_front', 'uv_back'):
        im = Image.new('RGB', (1008, 430), color if not side.startswith('uv') else '#05050a')
        draw = ImageDraw.Draw(im)
        draw.rectangle((12, 12, 995, 417), outline='#eeeecc', width=8)
        draw.text((65, 90), f'RESERVE TEST  {value}\n{side.upper()}',
                  font=ImageFont.load_default(size=64), fill=color if side.startswith('uv') else '#ffffff')
        file = art / f'{value}-{side}.png'
        im.save(file)
        files[side] = str(file)
    notes.append(dict(value=value, no_uv=False, **files))
project = {'schema_version': 1, 'currencies': [dict(id='ReserveBenchmark', code='RBT',
    name='Renderer reserve benchmark', symbol='R', usd_rate=1, notes=notes)]}
(run / 'project.json').write_text(json.dumps(project, indent=2))
fixture = builder.build(project, template, run / 'Fixture', 'Reserve-Fixture')
assert fixture['slots'] == 8
(run / 'fixture.json').write_text(json.dumps(fixture, indent=2))

seed = root / 'Tools/build-pile-bridge.py'
shutil.copy2(seed, run / 'build-pile-bridge-original.py')
code = seed.read_text(encoding='utf-8-sig')
report = {'dev_base': '23a5778415d76f3bfa46708c7c8099abd5fbb64a',
          'fixture': fixture['folder'], 'denominations': 8, 'piles': 16,
          'bills_per_pile': 30000, 'baker_sha256': sha(seed), 'variants': {}}
for slots in a.slots:
    if str(slots) in report['variants']:
        continue
    out = run / f'Reserve-{slots}'
    out.mkdir(exist_ok=True)
    script = code.replace('ROOT=Path(__file__).resolve().parents[1];GAME=ROOT.parents[1]',
                          f'ROOT=Path({str(root)!r});GAME=ROOT.parents[1]')
    assert 'SLOTS=64' in script and "out=ROOT/'Build/PileBridge'" in script
    script = script.replace('SLOTS=64', f'SLOTS={slots}', 1)
    script = script.replace("out=ROOT/'Build/PileBridge'", f'out=Path({str(out)!r})', 1)
    script = script.replace("stamp=datetime.now().strftime('%Y%m%d-%H%M%S')", "stamp=datetime.now().strftime('%Y%m%d-%H%M%S')+'-reserve-'+str(SLOTS)", 1)
    script = script.replace("(ROOT/'Diagnostics/latest-pile-bridge-build.json')", "(out/'result.json')")
    saved = out / 'bake.py'
    saved.write_text(script, encoding='utf-8')
    r = subprocess.run([sys.executable, '-B', '-X', 'utf8', str(saved)], capture_output=True)
    (out / 'bake.stdout.log').write_bytes(r.stdout)
    (out / 'bake.stderr.log').write_bytes(r.stderr)
    if r.returncode:
        raise RuntimeError(f'Reserve {slots} failed; retained logs in {out}')
    proof = json.loads((out / 'result.json').read_text())
    assert proof['capacity'] == slots
    report['variants'][str(slots)] = dict(folder=str(out / 'Package'),
        containers=proof['containers'], renderer_counts={s['system']: len(s['renderers']) for s in proof['systems']})
    (run / 'prepared.json').write_text(json.dumps(report, indent=2))
    print(f'RESERVE_PREPARED slots={slots} renderers={report["variants"][str(slots)]["renderer_counts"]}', flush=True)
(root / 'Diagnostics/latest-reserve-benchmark.txt').write_text(str(run))
print(run)
