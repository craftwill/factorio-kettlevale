-- See source/hand_map.py and design/ITEM-SOUNDS.md for the material choices.
local stock = require("__base__.prototypes.item_sounds")
local map = require("prototypes.hand_map")
local function cue(action, family, level, row)
  local s = {
    variations = ft.takes("hand/" .. action .. "-" .. family, level),
    allow_random_repeat = false,
    aggregation = {max_count = 1, remove = true}
  }
  if row then
    s.aggregation.count_already_playing = true
    s.aggregation.progress_threshold = 0.85
    for _,take in ipairs(s.variations) do take.min_speed, take.max_speed = 0.97, 1.03 end
  end
  return s
end

local function inventory(name, action)
  if name:sub(1,1) ~= "@" then
    return cue(action, name, action == "pick" and .30 or .36)
  end
  local key = name:sub(2) .. "_inventory_" .. (action == "pick" and "pickup" or "move")
  local s = table.deepcopy(assert(stock[key], key))
  s.volume = s.volume * (map.trim[key] or 1)
  return s
end

local entities = {}
for kind in pairs(defines.prototypes.entity) do
  for name,e in pairs(data.raw[kind] or {}) do
    if name:sub(1,3) == "ft-" then entities[name] = e end
  end
end

local function place(e, group, tile)
  local row = map.rows[group]
  local build = cue("place", group, row and .25 or .52, row)
  e.mined_sound = cue("lift", group, row and .23 or .43, row)
  if tile then
    e.build_sound = {small=build, medium=build, large=build, animated=build}
    return
  end
  e.build_sound = build
  e.rotated_sound = cue("turn", group, .31, row)
  e.mining_sound = cue("turn", group, .24, row)
  -- Keep the existing china and copper lids, wooden chests and network panel.
  local old = e.open_sound and e.open_sound.variations and e.open_sound.variations[1].filename
  if old and old:find("machine%-open") then e.open_sound = cue("turn", group, .29) end
  if not old then e.open_sound = cue("turn", group, .29) end
  local close = e.close_sound and e.close_sound.variations and e.close_sound.variations[1].filename
  if not close or close:find("machine%-close") then e.close_sound = cue("lift", group, .27) end
end

for kind in pairs(defines.prototypes.item) do
  for name,item in pairs(data.raw[kind] or {}) do
    if name:sub(1,3) == "ft-" and not item.hidden then
      local pair = assert(map.items[name], "Missing inventory sound for " .. name)
      item.inventory_move_sound = inventory(pair[1], "move")
      item.pick_sound = inventory(pair[1], "pick")
      item.drop_sound = table.deepcopy(item.inventory_move_sound)
      if item.place_result or item.place_as_tile then
        local tile = item.place_as_tile
        local e = assert(tile and data.raw.tile[tile.result] or entities[item.place_result], name)
        place(e, assert(pair[2], "Missing placement sound for " .. name), tile)
        assert(e.build_sound and e.mined_sound and (tile or e.rotated_sound), name)
      end
      assert(item.pick_sound and item.inventory_move_sound and item.drop_sound, name)
    end
  end
end

for _,family in ipairs(map.field) do
  local e = assert(entities[ft.id(family)], family)
  e.mining_sound = cue("mine", family, .59)
  e.mined_sound = cue("finish", family, e.type == "simple-entity" and .56 or .42)
end
for _,name in ipairs{"ft-gatherer","ft-powered-gatherer"} do
  entities[name].working_sound = {
    sound = {filename="__kettlevale__/sound/hand/gather.ogg", volume=.145, audible_distance_modifier=.47},
    fade_in_ticks=26, fade_out_ticks=38, max_sounds_per_prototype=1
  }
end
