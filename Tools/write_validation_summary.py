"""Publish a path-free summary after the documented local rebuild checks pass."""
import importlib.metadata,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def main():
 provenance=json.loads((ROOT/'release-provenance.json').read_text())
 source=json.loads((ROOT/'Build/latest-source-test.json').read_text());assert source['result']=='PASS'
 resources=json.loads((ROOT/'Build/Resources/result.json').read_text());assert resources['result']=='PASS'and resources['matches_original_visual_chunks']
 modes={}
 for mode in(('standalone',)if provenance.get('distribution_mode')=='standalone'else('standalone','onefile')):
  build=json.loads((ROOT/'Build'/('latest-'+mode+'.json')).read_text())
  test=json.loads((ROOT/'Build'/('latest-'+mode+'-test.json')).read_text())
  assert build['result']==test['result']=='PASS'and build['version']==provenance['version']
  assert build['source_sha256']==provenance['source_sha256']
  if provenance.get('layout')=='single-main-exe':assert test['single_app_process']and build['layout']=='single-main-exe'
  modes[mode]={'result':'PASS','rebuilt_exe_sha256':build['sha256'],'native_currencies':test['native_currencies'],'changed_or_added_notes':test['native_changes'],'external_python_blocked':test['compiled_without_python_discovery'],'gui_started_closed':test['gui_started_and_closed'],'local_temporary_files':test['local_temp']}
 report={'version':provenance['version'],'distribution_mode':provenance.get('distribution_mode','onefile'),'validation_date':'2026-12-01','python':sys.version.split()[0],'dependencies':{n:importlib.metadata.version(n)for n in('Pillow','Nuitka','zstandard')},'source_modules':len(provenance['source_sha256']),'runtime_files':len(provenance['runtime_sha256']),'release_source_hashes_match':True,'native_visual_chunk_bytes_match':True,'packed_native_bytes_match_this_run':resources['matches_original_native_payload'],'modes':modes,'game_started_or_modified':False,'antivirus_certification':False,'whole_exe_byte_reproducibility_claimed':False}
 (ROOT/'validation-summary.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
if __name__=='__main__':main()
