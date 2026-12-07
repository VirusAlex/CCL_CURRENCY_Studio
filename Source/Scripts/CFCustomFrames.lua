-- Swap the native artwork texture on each generated frame without changing its border.
local A=require('CFAssets')
local U=require('CFUtil')
local C={}
local artworkMaterial='/Game/Art/AllMoneyCompendium/MI_AllMoneyCompendium.MI_AllMoneyCompendium'

function C.apply(actor,pack)
 local filename=pack.frame_collectible and 'collectible.png' or 'regular.png'
 local path=pack.root..'/CollectionFrames/'..filename
 local file=io.open(path,'rb')
 if not file then return end
 file:close()
 local mesh=actor.StaticMesh
 local native=A.load(artworkMaterial)
 for i=0,mesh:GetNumMaterials()-1 do
  local existing=mesh:GetMaterial(i)
  if U.valid(existing) and existing:GetAddress()==native:GetAddress() then
   local texture=A.texture(actor,path)
   local library=StaticFindObject('/Script/Engine.Default__KismetMaterialLibrary')
   local material=library:CreateDynamicMaterialInstance(actor,native,FName('CFCustomFrameArtwork'),0)
   local parameter=FName('Tex')
   assert(U.valid(material) and U.valid(material:K2_GetTextureParameterValue(parameter)),
          'Native collection frame artwork parameter unavailable')
   material:SetTextureParameterValue(parameter,texture)
   mesh:SetMaterial(i,material)
   return function()if U.valid(mesh)then mesh:SetMaterial(i,existing)end end
  end
 end
 error('Native collection frame artwork material unavailable')
end

return C
