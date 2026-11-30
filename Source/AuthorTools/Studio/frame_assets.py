"""Build stable per-currency native collection frames from the vanilla frame seed."""
import json,re,struct,subprocess
from native_currencies import frame_values
from pathlib import Path
PREFIX='CurrencyFrameworkFrames_1003_P'
MARKER=b'Z'*16

def name(pack):
 code=pack['code']
 if not re.fullmatch(r'[A-Z][A-Z0-9_]{1,15}',code):raise ValueError('Invalid frame currency code')
 return 'BP_CFFrame_'+code.ljust(16,'_')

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
 for pack in packs:
  count=len(frame_values(pack));assert 1<=count<=64
  for suffix in('.uasset','.uexp'):
   raw=(seed/('Seed'+suffix)).read_bytes()
   if suffix=='.uasset':assert MARKER in raw
   raw=raw.replace(MARKER,pack['code'].ljust(16,'_').encode())
   if suffix=='.uexp':
    marker=struct.pack('<i',0x43504631);assert raw.count(marker)==1
    raw=raw.replace(marker,struct.pack('<i',count))
   (assets/(name(pack)+suffix)).write_bytes(raw)
  records.append({'id':pack['id'],'code':pack['code'],'class':class_path(pack),'denominations':frame_values(pack)})
 package=work/'Package';package.mkdir(exist_ok=True);utoc=package/(PREFIX+'.utoc')
 progress('Building native collection frames: '+str(len(packs)))
 for command in(('to-zen',str(work/'Assets'),str(utoc),'--version','UE5_4'),('verify',str(utoc))):
  result=subprocess.run([str(retoc),*command],capture_output=True,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
  (work/('retoc-'+command[0]+'.txt')).write_bytes(result.stdout+result.stderr)
  if result.returncode:raise RuntimeError('Frame build failed: '+result.stderr.decode(errors='replace'))
 (work/'frames.json').write_text(json.dumps(records,indent=2))
 return[package/(PREFIX+suffix)for suffix in('.pak','.utoc','.ucas')]
