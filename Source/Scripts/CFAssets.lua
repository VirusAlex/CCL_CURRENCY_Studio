local U=require('CFUtil');local H=require('UEHelpers')
local A={};local cache,owner={},nil
function A.retain(o)
 assert(U.valid(o),'Cannot retain missing currency asset')
 if not U.valid(owner)then
  local cls=StaticFindObject('/Script/Engine.ObjectLibrary')
  owner=StaticConstructObject(cls,cls:GetOuter(),FName('CurrencyFrameworkReferences'),0,0x40000000)
  assert(U.valid(owner)and owner:HasAnyInternalFlags(0x40000000),'Currency reference root unavailable')
  owner.bUseWeakReferences=false
 end
 for i=1,owner.Objects:GetArrayNum()do if owner.Objects[i]:GetAddress()==o:GetAddress()then return o end end
 owner.Objects[owner.Objects:GetArrayNum()+1]=o;return o
end
function A.load(path)
 if U.valid(cache[path])then return cache[path]end
 local o=StaticFindObject(path)
 if not U.valid(o)then
  if path:match('_C$')then
   local k=H.GetKismetSystemLibrary()
   o=k:LoadClassAsset_Blocking(k:Conv_SoftClassPathToSoftClassRef(k:MakeSoftClassPath(path)))
  else o=LoadAsset(path)end
 end
 assert(U.valid(o),'Currency asset unavailable: '..path)
 cache[path]=A.retain(o);return o
end
function A.texture(world,path)
 if U.valid(cache[path])then return cache[path]end
 local r=StaticFindObject('/Script/Engine.Default__KismetRenderingLibrary')
 local o=r:ImportFileAsTexture2D(world,path)
 assert(U.valid(o),'Currency PNG unavailable: '..path)
 cache[path]=A.retain(o);return o
end
return A
