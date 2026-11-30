local U=require('CFUtil');local A=require('CFAssets')
local R={packs={},denominations={},currencies={},order={}};local prefix='/Game/Core/Objects/System/FL_InteractiveObject.FL_InteractiveObject_C:'
local stateQuery
function R.fromState(id,world)
 local previous=stateQuery;local request={};stateQuery=request
 local ok,err=pcall(function()R.lib:GetDenominationFromState(id,world,{},{})end)
 stateQuery=previous;if not ok then error(err)end
 return request.valid and R.denominations[request.name]or nil
end
function R.load(root)
 local seen={};local ids=assert(loadfile(root..'/CurrencyPacks/packs.lua'))()
 for _,id in ipairs(ids)do
  assert(id:match('^[%w_%-]+$'),'Invalid currency pack folder')
  local p=assert(loadfile(root..'/CurrencyPacks/'..id..'/currency.lua'))()
  assert(p.schema_version==1 and p.id==id and type(p.usd_rate)=='number'and p.usd_rate>0,'Invalid currency schema/rate')
  assert(p.tag:match('^Object%.Property%.Denomination%.[%w_]+$')and not seen[p.tag],'Invalid/duplicate currency tag')
  seen[p.tag]=true;p.root=root..'/CurrencyPacks/'..id
  R.packs[#R.packs+1]=p;R.currencies[p.tag]=p
  local previous=-1
  for i,d in ipairs(p.denominations)do
   assert(d.tag:sub(1,#p.tag+1)==p.tag..'.'and not seen[d.tag],'Invalid/duplicate denomination tag')
   assert(math.type(d.value)=='integer'and d.value>previous and d.value<=2147483647,'Denominations must increase')
   previous=d.value;seen[d.tag]=true;d.pack=p;d.index=i-1
   local tape=p.pack_tapes and p.pack_tapes[d.value]
   if tape then
    assert(type(tape.tag)=='string'and not tape.tag:find('^'..p.tag:gsub('%.','%%.')..'%.'),'Tape donor must be a native denomination')
    d.pack_tape_tag=tape.tag;d.pack_tape_color=tape.color
    if tape.color then for _,channel in ipairs({'R','G','B','A'})do local value=tape.color[channel];assert(type(value)=='number'and value>=0 and value<=1,'Invalid tape colour channel')end end
   end
   for _,path in ipairs({d.texture,d.uv})do
    assert(not path:find('..',1,true)and not path:match('^[/\\]')and not path:find(':',1,true),'Unsafe texture path')
    local f=assert(io.open(p.root..'/'..path,'rb'));f:close()
   end
   R.denominations[d.tag]=d;R.order[#R.order+1]=d
  end
 end
 assert(#R.order>0,'No currency denominations enabled')
end
function R.install(world)
 R.lib=A.load('/Game/Core/Objects/System/FL_InteractiveObject.FL_InteractiveObject_C'):GetCDO()
 local tags=StaticFindObject('/Script/GameplayTags.Default__BlueprintGameplayTagLibrary')
 for _,d in ipairs(R.order)do assert(tags:MatchesTag(U.tag(d.tag),U.tag(d.pack.tag),false),'Startup tag absent: '..d.tag..'; run Setup and restart')end
 RegisterHook(prefix..'GetCurrencies',function(_,w,out)
  local map=U.unwrap(out);for _,p in ipairs(R.packs)do map:Add(U.tag(p.tag),p.code)end
 end)
 RegisterHook(prefix..'GetDenominations',function(_,w,bills,coins,rare)
  local map=U.unwrap(bills)
  for _,d in ipairs(R.order)do map:Add(U.tag(d.tag),{currency=U.tag(d.pack.tag),Value={Value=d.value,SubValue=0}})end
 end)
 RegisterHook(prefix..'GetCurrencySymbol',function(_,currency,w,out)
  local p=R.currencies[U.tagName(currency)];if p then out:set(p.symbol)end
 end)
 RegisterHook(prefix..'GetDenominationIndex',function(_,denomination,w,out)
  local d=R.denominations[U.tagName(denomination)];if d then out:set(d.index)end
 end)
 -- Read FName while its native out-struct is live. This UE4SS build does not
 -- copy TagName into the plain Lua table returned by a reflected struct call.
 RegisterHook(prefix..'GetDenominationFromState',function(_,id,w,valid,denomination)
  if stateQuery then stateQuery.valid=U.unwrap(valid);stateQuery.name=U.tagName(denomination)end
 end)
 -- Native money aggregation/conversion reads project settings, not the BP maps.
 local settings=StaticFindObject('/Script/CashCleanerSim.Default__ProjectSettings')
 assert(U.valid(settings),'Money conversion settings unavailable')
 -- Native rates are currency units per USD (JPY=100), whereas pack data
 -- expresses USD per currency unit for clarity.
 for _,p in ipairs(R.packs)do settings.MoneyCurrencyConversionRate:Add(U.tag(p.tag),1/p.usd_rate)end
 R.ready=true;U.log('Registered '..#R.packs..' currencies / '..#R.order..' denominations')
end
return R
