local U={}
function U.unwrap(v)
 if type(v)=='userdata'or(type(v)=='table'and type(v.type)=='function')then
  local t=v:type();if t=='RemoteUnrealParam'or t=='LocalUnrealParam'then return v:get()end
 end
 return v
end
function U.valid(v)v=U.unwrap(v);return v~=nil and v:IsValid()end
function U.tag(name)return{TagName=FName(name)}end
function U.name(v)
 v=U.unwrap(v);if type(v)=='string'then return v end
 if v==nil then return ''end
 return v:ToString()
end
function U.tagName(v)v=U.unwrap(v);return v and U.name(v.TagName)or''end
function U.set(param,value)param:set(value)end
function U.log(s)print('[CurrencyFramework] '..tostring(s)..'\n')end
return U
