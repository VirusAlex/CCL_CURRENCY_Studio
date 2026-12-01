local U=require('CFUtil');local A=require('CFAssets');local R=require('CFRegistry')
local P={systems={},renderers={}};local materialCache={}
local function material(world,d,donor,mode)
 local key=donor:GetFullName()..'/'..d.tag..'/'..mode
 if U.valid(materialCache[key])then return materialCache[key]end
 local m=StaticFindObject('/Script/Engine.Default__KismetMaterialLibrary'):CreateDynamicMaterialInstance(world,donor,FName('CFPile_'..d.pack.code..'_'..d.index..'_'..mode),0)
 A.retain(m)
 m:SetTextureParameterValue(FName('Money BaseColor'),A.texture(world,d.pack.root..'/'..d.texture))
 local uv=d.keep_native_uv and d.native_existing and require('CFVisuals').material(world,d,'Bill',false):K2_GetTextureParameterValue(FName('MoneyFactoryMark'))or A.texture(world,d.pack.root..'/'..d.uv)
 m:SetTextureParameterValue(FName('MoneyFactoryMark'),uv)
 if mode=='Pack'then require('CFVisuals').applyPackTape(world,m,d)end
 materialCache[key]=m;return m
end
local function extend(world,path,mode)
 local system=A.load(path);local count=0
 for i=1,system.EmitterHandles:GetArrayNum()do
  local emitter=system.EmitterHandles[i].VersionedInstance.Emitter
  if U.valid(emitter)then
   for v=1,emitter.VersionData:GetArrayNum()do
    local renderers=emitter.VersionData[v].RendererProperties
    for j=1,renderers:GetArrayNum()do
     local renderer=renderers[j]
     local slot=renderer.RendererVisibility-10000
     local d=R.order[slot]
     if d and renderer:GetClass():GetFName():ToString()=='NiagaraMeshRendererProperties'then
      A.retain(renderer)
      for slot=1,renderer.OverrideMaterials:GetArrayNum()do
       local donor=renderer.OverrideMaterials[slot].ExplicitMat
       assert(U.valid(donor),'Pile renderer has no material donor')
       renderer.OverrideMaterials[slot].ExplicitMat=material(world,d,donor,mode)
      end
      count=count+1
      P.renderers[#P.renderers+1]={renderer=renderer,denomination=d,mode=mode,system=system}
     end
    end
   end
  end
 end
 assert(count>0,'No extendable Niagara pile renderers: '..path)
 P.systems[mode]=system;U.log('Extended '..mode..' pile: '..count..' Niagara renderers')
end
function P.install(world)
 -- Separate from machine/UI denomination indices. Native Niagara renderers use
 -- global material visibility IDs, and never consume per-currency indices.
 for i,d in ipairs(R.order)do d.pileIndex=10000+i end
 RegisterHook('/Game/Core/Objects/System/FL_InteractiveObject.FL_InteractiveObject_C:GetBillDenominationIndices',function(_,denominations,w,out)
  local tags,indices=U.unwrap(denominations),U.unwrap(out)
  for i=1,tags:GetArrayNum()do
   local d=R.denominations[U.tagName(tags[i])]
   if d then indices[i]=d.pileIndex end
  end
 end)
 extend(world,'/Game/Art/FX/NS_MoneyPile.NS_MoneyPile','Bill')
 extend(world,'/Game/Art/FX/NS_MoneyPacksPile.NS_MoneyPacksPile','Pack')
 extend(world,'/Game/Art/FX/NS_MoneyDryer.NS_MoneyDryer','Dryer')
 P.ready=true
end
return P
