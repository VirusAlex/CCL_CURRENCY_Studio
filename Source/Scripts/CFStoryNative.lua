-- Reuse the game's full starting-money pipeline for authored story quests.
local H=require('UEHelpers');local U=require('CFUtil');local A=require('CFAssets');local R=require('CFRegistry')
local N={};local current;local installed=false
local prefix='/Game/Core/Quests/Generation/BP_QuestGenerator.BP_QuestGenerator_C:'
local function each(a,fn)for i=1,a:GetArrayNum()do fn(U.unwrap(a[i]),i)end end
local function rows(p,c)
 local result={};local ceiling=(c.plastic_block and c.value/1000)or(c.kind=='packs'and c.value/100)or math.huge
 for _,d in ipairs(p.counter_denominations or p.denominations)do if not d.collectible and d.value<=ceiling then result[#result+1]=d end end
 return result
end
local function fit(map,ctx)
 local counts={};local total,count=0,0;local low=math.ceil(ctx.c.value*1.05);local high=math.floor(ctx.c.value*1.15)
 map:ForEach(function(tag,n)local name=U.tagName(tag);counts[name]=U.unwrap(n)end)
 for _,d in ipairs(ctx.rows)do local n=counts[d.tag]or 0;total=total+n*d.value;count=count+n end
 local minimum={};local pinned=ctx.c.denomination
 if pinned and pinned~=''then for _,d in ipairs(ctx.rows)do if d.tag==pinned then minimum[d.tag]=math.ceil(ctx.c.value/d.value)end end end
 -- Native weights choose the mix. Keep low notes a small accent, then repair
 -- only the monetary remainder instead of replacing the game's distribution.
 if not pinned or pinned==''then
  local small=#ctx.rows>=3 and math.ceil(#ctx.rows/3)or 0
  for i=1,small do local d=ctx.rows[i];local old=counts[d.tag]or 0;local n=math.min(old,math.floor(count*.08/small));counts[d.tag]=n;total=total-(old-n)*d.value end
 end
 for i=#ctx.rows,1,-1 do
  if total<=high then break end
  local d=ctx.rows[i];local old=counts[d.tag]or 0;local remove=math.min(old-(minimum[d.tag]or 0),math.ceil((total-high)/d.value))
  if remove>0 then counts[d.tag]=old-remove;total=total-remove*d.value end
 end
 local target=math.max(low,math.min(high,ctx.c.value+(ctx.c.extra_value or math.floor(ctx.c.value*.1))))
 for i=#ctx.rows,1,-1 do
  if total>=low then break end
  local d=ctx.rows[i];local n=math.floor((target-total)/d.value)
  if n==0 and total+d.value<=high then n=1 end
  if n>0 then counts[d.tag]=(counts[d.tag]or 0)+n;total=total+n*d.value end
 end
 assert(total>=low and total<=high,'Native story cannot supply genuine goal + 5-15% with these denominations')
 local remove={};map:ForEach(function(tag)remove[#remove+1]=U.tagName(tag)end)
 for _,tag in ipairs(remove)do map:Remove(U.tag(tag))end
 for _,d in ipairs(ctx.rows)do local n=counts[d.tag]or 0;if n>0 then map:Add(U.tag(d.tag),n)end end
 ctx.counts=counts;ctx.genuine=total
end
function N.install()
 if installed then return end;installed=true
 A.hook('/Game/Core/Objects/System/FL_InteractiveObject.FL_InteractiveObject_C:GetBillDenominationsByCurrency',function(_,currency,w,out)
  local ctx=current;if not ctx or U.tagName(currency)~=ctx.p.tag then return end
  local allowed={};for _,d in ipairs(ctx.rows)do allowed[d.tag]=true end
  local map=U.unwrap(out);local remove={};map:ForEach(function(tag)if not allowed[U.tagName(tag)]then remove[#remove+1]=U.tagName(tag)end end)
  for _,tag in ipairs(remove)do map:Remove(U.tag(tag))end
 end)
 A.hook(prefix..'DetermineOuter',function(_,rules,outer,tags)
  if not current then return end
  outer:set(H.GetKismetSystemLibrary():Conv_ClassToSoftClassReference(A.load('/Game/Core/Objects/'..current.c.delivery_container..'.'..current.c.delivery_container..'_C')))
  U.unwrap(tags).GameplayTags:Empty()
 end)
 A.hook(prefix..'DetermineDenominationCounts',function(_,currency,value,rules,out)
  if current then fit(U.unwrap(out),current)end
 end)
 A.hook(prefix..'DetermineMoneyPropertyTags',function(_,rules,out)
  if not current then return end
  local tags=U.unwrap(out);tags:Empty()
  if current.c.marked_percent>0 then tags[tags:GetArrayNum()+1]=U.tag(current.mark)end
  if current.c.fake_percent>0 then tags[tags:GetArrayNum()+1]=U.tag('Object.Property.Mark.Fake')end
 end)
 A.hook(prefix..'DetermineMoneyModifiers',function(_,rules,out)
  if current and current.c.kind=='no_ink'then U.unwrap(out):Add(U.tag('Object.Modifier.Splatted'),{Min=.5,Max=1})end
 end)
 A.hook(prefix..'Get Money Packs Range',function()
  if current and(current.c.kind=='packs'or current.c.plastic_block)and current.c.kind~='no_goo'then return{Min=25,Max=50}end
 end)
 A.hook(prefix..'CreateAndAddNewBillGenerator',function(_,target,tags,range)
  local ctx=current;if not ctx then return end
  local denomination,mark
  each(U.unwrap(tags),function(choice)each(choice.Tags.GameplayTags,function(tag)local name=U.tagName(tag);if name:find('Object.Property.Denomination.',1,true)==1 then denomination=name elseif name:find('Object.Property.Mark.',1,true)==1 then mark=name end end)end)
  if not mark then ctx.localCounts=ctx.localCounts or{};ctx.localCounts[denomination]=U.unwrap(range).Min;return end
  local percent=mark=='Object.Property.Mark.Fake'and ctx.c.fake_percent or ctx.c.marked_percent
  local n=math.ceil(((ctx.localCounts or{})[denomination]or 0)*percent/100)
  local array=U.unwrap(target);if array:GetArrayNum()>0 then local g=U.unwrap(array[array:GetArrayNum()]);g.ObjectsCount.Min=n;g.ObjectsCount.Max=n end
 end)
end
function N.generate(world,q,p,c)
 N.install();assert(not current,'Nested story generation')
 local g=A.load('/Script/Engine.Default__SubsystemBlueprintLibrary'):GetWorldSubsystem(world,A.load('/Game/Core/Quests/Generation/BP_QuestGenerator.BP_QuestGenerator_C'))
 assert(U.valid(g),'Native money generator unavailable')
 local ctx={p=p,c=c,rows=rows(p,c),counts={},mark=({'Object.Property.Mark.Police','Object.Property.Mark.BanditCorpA','Object.Property.Mark.BanditCorpB','Object.Property.Mark.Bandits'})[math.random(4)]}
 assert(#ctx.rows>0,'No eligible story banknotes')
 local snapshot={};local settings={AdditionalMoneyValuePercent={Min=5,Max=15},MarkedMoneyPercent={Min=100,Max=100},CurrencyMixProbability=0,CoinsAddProbability=0,RareMoneyChance=0,RareCoinChance=0,UniqueObjectAddProbability=0}
 for key,value in pairs(settings)do if type(value)=='table'then snapshot[key]={Min=g[key].Min,Max=g[key].Max}else snapshot[key]=g[key]end;g[key]=value end
 local rules={FName(c.rule),FName('no-coins')}
 if c.kind=='clean'then rules[#rules+1]=FName('money-clean-dry')end
 if c.kind=='no_goo'then rules[#rules+1]=FName('no-chemical-stained')end
 if c.kind=='no_ink'then rules[#rules+1]=FName('not-ink-stained')end
 if c.trash then rules[#rules+1]=FName('no-trash')end
 current=ctx
 local ok,err=xpcall(function()
  local requests=g:GenerateStartingMoney(U.tag(p.tag),{Value=c.value,SubValue=0},rules)
  q.Info.StartingObjects:Empty()
  for i,request in ipairs(requests)do q.Info.StartingObjects[i]=U.unwrap(request)end
  assert(q.Info.StartingObjects:GetArrayNum()>0,'Native story delivery is empty')
 end,debug.traceback)
 current=nil;for key,value in pairs(snapshot)do g[key]=value end
 assert(ok,err)
 U.log('Native story shipment '..p.code..' outer='..c.delivery_container..' genuine='..ctx.genuine..' required='..c.value)
 return ctx
end
return N
