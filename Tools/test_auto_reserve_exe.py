"""Exercise the actual dev EXE with Python paths blocked and source data hidden.

Uses the same CLI/environment/window ownership checks as test_review_exe.py.
No game installation, saves or user projects are used.
"""
import ctypes
from ctypes import wintypes
import hashlib
import json
import os
import shutil
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
SOURCE=ROOT/'Source/AuthorTools/Studio'
sys.path.insert(0,str(SOURCE))
build=json.loads((ROOT/'Build/latest-standalone.json').read_text())
proof=json.loads((ROOT/'Build/latest-auto-reserve-test.json').read_text())
exe=Path(build['exe'])
run=ROOT/'Build/ExeTests'/(datetime.now().strftime('%Y%m%d-%H%M%S')+'-auto-reserve');run.mkdir(parents=True)
shutil.copy2(__file__,run/Path(__file__).name)
system_temp=run/'SystemTemp';system_temp.mkdir()
env=os.environ.copy();env.update(PATH=str(Path(os.environ['SystemRoot'])/'System32'),PYTHONHOME=str(run/'NoPython'),PYTHONPATH='',TEMP=str(system_temp),TMP=str(system_temp))
for key in('TCL_LIBRARY','TK_LIBRARY'):env.pop(key,None)
hidden=[];results={}
sha=lambda file:hashlib.sha256(file.read_bytes()).hexdigest()
from studio_folder_layout import overlay_bytes
assert overlay_bytes(exe)==0,'Main EXE has an appended overlay/archive'
assert len(list(exe.parent.rglob('*.exe')))==3,'Expected only main editor and repak/retoc helpers'
assert not list(exe.parent.rglob('*.zip')),'Nested ZIP in the portable distribution'
assert not list((exe.parent/'CashStudioData/App').glob('*.py')),'Authoring source left loose beside compiled modules'
bundled=exe.parent/'CashStudioData/App/PileTemplate'
library=json.loads((bundled/'reserves.json').read_text())
assert set(library['variants'])=={str(i)for i in range(1,65)}
for capacity,definition in library['variants'].items():
 assert not any(path.is_dir()for path in(bundled/f'{int(capacity):02}').iterdir()),'Stale nested reserve data left in the distribution'
 for row in definition['files']:
  assert sha(bundled/f'{int(capacity):02}'/Path(row['path']).name)==row['sha256'],'Bundled input damaged'
try:
 # Validate resolved paths before moving whole source-data folders. No files
 # outside this dev checkout are moved, and originals are restored in finally.
 for name in('PileTemplate','Template'):
  source=(SOURCE/name).resolve();target=(run/('HiddenSource'+name)).resolve()
  assert source.is_relative_to(ROOT.resolve())and target.is_relative_to(ROOT.resolve())
  assert source.is_dir()and not target.exists()
  shutil.move(str(source),str(target));hidden.append((source,target))
 for name,expected in(('Eight',8),('Expanded-Twelve',12),('Native-Artwork',8)):
  data=json.loads(Path(proof['cases'][name]['project']).read_text())
  if name!='Expanded-Twelve':data.pop('base_zip',None)
  project=run/(name+'.json');project.write_text(json.dumps(data,indent=2))
  output=run/(name+'-output');report=run/(name+'-result.json')
  command=[str(exe),'--build-project',str(project),'--output',str(output),'--folder-only','--report',str(report)]
  (run/(name+'-command.json')).write_text(json.dumps(command,indent=2))
  r=subprocess.run(command,cwd=run,env=env,capture_output=True,timeout=150)
  (run/(name+'-stdout.bin')).write_bytes(r.stdout);(run/(name+'-stderr.bin')).write_bytes(r.stderr)
  result=json.loads(report.read_text())if report.exists()else{}
  assert r.returncode==0 and result.get('result')=='PASS',result
  assert result['compiled']and result['pile_capacity']==expected and result['zip']is None
  manifest=json.loads((Path(result['folder'])/'CurrencyFramework-manifest.json').read_text())
  for script in (ROOT/'Source/Scripts').glob('*.lua'):
   emitted=Path(result['folder'])/'Binaries/Win64/ue4ss/Mods/CurrencyFramework/Scripts'/script.name
   assert sha(emitted)==sha(script),'Compiled build contains stale runtime: '+script.name
  assert manifest['pile_capacity']==expected and manifest['pile_capacity_limit']==64
  assert manifest['pile_reserve_mode']=='automatic'
  assert Path(result['temporary_directory'])==exe.parent/'CashStudioData/Temp'
  assert not list(system_temp.iterdir()),'Used the external system temp folder'
  results[name]=result
 # Open/close only the GUI process created by this check.
 gui=subprocess.Popen([str(exe)],cwd=run,env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
 user32=ctypes.windll.user32;found=[]
 callback_type=ctypes.WINFUNCTYPE(wintypes.BOOL,wintypes.HWND,wintypes.LPARAM)
 def visit(hwnd,param):
  pid=wintypes.DWORD();user32.GetWindowThreadProcessId(hwnd,ctypes.byref(pid))
  if pid.value==gui.pid:
   title=ctypes.create_unicode_buffer(512);user32.GetWindowTextW(hwnd,title,512)
   if title.value=='Currency Studio · Cash Cleaner Simulator':found.append(int(hwnd))
  return True
 callback=callback_type(visit)
 try:
  deadline=time.monotonic()+30
  while time.monotonic()<deadline and not found:
   if gui.poll()is not None:break
   user32.EnumWindows(callback,0);time.sleep(.15)
  assert found,'Compiled GUI did not appear in the main EXE process'
  user32.PostMessageW.argtypes=[wintypes.HWND,wintypes.UINT,wintypes.WPARAM,wintypes.LPARAM]
  for hwnd in found:user32.PostMessageW(hwnd,0x0010,0,0)
  gui.wait(timeout=20);assert gui.returncode==0
 finally:
  if gui.poll()is None:gui.kill();gui.wait(timeout=10)
finally:
 for source,target in reversed(hidden):
  assert not source.exists(),'Source-data path was unexpectedly recreated; retained backup: '+str(target)
  shutil.move(str(target),str(source))
result=dict(result='PASS',run=str(run),exe=str(exe),exe_sha256=sha(exe),compiled=True,
 exact_reserves=[8,12,8],bundled_variants=64,source_data_hidden=True,external_python_blocked=True,
 single_main_exe=True,overlay_bytes=0,GUI_exit_code=0,game_modified=False,builds=results)
(run/'result.json').write_text(json.dumps(result,indent=2));(ROOT/'Build/latest-auto-reserve-exe.json').write_text(json.dumps(result,indent=2));print(json.dumps({k:v for k,v in result.items()if k!='builds'},indent=2))
