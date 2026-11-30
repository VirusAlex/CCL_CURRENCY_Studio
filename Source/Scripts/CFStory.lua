-- Finite authored chains backed by real cooked QuestPreset assets.
local U=require('CFUtil');local A=require('CFAssets');local R=require('CFRegistry');local H=require('UEHelpers')
local S={chains={},ready=false,references={},byReference={},presets={}};local busy=false
local function each(array,fn)for i=1,array:GetArrayNum()do fn(U.unwrap(array[i]))end end
local function reference(info)return info.Description:ToString():match('Contract reference: ([%w_%-]+)%.')end
local function savedTag(info)
 local found;each(info.GameplayTags.GameplayTags,function(tag)local name=U.tagName(tag);if S.references[name]then found=name end end);return found
end
function S.owned(q)return savedTag(q.Info)~=nil end
function S.status(subsystem,tag)
 local ref=assert(S.references[tag]);local found
 for _,array in ipairs({subsystem.ActiveQuests,subsystem.AvailableQuests})do
  each(array,function(q)if U.valid(q)and savedTag(q.Info)==tag then found=q end end)
 end
 if found then return 'existing',found end
 local finished=false;subsystem.FinishedQuests:ForEach(function(_,v)if savedTag(U.unwrap(v).QuestInfo)==tag then finished=true end end)
 return finished and'finished'or'missing'
end
local function generator(q,d,count,wet)
 local g=A.retain(StaticConstructObject(A.load('/Script/CashCleanerSim.CompositionGenerator_Universal'),q))
 g:SetupObjects(H.GetKismetSystemLibrary():Conv_ClassToSoftClassReference(A.load('/Game/Core/Objects/BP_MoneyBill.BP_MoneyBill_C')),{Min=count,Max=count})
 g.Tags[1]={Selector=0,Count=1};g.Tags[1].Tags.GameplayTags[1]=U.tag(d.tag)
 if wet then g.Modifiers:Add(U.tag('Object.Modifier.Wet'),{Min=1,Max=1});g.Modifiers:Add(U.tag('Object.Modifier.Dirty'),{Min=.5,Max=.5})end
 return g
end
local function configure(p,chapter)
 local loader=H.GetKismetSystemLibrary()
 local preset=A.retain(loader:LoadAsset_Blocking(loader:Conv_SoftObjPathToSoftObjRef(loader:MakeSoftObjectPath(chapter.asset))));local q=preset.questTemplate
 assert(U.valid(q)and q.Objectives:GetArrayNum()==1,'Invalid native story preset')
 local text=A.load('/Script/Engine.Default__KismetTextLibrary');local k=H.GetKismetSystemLibrary()
 q.Info.Difficulty=chapter.difficulty;q.Info.bReputationLevelRequirementSet=true;q.Info.ReputationLevelRequirement=chapter.reputation_level
 q.Info.bLimitedAvailability=false;q.Info.bLimitedTime=false;q.Info.StartingObjectsDeliveryDuration=0;q.Info.bCustomRewardsDescriptionSet=false
 q.StartActions:Empty();q.FinishActions:Empty();q.Info.FinishDialogues:Empty()
 local d=assert(R.denominations[chapter.denomination])
 q.Info.StartingObjects:Empty();q.Info.StartingObjects[1]={objectClass=k:Conv_ClassToSoftClassReference(A.load('/Game/Core/Objects/BP_MoneyBag.BP_MoneyBag_C')),ObjectsCount={Min=1,Max=1}}
 local request=q.Info.StartingObjects[1];request.CompositionGenerators[1]=generator(q,d,chapter.bill_count,chapter.wet)
 if chapter.kind=='sort'and #p.denominations>1 then local other=p.denominations[1];if other==d then other=p.denominations[2]end;request.CompositionGenerators[2]=generator(q,other,50,false)end
 local o=q.Objectives[1];o.DesiredMoneyCurrency.TagName=FName(p.tag);o.DesiredMoneyValueV2.Value=chapter.value;o.DesiredMoneyValueV2.SubValue=0
 o.ValidationRules:Empty();o.ValidationRules[1]=FName(chapter.rule);o.ValidationRules[2]=FName('money-clean-dry')
 if chapter.kind=='packs'then o.ValidationRules[3]=FName('packs')end
 o.bCustomDescriptionSet=false;o.bConsumeObjects=true;o.bCustomZoneTagSet=false;o.ActivationRule=0
 q.GlobalSuccessCondition=3;q.GlobalSuccessConditionMinimum=0;q.GlobalFailCondition=1
 each(q.Info.Rewards,function(reward)
  if reward:IsA(A.load('/Script/CashCleanerSim.QuestReward_CryptoCurrency'))then reward.CryptoCurrency=chapter.crypto end
  if reward:IsA(A.load('/Script/CashCleanerSim.QuestReward_Reputation'))then reward.Reputation=chapter.reputation end
 end)
 q.Info.FailurePenalty:Empty();q.Info.CancelFee:Empty()
 return preset
end
function S.prepare(subsystem)
 for _,chain in ipairs(S.chains)do for _,chapter in ipairs(chain.chapters)do
  local preset=assert(S.presets[chapter.tag]);subsystem.QuestPresetsMap:Add(U.tag(chapter.tag),preset)
 end end
end
function S.create(world,subsystem,p,chapter)
 S.prepare(subsystem)
 local q=A.retain(S.presets[chapter.tag]:ConstructQuest(subsystem,FName('CFStory_'..p.id..'_'..chapter.chapter),true))
 assert(U.valid(q)and q:IsInitialized(),'Native story construction failed')
 U.log('Native story constructed: '..chapter.reference)
 subsystem:RegisterQuest(q);assert(S.status(subsystem,chapter.tag)=='existing','Native story registration failed')
 U.log('Story available: '..chapter.reference);return q
end
function S.reconcile(world)
 if busy or #S.chains==0 then return end
 local subs=A.load('/Script/Engine.Default__SubsystemBlueprintLibrary');local quests=subs:GetWorldSubsystem(world,A.load('/Script/CashCleanerSim.QuestSubsystem'))
 local player=H.GetGameplayStatics():GetPlayerController(world,0)
 if not U.valid(quests)or not U.valid(player)or not U.valid(player.PlayerState)or not U.valid(player.Pawn)then return end
 busy=true;local ok,err=xpcall(function()
  local states={};quests.FinishedQuests:ForEach(function(_,v)local tag=savedTag(U.unwrap(v).QuestInfo);if tag then states[tag]='finished'end end)
  for _,array in ipairs({quests.ActiveQuests,quests.AvailableQuests})do each(array,function(q)if U.valid(q)then local tag=savedTag(q.Info);if tag then states[tag]='existing'end end end)end
  for _,chain in ipairs(S.chains)do for _,chapter in ipairs(chain.chapters)do
   local state=states[chapter.tag]or'missing'
   if state~='finished'then if state=='missing'and player.PlayerState.ReputationLevel>=chapter.reputation_level then S.create(world,quests,chain.pack,chapter)end;break end
  end end
 end,debug.traceback);busy=false;if not ok then error(err)end
end
function S.install()
 for _,p in ipairs(R.packs)do if p.story_quests and p.story_quests.enabled then
  local chapters=assert(loadfile(p.root..'/story.lua'))();assert(#chapters==p.story_quests.count and #chapters<=100)
  for _,chapter in ipairs(chapters)do
   S.references[chapter.tag]=chapter.reference;S.byReference[chapter.reference]=chapter.tag;S.presets[chapter.tag]=configure(p,chapter)
  end
  S.chains[#S.chains+1]={pack=p,chapters=chapters}
 end end
 S.ready=true
 if #S.chains>0 then
  RegisterLoadMapPostHook(function(_,world)
   world=U.unwrap(world);if U.valid(world)then local subs=A.load('/Script/Engine.Default__SubsystemBlueprintLibrary'):GetWorldSubsystem(world,A.load('/Script/CashCleanerSim.QuestSubsystem'));if U.valid(subs)then S.prepare(subs)end end
  end)
  LoopInGameThreadAfterFrames(60,function()
   local ok,err=xpcall(function()
    local gi=H.GetGameInstance();if not U.valid(gi)then return end
    local transition=A.load('/Script/Engine.Default__SubsystemBlueprintLibrary'):GetGameInstanceSubsystem(gi,A.load('/Script/CashCleanerSim.TransitionSubsystem'))
    if U.valid(transition)and transition:IsTransiting()then return end
    local world=gi:GetWorld();if not U.valid(world)or not world:GetFullName():find('GasholderSandbox',1,true)then return end
    if S.world~=world:GetAddress()then S.world=world:GetAddress();S.warmup=0 end;S.warmup=S.warmup+1;if S.warmup>=5 then S.reconcile(world)end
   end,debug.traceback)
   if not ok then U.log('Story quests stopped: '..err);return true end
  end)
 end
 U.log('Story chains enabled: '..#S.chains)
end
return S
