"""Test actual compiled PR3 builds without external Python/source resources."""
import hashlib,json,os,shutil,subprocess
from datetime import datetime
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
build=json.loads((ROOT/'Build/latest-standalone.json').read_text());source=json.loads((ROOT/'Build/latest-pr3-test.json').read_text())
assert build['result']==source['result']=='PASS'
exe=Path(build['exe']);run=ROOT/'Build/ExeTests'/(datetime.now().strftime('%Y%m%d-%H%M%S')+'-custom-frames');run.mkdir(parents=True)
shutil.copy2(__file__,run/Path(__file__).name)
temp=run/'SystemTemp';temp.mkdir();env=os.environ.copy();env.update(PATH=str(Path(os.environ['SystemRoot'])/'System32'),PYTHONHOME=str(run/'NoPython'),PYTHONPATH='',TEMP=str(temp),TMP=str(temp))
for key in ['TCL_LIBRARY','TK_LIBRARY']:env.pop(key,None)
runtime={p.name:hashlib.sha256(p.read_bytes()).hexdigest()for p in(ROOT/'Source/Scripts').glob('*.lua')}
for n in ['CFFrames.lua','CFCustomFrames.lua']:assert (exe.parent/'CashStudioData/App/FrameRuntime'/n).is_file()
hidden=[];cases={}
try:
 for name in ['Source/Scripts','Source/AuthorTools/Studio/Template','Source/AuthorTools/Studio/PileTemplate']:
  src=(ROOT/name).resolve();dst=(run/('Hidden-'+src.name)).resolve()
  assert src.is_relative_to(ROOT.resolve())and dst.is_relative_to(run.resolve())and not dst.exists()
  shutil.move(str(src),str(dst));hidden.append((src,dst))
 for label in ['Existing','Shared','Native']:
  project=source['results'][label+'-fixture']['project'];report=run/(label+'-report.json')
  command=[str(exe),'--build-project',project,'--output',str(run/label),'--folder-only','--report',str(report)]
  p=subprocess.run(command,cwd=run,env=env,capture_output=True,timeout=150)
  (run/(label+'-stdout.bin')).write_bytes(p.stdout);(run/(label+'-stderr.bin')).write_bytes(p.stderr)
  result=json.loads(report.read_text())if report.exists()else{}
  assert p.returncode==0 and result.get('result')=='PASS',(label,result,p.stderr.decode(errors='replace'))
  assert result['compiled']and result['zip']is None
  folder=Path(result['folder']);mod=folder/'Binaries/Win64/ue4ss/Mods/CurrencyFramework'
  for name,digest in runtime.items():assert hashlib.sha256((mod/'Scripts'/name).read_bytes()).hexdigest()==digest,(label,name)
  if label!='Existing':
   assert len(list((mod/'CollectionFrames').rglob('regular.png')))==1
   assert len(list((mod/'CollectionFrames').rglob('collectible.png')))==1
  cases[label]=dict(result='PASS',folder=str(folder),compiled=True,exact_runtime=True)
  print(label,'PASS',flush=True)
finally:
 for src,dst in reversed(hidden):
  assert dst.is_dir()and not src.exists();shutil.move(str(dst),str(src))
assert not list(temp.iterdir()),'Unexpected system-temp residue'
report=dict(result='PASS',version=build['version'],exe_sha256=hashlib.sha256(exe.read_bytes()).hexdigest(),cases=cases,external_python_blocked=True,source_resources_hidden=True,game_modified=False,run=str(run))
(run/'result.json').write_text(json.dumps(report,indent=2));(ROOT/'Build/latest-pr3-exe.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
