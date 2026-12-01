"""Edit a base currency while preserving its original identity and banknote tags."""
import copy
from currency_data import DataError,validate_pack

def ribbon_hex(color):
 def channel(v):return round(255*(12.92*v if v<=.0031308 else 1.055*v**(1/2.4)-.055))
 return '#'+''.join(format(channel(color[k]),'02x')for k in('R','G','B'))

def expanded(original,edit):
 if edit is None:return copy.deepcopy(original)
 if not isinstance(edit,dict)or any(edit.get(k)!=original[k]for k in('id','code')):raise DataError('Base pack ID and currency code must stay unchanged')
 pack=copy.deepcopy(original)
 for key in('name','symbol','usd_rate'):pack[key]=edit.get(key,pack[key])
 source={d['tag']:d for d in original['denominations']};seen=set();rows=[];tapes={}
 notes=edit.get('notes',[])
 if not isinstance(notes,list):raise DataError('Invalid edited base banknotes')
 for n in notes:
  if not isinstance(n,dict)or not isinstance(n.get('enabled',True),bool):raise DataError('Invalid edited banknote')
  tag=n.get('base_tag')
  if tag:
   if tag not in source or tag in seen or n.get('value')!=source[tag]['value']:raise DataError('Existing banknote tags and denominations must stay unchanged; add a new banknote instead')
   seen.add(tag);row=copy.deepcopy(source[tag])
  else:
   value=n.get('value');name='Studio_'+str(value)
   row={'value':value,'tag':pack['tag']+'.'+str(value),'texture':'Textures/'+name+'_BC.png','uv':'Textures/'+name+'_UV.png'}
  rows.append(row)
  if n.get('ribbon_image')or n.get('custom_ribbon'):row['custom_ribbon']=True
  else:row.pop('custom_ribbon',None)
  if pack.get('native'):row['keep_native_uv']=bool(n.get('keep_native_uv',row.get('keep_native_uv',False)))
  old=original.get('pack_tapes',{}).get(n.get('value'))
  donor=n.get('tape_donor')or {5:'GBP.5',10:'USD.10',20:'USD.20',50:'USD.50',100:'USD.100'}.get(n.get('value'),'USD.10')
  if old and donor==old['tag'].split('Denomination.')[-1]and(n.get('tape_color')or'').lower()==(ribbon_hex(old['color'])if'color'in old else''):
   tapes[row['value']]=copy.deepcopy(old)
  elif not(pack.get('native')and not n.get('tape_donor')and not n.get('tape_color')):
   from builder import linear_color
   tapes[row['value']]={'tag':'Object.Property.Denomination.'+donor}
   if n.get('tape_color'):tapes[row['value']]['color']=linear_color(n['tape_color'])
 if seen!=set(source):raise DataError('Keep existing base banknotes in the project; use Include to exclude them')
 pack['denominations']=sorted(rows,key=lambda d:d['value']);pack['pack_tapes']=tapes
 return validate_pack(pack)
