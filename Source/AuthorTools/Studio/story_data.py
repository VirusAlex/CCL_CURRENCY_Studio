"""Deterministic currency story contracts using researched native quest patterns."""
import hashlib
from currency_data import DataError,quote
MAX_STORY_QUESTS=100
AMOUNTS=tuple(range(5000,350001,5000))
TASK_LABELS={'sort':'Denomination sorting','clean':'Clean and dry','packs':'Bound packs'}
CLIENT_NAMES={'DA_Client_BillWhisperer':'Bill Whisperer','DA_Client_KermitGreen':'Kermit Green','DA_Client_SIR9000':'SIR 9000'}
PATTERNS=(
 ('sort','A New Ledger','Sort the first shipment. Our contact needs one denomination kept together.',300,150,15,2,'DA_Client_BillWhisperer'),
 ('clean','After the Rain','The second shipment was caught in the rain. Dry the notes and send back clean cash.',400,230,25,4,'DA_Client_KermitGreen'),
 ('packs','Ready for the Vault','The contact trusts your work. Bind the requested denomination into packs for the vault.',500,300,35,6,'DA_Client_SIR9000'))

def settings(value=None):
 if value is None:return {'enabled':False,'count':3}
 if not isinstance(value,dict)or not isinstance(value.get('enabled',False),bool):raise DataError('Invalid story quest settings')
 count=value.get('count',3)
 if isinstance(count,bool)or not isinstance(count,int)or not 1<=count<=MAX_STORY_QUESTS:raise DataError('Story quest count must be between 1 and '+str(MAX_STORY_QUESTS))
 chapters=value.get('chapters',[])
 if not isinstance(chapters,list)or len(chapters)>MAX_STORY_QUESTS:raise DataError('Invalid story chapter settings')
 normalized=[]
 for chapter in chapters:
  if not isinstance(chapter,dict)or set(chapter)-{'amount','kind','reputation_level'}:raise DataError('Invalid story chapter settings')
  row=dict(chapter)
  if 'amount'in row and(type(row['amount'])is not int or row['amount']not in AMOUNTS):raise DataError('Story amount must be 5,000 to 350,000 in steps of 5,000')
  if 'kind'in row and(not isinstance(row['kind'],str)or row['kind']not in TASK_LABELS):raise DataError('Unknown story quest type')
  if 'reputation_level'in row and(type(row['reputation_level'])is not int or not 0<=row['reputation_level']<=100):raise DataError('Minimum reputation level must be between 0 and 100')
  normalized.append(row)
 result={'enabled':value.get('enabled',False),'count':count}
 if normalized:result['chapters']=normalized
 return result

def plan(pack,choice=None):
 config=settings(choice if choice is not None else pack.get('story_quests'))
 if not config['enabled']:return []
 rows=sorted(pack.get('denominations',pack.get('notes',[])),key=lambda d:d['value'])
 if not rows:raise DataError('Story quests need at least one included banknote')
 result=[]
 for i in range(config['count']):
  override=config.get('chapters',[])[i]if i<len(config.get('chapters',[]))else{}
  pattern=next((p for p in PATTERNS if p[0]==override.get('kind')),PATTERNS[i%len(PATTERNS)])
  kind,title,text,count,crypto,rep,level,client=pattern;cycle=i//len(PATTERNS)
  d=rows[i%len(rows)];value=d['value']*count
  if 'amount'in override:
   value=override['amount']
   compatible=[n for n in rows if value%n['value']==0]
   if not compatible:raise DataError(pack['code']+' chapter '+str(i+1)+': '+format(value,',')+' cannot be made exactly with one included denomination. Choose another amount or include a compatible banknote.')
   if value%d['value']:d=compatible[i%len(compatible)]
   count=value//d['value']
  if value>2147483647:raise DataError('A story quest amount exceeds the game integer limit; reduce banknote values')
  asset_key=hashlib.sha256(pack['id'].casefold().encode()).hexdigest()[:32]
  tag='Quest.Specific.Side.CurrencyFramework.P'+asset_key+'.Chapter'+str(i+1).zfill(3)
  asset_name='DA_CFStory_'+asset_key+'_C'+str(i+1).zfill(3)
  reference='CF-'+pack['id']+'-'+str(i+1).zfill(3)
  denomination=d.get('tag','Object.Property.Denomination.'+pack['code']+'.'+str(d['value']))
  rule='cf-'+pack['id'].lower()+'-'+('packs'if kind=='packs'else'bills')+'-'+str(d['value'])
  result.append({'tag':tag,'reference':reference,'asset_key':asset_key,'asset':'/Game/Core/Quests/Presets/Story/CurrencyFramework/'+asset_name+'.'+asset_name,'chapter':i+1,'kind':kind,'title':pack['code']+' · '+str(i+1)+' · '+CLIENT_NAMES[client]+' — '+title,
   'description':text+'\n\nSend '+str(value)+' '+pack['code']+' in '+str(d['value'])+' notes'+(' bound in packs.'if kind=='packs'else', clean and dry.')+'\n\nContract reference: '+reference+'.',
   'denomination':denomination,'value':value,'bill_count':count,'wet':kind=='clean','rule':rule,
   'difficulty':min(8,2+i%3+cycle),'reputation_level':override.get('reputation_level',min(12,level+cycle)),'crypto':min(600,crypto+cycle*50),
   'reputation':min(60,rep+cycle*5),'client':'/Game/Core/Clients/'+client+'.'+client})
 return result

def dump_plan(rows):
 lines=['-- Stable story identities: keep pack ID and chapter numbers unchanged.','return {']
 for row in rows:
  fields=[]
  for k,v in row.items():fields.append(k+' = '+('true'if v is True else'false'if v is False else repr(v)if isinstance(v,(int,float))else quote(v)))
  lines.append(' {'+', '.join(fields)+'},')
 return '\n'.join(lines+['}'])+'\n'
