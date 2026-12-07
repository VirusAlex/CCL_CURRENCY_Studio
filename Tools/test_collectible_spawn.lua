-- Isolated contract tests for PR #2, no game/API/profile needed.
local path=assert(arg[1],'Usage: lua test_collectible_spawn.lua CFSpawn.lua')
local registry={ready=true,packs={},order={}};local messages,binds,spawns={},{},{}
local pawn={IsValid=function()return true end,K2_GetActorLocation=function()return{X=10,Y=20,Z=30}end,GetActorForwardVector=function()return{X=1,Y=0,Z=0}end,GetActorRightVector=function()return{X=0,Y=1,Z=0}end}
local helper={GetGameInstance=function()return{GetWorld=function()return{}end}end,GetGameplayStatics=function()return{GetPlayerPawn=function()return pawn end}end}
package.loaded.CFUtil={valid=function(v)return v and v:IsValid()end,log=function(s)messages[#messages+1]=s end}
package.loaded.CFAssets={};package.loaded.CFRegistry=registry;package.loaded.UEHelpers=helper
Key={F7=7,F8=8,F9=9};ModifierKey={CONTROL=1}
RegisterKeyBind=function(key,mods,callback)assert(mods[1]==1 and #mods==1);assert(not binds[key]);binds[key]=callback end
ExecuteInGameThread=function(fn)fn()end
local S=assert(loadfile(path))();local nativeBill=S.bill
S.bill=function(world,d,pos,fake)spawns[#spawns+1]={d=d,pos=pos,fake=fake};return{}end
local regular={tag='CUR.10',value=10,collectible=false};local rare={tag='CUR.10',value=10,collectible=true};local rare2={tag='ALT.5',value=5,collectible=true}
registry.packs={{collectible_denominations={},regular_denominations={regular}}}
S.previewCollectibles();assert(#spawns==0 and messages[#messages]=='No collectible bills are registered')
registry.packs={{collectible_denominations={rare},regular_denominations={regular}},{collectible_denominations={rare2}},{collectible_denominations={}}}
registry.order={regular};S.previewCollectibles();assert(#spawns==2 and spawns[1].d==rare and spawns[2].d==rare2)
for _,v in ipairs(spawns)do assert(v.fake==false and v.pos.X==180 and v.pos.Z==50)end
assert(spawns[2].pos.Y-spawns[1].pos.Y==23)
S.install();assert(binds[7]and binds[8]and binds[9]and #spawns==2,'Registration spawned money automatically')
spawns={};binds[7]();assert(#spawns==2 and spawns[1].d==rare and not spawns[1].fake)
spawns={};binds[8]();assert(#spawns==1 and spawns[1].d==regular and not spawns[1].fake)
spawns={};binds[9]();assert(#spawns==1 and spawns[1].fake)
registry.ready=false;spawns={};binds[7]();assert(#spawns==0 and messages[#messages]:find('not initialized',1,true))
registry.ready=true;pawn=nil;binds[7]();assert(#spawns==0 and messages[#messages]:find('Load a game',1,true))
assert(type(nativeBill)=='function')
print('COLLECTIBLE_SPAWN_UNIT_PASS no-auto-spawn no-collectibles multi-currency same-value-variant genuine-only spacing CtrlF7 F8-F9-unchanged no-world not-ready')
