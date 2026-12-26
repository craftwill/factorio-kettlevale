-- conveyors, arms, stores, pipes, line power
local D, art = ft.design.machines, ft.art
local function belt_set(set) return { animation_set = { filename = ft.G .. art[set].file .. ".png", priority = "extra-high", size = 80, scale = 0.5, frame_count = 16, direction_count = 13 },
  -- the game names a curve by the two sides it joins
  east_index = 1, west_index = 2, north_index = 3, south_index = 4, west_to_north_index = 5, west_to_south_index = 6, east_to_north_index = 7, east_to_south_index = 8, south_to_east_index = 9, south_to_west_index = 10, north_to_east_index = 11, north_to_west_index = 12,
  starting_south_index = 13, ending_south_index = 13, starting_west_index = 13, ending_west_index = 13, starting_north_index = 13, ending_north_index = 13, starting_east_index = 13, ending_east_index = 13 } end
local DIRS = { "north", "east", "south", "west" }
local function family(suffix, belt, under, split, snd)
  local s = D[belt].speed
  local common = { flags = { "placeable-neutral", "player-creation" }, speed = s, animation_speed_coefficient = 32, belt_animation_set = belt_set("belt" .. suffix), fast_replaceable_group = "transport-belt", working_sound = { sound = ft.snd(snd, 0.3), persistent = true } }
  local function make(kind, n, o) local t = table.deepcopy(common); for k, v in pairs(o) do t[k] = v end; return ft.building(kind, n, t) end
  make("transport-belt", belt, { related_underground_belt = ft.id(under), collision_box = { { -0.4, -0.4 }, { 0.4, 0.4 } } })
  local function side(way) -- four directions next to each other
    local a = art["chute" .. suffix]
    return { sheets = { { filename = ft.G .. a.file .. "-" .. way .. "-shadow.png", width = a.w / 2, height = a.h / 2, scale = 1, priority = "extra-high", draw_as_shadow = true }, { filename = ft.G .. a.file .. "-" .. way .. ".png", width = a.w, height = a.h, scale = 0.5, priority = "extra-high" } } }
  end
  make("underground-belt", under, { max_distance = D[under].reach, structure = { direction_in = side("in"), direction_out = side("out") }, underground_sprite = { filename = "__core__/graphics/arrows/underground-lines.png", priority = "high", width = 64, height = 64, x = 64, scale = 0.5 } })
  local st, sp = {}, art["splitter" .. suffix]
  for i, d in ipairs(DIRS) do st[d] = { layers = { ft.shade("splitter" .. suffix, i - 1, { repeat_count = 16, animation_speed = 1 }), ft.cell("splitter" .. suffix, i - 1, 0, { frame_count = 16, line_length = 16, animation_speed = 1 }) } } end
  make("splitter", split, { collision_box = { { -0.9, -0.4 }, { 0.9, 0.4 } }, selection_box = { { -0.9, -0.5 }, { 0.9, 0.5 } }, related_transport_belt = ft.id(belt), structure_animation_speed_coefficient = 0.6, structure_animation_movement_cooldown = 10, structure = st, icon_draw_specification = { scale = 0.5 } })
end
family("", "conveyor", "cellar-chute", "sorting-gate", "transport-belt"); family("-marble", "marble-conveyor", "marble-chute", "marble-gate", "fast-transport-belt")
data.raw["transport-belt"]["ft-conveyor"].next_upgrade = "ft-marble-conveyor"; data.raw["underground-belt"]["ft-cellar-chute"].next_upgrade = "ft-marble-chute"; data.raw.splitter["ft-sorting-gate"].next_upgrade = "ft-marble-gate"

local ARM = { ["tongs-arm"] = { "arm-tongs", 0, "inserter-basic" }, ["ladle-arm"] = { "arm-ladle", 1, "inserter-long-handed" }, ["quick-tongs"] = { "arm-quick", 2, "inserter-fast" } }
for n, a in pairs(ARM) do
  local d, set = D[n], art[a[1]]
  local function hand(k, sh) local s = set[k]; return { filename = ft.G .. s.file .. ".png", width = s.w, height = s.h, scale = s.scale * (d.long and 1.25 or 1), priority = "extra-high", draw_as_shadow = sh or nil } end
  local snd = {}; for i = 1, 5 do snd[i] = a[3] .. "-" .. i end
  local reach = d.long and 2 or 1
  ft.building("inserter", n, { collision_box = { { -0.15, -0.15 }, { 0.15, 0.15 } }, selection_box = { { -0.4, -0.35 }, { 0.4, 0.45 } }, energy_per_movement = d.kw and "2.2kJ" or "1J", energy_per_rotation = d.kw and "2.2kJ" or "1J", energy_source = d.power == "line" and { type = "electric", usage_priority = "secondary-input", drain = "0.4kW" } or { type = "void" },
    extension_speed = d.ext, rotation_speed = d.rot, hand_size = d.long and 1.5 or nil, pickup_position = { 0, -reach }, insert_position = { 0, reach + 0.2 }, filter_count = 5, icon_draw_specification = { scale = 0.5 }, fast_replaceable_group = d.long and "long-handed-inserter" or "inserter",
    hand_base_picture = hand("upper"), hand_open_picture = hand("open"), hand_closed_picture = hand("closed"), hand_base_shadow = hand("upper", true), hand_open_shadow = hand("open", true), hand_closed_shadow = hand("closed", true),
    platform_picture = { sheets = { ft.shade("arm-base", a[2], { frames = 1 }), ft.cell("arm-base", a[2], 0, { frames = 1 }) } }, working_sound = { sound = ft.snd(snd, 0.3, { audible_distance_modifier = 0.3 }), match_progress_to_activity = true, max_sounds_per_prototype = 3 } })
end
data.raw.inserter["ft-tongs-arm"].next_upgrade = "ft-quick-tongs"

for _, n in ipairs{ "produce-crate", "pantry-cupboard" } do
  ft.building("container", n, { inventory_size = D[n].slots, picture = ft.still(n, 1), collision_box = { { -0.35, -0.35 }, { 0.35, 0.35 } }, fast_replaceable_group = "container", open_sound = ft.snd("wooden-chest-open", 0.5), close_sound = ft.snd("wooden-chest-close", 0.5) })
end
data.raw.container["ft-produce-crate"].next_upgrade = "ft-pantry-cupboard"

-- pipes. the set has one row for every way a pipe can be joined
local ROW = { "straight_vertical_single", "ending_up", "straight_vertical", "straight_horizontal", "corner_up_right", "corner_up_left", "corner_down_right", "corner_down_left", "t_up", "t_down", "t_right", "t_left", "cross", "ending_down", "ending_right", "ending_left", "straight_vertical_window", "straight_horizontal_window" }
local P, blank = {}, util.empty_sprite()
for i, n in ipairs(ROW) do P[n] = ft.pipe_sprite("pipe", i - 1) end
for _, n in ipairs{ "horizontal_window_background", "vertical_window_background", "fluid_background", "low_temperature_flow", "middle_temperature_flow", "high_temperature_flow", "gas_flow" } do P[n] = blank end
-- the game's own network overlay (alt mode, pipe in hand) needs a line picture for every joint
for n, v in pairs(data.raw.pipe.pipe.pictures) do if n:find("_visualization$") then P[n] = table.deepcopy(v) end end
local flow = { sound = ft.snd("pipe", 0.25, { audible_distance_modifier = 0.25 }), match_volume_to_activity = true, max_sounds_per_prototype = 2 }
ft.building("pipe", "copper-pipe", { collision_box = { { -0.29, -0.29 }, { 0.29, 0.29 } }, impact_category = "metal", minable = { mining_time = 0.1, result = "ft-copper-pipe" }, fast_replaceable_group = "pipe", pictures = P, horizontal_window_bounding_box = { { 0, 0 }, { 0, 0 } }, vertical_window_bounding_box = { { 0, 0 }, { 0, 0 } }, working_sound = flow,
  fluid_box = { volume = 100, pipe_connections = { ft.port("n", 0, 0), ft.port("e", 0, 0), ft.port("s", 0, 0), ft.port("w", 0, 0) }, hide_connection_info = true } })
local four = {}; for i, d in ipairs(DIRS) do four[d] = ft.pipe_sprite("cellar-pipe", i - 1) end
local under = data.raw["pipe-to-ground"]["pipe-to-ground"]
ft.building("pipe-to-ground", "cellar-pipe", { collision_box = { { -0.29, -0.29 }, { 0.29, 0.2 } }, impact_category = "metal", minable = { mining_time = 0.1, result = "ft-cellar-pipe" }, fast_replaceable_group = "pipe", pictures = four, visualization = table.deepcopy(under.visualization), disabled_visualization = table.deepcopy(under.disabled_visualization), working_sound = flow,
  fluid_box = { volume = 100, pipe_covers = ft.plugs(), pipe_connections = { ft.port("n", 0, 0), { direction = defines.direction.south, position = { 0, 0 }, connection_type = "underground", max_underground_distance = D["cellar-pipe"].reach } }, hide_connection_info = true } })
local vat = ft.still("copper-vat", 3)
ft.building("storage-tank", "copper-vat", { impact_category = "metal", two_direction_only = true, window_bounding_box = { { 0, 0 }, { 0, 0 } }, flow_length_in_ticks = 360, pictures = { picture = { north = vat, east = vat, south = vat, west = vat }, fluid_background = blank, window_background = blank, flow_sprite = blank, gas_flow = blank }, working_sound = flow,
  fluid_box = { volume = D["copper-vat"].volume, pipe_covers = ft.plugs(), pipe_picture = ft.sockets(), secondary_draw_orders = { north = -1 }, pipe_connections = { ft.port("n", -1, -1), ft.port("e", 1, 1), ft.port("s", 1, 1), ft.port("w", -1, -1) }, hide_connection_info = true } })

-- the wire hangs in the groove of the right pulley
local post = ft.still("line-post", 1); for _, l in pairs(post.layers) do l.direction_count = 1 end
local top = { 0.38, -1.457 }; local down = { 1.965, 0 }
ft.building("electric-pole", "line-post", { collision_box = { { -0.15, -0.15 }, { 0.15, 0.15 } }, selection_box = { { -0.4, -0.4 }, { 0.4, 0.4 } }, drawing_box_vertical_extension = 1.5, maximum_wire_distance = D["line-post"].reach, supply_area_distance = D["line-post"].area, pictures = post, connection_points = { { shadow = { copper = down, red = down, green = down }, wire = { copper = top, red = top, green = top } } },
  radius_visualisation_picture = { filename = "__base__/graphics/entity/small-electric-pole/electric-pole-radius-visualization.png", width = 12, height = 12, priority = "extra-high-no-scale" }, track_coverage_during_build_by_moving = true, fast_replaceable_group = "electric-pole", open_sound = ft.snd("electric-network-open", 0.5), close_sound = ft.snd("electric-network-close", 0.5) })
local on, off = ft.still("lantern", 1), ft.still("lantern", 1, "off")
ft.building("lamp", "lantern", { collision_box = { { -0.15, -0.15 }, { 0.15, 0.15 } }, drawing_box_vertical_extension = 0.8, energy_source = { type = "electric", usage_priority = "lamp" }, energy_usage_per_tick = D.lantern.kw .. "kW", darkness_for_all_lamps_on = 0.5, darkness_for_all_lamps_off = 0.3, light = { intensity = 0.9, size = 40, shift = { 0.26, -0.73 }, color = { 1, 0.76, 0.42 } }, glow_size = 6, glow_color_intensity = 0.2, glow_render_mode = "multiplicative", picture_off = off, picture_on = { filename = ft.G .. "set/glow.png", size = 64, scale = 0.55, shift = { 0.26, -0.73 }, draw_as_glow = true, blend_mode = "additive" } })
