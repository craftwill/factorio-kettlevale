local masks = require("__base__/prototypes/tile/tile-collision-masks")
local E = ft.G .. "terrain/edges/"
local function layout(file)
  local t = {}
  for k, v in pairs{ inner_corner = { 0, 8 }, outer_corner = { 576, 8 }, side = { 1152, 8 }, u_transition = { 1728, 1 }, o_transition = { 2304, 1 } } do t[k] = { spritesheet = E .. file .. ".png", x = v[1], y = 0, count = v[2], line_length = v[2], scale = 0.5 } end
  return t
end
local WATER = { "ft-spring-shallows", "ft-spring-deeps" }
data:extend{{ type = "tile-effect", name = "ft-spring", shader = "water", water = { shader_variation = "water", lightmap_alpha = 0, noise_textures = { { filename = ft.G .. "terrain/ripple.png", size = 512, color_channels = 1 } }, specular_lightness = { 230, 244, 246 }, foam_color = { 226, 238, 232 }, foam_color_multiplier = 0.35, tick_scale = 0.08, animation_speed = 0.07, animation_scale = { 0.006, 0.006 }, dark_threshold = { 0.3, 0.3 }, reflection_threshold = { 0.27, 0.3 }, specular_threshold = { 0.25, 0.22 }, near_zoom = 2 } }}
local function steps(copy) local t = data.raw.tile[copy]; return t and table.deepcopy(t.walking_sound) end
local function edges(file, over) return { mask_layout = layout(file .. "-mask"), overlay_layout = layout(over), background_enabled = false, effect_map_enabled = false, lightmap_enabled = false, auxiliary_effect_mask_enabled = false, background_mask_enabled = false } end
local function ground(n, o)
  local t = { type = "tile", name = ft.id(n), order = string.format("%03d", o.layer), subgroup = "ft-ground", layer = o.layer, layer_group = o.group or "ground-natural", collision_mask = o.mask or masks.ground(), needs_correction = false, map_color = o.map, walking_speed_modifier = o.walk or 1, vehicle_friction_modifier = 1, walking_sound = steps(o.step), decorative_removal_probability = o.clean or 0, absorptions_per_second = {},
    autoplace = o.where and { probability_expression = o.where } or nil, variants = { material_background = { picture = ft.G .. "terrain/" .. n .. ".png", count = 1, scale = 0.5 }, material_texture_width_in_tiles = 32, material_texture_height_in_tiles = 32 } }
  if o.edge then t.variants.transition = edges(n, n) else t.variants.empty_transitions = true end
  if o.shore then local s = edges(n, n .. "-shore"); s.to_tiles = WATER; s.transition_group = 1; t.transitions = { s } end
  for k, v in pairs(o.extra or {}) do t[k] = v end
  data:extend{ t }
end
-- Water effects run after the bed textures blend. At a covered tile edge
-- the shallow pass can still show the lower pass through it. Keep the
-- deep reflection close to neutral over shallow stones. The deep bed in
-- terrain.py carries the rest of the colour.
local wet = { fluid = "ft-spring-water", effect = "ft-spring", effect_is_opaque = false, effect_color = { 4, 5, 4, 9 }, effect_color_secondary = { 60, 120, 110 } }
ground("spring-deeps", { layer = 1, group = "water", mask = masks.water(), map = { 30, 78, 88 }, where = "300 * ft_deep", extra = wet, step = "water-shallow" })
ground("spring-shallows", { layer = 2, group = "water", mask = masks.shallow_water(), map = { 92, 138, 128 }, where = "200 * (ft_land < 0)", edge = true, walk = 0.75, extra = { fluid = "ft-spring-water", effect = "ft-spring", effect_is_opaque = false, effect_color = { 20, 70, 72, 120 }, effect_color_secondary = { 60, 110, 96 } }, step = "water-shallow" })
ground("loam", { layer = 20, edge = true, shore = true, map = { 92, 66, 42 }, where = "50 * (ft_till > 0)", walk = 0.95, step = "dirt-1" })
ground("salt-flat", { layer = 21, edge = true, shore = true, map = { 196, 184, 170 }, where = "65 * (ft_salt > 0)", walk = 1.05, step = "sand-1" })
ground("barley-grass", { layer = 23, edge = true, shore = true, map = { 164, 136, 78 }, where = "45 * (ft_dry > 0)", step = "grass-1" })
ground("meadow", { layer = 24, edge = true, shore = true, map = { 88, 106, 46 }, where = "30", step = "grass-1" })
ground("clover", { layer = 25, edge = true, shore = true, map = { 82, 112, 58 }, where = "40 * (ft_clover > 0)", step = "grass-1" })
ground("garden-path", { layer = 60, group = "ground-artificial", edge = true, map = { 160, 148, 124 }, walk = 1.3, step = "stone-path", clean = 1, extra = { minable = { mining_time = 0.1, result = "ft-garden-path" }, is_foundation = false } })
