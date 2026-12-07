"""Read a complete mod folder or ZIP through the same checked package interface."""
import hashlib,io,json,shutil,zipfile
from pathlib import Path
from currency_data import DataError,load_lua
MOD='Binaries/Win64/ue4ss/Mods/CurrencyFramework'
MANIFEST='CurrencyFramework-manifest.json'
def linked(p):return p.is_symlink()or getattr(p,'is_junction',lambda:False)()
def owned(name):
 p=Path(name)
 return p.is_relative_to(Path(MOD))or(p.parent==Path('Content/Paks/~mods')and p.name.startswith('CurrencyFramework')and p.suffix.lower()in('.pak','.utoc','.ucas'))
def root_folder(folder):
 p=Path(folder).resolve()
 if p.name=='CurrencyFramework'and p.parent.name=='Mods':p=p.parents[4]
 if not(p/MOD).is_dir()and(p/'CashCleanerSimulator'/MOD).is_dir():p=p/'CashCleanerSimulator'
 if not(p/MOD).is_dir():raise DataError('Choose a package folder or game folder containing CurrencyFramework.')
 return p
def folder_payload(folder):
 root=root_folder(folder);mod=root/MOD;items={}
 for part in('enabled.txt','Scripts','CurrencyPacks','CollectionFrames'):
  target=mod/part
  paths=target.rglob('*')if target.is_dir()else[target]
  for path in paths:
   if linked(path)or any(linked(p)for p in path.parents if p!=root and p.is_relative_to(root)):raise DataError('Linked mod folders are not supported.')
   if path.is_file()and '__pycache__'not in path.parts:items[path.relative_to(root).as_posix()]=path.read_bytes()
 native=root/'Content/Paks/~mods'
 for path in native.glob('CurrencyFramework*'):
  if linked(path):raise DataError('Linked containers are not supported.')
  if path.is_file()and path.suffix.lower()in('.pak','.utoc','.ucas'):items[path.relative_to(root).as_posix()]=path.read_bytes()
 # Only active currency folders are part of a newly authored package.
 ids=load_lua(items[MOD+'/CurrencyPacks/packs.lua'].decode('utf-8-sig'))
 for name in list(items):
  rel=Path(name).relative_to(MOD)if name.startswith(MOD+'/')else None
  if rel and len(rel.parts)>2 and rel.parts[0]=='CurrencyPacks'and rel.parts[1]not in ids:del items[name]
 installed=mod/'studio-installation.json';manifest=root/MANIFEST
 if installed.is_file():meta=json.loads(installed.read_text(encoding='utf-8'))['manifest']
 elif manifest.is_file()and not(root/'Binaries/Win64/CashCleanerSim-Win64-Shipping.exe').is_file():meta=json.loads(manifest.read_text(encoding='utf-8'))
 else:meta={'version':'0.4.0-alpha-folder'if(mod/'Scripts/CFFrames.lua').is_file()else'0.2.0-folder','pile_capacity':64 if(mod/'Scripts/CFFrames.lua').is_file()else 32,'story_support':(mod/'Scripts/CFStory.lua').is_file()}
 meta={**meta,'files':[{'path':name,'sha256':hashlib.sha256(raw).hexdigest(),'bytes':len(raw)}for name,raw in sorted(items.items())]}
 items[MANIFEST]=json.dumps(meta,indent=2).encode();return items
def open_package(path):
 path=Path(path)
 if not path.is_dir():return zipfile.ZipFile(path)
 data=io.BytesIO()
 with zipfile.ZipFile(data,'w',zipfile.ZIP_STORED)as z:
  for name,raw in folder_payload(path).items():z.writestr(name,raw)
 data.seek(0);return zipfile.ZipFile(data)
def fingerprint(path):
 if not Path(path).is_dir():return hashlib.sha256(Path(path).read_bytes()).hexdigest()
 digest=hashlib.sha256()
 for name,raw in sorted(folder_payload(path).items()):digest.update(name.encode()+b'\0'+hashlib.sha256(raw).digest())
 return digest.hexdigest()
def export_zip(folder,target):
 target=Path(target);target.parent.mkdir(parents=True,exist_ok=True)
 with open_package(folder)as source:
  manifest=json.loads(source.read(MANIFEST))
  for row in manifest['files']:
   if hashlib.sha256(source.read(row['path'])).hexdigest()!=row['sha256']:raise DataError('The package folder changed before export.')
  with zipfile.ZipFile(target,'w',zipfile.ZIP_DEFLATED)as output:
   for name in source.namelist():output.writestr(name,source.read(name))
 with zipfile.ZipFile(target)as output:
  if output.testzip():raise DataError('ZIP export integrity check failed.')
 return str(target)
def save_base(source,assets):
 source=Path(source);assets=Path(assets);dest=assets/('Base-'+fingerprint(source)[:20]+(''if source.is_dir()else'.zip'))
 assets.mkdir(parents=True,exist_ok=True)
 if source.resolve()==dest.resolve():return dest
 if source.is_dir():
  if not dest.exists():
   dest.mkdir()
   with open_package(source)as z:z.extractall(dest)
 else:shutil.copy2(source,dest)
 return dest
