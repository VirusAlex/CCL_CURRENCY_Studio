"""Offline review checks and a source-only package build; no real game needed."""
import ast,hashlib,json,sys,zipfile
from datetime import datetime
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];SOURCE=ROOT/'Source/AuthorTools/Studio';sys.path.insert(0,str(SOURCE))
def main():
 provenance=json.loads((ROOT/'release-provenance.json').read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
 for section in('source_sha256','runtime_sha256','resource_inputs'):
  for name,digest in provenance[section].items():assert sha(ROOT/name)==digest,('Release input changed',name)
 for file in list(SOURCE.glob('*.py'))+list((ROOT/'Tools').glob('*.py')):ast.parse(file.read_text(encoding='utf-8'),filename=str(file))
 import builder,story_assets,frame_assets
 from PIL import Image
 run=ROOT/'Build/Tests'/datetime.now().strftime('%Y%m%d-%H%M%S');run.mkdir(parents=True)
 normal=run/'normal.png';uv=run/'uv.png';Image.new('RGB',(1008,430),'#9ea89b').save(normal);Image.new('RGB',(1008,430),'#006688').save(uv)
 project={'schema_version':1,'currencies':[{'id':'ReviewTest','code':'RVT','name':'Review fixture','symbol':'R','usd_rate':1,'notes':[{'value':5,'front':str(normal),'back':str(normal),'uv_front':str(uv),'uv_back':str(uv),'no_uv':False},{'value':50,'front':str(normal),'back':str(normal),'uv_front':str(uv),'uv_back':str(uv),'no_uv':False}]}],'story_quests':{'ReviewTest':{'enabled':True,'count':1}}}
 core=SOURCE/'Template/CurrencyFramework-Core.zip';assert builder.base_info(core)['packs']==[]
 result=builder.build(project,core,run/'Output','Review-Source')
 with zipfile.ZipFile(result['zip'])as z:
  assert z.testzip()is None and [p['code']for p in builder.base_info(result['zip'])['packs']]==['RVT']
  for prefix in(story_assets.PREFIX,frame_assets.PREFIX):
   for suffix in('.pak','.utoc','.ucas'):assert z.getinfo('Content/Paks/~mods/'+prefix+suffix).file_size>0
 project_path=run/'Project.json';project_path.write_text(json.dumps(project,indent=2))
 report={'result':'PASS','run':str(run),'project':str(project_path),'exact_release_sources':True,'empty_core':True,'custom_currency':True,'story_and_frame_build':True,'folder_and_zip':True,'game_modified':False}
 (run/'result.json').write_text(json.dumps(report,indent=2));(ROOT/'Build/latest-source-test.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
if __name__=='__main__':main()
