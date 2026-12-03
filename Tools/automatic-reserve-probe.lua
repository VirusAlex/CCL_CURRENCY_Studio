-- Focused native validation of the actual twelve-slot package from the builder.
local k=require('UEHelpers').GetKismetSystemLibrary()
local project=assert(k:GetCommandLine():ToString():match('%-CurrencyFrameworkProject="([^"]+)"'))
local f=assert(io.open(project..'/Tools/currency-runtime-probe.lua','r'))
local source=f:read('*a');f:close()
source=source:gsub('/Tools/currency%-t3%-feed%-check.lua','/Tools/automatic-reserve-check.lua')
source=source:gsub('worldFrames<540','worldFrames<60')
_G.CurrencyT3FeedCheck=true
assert(load(source,debug.getinfo(1,'S').source))()
