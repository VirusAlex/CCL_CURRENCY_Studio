local H=require('UEHelpers');local U=require('CFUtil');local A=require('CFAssets');local R=require('CFRegistry')
local C={};local log,world,pile;local frames=0
function C.start(w,write,folder)
 world,log=w,write
 assert(#R.order==12,'Expected the builder-expanded twelve-denomination package')
 assert(not U.valid(StaticFindObject('/Script/Engine.NewCurrencyInterop1')),'Foreign core unexpectedly loaded')
 local P=require('CFPiles');local counts={}
 for _,mode in ipairs({'Bill','Pack','Dryer'})do
  local visited={};local n=0;local system=P.systems[mode]
  for i=1,system.EmitterHandles:GetArrayNum()do local emitter=system.EmitterHandles[i].VersionedInstance.Emitter
   if U.valid(emitter)then for v=1,emitter.VersionData:GetArrayNum()do local renderers=emitter.VersionData[v].RendererProperties
    for j=1,renderers:GetArrayNum()do local r=renderers[j];local addr=r:GetAddress()
     if not visited[addr]and r:GetFName():ToString():match('^CF_ReservedSlot')then n=n+1;visited[addr]=true end
    end
   end end
  end
  counts[mode]=n
 end
 assert(counts.Bill==36 and counts.Pack==24 and counts.Dryer==12,'A stale/wrong visual reserve was loaded')
 local materials=0
 for _,entry in ipairs(P.renderers)do
  local d=entry.denomination
  assert(entry.renderer.RendererVisibility==P.palette[d.tag],'Renderer palette mismatch')
  for i=1,entry.renderer.OverrideMaterials:GetArrayNum()do
   local m=entry.renderer.OverrideMaterials[i].ExplicitMat
   assert(U.valid(m)and m:K2_GetTextureParameterValue(FName('Money BaseColor')):GetAddress()==A.texture(world,d.pack.root..'/'..d.texture):GetAddress(),'Renderer texture mismatch')
   materials=materials+1
  end
 end
 local pool=require('CFSpawn').pool(world);local k=H.GetKismetSystemLibrary()
 local bank=StaticFindObject('/Script/Engine.Default__SubsystemBlueprintLibrary'):GetWorldSubsystem(world,A.load('/Script/CashCleanerSim.InteractiveObjectBank'))
 local pos={X=57000,Y=51000,Z=20000}
 pile=pool:GetObject(k:Conv_ClassToSoftClassReference(A.load('/Game/Core/Objects/BP_MoneyPile.BP_MoneyPile_C')),{},{X=pos.X,Y=pos.Y,Z=pos.Z},{Pitch=0,Yaw=0,Roll=0},false)
 pile.CompositionComponent:ResetMaxInnerStatesCount()
 for _,d in ipairs(R.order)do
  local gen=StaticConstructObject(A.load('/Script/CashCleanerSim.CompositionGenerator_Universal'),pile)
  gen:SetupObjects(k:Conv_ClassToSoftClassReference(A.load('/Game/Core/Objects/BP_MoneyBill.BP_MoneyBill_C')),{Min=128,Max=128})
  gen.Tags[1]={Selector=0,Count=1};gen.Tags[1].Tags.GameplayTags[1]=U.tag(d.tag)
  gen:Generate(pile.CompositionComponent,pool,bank)
 end
 local id=pile:SerializeStateToBank();pile:ReturnToPool(0)
 pile=pool:GetObjectFromId(id,pos,{Pitch=0,Yaw=0,Roll=0},false)
 pile.Sphere:SetSimulatePhysics(false);pile.Sphere:SetEnableGravity(false)
 assert(pile.CompositionComponent.AtomicStatesCount==1536)
 log('AUTO_RESERVE_NATIVE_BOUND capacity=12 Bill=36 Pack=24 Dryer=12 materials='..materials..' runtime=unchanged')
end
function C.tick()
 frames=frames+1;if frames<120 then return false end
 assert(U.valid(pile)and pile.CompositionComponent.AtomicStatesCount==1536,'Native composition changed')
 local lib=A.load('/Script/Niagara.Default__NiagaraDataInterfaceArrayFunctionLibrary')
 local values=U.unwrap(lib:GetNiagaraArrayInt32(pile.Niagara,FName('denomination')))
 local seen={};local expected={};for _,d in ipairs(R.order)do expected[require('CFPiles').palette[d.tag]]=true end
 for i=1,require('LineUtil').count(values)do local v=U.unwrap(values[i]);assert(expected[v],'Invalid visual index');seen[v]=true end
 local n=0;for _ in pairs(seen)do n=n+1 end;assert(n==12,'Missing denomination in native visual array')
 log('AUTO_RESERVE_NATIVE_PASS capacity=12 denominations=12 atomic=1536 frames=120')
 return true
end
return C
