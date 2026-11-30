local U=require('CFUtil');local A=require('CFAssets');local R=require('CFRegistry')
local Q={rules={},activities={}};local prefix='/Game/Core/Quests/Generation/BP_QuestGenerator.BP_QuestGenerator_C:'
local kinds={bills='MoneyBill',packs='MoneyPack',blocks='MoneyWrappedBlock'}
local function each(array,fn)for i=1,array:GetArrayNum()do fn(U.unwrap(array[i]),i)end end
local function selected(rules)
 local found
 each(U.unwrap(rules),function(name)
  local rule=Q.rules[U.name(name)]
  if rule and(not found or rule.d)then found=rule end
 end)
 return found
end
function Q.ruleName(p,kind,d)return 'cf-'..p.id:lower()..'-'..kind..(d and'-'..d.value or'')end
local function query(p,d,kind)
 local tags={};local function add(name)tags[#tags+1]=U.tag(name);return #tags-1 end
 local typeIndex=add('Object.Specific.'..kinds[kind]);local valueIndex=add(d and d.tag or p.tag)
 local excluded={add('Object.Type.Container')}
 for _,name in ipairs({'USD','EUR','JPY','GBP'})do if name~=p.code then excluded[#excluded+1]=add('Object.Property.Denomination.'..name)end end
 for _,other in ipairs(R.packs)do if other~=p then excluded[#excluded+1]=add(other.tag)end end
 if d then for _,other in ipairs(p.counter_denominations or p.denominations)do if other.tag~=d.tag then excluded[#excluded+1]=add(other.tag)end end end
 -- Native query encoding: AllExpr(AllTags(type, denomination), NoTags(others)).
 local tokens={0,1,5,2,2,2,typeIndex,valueIndex,3,#excluded}
 for _,index in ipairs(excluded)do tokens[#tokens+1]=index end
 return{TokenStreamVersion=0,TagDictionary=tags,QueryTokenStream=tokens,UserDescription='',AutoDescription='Currency Framework '..p.code}
end
function Q.install()
 local data=A.load('/Game/Core/Objects/System/DA_ValidationData.DA_ValidationData')
 local text=A.load('/Script/Engine.Default__KismetTextLibrary')
 for _,p in ipairs(R.packs)do
  for kind in pairs(kinds)do
   for i=0,#p.denominations do
    local d=i>0 and p.denominations[i]or nil;local name=Q.ruleName(p,kind,d)
    local label=(kind=='bills'and'In 'or kind=='packs'and'Bound in packs of 'or'Wrapped in blocks of ')..'<terms>'..p.code..(d and' '..d.value or' bills')..'</>'
    -- Initialize FText through native map-value construction. On this UE4SS/UE5.4
    -- build, assigning Description through a borrowed ForEach struct corrupts
    -- text ownership and crashes the engine's text cleanup during process exit.
    data.rules:Add(FName(name),{Description=FText(label)})
    Q.rules[name]={p=p,d=d,kind=kind,label=label}
   end
  end
 end
 -- Populate nested native arrays in place: UE4SS's TMap:Add table conversion
 -- does not populate the nested GameplayTagQuery in this game build.
 data.rules:ForEach(function(key,value)
  local rule=Q.rules[U.name(key)];if not rule then return end
  local row=U.unwrap(value);local definition=query(rule.p,rule.d,rule.kind)
  row.query.TokenStreamVersion=definition.TokenStreamVersion
  for i,tag in ipairs(definition.TagDictionary)do row.query.TagDictionary[i]=tag end
  for i,token in ipairs(definition.QueryTokenStream)do row.query.QueryTokenStream[i]=token end
  row.query.UserDescription=definition.UserDescription;row.query.AutoDescription=definition.AutoDescription
 end)
 -- Extend the real sorting activity; other activities (cleaning, drying,
 -- repacking, destruction) use PickMoneyCurrency when no currency is prescribed.
 local activity=A.load('/Game/Core/Quests/Generation/Activities/BP_QuestActivity_SortMoney.BP_QuestActivity_SortMoney_C'):GetCDO()
 for _,p in ipairs(R.packs)do
  activity.DefaultRulePool[activity.DefaultRulePool:GetArrayNum()+1]={Rule=FName(Q.ruleName(p,'bills')),Weight=1,RequiredReputationLevel=1}
  for _,d in ipairs(p.denominations)do
   for _,kind in ipairs({'bills','packs','blocks'})do
    local names={FName(Q.ruleName(p,kind,d))}
    if kind~='bills'then names[#names+1]=FName(Q.ruleName(p,kind));names[#names+1]=FName(kind)end
    local index=activity.Routes:GetArrayNum()+1
    activity.Routes[index]={Weight=kind=='bills'and 10 or 5,RequiredReputationLevel=1}
    for i,name in ipairs(names)do activity.Routes[index].rules[i]=name end
   end
  end
 end
 Q.activities.SortMoney=activity
 A.load('/Game/Core/Quests/Generation/BP_QuestGenerator.BP_QuestGenerator_C')
 RegisterHook(prefix..'ValidationRulesToDenomination',function(_,rules,currency,denom)
  local rule=selected(rules)
  if rule then currency:set(U.tag(rule.p.tag));denom:set(U.tag(rule.d and rule.d.tag or'None'))end
 end)
 RegisterHook(prefix..'GetCurrencyFromRules',function(_,rules)
  local rule=selected(rules);if rule then return U.tag(rule.p.tag)end
 end)
 RegisterHook(prefix..'DetermineDenominationCounts',function(_,currency,value,rules,counts)
  -- Native DivideMoneyValue can include zero-count denominations (e.g. zero
  -- extra-money allowance). Native SplitDenominationCounts never drains them.
  local map=U.unwrap(counts);local empty={}
  map:ForEach(function(tag,count)if U.unwrap(count)<=0 then empty[#empty+1]=U.tagName(tag)end end)
  for _,tag in ipairs(empty)do map:Remove(U.tag(tag))end
 end)
 RegisterHook(prefix..'HasAnyVaildationRuleAboutPacks',function(_,rules,result)
  local rule=selected(rules);if rule and rule.kind~='bills'then result:set(true)end
 end)
 RegisterHook(prefix..'PickMoneyCurrency',function(_,amount,rules)
  local rule=selected(rules);if rule then return U.tag(rule.p.tag)end
  -- Keep explicit native denomination/currency requirements (including coins).
  local nativePinned=false
  each(U.unwrap(rules),function(name)
   local currency=U.name(name):match('^[%a]+%-([%a]+)')
   if currency=='usd'or currency=='eur'or currency=='jpy'or currency=='gbp'then nativePinned=true end
  end)
  if nativePinned then return end
  local n=math.random(1,4+#R.customPacks)
  return U.tag(n<=4 and'Object.Property.Denomination.'..({'USD','EUR','JPY','GBP'})[n]or R.customPacks[n-4].tag)
 end)
 Q.ready=true;U.log('Quest generator: '..#R.packs..' custom currencies; native rules and activities extended')
 require('CFStory').install()
end
return Q
