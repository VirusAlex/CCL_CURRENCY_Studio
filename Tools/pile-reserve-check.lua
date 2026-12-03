-- Six reserve sizes, eight authored denominations, sixteen real native 30k piles.
-- No per-bill Lua processing during measurements. Time source is native wall time.
local H=require('UEHelpers');local U=require('CFUtil');local A=require('CFAssets');local R=require('CFRegistry')
local C={};local world,log,folder,pool,bank,k,g,pc,capacity,camera,config
local phase,phaseStart,last,frame='baseline-warmup',nil,nil,0
local piles,results,samples={},{},{}
-- Away from level walls/posters so all sixteen piles have an unobstructed view.
local center={X=500000,Y=500000,Z=100000}
local function dump(v)
 if type(v)=='table'then local o={};for key,value in pairs(v)do o[#o+1]='['..dump(key)..']='..dump(value)end;return'{'..table.concat(o,',')..'}'end
 return type(v)=='string'and string.format('%q',v)or tostring(v)
end
local function clock()return g:GetRealTimeSeconds(world)end
local function command(s)k:ExecuteConsoleCommand(world,s,pc)end
local function setPhase(name)
 phase=name;phaseStart=clock();last=nil;samples={};frame=0
 log('RESERVE_PHASE '..name)
 command('csvprofile event Reserve_'..capacity..'_'..name)
end
local function finishSample(name)
 local output=assert(io.open(folder..'/'..name..'-frames.csv','w'));output:write('frame,wall_ms\n')
 local sorted={};local total=0
 for i,ms in ipairs(samples)do output:write(string.format('%d,%.6f\n',i,ms));sorted[i]=ms;total=total+ms end;output:close()
 assert(#sorted>=5,'Too few measured frames '..name)
 table.sort(sorted)
 local row={frames=#sorted,duration_seconds=total/1000,mean_ms=total/#sorted,
  median_ms=sorted[math.ceil(#sorted*.5)],p95_ms=sorted[math.ceil(#sorted*.95)],p99_ms=sorted[math.ceil(#sorted*.99)],max_ms=sorted[#sorted],fps=1000*#sorted/total}
 results[name]=row
 log(string.format('RESERVE_RESULT %s capacity=%d frames=%d fps=%.2f mean=%.3f p95=%.3f p99=%.3f max=%.3f',name,capacity,row.frames,row.fps,row.mean_ms,row.p95_ms,row.p99_ms,row.max_ms))
end
local function createPile(index)
 local pos={X=center.X+((index-1)%4-1.5)*380,Y=center.Y+(math.floor((index-1)/4)-1.5)*380,Z=center.Z}
 local soft=k:Conv_ClassToSoftClassReference(A.load('/Game/Core/Objects/BP_MoneyPile.BP_MoneyPile_C'))
 local pile=pool:GetObject(soft,{},pos,{Pitch=0,Yaw=0,Roll=0},false)
 assert(U.valid(pile));pile.CompositionComponent:ResetMaxInnerStatesCount()
 local begin=os.clock()
 for _,d in ipairs(R.order)do
  local generator=StaticConstructObject(A.load('/Script/CashCleanerSim.CompositionGenerator_Universal'),pile)
  generator:SetupObjects(k:Conv_ClassToSoftClassReference(A.load('/Game/Core/Objects/BP_MoneyBill.BP_MoneyBill_C')),{Min=3750,Max=3750})
  generator.Tags[1]={Selector=0,Count=1};generator.Tags[1].Tags.GameplayTags[1]=U.tag(d.tag)
  generator:Generate(pile.CompositionComponent,pool,bank)
 end
 pile.CompositionComponent:Shuffle(false)
 local id=pile:SerializeStateToBank();pile:ReturnToPool(0)
 pile=pool:GetObjectFromId(id,pos,{Pitch=0,Yaw=0,Roll=0},false)
 assert(pile.CompositionComponent.AtomicStatesCount==30000,'Fixture pile does not have 30k bills')
 pile:SetFrozen(false);pile.Sphere:SetSimulatePhysics(false);pile.Sphere:SetEnableGravity(false)
 piles[index]=pile
 log(string.format('RESERVE_PILE index=%d count=30000 build_cpu_ms=%.3f',index,(os.clock()-begin)*1000))
end
local function validate()
 local niagara=A.load('/Script/Niagara.Default__NiagaraDataInterfaceArrayFunctionLibrary')
 local expected={};for _,d in ipairs(R.order)do expected[require('CFPiles').palette[d.tag]]=true end
 for index,pile in ipairs(piles)do
  assert(U.valid(pile)and pile.CompositionComponent.AtomicStatesCount==30000,'Pile count changed '..index)
  assert(pile.Niagara:GetAsset():GetAddress()==require('CFPiles').systems.Bill:GetAddress(),'Wrong pile system')
  local values=U.unwrap(niagara:GetNiagaraArrayInt32(pile.Niagara,FName('denomination')))
  local n=require('LineUtil').count(values);assert(n>=7000,'Insufficient native rendered entries '..index)
  local seen={};for i=1,n do local v=U.unwrap(values[i]);assert(expected[v],'Unknown denomination index');seen[v]=true end
  local count=0;for _ in pairs(seen)do count=count+1 end;assert(count==8,'Not all 8 denominations present')
  log('RESERVE_PILE_VALID index='..index..' atomic=30000 entries='..n..' denominations='..count)
 end
end
function C.start(w,write,f)
 world,log,folder=w,write,f;k=H.GetKismetSystemLibrary();g=H.GetGameplayStatics();pc=g:GetPlayerController(world,0)
 config=assert(loadfile(folder..'/reserve-config.lua'))();capacity=config.capacity
 assert(#R.order==8 and #R.packs==1 and R.packs[1].code=='RBT','Fixture must contain only 8 generated denominations')
 assert(not U.valid(StaticFindObject('/Script/Engine.NewCurrencyInterop1')),'Unexpected external currency core')
 local count=0;local visited={};local system=require('CFPiles').systems.Bill
 for i=1,system.EmitterHandles:GetArrayNum()do local emitter=system.EmitterHandles[i].VersionedInstance.Emitter
  if U.valid(emitter)then for v=1,emitter.VersionData:GetArrayNum()do local renderers=emitter.VersionData[v].RendererProperties
   for j=1,renderers:GetArrayNum()do local r=renderers[j];local addr=r:GetAddress()
    if not visited[addr]and r:GetFName():ToString():match('^CF_ReservedSlot')then count=count+1;visited[addr]=true end
   end
  end end
 end
 assert(count==config.bill_renderers,'Wrong delivered renderer reserve '..count..' expected '..config.bill_renderers)
 results.config={capacity=capacity,reserved_bill_renderers=count,denominations=8,piles=16,bills_per_pile=30000,
  resolution='1280x720',rhi='d3d11',timing='GameplayStatics.GetRealTimeSeconds',repetition=config.repetition,seed=20261203}
 pool=require('CFSpawn').pool(world)
 bank=StaticFindObject('/Script/Engine.Default__SubsystemBlueprintLibrary'):GetWorldSubsystem(world,A.load('/Script/CashCleanerSim.InteractiveObjectBank'))
 g:SetGamePaused(world,false)
 for _,s in ipairs({'r.VSync 0','t.MaxFPS 0','t.IdleWhenNotForeground 0','r.DynamicRes.OperationMode 0'})do command(s)end
 local view={X=center.X,Y=center.Y-1800,Z=center.Z+2400}
 -- Use an owned plain rotator; borrowed reflected math structs can be overwritten.
 local rotation={Pitch=math.deg(math.atan(-2400,1800)),Yaw=90,Roll=0}
 camera=world:SpawnActor(A.load('/Script/Engine.CameraActor'),view,rotation);camera.CameraComponent.FieldOfView=45
 camera:K2_SetActorLocationAndRotation(view,rotation,false,{},true)
 local pawn=g:GetPlayerPawn(world,0);pawn.CharacterMovement:DisableMovement();pawn:SetActorEnableCollision(false);pawn:SetActorHiddenInGame(true)
 pc:SetViewTargetWithBlend(camera,0,0,0,false)
 for _,offset in ipairs({{-650,-650},{650,-650},{-650,650},{650,650}})do
  local light=world:SpawnActor(A.load('/Script/Engine.PointLight'),{X=center.X+offset[1],Y=center.Y+offset[2],Z=center.Z+850},{Pitch=0,Yaw=0,Roll=0})
  light.PointLightComponent:SetIntensity(50000);light.PointLightComponent:SetAttenuationRadius(4000);light.PointLightComponent:SetCastShadows(false)
 end
 command('csvprofile start');setPhase('baseline-warmup')
 log('RESERVE_BEGIN capacity='..capacity..' renderers='..count..' generatedDenominations=8 targetBills=480000')
end
function C.tick()
 frame=frame+1;local now=clock();local elapsed=now-phaseStart
 if phase:match('%-sample$')then if last then samples[#samples+1]=(now-last)*1000 end;last=now end
 if phase=='baseline-warmup'and elapsed>=10 then setPhase('baseline-sample')
 elseif phase=='baseline-sample'and elapsed>=8 then finishSample('baseline');setPhase('spawning')
 elseif phase=='spawning'then
  createPile(#piles+1)
  if #piles==16 then
   validate();collectgarbage('collect');k:CollectGarbage()
   command('HighResShot 1 filename="'..folder..'/Setup16.png"')
   setPhase('visible-warmup')
  end
 elseif phase=='visible-warmup'and elapsed>=15 then
  pc:SetViewTargetWithBlend(camera,0,0,0,false)
  local pos=camera:K2_GetActorLocation();local rot=camera:K2_GetActorRotation()
  log(string.format('RESERVE_CAMERA position=%.2f,%.2f,%.2f rotation=%.2f,%.2f,%.2f',pos.X,pos.Y,pos.Z,rot.Pitch,rot.Yaw,rot.Roll))
  setPhase('visible-sample')
 elseif phase=='visible-sample'and elapsed>=20 then
  finishSample('visible');validate()
  for _,pile in ipairs(piles)do pile.Niagara:SetVisibility(false,false)end
  setPhase('hidden-warmup')
 elseif phase=='hidden-warmup'and elapsed>=3 then setPhase('hidden-sample')
 elseif phase=='hidden-sample'and elapsed>=8 then
  finishSample('hidden');for _,pile in ipairs(piles)do pile.Niagara:SetVisibility(true,false)end
  setPhase('capture-warmup')
 elseif phase=='capture-warmup'and elapsed>=2 then
  command('csvprofile stop')
  local f=assert(io.open(folder..'/reserve-results.lua','w'));f:write('return '..dump(results));f:close()
  command('HighResShot 1 filename="'..folder..'/SixteenPiles.png"')
  log('RESERVE_BENCHMARK_PASS capacity='..capacity..' piles=16 totalBills=480000');return true
 end
 return false
end
return C
