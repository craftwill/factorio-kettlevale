local function path(id) return "__kettlevale__/sound/"..id..".ogg" end
local function find(n)
  for _,kind in ipairs{"assembling-machine","lab","burner-generator","furnace"} do
    local m=data.raw[kind]["ft-"..n]
    if m then return m end
  end
  error(n)
end
local function loop(id,volume,...)
  for _,n in ipairs{...} do
    find(n).working_sound={sound={filename=path(id),volume=volume,audible_distance_modifier=.47},
      fade_in_ticks=26,fade_out_ticks=38,max_sounds_per_prototype=1}
  end
end
loop("hearth",.22,"kiln","brick-oven","range-engine")
loop("boil",.15,"sugar-boiler","brew-kettle")
loop("bubble",.14,"pot-still","fermenting-tub")
loop("stone",.18,"millstone","conche")
loop("timber",.12,"churn","fruit-press","cheese-press")
loop("whisk",.16,"kneader")
loop("motor",.12,"stand-mixer")

-- Keep the belt, arm and fluid responses of the corresponding base entities.
-- Bound the number and reach of these frequent sounds, even on a full bus.
local function nearby(kind, id, reference, gain, reach, voices)
  local prototypes = data.raw[kind]
  local work = table.deepcopy(prototypes[reference].working_sound)
  if kind == "inserter" then
    work.sound = {variations=ft.takes(id, gain), audible_distance_modifier=reach}
  else
    work.sound = {filename=path(id), volume=gain, audible_distance_modifier=reach}
  end
  work.max_sounds_per_prototype = voices
  prototypes["ft-"..id].working_sound = work
end
nearby("transport-belt", "conveyor", "transport-belt", .12, .29, 2)
nearby("underground-belt", "cellar-chute", "underground-belt", .11, .26, 1)
nearby("splitter", "sorting-gate", "splitter", .12, .29, 2)
nearby("transport-belt", "marble-conveyor", "fast-transport-belt", .12, .29, 2)
nearby("underground-belt", "marble-chute", "fast-underground-belt", .11, .26, 1)
nearby("splitter", "marble-gate", "fast-splitter", .12, .29, 2)
nearby("inserter", "tongs-arm", "inserter", .19, .26, 2)
nearby("inserter", "ladle-arm", "long-handed-inserter", .19, .26, 2)
nearby("inserter", "quick-tongs", "fast-inserter", .17, .24, 2)
nearby("pipe", "copper-pipe", "pipe", .13, .23, 2)
nearby("pipe-to-ground", "cellar-pipe", "pipe-to-ground", .12, .23, 1)
nearby("storage-tank", "copper-vat", "storage-tank", .17, .25, 1)
nearby("offshore-pump", "spring-pump", "offshore-pump", .29, .45, 1)

local function workshop(id, gain) loop(id, gain, id) end
workshop("barrel-cellar", .16)
workshop("orchard", .23)
workshop("vineyard", .23)
workshop("glasshouse", .23)
workshop("tinkers-bench", .35)
workshop("pastry-table", .31)
workshop("chocolatier", .28)
workshop("decorating-table", .25)
workshop("riddling-rack", .24)
workshop("tasting-table", .24)
workshop("market-stall", .19)
workshop("import-store", .26)
workshop("export-store", .26)
workshop("tunnel-oven", .31)
workshop("roaster", .42)
workshop("grand-banquet", .24)

for _,id in ipairs{"samovar","espresso-bar"} do
  local v={}
  for j=1,3 do v[j]={filename=path("hot-"..id..(j==1 and "" or "-"..j)),volume=.18} end
  find(id).working_sound={sound={variations=v,allow_random_repeat=false,audible_distance_modifier=.47},
    fade_in_ticks=24,fade_out_ticks=36,max_sounds_per_prototype=1}
end
local takes=ft.takes
for _,n in ipairs{"hen","cow","birds","water","wind","night","step","phase"} do
  data:extend{{type="sound",name="ft-"..n,variations=takes(n,1),
    aggregation={max_count=1,count_already_playing=true,remove=true},
    category=(n=="step" or n=="phase") and "gui-effect" or "environment",audible_distance_modifier=.65}}
end
for _,n in ipairs{"hen-house","dairy-barn"} do find(n).working_sound=nil end
for _,n in ipairs{"brew-kettle","pot-still","sugar-boiler"} do find(n).open_sound={variations=takes("copper",.22)} end
for _,n in ipairs{"grand-banquet","tasting-table","pastry-table"} do find(n).open_sound={variations=takes("china",.21)} end

-- A sale uses a single nearby voice, including when a row finishes together.
data:extend{{type="sound",name="ft-market-coin",category="environment",
  variations=ft.takes("market-coin",.12),allow_random_repeat=false,
  audible_distance_modifier=.44,
  aggregation={max_count=1,count_already_playing=true,remove=true}}}
