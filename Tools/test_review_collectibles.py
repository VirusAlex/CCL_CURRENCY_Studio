"""Portable 1.15 source checks; generated images only, no real game required."""
import copy,io,json,zipfile
from pathlib import Path

def verify(core,run):
 import builder,banknotes,story_data
 from currency_data import load_lua,DataError
 from PIL import Image
 image=run/'collectible.png';Image.new('RGB',(1008,430),'#1646dd').save(image)
 ordinary=run/'normal.png'
 def note(value,rare=False):return {'value':value,'collectible':rare,'front':str(image if rare else ordinary),'back':str(image if rare else ordinary),'no_uv':True}
 currency={'id':'RarityTest','code':'RRT','name':'Rarity test','symbol':'R','usd_rate':1,'notes':[note(10),note(10,True),note(20)]}
 project={'schema_version':1,'currencies':[currency]}
 result=builder.build(project,core,run/'Collectibles','Review-Collectibles');info=builder.base_info(result['zip']);pack=info['packs'][0]
 assert result['slots']==2 and len(pack['denominations'])==3
 assert pack['denominations'][0]['tag']==pack['denominations'][1]['tag']
 assert [banknotes.identity(n)for n in pack['denominations']]==[(10,False),(10,True),(20,False)]
 with zipfile.ZipFile(result['zip'])as z:
  with Image.open(io.BytesIO(z.read(builder.MOD+'/CurrencyPacks/RarityTest/'+pack['denominations'][1]['texture'])))as art:assert art.getpixel((50,50))==(22,70,221)
 frames=json.loads((Path(result['history'])/'FrameAssets/frames.json').read_text());assert [(f['collectible'],f['denominations'])for f in frames]==[(False,[10,20]),(True,[10])]
 for rare in(False,True):
  invalid=copy.deepcopy(project);invalid['currencies'][0]['notes'].append(note(10,rare))
  try:builder.validate_project(invalid,builder.base_info(core))
  except DataError:pass
  else:raise AssertionError('Duplicate banknote variant accepted')
 selected={'schema_version':1,'currencies':[],'base_selection':{'RarityTest':{'enabled':True,'denominations':[d['tag']for d in pack['denominations']if not d.get('collectible')]}}}
 no_rare=builder.build(selected,result['zip'],run/'Collectibles','Review-No-Rare')
 frames=json.loads((Path(no_rare['history'])/'FrameAssets/frames.json').read_text());assert len(frames)==1 and not frames[0]['collectible']
 chain={'id':'ChainTest','code':'CHT','notes':[note(n)for n in(1,2,5,10,20,50,100)]}
 assert story_data.automatic_amounts(1,0)==story_data.AMOUNTS[35:]
 for count in(2,3,10,70,100):
  rows=story_data.plan(chain,{'enabled':True,'count':count,'seed':42})
  assert [r['value']for r in rows]==sorted(r['value']for r in rows)
  assert all(r['value']in story_data.automatic_amounts(count,i)for i,r in enumerate(rows))
  assert all(r['reputation_level']==14 for r in rows)
  assert [r['reputation_level_required']for r in rows]==[True]+[False]*(count-1)
 return {'collectible_variants':True,'distinct_collectible_pixels':True,'conditional_collectible_frame':True,'independent_variant_selection':True,'ascending_story_bands':True,'default_entry_level_14':True}
