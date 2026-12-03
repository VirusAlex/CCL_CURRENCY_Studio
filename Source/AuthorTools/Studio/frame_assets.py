"""Build stable per-currency native collection frames from the vanilla frame seed."""
import json,re,struct,subprocess
from native_currencies import frame_values
from banknotes import frame_marker
from pathlib import Path
PREFIX='CurrencyFrameworkFrames_1003_P'
MARKER=b'Z'*16

def name(pack):
 code=pack['code']
 if not re.fullmatch(r'[A-Z][A-Z0-9_]{1,15}',code):raise ValueError('Invalid frame currency code')
 return 'BP_CFFrame_'+frame_marker(code,pack.get('frame_collectible',False))

def class_path(pack):
 stem=name(pack);return '/Game/CurrencyFramework/Frames/'+stem+'.'+stem+'_C'

def build(packs,work,retoc,progress=lambda text:None):
 if not packs:return []
 work=Path(work);assets=work/'Assets/CashCleanerSimulator/Content/CurrencyFramework/Frames';assets.mkdir(parents=True,exist_ok=True)
 # Only these generated classes belong to this build. Reusing a work directory
 # after deselecting a currency must not retain its obsolete frame.
 for old in assets.glob('BP_CFFrame_*'):
  if old.is_file()and old.suffix in('.uasset','.uexp'):old.unlink()
 seed=Path(__file__).resolve().parent/'FrameTemplate';records=[]
 frames=[{**p,'frame_collectible':rare}for p in packs for rare in(False,True)if frame_values(p,rare)]
 assert len({name(p)for p in frames})==len(frames),'Frame class identity collision'
 for pack in frames:
  rare=pack['frame_collectible'];values=frame_values(pack,rare);count=len(values);assert 1<=count<=64
  for suffix in('.uasset','.uexp'):
   raw=(seed/('Seed'+suffix)).read_bytes()
   if suffix=='.uasset':assert MARKER in raw
   raw=raw.replace(MARKER,frame_marker(pack['code'],rare).encode())
   if suffix=='.uexp':
    marker=struct.pack('<i',0x43504631);assert raw.count(marker)==1
    raw=raw.replace(marker,struct.pack('<i',count))
   (assets/(name(pack)+suffix)).write_bytes(raw)
  records.append({'id':pack['id'],'code':pack['code'],'collectible':rare,'class':class_path(pack),'denominations':values})
 package=work/'Package';package.mkdir(exist_ok=True);utoc=package/(PREFIX+'.utoc')
 progress('Building native collection frames: '+str(len(frames)))
 for command in(('to-zen',str(work/'Assets'),str(utoc),'--version','UE5_4'),('verify',str(utoc))):
  result=subprocess.run([str(retoc),*command],capture_output=True,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
  (work/('retoc-'+command[0]+'.txt')).write_bytes(result.stdout+result.stderr)
  if result.returncode:raise RuntimeError('Frame build failed: '+result.stderr.decode(errors='replace'))
 (work/'frames.json').write_text(json.dumps(records,indent=2))
 return[package/(PREFIX+suffix)for suffix in('.pak','.utoc','.ucas')]
