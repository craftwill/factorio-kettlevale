-- every building that makes something
local D = ft.design.machines
local hits = require("__base__/prototypes/entity/hit-effects")
local way = { n = defines.direction.north, e = defines.direction.east, s = defines.direction.south, w = defines.direction.west }
-- Keep cast shadows below the metal on both sides of a joined pipe.
function ft.pipe_sprite(set, row)
  return { layers = { ft.shade(set, row), ft.cell(set, row) } }
end
local function fittings(set, first)
  local t = {}
  for i, d in ipairs{ "north", "east", "south", "west" } do
    t[d] = ft.pipe_sprite(set, first + i - 1)
  end
  return t
end
function ft.sockets(depth) return fittings(depth and "socket-inset" or "socket", ((depth or 1)-1)*4) end
-- The capped assembly comes away as a unit when a neighbour joins. Choose
-- its reach independently of the fixed pipe's draw order and inward length.
-- The back cap sits against the body. A standing cap here looked like a
-- second chimney when an inlet or outlet turned towards the north.
local short_north = { kneader=true, ["sugar-boiler"]=true, ["brew-kettle"]=true, ["fruit-press"]=true,
  ["pot-still"]=true, ["stand-mixer"]=true, ["hen-house"]=true, ["dairy-barn"]=true, glasshouse=true }
local recessed = { ["dairy-barn"]=true, ["pot-still"]=true, ["fruit-press"]=true,
  ["riddling-rack"]=true, ["tunnel-oven"]=true, orchard=true, ["hen-house"]=true,
  glasshouse=true, ["spring-pump"]=true, ["barrel-cellar"]=true }
function ft.plugs(n, kind)
  local t = fittings("socket", recessed[n] and 8 or 4)
  if short_north[n] and not (n == "pot-still" and kind == "output") then t.north = ft.pipe_sprite("socket", 4)
  elseif n and n ~= "decorating-table" and n ~= "tunnel-oven" then t.north = ft.pipe_sprite("socket", 8) end
  if n == "chocolatier" then
    t.east, t.west = ft.pipe_sprite("socket", 9), ft.pipe_sprite("socket", 11)
  end
  return t
end
function ft.port(d, x, y, flow) return { direction = way[d], position = { x, y }, flow_direction = flow } end
-- Allow for the silhouette above the collision box, including the back eaves.
local extension = { glasshouse = 3.1, ["dairy-barn"] = 2.5, ["export-store"] = 2.2, ["import-store"] = 2.1, ["hen-house"] = 2.5, ["stand-mixer"] = 2.5, ["grand-banquet"] = 2.1,
  kneader = 2.05, ["fruit-press"] = 2.05, ["sugar-boiler"] = 2.05 }
-- shared parts of every building
function ft.building(kind, n, o)
  local d = D[n]; local h = d.size / 2; local pad = d.size == 1 and 0.21 or 0.2
  local small = d.size == 1
  local t = { type = kind, name = ft.id(n), icon = ft.icon(n), icon_size = 128, flags = { "placeable-neutral", "placeable-player", "player-creation" }, minable = { mining_time = small and 0.15 or 0.3, result = ft.id(n) }, drawing_box_vertical_extension = extension[n] or 1.85, max_health = 60 + d.size * d.size * 30,
    collision_box = { { -h + pad, -h + pad }, { h - pad, h - pad } }, selection_box = { { -h, -h }, { h, h } }, damaged_trigger_effect = hits.entity(), impact_category = "wood", circuit_wire_max_distance = 0,
    open_sound = ft.snd("machine-open", 0.5), close_sound = ft.snd("machine-close", 0.5) }
  for k, v in pairs(o) do t[k] = v end
  data:extend{ t }
  return t
end
-- Reuse only the frames. Centre the puff on the outlet (mean ink centre in pixels).
local wisp = table.deepcopy(data.raw["trivial-smoke"].smoke.animation)
wisp.shift = util.by_pixel(-5, -3.5)
data:extend{{
  type = "trivial-smoke", name = ft.id("hearth-wisp"), animation = wisp, cyclic = true,
  duration = 150, fade_away_duration = 150, spread_duration = 150,
  start_scale = 0.1, end_scale = 0.5, color = { 0.13, 0.12, 0.105, 0.13 },
  affected_by_wind = false, movement_slow_down_factor = 0
}}
-- The ports turn, but the painted stack and firebox stay put.
local function fixed_at(point, effect)
  effect.north_position, effect.east_position = point, point
  effect.south_position, effect.west_position = point, point
  return effect
end
local function fire(smoke, scraps)
  return { type = "burner", fuel_categories = scraps and { "ft-fire", "ft-scraps" } or { "ft-fire" }, effectivity = 1, fuel_inventory_size = 1, light_flicker = { color = { 0, 0, 0 } }, emissions_per_minute = {},
    smoke = smoke and { fixed_at(smoke, {
      name = ft.id("hearth-wisp"), frequency = 1.75, starting_vertical_speed = 0.024, starting_frame_deviation = 60
    }) } or nil }
end
-- where the smoke leaves, how long one turn of the machinery takes in seconds, what it sounds like
local X = {
  samovar={turn=4.8}, ["espresso-bar"]={turn=4.0},
  gatherer = { smoke = { 1.1, -1.44 }, turn = 3.2, snd = { "burner-mining-drill-1", "burner-mining-drill-2" }, vol = 0.5, glow = { 1.1, -0.43 } },
  kiln = { smoke = { 0, -1.18 }, turn = 2.0, snd = "furnace", vol = 0.6, glow = { 0, 0.4 } },
  millstone = { smoke = { -1.12, -1.68 }, turn = 5.0, snd = { "assembling-machine-t1-1", "assembling-machine-t1-2" }, vol = 0.45, glow = { -1.12, -0.50 } },
  kneader = { smoke = { -1.1, -1.57 }, turn = 2.6, snd = { "assembling-machine-t1-1", "assembling-machine-t1-2" }, vol = 0.45, glow = { -1.1, -0.43 } },
  ["brick-oven"] = { smoke = { 0.62, -2.17 }, turn = 2.0, snd = { "fire-1", "fire-2" }, vol = 0.6, glow = { 0, -0.12 } },
  ["tinkers-bench"] = { smoke = { -1.16, -1.48 }, turn = 2.4, snd = { "assembling-machine-t1-1", "assembling-machine-t1-2" }, vol = 0.5, glow = { -1.1, -0.43 } },
  ["tasting-table"] = { turn = 5.0, snd = "lab", vol = 0.35 },
  ["market-stall"] = { turn = 4.0, snd = "open-close/coin", vol = 0.2 },
  ["range-engine"] = { smoke = { -1.08, -2.39 }, turn = 1.2, snd = "boiler", vol = 0.6, glow = { -0.62, 0.46 } },
  ["powered-gatherer"] = { turn = 2.4, snd = "electric-mining-drill", vol = 0.45 },
  ["dairy-barn"] = { turn = 5.0, snd = "pipe", vol = 0.4 }, churn = { turn = 2.6, snd = { "assembling-machine-t1-1", "assembling-machine-t1-2" }, vol = 0.4 },
  ["cheese-press"] = { turn = 4.4, snd = { "assembling-machine-t2-1", "assembling-machine-t2-2" }, vol = 0.35 }, orchard = { turn = 5.0, snd = "offshore-pump", vol = 0.3 },
  ["pastry-table"] = { turn = 2.8, snd = { "assembling-machine-t1-1", "assembling-machine-t1-2" }, vol = 0.35 }, ["import-store"] = { turn = 6.0, snd = { "assembling-machine-t2-1", "assembling-machine-t2-2" }, vol = 0.35 },
  ["sugar-boiler"] = { turn = 4.0, snd = { "chemical-plant-1", "chemical-plant-2", "chemical-plant-3" }, vol = 0.45, glow = { 0, 0.61 } }, glasshouse = { turn = 6.0, snd = "offshore-pump", vol = 0.3 }, roaster = { turn = 3.6, snd = "furnace", vol = 0.55, glow = { 0, -0.41 } },
  conche = { turn = 5.0, snd = { "chemical-plant-1", "chemical-plant-2" }, vol = 0.4 }, chocolatier = { turn = 4.0, snd = { "assembling-machine-t2-1", "assembling-machine-t2-2" }, vol = 0.4 },
  ["hen-house"] = { turn = 6.0, snd = "idle1", vol = 0.2 }, ["stand-mixer"] = { turn = 1.8, snd = { "assembling-machine-t3-1", "assembling-machine-t3-2" }, vol = 0.4 }, ["tunnel-oven"] = { turn = 3.6, snd = "electric-furnace", vol = 0.55, glow = { 0, -0.08 } },
  ["decorating-table"] = { turn = 5.0, snd = { "assembling-machine-t2-1", "assembling-machine-t2-2" }, vol = 0.35 }, ["export-store"] = { turn = 4.0, snd = { "assembling-machine-t2-1", "assembling-machine-t2-2" }, vol = 0.35 }, ["grand-banquet"] = { turn = 6.0, snd = "fire-1", vol = 0.25, glow = { 0, 0 } },
  ["brew-kettle"] = { smoke = { 0, -2.01 }, turn = 4.4, snd = "boiler", vol = 0.45, glow = { 0, 0.57 } }, ["fermenting-tub"] = { turn = 6.0, snd = "pipe", vol = 0.3 },
  ["fruit-press"] = { turn = 5.0, snd = { "assembling-machine-t1-1", "assembling-machine-t1-2" }, vol = 0.4 }, ["barrel-cellar"] = { turn = 6.0, snd = "pipe", vol = 0.25, glow = { 0, 0.03 } },
  ["pot-still"] = { turn = 4.0, snd = { "chemical-plant-1", "chemical-plant-2", "chemical-plant-3" }, vol = 0.45, glow = { -0.80, 0.30 } }, vineyard = { turn = 5.0, snd = "offshore-pump", vol = 0.3 },
  ["riddling-rack"] = { turn = 5.0, snd = { "assembling-machine-t2-1", "assembling-machine-t2-2" }, vol = 0.35 },
  ["spring-pump"] = { turn = 1.6, snd = "offshore-pump", vol = 0.45 },
}
ft.machine_info = X
X["market-stall"].snd = "inserter-basic-1"; X["hen-house"].snd = "pipe"
-- A cycle is measured in seconds. Packing extra native poses must never
-- speed up a machine, its contents, or its recipe-coloured overlay.
local function speed(n)
  local art = ft.art[n]
  local frames = art and art.anims and art.anims[1] and art.anims[1].frames or 1
  return frames / (60 * X[n].turn)
end
local function power(n) local d = D[n]; if d.power == "burn" then return fire(X[n].smoke, d.kind == "generator") elseif d.power == "line" then return { type = "electric", usage_priority = "secondary-input" } else return { type = "void" } end end
local WARM = { 1, 0.55, 0.22 }
local function looks(n)
  local x, wv = X[n], {}
  local tint = ft.tinted(n, speed(n)); if tint then wv[#wv + 1] = tint end
  if x.glow then
    wv[#wv + 1] = fixed_at(x.glow, {
      fadeout = true, effect = "flicker", light = { intensity = 0.45, size = D[n].size * 2.2, color = WARM }
    })
  end
  return { animation = ft.anim(n, speed(n), D[n].size), idle_animation = ft.off(n, speed(n)), working_visualisations = wv }
end
local inset = { ["stand-mixer"]=1, ["decorating-table"]=2, ["tunnel-oven"]=1, ["riddling-rack"]=1, churn=1, chocolatier=1, ["barrel-cellar"]=1 }
-- Let fences, animals, crates and glassware occlude the fixed pipe, but
-- keep the removable neck outside the foundation when a port is capped.
local function draw_orders(n)
  if recessed[n] or inset[n] then return { north = -1, east = -1, south = -1, west = -1 } end
  return { north = -1 }
end
local function fluidbox(n, kind, port, i)
  local depth = inset[n]==2 and (i+1) or inset[n]
  return { production_type = kind, volume = 1000, pipe_covers = ft.plugs(n, kind), pipe_picture = ft.sockets(depth),
    pipe_connections = { port }, secondary_draw_orders = draw_orders(n) }
end
local function fluids(n)
  local d, L = D[n], {}
  local h = (d.size - 1) / 2; local wide = math.floor(h) -- pipes sit on whole tiles: the middle of odd machines, the outer tiles of even ones
  local function at(i, count) if d.size % 2 == 0 then return count == 1 and -0.5 or (i == 1 and -h or h) end; return count == 1 and 0 or (i == 1 and -1 or 1) end
  for i = 1, d.fluid_in or 0 do L[#L + 1] = fluidbox(n, "input", ft.port("n", at(i, d.fluid_in), -h, "input"), i) end
  for i = 1, d.fluid_out or 0 do L[#L + 1] = fluidbox(n, "output", ft.port("s", at(i, d.fluid_out), h, "output"), i) end
  return #L > 0 and L or nil
end
local seen = {}
local function category(c) if c ~= "crafting" and not seen[c] then seen[c] = true; data:extend{{ type = "recipe-category", name = ft.id(c) }} end; return c == "crafting" and "crafting" or ft.id(c) end
for _, r in ipairs(ft.design.recipes) do category(r.at) end
local function crafts(kind, n, o)
  local d, cats = D[n], {}
  for _, c in ipairs(d.cats) do cats[#cats + 1] = category(c) end
  local t = { crafting_categories = cats, crafting_speed = d.speed, energy_usage = (d.kw or 1) .. "kW", energy_source = power(n), graphics_set = looks(n), fluid_boxes = fluids(n), working_sound = X[n].snd and ft.loud(X[n].snd, X[n].vol), fluid_boxes_off_when_no_fluid_recipe = false }
  if kind == "furnace" then t.source_inventory_size = 1; t.result_inventory_size = 1 end
  for k, v in pairs(o or {}) do t[k] = v end
  return ft.building(kind, n, t)
end
ft.lab_inputs = {}; for _, g in ipairs{ "course", "drink" } do for _, n in ipairs(ft.ordered(ft.design.items)) do if ft.design.items[n].group == g then ft.lab_inputs[#ft.lab_inputs + 1] = ft.id(n) end end end
local radius = { filename = "__base__/graphics/entity/electric-mining-drill/electric-mining-drill-radius-visualization.png", width = 10, height = 10 }
for _, n in ipairs(ft.ordered(D)) do
  local d = D[n]
  if d.kind == "drill" then
    ft.building("mining-drill", n, { fast_replaceable_group = "ft-gatherer", next_upgrade = n == "gatherer" and "ft-powered-gatherer" or nil, resource_categories = { "ft-gathering" }, mining_speed = d.speed, energy_usage = d.kw .. "kW", energy_source = power(n), resource_searching_radius = 2.49, vector_to_place_result = { 0, -1.85 }, radius_visualisation_picture = radius, graphics_set = looks(n), working_sound = ft.loud(X[n].snd, X[n].vol) })
  elseif d.kind == "kiln" then crafts("furnace", n)
  elseif d.kind == "sell" then crafts("furnace", n, { cant_insert_at_source_message_key = "inventory-restriction.ft-cant-be-sold" })
  elseif d.kind == "oven" or d.kind == "banquet" then crafts("assembling-machine", n)
  elseif d.kind == "lab" then
    ft.building("lab", n, { energy_usage = "1kW", energy_source = { type = "void" }, researching_speed = d.speed, inputs = ft.lab_inputs, on_animation = ft.anim(n, speed(n), 3), off_animation = ft.anim(n, 0.0001, 3), working_sound = ft.loud(X[n].snd, X[n].vol), light = { intensity = 0.4, size = 6, color = WARM } })
  elseif d.kind == "generator" then
    ft.building("burner-generator", n, { max_power_output = d.kw .. "kW", energy_source = { type = "electric", usage_priority = "secondary-output" }, burner = fire(X[n].smoke, true), animation = ft.anim(n, speed(n), 3), idle_animation = ft.off(n, speed(n)) or ft.anim(n, speed(n), 3), perceived_performance = { minimum = 0.25 }, working_sound = ft.loud(X[n].snd, X[n].vol) })
  elseif d.kind == "pump" then -- the place rules are the ones of the game's own pump: they look at what a tile is, not at its name
    local p = table.deepcopy(data.raw["offshore-pump"]["offshore-pump"])
    p.drawing_box_vertical_extension = 1.25; p.name = ft.id(n); p.icon = ft.icon(n); p.icon_size = 128; p.minable = { mining_time = 0.15, result = ft.id(n) }; p.next_upgrade = nil; p.fast_replaceable_group = nil; p.pumping_speed = d.rate / 60; p.energy_source = { type = "void" }; p.energy_usage = "1kW"; p.circuit_wire_max_distance = 0; p.circuit_connector = nil; p.localised_name = nil
    p.fluid_box.pipe_covers = ft.plugs(n); p.fluid_box.pipe_picture = ft.sockets(); p.fluid_box.filter = nil; p.fluid_box.secondary_draw_orders = draw_orders(n)
    p.graphics_set = { animation = ft.anim(n, speed(n), 1) }; p.placeable_position_visualization = p.placeable_position_visualization; p.working_sound = ft.loud(X[n].snd, X[n].vol); p.dying_explosion = nil; p.corpse = nil; p.damaged_trigger_effect = hits.entity()
    data:extend{ p }
  end
end
data:extend{{ type = "resource-category", name = "ft-gathering" }}
data.raw.character.character.mining_categories = { "ft-gathering" }
