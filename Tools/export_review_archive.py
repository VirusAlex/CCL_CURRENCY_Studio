"""Export an audited staged source tree as a separate source-only review ZIP."""
import argparse,hashlib,json,shutil,subprocess,zipfile
from datetime import datetime
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
p=argparse.ArgumentParser();p.add_argument('--output',required=True,type=Path);a=p.parse_args()
def git(*args):return subprocess.check_output(['git','-C',str(ROOT),*args])
provenance=json.loads(git('show',':release-provenance.json'))
audit=json.loads((ROOT/'Build/Tests/repository-audit.json').read_text())
assert audit['result']=='PASS'and not audit['development']
for section in ('source_sha256','runtime_sha256','resource_inputs'):
 for name,digest in provenance[section].items():assert hashlib.sha256(git('show',':'+name)).hexdigest()==digest,name
tree=git('write-tree').decode().strip()
output=a.output.resolve();output.mkdir(parents=True,exist_ok=True)
history=ROOT/'Build/History'/(datetime.now().strftime('%Y%m%d-%H%M%S')+'-review-archive');history.mkdir(parents=True)
shutil.copy2(__file__,history/Path(__file__).name)
name='CurrencyStudio-'+provenance['version']+'-Source'
archive=output/(name+'.zip')
if archive.exists():shutil.copy2(archive,history/archive.name)
pending=history/archive.name
# Read staged blobs directly: archive conversion can obey host line-ending settings.
digests={}
with zipfile.ZipFile(pending,'w',zipfile.ZIP_DEFLATED,compresslevel=6)as z:
 for raw in git('ls-tree','-r','--name-only','-z',tree).split(b'\0'):
  if not raw:continue
  relative=raw.decode('utf-8')
  data=git('show',':'+relative)
  z.writestr(name+'/'+relative,data)
  digests[relative]=hashlib.sha256(data).hexdigest()
assert git('write-tree').decode().strip()==tree,'Staged source changed during export'
with zipfile.ZipFile(pending)as z:
 assert z.testzip()is None
 files=[n for n in z.namelist()if not n.endswith('/')]
 for path in files:
  relative=path[len(name)+1:]
  assert Path(relative).suffix.lower()not in('.exe','.dll','.zip','.pak','.utoc','.ucas','.sav','.pyc','.dmp')
  assert hashlib.sha256(z.read(path)).hexdigest()==digests[relative],relative
shutil.copy2(pending,archive)
report=dict(result='PASS',version=provenance['version'],staged_tree=tree,zip=str(archive),files=len(files),sha256=hashlib.sha256(archive.read_bytes()).hexdigest(),binaries=False)
(ROOT/'Build/latest-review-archive.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
