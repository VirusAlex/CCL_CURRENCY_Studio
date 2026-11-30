local U=require('CFUtil');local A=require('CFAssets');local R=require('CFRegistry')
local V={cache={}};local lib,packClass
local function packParent(world,d,fake)
 return lib['Get Desired Pack Material'](lib,false,fake,U.tag(d.pack_tape_tag or'Object.Property.Denomination.USD.10'),world)
end
function V.material(world,d,mode,fake)
 local key=d.tag..'/'..mode..'/'..tostring(fake)
 if U.valid(V.cache[key])then return V.cache[key]end
 local donor
 local donorTag=U.tag((mode=='Pack'and d.pack_tape_tag)or'Object.Property.Denomination.USD.10')
 if mode=='Bill'then donor=lib['Get Desired Bill Material'](lib,false,fake,false,donorTag,world)
 else donor=lib['Get Desired Pack Material'](lib,false,fake,donorTag,world)end
 assert(U.valid(donor),'Missing currency material donor')
 local m=StaticFindObject('/Script/Engine.Default__KismetMaterialLibrary'):CreateDynamicMaterialInstance(world,donor,FName('CF_'..d.pack.code..'_'..d.index..'_'..mode..'_'..tostring(fake)),0)
 A.retain(m)
 m:SetTextureParameterValue(FName('Money BaseColor'),A.texture(world,d.pack.root..'/'..d.texture))
 m:SetTextureParameterValue(FName('MoneyFactoryMark'),A.texture(world,d.pack.root..'/'..(fake and d.pack.fake_uv or d.uv)))
 if mode=='Pack'and d.pack_tape_color then m:SetVectorParameterValue(FName('TapeColorB'),d.pack_tape_color)end
 V.cache[key]=m;return m
end
function V.applyPackTape(world,m,d)
 -- Native pack parents supply both the paper colour and denomination stripe.
 -- Use the same resolved colours for the Niagara pack-pile materials.
 local reference=V.material(world,d,'Pack',false)
 for _,name in ipairs({'TapeColorA','TapeColorB'})do m:SetVectorParameterValue(FName(name),reference:K2_GetVectorParameterValue(FName(name)))end
end
function V.updatePack(a)
 -- Mesh.CreateDynamicMaterialInstance reuses a MID supplied as its parent.
 -- Return a native immutable parent to BP_MoneyPack, then decorate its OWN MIDs.
 -- Otherwise native Mixed handling overwrites the shared palette cache.
 for _,side in ipairs({'Top','Bottom'})do
  local d=R.denominations[U.tagName(a[side..'Denomination'])];local m=a[side..'Material']
  if d and U.valid(m)then
   m:SetTextureParameterValue(FName('Money BaseColor'),A.texture(a,d.pack.root..'/'..d.texture))
   m:SetTextureParameterValue(FName('MoneyFactoryMark'),A.texture(a,d.pack.root..'/'..(a[side..'Fake']and d.pack.fake_uv or d.uv)))
   -- Native Mixed handling owns the neutral tape. Custom colours apply only
   -- when the native pack says its contents are homogeneous.
   if not a.GameplayTags:HasTag(U.tag('Object.Property.Mixed'),false)then V.applyPackTape(a,m,d)end
  end
 end
end
function V.install()
 lib=A.load('/Game/Core/Objects/System/FL_Visual.FL_Visual_C'):GetCDO()
 packClass=A.load('/Game/Core/Objects/BP_MoneyPack.BP_MoneyPack_C')
 RegisterHook('/Game/Core/Objects/System/FL_Visual.FL_Visual_C:Get Desired Bill Material',function(_,rare,fake,mark,denom,w)
  local d=R.denominations[U.tagName(denom)]
  if d then return V.material(U.unwrap(w),d,'Bill',U.unwrap(fake))end
 end)
 RegisterHook('/Game/Core/Objects/System/FL_Visual.FL_Visual_C:Get Desired Pack Material',function(_,rare,fake,denom,w)
  local d=R.denominations[U.tagName(denom)]
  if d then
   local context=U.unwrap(w)
   if U.valid(context)and context:IsA(packClass)then return packParent(context,d,U.unwrap(fake))end
   return V.material(context,d,'Pack',U.unwrap(fake))
  end
 end)
 RegisterHook('/Game/Core/Objects/BP_MoneyPack.BP_MoneyPack_C:UpdateMaterials',function(ctx)
  V.updatePack(U.unwrap(ctx))
 end)
end
return V
