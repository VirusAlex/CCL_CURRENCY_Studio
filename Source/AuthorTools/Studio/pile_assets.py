"""Build exactly-sized native pile resources; never runs inside the game."""
import hashlib
import json
import shutil
import subprocess
from functools import lru_cache
from pathlib import Path, PurePosixPath
from currency_data import DataError
from studio_version import PILE_CAPACITY

PREFIX = 'CurrencyFrameworkVisuals_1000_P'
LIBRARY = Path(__file__).resolve().parent / 'PileTemplate'

@lru_cache(maxsize=1)
def library():
    try:
        data = json.loads((LIBRARY / 'reserves.json').read_text(encoding='utf-8'))
        if data.get('schema_version') != 1 or data.get('maximum') != PILE_CAPACITY:
            raise ValueError('Unsupported reserve library')
        if set(data['variants']) != {str(n) for n in range(1, PILE_CAPACITY+1)}:
            raise ValueError('Incomplete reserve library')
        return data
    except (OSError, ValueError, KeyError) as e:
        raise DataError('Pile renderer resources are missing or damaged. Extract the complete Currency Studio folder.') from e

def build(capacity, work, retoc, progress=lambda text: None):
    if type(capacity) is not int or not 1 <= capacity <= PILE_CAPACITY:
        raise DataError('The pile reserve must be between 1 and 64 denominations.')
    source = LIBRARY / f'{capacity:02}'
    definition = library()['variants'][str(capacity)]
    work = Path(work)
    assets = work / 'Assets'
    assets.mkdir(parents=True)
    if len(definition['files']) != 6:
        raise DataError('Invalid pile renderer resource list')
    expected = {f'CashCleanerSimulator/Content/Art/FX/{name}{suffix}'
                for name in ('NS_MoneyPile', 'NS_MoneyPacksPile', 'NS_MoneyDryer')
                for suffix in ('.uasset', '.uexp')}
    if {row['path'] for row in definition['files']} != expected:
        raise DataError('Invalid pile renderer resource paths')
    for row in definition['files']:
        relative = PurePosixPath(row['path'])
        if relative.is_absolute() or '..' in relative.parts or relative.suffix not in ('.uasset', '.uexp'):
            raise DataError('Unsafe pile renderer resource path')
        # Keep app data paths short on Windows; path describes the game's
        # virtual destination, while each reserve stores six flat input files.
        file = source / relative.name
        if not file.is_file() or hashlib.sha256(file.read_bytes()).hexdigest() != row['sha256']:
            raise DataError('A pile renderer resource is missing or damaged: ' + file.name)
        dest = assets / str(relative)
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(file, dest)
    package = work / 'Package'
    package.mkdir()
    utoc = package / (PREFIX + '.utoc')
    progress(f'Building pile reserve: {capacity} / {PILE_CAPACITY} denomination slots')
    for command in (('to-zen', str(assets), str(utoc), '--version', 'UE5_4'), ('verify', str(utoc))):
        r = subprocess.run([str(retoc), *command], capture_output=True,
                           creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
        (work / ('retoc-' + command[0] + '.log')).write_bytes(r.stdout + r.stderr)
        if r.returncode:
            raise DataError('Pile renderer build failed; see the retained build log.')
    (work / 'reserve.json').write_text(json.dumps(dict(capacity=capacity, maximum=PILE_CAPACITY,
        renderer_counts=definition['renderer_counts'], inputs=definition['files']), indent=2))
    return [package / (PREFIX + suffix) for suffix in ('.pak', '.utoc', '.ucas')]
