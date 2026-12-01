"""Single main EXE, native DLLs beside it, all other runtime files under App."""
import hashlib,shutil,struct
from pathlib import Path

def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def overlay_bytes(path):
 raw=Path(path).read_bytes();pe=struct.unpack_from('<I',raw,0x3c)[0]
 assert raw[:2]==b'MZ'and raw[pe:pe+4]==b'PE\0\0'
 count=struct.unpack_from('<H',raw,pe+6)[0];sections=pe+24+struct.unpack_from('<H',raw,pe+20)[0]
 return len(raw)-max(sum(struct.unpack_from('<II',raw,sections+i*40+16))for i in range(count))
def assemble(dist,target,documents):
 dist=Path(dist).resolve();target=Path(target).resolve();assert not target.exists(),'Preserve the previous layout before replacing it'
 app=target/'CashStudioData/App';app.mkdir(parents=True)
 for item in dist.iterdir():
  if item.name in('CacheStudioFiles','CashStudioData'):continue
  destination=target/item.name if item.name=='CurrencyStudio.exe'or(item.is_file()and item.suffix.lower()=='.dll')else app/item.name
  if item.is_dir():shutil.copytree(item,destination)
  else:shutil.copy2(item,destination)
 docs=target/'Documents';docs.mkdir()
 for name,path in documents.items():shutil.copy2(path,docs/name)
 assert {p.name for p in target.iterdir()if p.is_dir()}=={'CashStudioData','Documents'}
 assert all(p.name=='CurrencyStudio.exe'or p.suffix.lower()=='.dll'for p in target.iterdir()if p.is_file())
 assert not list(target.rglob('CurrencyStudioApp.exe'))and not list(target.rglob('*.zip'))
 assert sha(target/'CurrencyStudio.exe')==sha(dist/'CurrencyStudio.exe'),'Main EXE was replaced by a wrapper'
 return target/'CurrencyStudio.exe'
