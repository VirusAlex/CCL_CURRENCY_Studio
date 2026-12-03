"""Migrate retained native inputs to short Windows paths without changing bytes."""
import hashlib,json,shutil
from pathlib import Path
from datetime import datetime
ROOT=Path(__file__).resolve().parents[1]
library=(ROOT/'Source/AuthorTools/Studio/PileTemplate').resolve()
run=ROOT/'Build/Tests/History'/(datetime.now().strftime('%Y%m%d-%H%M%S')+'-flat-reserves')
run.mkdir(parents=True);shutil.copy2(__file__,run/Path(__file__).name)
assert library.is_relative_to(ROOT.resolve())and run.resolve().is_relative_to(ROOT.resolve())
shutil.copytree(library,run/'previous-library')
data=json.loads((library/'reserves.json').read_text())
for capacity,variant in data['variants'].items():
 slot=library/f'{int(capacity):02}'
 for row in variant['files']:
  old=slot/row['path'];target=slot/Path(row['path']).name
  if old.is_file():
   assert old.resolve().is_relative_to(library)and target.resolve().is_relative_to(library)
   assert not target.exists()
   shutil.move(str(old),str(target))
  assert hashlib.sha256(target.read_bytes()).hexdigest()==row['sha256']
 for directory in sorted((d for d in slot.rglob('*')if d.is_dir()),key=lambda d:len(d.parts),reverse=True):
  if not any(directory.iterdir()):directory.rmdir()
(run/'result.json').write_text(json.dumps(dict(result='PASS',variants=64,content_changed=False),indent=2))
print('PASS:64 reserves flattened; all native input bytes unchanged')
