local D, art = ft.design, ft.art
local function ex(name, e) data:extend{{ type = "noise-expression", name = name, expression = e }} end
local function n(seed, scale, oct, pers) return "multioctave_noise{x = x, y = y, persistence = " .. (pers or 0.55) .. ", seed0 = map_seed, seed1 = " .. seed .. ", octaves = " .. oct .. ", input_scale = 1/" .. scale .. ", output_scale = 1}" end
ex("ft_rag", n(8011, 2.6, 3, 0.65))
-- height over the water. a spring always lies a short walk from the start, whatever the seed
ex("ft_bay", n(8003, 5, 4, 0.6))
ex("ft_pond", "1 + 0.42 * ft_bay - ((x - 36)^2 + ((y + 30) * 1.3)^2)^0.5 / 17")
ex("ft_land", n(8001, 14, 5, 0.62) .. " * 0.80 + 0.62 + max(0, 1 - distance / 130) * 0.7 + 0.05 * ft_rag - 2.3 * max(0, ft_pond)")
ex("ft_deep", "(ft_land < -0.52)")
ex("ft_dryness", n(8101, 30, 5, 0.6) .. " - max(0, 1 - distance / 120) * 0.6")
ex("ft_dry", "ft_dryness - 0.55 + 0.06 * ft_rag")
ex("ft_salt", "ft_dryness * 0.7 + " .. n(8102, 9, 4, 0.55) .. " * 0.8 - 1.28 + 0.05 * ft_rag")
ex("ft_till", n(8103, 7, 4, 0.6) .. " - 0.98 + 0.08 * ft_rag")
ex("ft_clover", n(8104, 6, 4, 0.6) .. " - 0.62 + 0.10 * ft_rag")
ex("ft_grove", n(8105, 13, 5, 0.62) .. " - 0.45 - max(0, 1 - distance / 45) * 1.4")
ex("ft_open", n(8106, 4, 3, 0.6))
ex("ft_elevation", "ft_land * 24")
local g = { aux_climate_control = false, moisture_climate_control = false, property_expression_names = { elevation = "ft_elevation", cliffiness = 0 }, autoplace_controls = {}, autoplace_settings = { tile = { settings = {} }, decorative = { settings = {} }, entity = { settings = {} } } }
for _, t in ipairs{ "loam", "meadow", "clover", "barley-grass", "salt-flat", "spring-shallows", "spring-deeps" } do g.autoplace_settings.tile.settings["ft-" .. t] = {} end

-- the wild patches
local RA = require("resource-autoplace")
do -- six patches share the start here, so they keep more distance from each other
  local f = data.raw["noise-function"].resource_autoplace_all_patches.local_expressions
  f.starting_patches = f.starting_patches:gsub("(suggested_minimum_candidate_point_spacing = )48", "%162")
end
local start = {}; for _, s in ipairs(D.start_patch) do start[s] = true end
local names = { "wheat", "old-kitchenware", "fieldstone", "fallen-timber", "salt", "sugar-beet", "tea-leaf", "coffee-cherry" }
for i, p in ipairs(names) do
  local give = p == "fallen-timber" and "firewood" or p
  data:extend{{ type = "autoplace-control", name = ft.id(p), category = "resource", richness = true, order = "a-" .. i, localised_name = { "", "[item=" .. ft.id(give) .. "] ", { "entity-name." .. ft.id(p) } } }}
  RA.initialize_patch_set(ft.id(p), start[p] or false, "ft")
end
local pick = { wheat = { "tree-leaves" }, ["old-kitchenware"] = { "metal" }, fieldstone = { "stone" }, ["fallen-timber"] = { "wood" }, salt = { "stone" }, ["sugar-beet"] = { "tree-leaves" } }
for i, p in ipairs(names) do
  local d, give = D.patches[p], p == "fallen-timber" and "firewood" or p
  local ap = RA.resource_autoplace_settings{ name = ft.id(p), autoplace_set_name = "ft", order = string.char(96 + i), base_density = d[1], base_spots_per_km2 = d[2], has_starting_area_placement = start[p] or false, regular_rq_factor_multiplier = 1.1, starting_rq_factor_multiplier = 1.05, candidate_spot_count = 22 }
  ap.probability_expression = "(" .. ap.probability_expression .. ") * (ft_land > 0.06)"
  -- Reliable first groves are surveyed along two dry approaches by script.groves.
  -- Farther out, the same plants recur on ordinary generated terrain.
  if i>6 then ap.probability_expression="("..ap.probability_expression..") * (distance > 900)" end
  ex("ft_ore_" .. i, ap.probability_expression) -- so that nothing else grows on a patch
  local s = art["ore-" .. p]
  data:extend{{ type = "resource", name = ft.id(p), icon = ft.icon(give), icon_size = 128, flags = { "placeable-neutral" }, order = "a-b-" .. i, subgroup = "ft-scenery", category = "ft-gathering", collision_box = { { -0.1, -0.1 }, { 0.1, 0.1 } }, selection_box = { { -0.5, -0.5 }, { 0.5, 0.5 } },
    minable = { mining_time = d[3], result = ft.id(give) }, map_color = ft.hex(d[4]), stage_counts = { 2000, 1200, 700, 400, 220, 120, 50, 1 }, stages = { sheet = { filename = ft.G .. s.file .. ".png", width = s.w, height = s.h, shift = s.shift, frame_count = 8, variation_count = 8, scale = 0.5, priority = "extra-high" } },
    resource_patch_search_radius = 12, tree_removal_probability = 1, tree_removal_max_distance = 32 * 32, walking_sound = i>6 and {variations=ft.takes("hand/mine-"..p,.19)} or table.deepcopy(data.raw.resource.stone.walking_sound), autoplace = ap }}
  g.autoplace_controls[ft.id(p)] = {}; g.autoplace_settings.entity.settings[ft.id(p)] = {}
end

ex("ft_free", "max(ft_ore_1, ft_ore_2, ft_ore_3, ft_ore_4, ft_ore_5, ft_ore_6, ft_ore_7, ft_ore_8) <= 0")
-- trees: rows 1-3 oak, 4-6 birch, 7-9 wild apple
-- Hand sounds are assigned with the other materials in prototypes/hand.lua.
local function tree(name, rows, wood, where, extra)
  local P = {}; for _, r in ipairs(rows) do P[#P + 1] = { layers = { ft.shade("tree", r - 1), ft.cell("tree", r - 1) } } end
  local res = { { type = "item", name = "ft-firewood", amount = wood } }; for _, e in ipairs(extra or {}) do res[#res + 1] = e end
  data:extend{{ type = "tree", name = name, icon = ft.icon("garden-tree"), icon_size = 128, flags = { "placeable-neutral", "placeable-off-grid", "breaths-air" }, subgroup = "ft-scenery", order = name, minable = { mining_time = 0.5, results = res, mining_particle = "wooden-particle" }, max_health = 50, impact_category = "tree", collision_box = { { -0.35, -0.35 }, { 0.35, 0.35 } }, selection_box = { { -0.8, -1.9 }, { 0.8, 0.5 } }, drawing_box_vertical_extension = 2.5, pictures = P, autoplace = { probability_expression = where, order = "z" } }}
  g.autoplace_settings.entity.settings[name] = {}
end
local dry_land = "ft_free * (ft_land > 0.10) * (ft_salt < 0) * "
tree("ft-oak", { 1, 2, 3 }, 6, dry_land .. "(ft_dry < 0) * clamp(ft_grove, 0, 0.16)")
tree("ft-birch", { 4, 5, 6 }, 4, dry_land .. "clamp(max(ft_grove - 0.25, 0.22 - ft_land) * 0.5, 0, 0.12)")
tree("ft-wild-apple-tree", { 7, 8, 9 }, 3, dry_land .. "(ft_dry < 0) * clamp(0.02 * (ft_clover > 0.1) * (distance > 25), 0, 1)",
  { { type = "item", name = "ft-apple", amount = 2, ignored_by_stats = 2 } })

-- small things on the ground
local function flat(name, set, where, box)
  local s, P = art[set], {}; for r = 1, s.rows do P[r] = ft.cell(set, r - 1, 0, { priority = "low" }) end
  local b = box or 0.4
  data:extend{{ type = "optimized-decorative", name = "ft-" .. name, subgroup = "ft-scenery", order = name, collision_box = { { -b, -b }, { b, b } }, collision_mask = { layers = { water_tile = true }, not_colliding_with_itself = true }, render_layer = "decorative", pictures = P, autoplace = { probability_expression = where, order = "d" } }}
  g.autoplace_settings.decorative.settings["ft-" .. name] = {}
end
local L = "ft_free * (ft_land > 0.08) * "
flat("poppies", "poppies", L .. "(ft_salt < 0) * clamp((ft_open - 0.7) * 0.10 + 0.02 * (ft_dry > 0) * (ft_open > 0.3), 0, 0.08)")
flat("cornflowers", "cornflowers", L .. "(ft_dry > -0.3) * (ft_salt < 0) * clamp((-0.7 - ft_open) * 0.09, 0, 0.07)")
flat("daisies", "daisies", L .. "(ft_dry < 0) * clamp(ft_clover * 0.07, 0, 0.05)")
flat("tuft", "tuft", L .. "(ft_dry < 0) * (ft_till < 0) * (ft_salt < 0) * clamp(0.03 + 0.05 * ft_open, 0, 0.12)")
flat("dry-tuft", "dry-tuft", L .. "(ft_salt < 0) * clamp((ft_dry > 0) * (0.05 + 0.06 * ft_open), 0, 0.14)")
flat("pebbles", "pebbles", L .. "clamp(0.006 + 0.03 * (ft_till > 0) * (ft_open <= 0.2) + 0.02 * (ft_salt > 0), 0, 0.05)")
flat("mushrooms", "mushrooms", L .. "clamp((ft_grove - 0.2) * 0.03, 0, 0.025)")
flat("pumpkins", "pumpkins", L .. "(ft_till > 0.05) * (ft_open > 0.2) * 0.05", 0.9)
flat("reeds", "reeds", "(ft_land > 0.012) * (ft_land < 0.10) * clamp(0.10 + 0.14 * ft_open, 0, 0.22)")
local lily = { type = "optimized-decorative", name = "ft-lilies", subgroup = "ft-scenery", order = "lilies", collision_box = { { -0.5, -0.5 }, { 0.5, 0.5 } }, collision_mask = { layers = { ground_tile = true }, not_colliding_with_itself = true }, render_layer = "decals", tile_layer = 255, pictures = {}, autoplace = { probability_expression = "(ft_land < -0.05) * clamp((ft_open - 0.5) * 0.10, 0, 0.07)", order = "d" } }
for r = 1, art.lilies.rows do lily.pictures[r] = ft.cell("lilies", r - 1, 0, { priority = "low" }) end
data:extend{ lily }; g.autoplace_settings.decorative.settings["ft-lilies"] = {}

-- relics of the people who cooked here before
local function relic(name, set, box, results, where)
  local P = {}; for r = 1, art[set].rows do P[r] = { layers = { ft.shade(set, r - 1), ft.cell(set, r - 1) } } end
  data:extend{{ type = "simple-entity", name = "ft-" .. name, icon = ft.icon("old-oven"), icon_size = 128, flags = { "placeable-neutral" }, subgroup = "ft-scenery", order = name, minable = { mining_time = 1, results = results }, max_health = 120, collision_box = { { -box[1], -box[2] }, { box[1], box[2] } }, selection_box = { { -box[1], -box[2] }, { box[1], box[2] } }, render_layer = "object", pictures = P, autoplace = { probability_expression = where, order = "c" } }}
  g.autoplace_settings.entity.settings["ft-" .. name] = {}
end
relic("broken-cart", "old-cart", { 1.1, 0.7 }, { { type = "item", name = "ft-plank", amount = 12 }, { type = "item", name = "ft-crank", amount = 2 } }, "ft_free * (ft_land > 0.15) * (distance > 30) * (ft_open > 0) * 0.00022")
relic("ruined-oven", "old-oven", { 1.0, 0.9 }, { { type = "item", name = "ft-hearth-brick", amount = 10 }, { type = "item", name = "ft-fieldstone", amount = 8 } }, "ft_free * (ft_land > 0.15) * (distance > 30) * (ft_open <= 0) * 0.00022")

local P = data.raw.planet.nauvis
P.localised_name = { "space-location-name.ft-larder-vale" }; P.localised_description = { "space-location-description.ft-larder-vale" }
P.icon = ft.icon("country-loaf"); P.icon_size = 128; P.starmap_icon = ft.icon("country-loaf"); P.starmap_icon_size = 128; P.pollutant_type = nil; P.map_gen_settings = g
