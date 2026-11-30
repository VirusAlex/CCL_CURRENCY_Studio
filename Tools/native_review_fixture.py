"""Small native-currency project shared by source and compiled review checks."""
def project(normal,uv):
 import native_currencies
 result={'schema_version':1,'currencies':[]}
 for code,info in native_currencies.CATALOG.items():
  draft=native_currencies.draft(code)
  draft['notes']=[{'value':info['values'][0],'front':str(normal),'back':str(normal),'no_uv':False,'keep_native_uv':True},
   {'value':2000 if code=='JPY'else 1,'front':str(normal),'back':str(normal),'uv_front':str(uv),'uv_back':str(uv),'no_uv':False}]
  result['currencies'].append(draft)
 return result

def verify(package):
 import builder,native_currencies
 info=builder.base_info(package)
 assert info['slots']==8 and {p['code']for p in info['packs']}==set(native_currencies.CATALOG)
 for pack in info['packs']:
  assert pack['native']and pack['tag']=='Object.Property.Denomination.'+pack['code']
  assert len(pack['denominations'])==2 and sum(bool(d.get('keep_native_uv'))for d in pack['denominations'])==1
  assert not pack['pack_tapes'],'Auto ribbons must preserve native materials'
  assert set(pack['native_denominations'])==set(native_currencies.CATALOG[pack['code']]['values'])|{d['value']for d in pack['denominations']}
 return info
