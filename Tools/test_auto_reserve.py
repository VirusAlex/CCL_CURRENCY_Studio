"""Focused source/package/UI checks for exact automatic reserve selection."""
import argparse
import ast
import copy
import hashlib
import json
import shutil
import sys
import time
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'Source/AuthorTools/Studio'
sys.path.insert(0, str(SOURCE))
p = argparse.ArgumentParser(description=__doc__)
p.add_argument('--ui', action='store_true')
a = p.parse_args()
run = ROOT / 'Build/Tests' / (datetime.now().strftime('%Y%m%d-%H%M%S-%f') + '-auto-reserve')
run.mkdir(parents=True)
shutil.copy2(__file__, run / Path(__file__).name)
for file in list(SOURCE.glob('*.py')) + list((ROOT / 'Tools').glob('*.py')):
    ast.parse(file.read_text(encoding='utf-8'), filename=str(file))
import builder, banknotes, pile_assets, pile_budget, package_io, zip_import
from build_tools import core_template
from currency_data import DataError
from PIL import Image
sha = lambda file: hashlib.sha256(file.read_bytes()).hexdigest()
normal = run / 'normal.png'
uv = run / 'uv.png'
Image.new('RGB', (1008, 430), '#298f98').save(normal)
Image.new('RGB', (1008, 430), '#16ce86').save(uv)
def note(value, rare=False):
    return dict(value=value, front=str(normal), back=str(normal), no_uv=True, collectible=rare)
def currency(code, values):
    return dict(id=code+'Fixture', code=code, name=code+' fixture', symbol=code, usd_rate=1,
                notes=[note(value) for value in values])
def project(*currencies):
    return dict(schema_version=1, currencies=list(currencies))
core = core_template()
base = builder.base_info(core)
records = {}
def build(label, data, source=core, slots=None):
    result = builder.build(data, source, run / 'Output', label)
    info = builder.base_info(result['folder'])
    expected = slots if slots is not None else result['slots']
    assert info['pile_capacity'] == expected == result['pile_capacity']
    assert info['pile_capacity_limit'] == 64 and info['pile_reserve_mode'] == 'automatic'
    proof = json.loads((Path(result['history']) / 'PileAssets/reserve.json').read_text())
    assert proof['capacity'] == expected and proof['renderer_counts'] == dict(Bill=3*expected, Pack=2*expected, Dryer=expected)
    for row in pile_assets.library()['variants'][str(expected)]['files']:
        assert sha(Path(result['history']) / 'PileAssets/Assets' / row['path']) == row['sha256']
    with package_io.open_package(result['folder']) as content:
        assert content.testzip() is None
        assert not any('/PileTemplate/' in name or '/PileAssets/' in name for name in content.namelist())
    records[label] = result
    return result

eight = project(currency('AUT', range(1, 9)))
first = build('Eight', eight, slots=8)
expanded = project(currency('EXT', range(1, 5)))
second = build('Expanded-Twelve', expanded, first['folder'], 12)
info = builder.base_info(second['folder'])
selection = {pack['id']: dict(enabled=pack['code']=='AUT',
    denominations=[banknotes.key(d) for d in pack['denominations'][:3]]) for pack in info['packs']}
shrink = project()
shrink['base_selection'] = selection
small = build('Shrunk-Three', shrink, second['folder'], 3)
build('Expand-Small-Base', project(currency('NEW', range(1, 5))), small['folder'], 7)

rare = currency('RAR', [10, 20])
rare['notes'].insert(1, note(10, True))
build('Shared-Collectible-Slot', project(rare), slots=2)
disabled = project(currency('DIS', [1, 2, 3]))
disabled['currencies'][0]['notes'][1]['enabled'] = False
build('Disabled-Note', disabled, slots=2)
build('One', project(currency('ONE', [1])), slots=1)
build('Maximum', project(currency('MAX', range(1, 65))), slots=64)
try:
    builder.validate_project(project(currency('BAD', range(1, 66))), base)
except DataError:
    pass
else:
    raise AssertionError('65 slots were accepted')

extra = build('Import-Four', expanded, slots=4)
merged = zip_import.merge(first['zip'], [extra['zip']], run / 'Imports')
build('Merged-Twelve', project(), merged['zip'], 12)
original_library = pile_assets.LIBRARY
original_output_hash = package_io.fingerprint(first['folder'])
damaged = run / 'DamagedLibrary'
shutil.copytree(original_library / '08', damaged / '08')
spoiled = next((damaged / '08').rglob('*.uasset'))
spoiled.write_bytes(spoiled.read_bytes()+b'damaged')
try:
    pile_assets.LIBRARY = damaged
    try:
        builder.build(eight, core, run / 'Output', 'Eight')
    except DataError:
        pass
    else:
        raise AssertionError('Damaged renderer resource was accepted')
finally:
    pile_assets.LIBRARY = original_library
assert package_io.fingerprint(first['folder']) == original_output_hash, 'Failed rebuild replaced a good package'
import native_review_fixture
native = native_review_fixture.project(normal, uv)
native_result = build('Native-Artwork', native, slots=8)
native_review_fixture.verify(native_result['folder'])
import test_review_collectibles
preserved = test_review_collectibles.verify(core, run)
assert pile_budget.estimate(65) is None and pile_budget.estimate(0) is None
assert pile_budget.estimate(3)['below_measured_range']
assert abs(pile_budget.estimate(24)['fps'] - 83.31) < .1
assert all(pile_budget.estimate(n)['fps'] >= pile_budget.estimate(n+1)['fps'] for n in range(1,64))
assert 'maximum 64' in pile_budget.preview(65)[0]
provenance = json.loads((ROOT / 'release-provenance.json').read_text())
for name, digest in provenance['runtime_sha256'].items():
    assert sha(ROOT / name) == digest, 'Game Lua runtime must match the release provenance'

ui = {}
if a.ui:
    import CurrencyStudio
    CurrencyStudio.workspace = lambda: run / 'UIWorkspace'
    app = CurrencyStudio.Studio()
    try:
        app.base = base
        app.base_path.set(str(core))
        app.currencies = copy.deepcopy(eight['currencies'])
        app.current = None
        app.refresh_composition()
        app.tabs.select(app.build_tab)
        app.geometry('1360x940+20+20')
        app.update()
        time.sleep(.3)
        app.update()
        assert '8 / 64' in app.reserve_title.get()
        assert '113' in app.reserve_reference.get()
        app.currencies[0]['notes'][0]['enabled'] = False
        app.refresh_composition()
        assert '7 / 64' in app.reserve_title.get() and 'No direct measurement' in app.reserve_reference.get()
        app.currencies = copy.deepcopy(project(currency('UIX', range(1,25)))['currencies'])
        app.refresh_list()
        app.refresh_composition()
        assert '24 / 64' in app.reserve_title.get() and '83' in app.reserve_reference.get()
        app.update()
        from PIL import ImageGrab
        box = (app.winfo_rootx(), app.winfo_rooty(), app.winfo_rootx()+app.winfo_width(), app.winfo_rooty()+app.winfo_height())
        ImageGrab.grab(bbox=box).save(run / 'Build-Page.png')
        app.geometry('1080x760+20+20')
        app.update()
        app.build_canvas.yview_moveto(1)
        app.update()
        assert app.build_canvas.yview()[1] > .99
        ui = dict(dynamic_count=True, checkbox_updates=True, reference_model=True, small_window_scroll=True,
                  screenshot=str(run / 'Build-Page.png'))
    finally:
        app.destroy()

for name, data, source in (('Eight', eight, core), ('Expanded-Twelve', expanded, first['folder']), ('Native-Artwork', native, core)):
    data = copy.deepcopy(data)
    data['base_zip'] = str(source)
    file = run / (name + '.json')
    file.write_text(json.dumps(data, indent=2))
    records[name]['project'] = str(file)
report = dict(result='PASS', run=str(run), cases=records, ui=ui, exact_reserve=True,
              small_base_expands=True, merged_imports=True, maximum=64, runtime_matches_provenance=True,
              preserved_115=preserved)
(run / 'result.json').write_text(json.dumps(report, indent=2))
(ROOT / 'Build/latest-auto-reserve-test.json').write_text(json.dumps(report, indent=2))
print(json.dumps({k:v for k,v in report.items() if k!='cases'}, indent=2))
