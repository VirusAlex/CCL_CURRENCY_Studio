"""Exercise the actual source editor's PR3 controls and preserve layout evidence."""
import copy,json,sys,time,traceback
from datetime import datetime
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'Source/AuthorTools/Studio'))
import CurrencyStudio as ui
from PIL import ImageGrab
run=ROOT/'Build/Tests'/(datetime.now().strftime('%Y%m%d-%H%M%S')+'-pr3-ui');run.mkdir(parents=True)
proof=json.loads((ROOT/'Build/latest-pr3-test.json').read_text())
p=json.loads(Path(proof['results']['Shared-fixture']['project']).read_text())
ui.workspace=lambda:run/'Workspace'
app=ui.Studio();errors=[];app.report_callback_exception=lambda t,v,tb:errors.append(''.join(traceback.format_exception(t,v,tb)))
def bounds(w):return dict(x=w.winfo_rootx(),y=w.winfo_rooty(),width=w.winfo_width(),height=w.winfo_height())
try:
 app.currencies=copy.deepcopy(p['currencies']);app.frame_sets=copy.deepcopy(p['frame_sets']);app.show_currency(0);app.tabs.select(app.collection_frame_tab)
 for _ in range(8):app.update();time.sleep(.05)
 measures=[]
 for width,height in [(1280,900),(1120,790)]:
  app.geometry(f'{width}x{height}+20+20')
  for _ in range(5):app.update();time.sleep(.05)
  tab=bounds(app.collection_frame_tab);panel=bounds(app.frame_layout.panel);selected=app.frame_layout.editors['regular']
  entry=selected.coordinates['front']['x'];entry.set('220');app.store_currency()
  assert app.currencies[0]['collection_frame']['positions']['10']['front']['x']=='220'
  box=(app.winfo_rootx(),app.winfo_rooty(),app.winfo_rootx()+app.winfo_width(),app.winfo_rooty()+app.winfo_height())
  try:ImageGrab.grab(bbox=box).save(run/f'{width}x{height}.png')
  except OSError as error:(run/'screenshot-unavailable.txt').write_text(str(error))
  if hasattr(app,'frame_canvas'):
   app.frame_canvas.yview_moveto(1);app.update();panel=bounds(app.frame_layout.panel)
   bottom=app.frame_canvas.winfo_rooty()+app.frame_canvas.winfo_height()
  else:bottom=tab['y']+tab['height']
  measures.append(dict(window=[width,height],tab=tab,layout=panel,clipped_below_px=max(0,panel['y']+panel['height']-bottom)))
 assert not errors,errors
 result=dict(result='PASS'if not any(m['clipped_below_px']for m in measures)else'FAIL',measures=measures,callback_errors=errors,run=str(run),game_modified=False)
 (run/'result.json').write_text(json.dumps(result,indent=2));(ROOT/'Build/latest-pr3-ui.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
finally:app.destroy()
