"""Portable data layout and nondestructive migration from the old cache name."""
import json,shutil
from pathlib import Path

def data_directory(application_dir):
 here=Path(application_dir).resolve()
 if here.name.casefold()=='app'and here.parent.name.casefold()=='cashstudiodata':return here.parent
 return here/'CashStudioData'

def migrate_legacy(data):
 data=Path(data).resolve();legacy=data.parent/'CacheStudioFiles';marker=data/'LegacyMigration.json'
 if marker.exists()or not legacy.is_dir():return
 if legacy.is_symlink()or getattr(legacy,'is_junction',lambda:False)():return
 data.mkdir(parents=True,exist_ok=True);report={'source':str(legacy),'copied':[],'kept_existing':[],'skipped_links':[]}
 def copy(source,target):
  relative=source.relative_to(legacy).as_posix()
  if source.is_symlink()or getattr(source,'is_junction',lambda:False)():report['skipped_links'].append(relative);return
  if source.is_dir():
   if target.exists()and not target.is_dir():report['kept_existing'].append(relative);return
   target.mkdir(parents=True,exist_ok=True)
   for child in source.iterdir():copy(child,target/child.name)
  elif target.exists():report['kept_existing'].append(relative)
  else:shutil.copy2(source,target);report['copied'].append(relative)
 for child in legacy.iterdir():
  if child.name.casefold()not in('runtime','temp','app','documents','legacymigration.json'):copy(child,data/child.name)
 marker.write_text(json.dumps(report,indent=2),encoding='utf-8')
