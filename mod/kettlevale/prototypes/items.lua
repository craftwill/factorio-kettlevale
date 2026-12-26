local D = ft.design
data:extend{
  { type = "fuel-category", name = "ft-fire" }, { type = "fuel-category", name = "ft-scraps" }, -- scraps burn only in the stove engine, so other machines never eat the cows' or the trees' food
  { type = "item-group", name = "ft-kitchen", order = "a", icon = ft.icon("brick-oven"), icon_size = 128 },
  { type = "item-group", name = "ft-carrying", order = "b", icon = ft.icon("conveyor"), icon_size = 128 },
  { type = "item-group", name = "ft-larder", order = "c", icon = ft.icon("country-loaf"), icon_size = 128 },
  { type = "item-group", name = "ft-trade", order = "d", icon = ft.icon("coin"), icon_size = 128 },
}
local function sub(n, g, o) data:extend{{ type = "item-subgroup", name = n, group = g, order = o }} end
for p = 1, 4 do sub("ft-machines-" .. p, "ft-kitchen", "a" .. p); sub("ft-food-" .. p, "ft-larder", "c" .. p); sub("ft-liquid-" .. p, "ft-larder", "e" .. p) end
sub("ft-belts", "ft-carrying", "a"); sub("ft-arms", "ft-carrying", "b"); sub("ft-stores", "ft-carrying", "c"); sub("ft-pipes", "ft-carrying", "d"); sub("ft-line", "ft-carrying", "e")
sub("ft-raw", "ft-larder", "a"); sub("ft-parts", "ft-kitchen", "0"); sub("ft-courses", "ft-larder", "d"); sub("ft-drinks", "ft-larder", "da")
sub("ft-coins", "ft-trade", "a"); sub("ft-decor", "ft-trade", "b"); sub("ft-sell", "ft-trade", "c"); sub("ft-import", "ft-trade", "d"); sub("ft-export", "ft-trade", "e"); sub("ft-sittings", "ft-kitchen", "b")
sub("ft-scenery", "ft-larder", "y"); sub("ft-ground", "ft-larder", "z")
ft.carry_group = { conveyor = "ft-belts", ["cellar-chute"] = "ft-belts", ["sorting-gate"] = "ft-belts", ["marble-conveyor"] = "ft-belts", ["marble-chute"] = "ft-belts", ["marble-gate"] = "ft-belts", ["tongs-arm"] = "ft-arms", ["ladle-arm"] = "ft-arms", ["quick-tongs"] = "ft-arms", ["produce-crate"] = "ft-stores", ["pantry-cupboard"] = "ft-stores", ["copper-vat"] = "ft-pipes", ["copper-pipe"] = "ft-pipes", ["cellar-pipe"] = "ft-pipes", ["spring-pump"] = "ft-pipes", ["line-post"] = "ft-line", lantern = "ft-line" }
for _, n in ipairs(ft.ordered(D.items)) do
  local d = D.items[n]
  local group = ({ raw = "ft-raw", parts = "ft-parts", course = "ft-courses", drink = "ft-drinks", trade = "ft-coins" })[d.group] or "ft-food-" .. d.phase
  local t = { type = "item", name = ft.id(n), icon = ft.icon(n), icon_size = 128, stack_size = d.stack, subgroup = group, order = string.format("%03d", d.n) }
  if n=="tea-leaf" or n=="coffee-cherry" then t.weight=1000 end
  if d.fuel then t.fuel_categories = { (n == "firewood" or n == "plank" or n == "bran" or n == "draff") and "ft-fire" or "ft-scraps" }; t.fuel_value = d.fuel .. "MJ" end
  local eat = D.edible[n]
  if eat then -- eating it makes you walk faster for a while
    t.type = "capsule"
    local description = n == "apple" and "item-description.ft-apple"
      or d.group == "drink" and "item-description.ft-drinkable" or "item-description.ft-edible"
    local bite = n == "apple" and { variations = ft.takes("chomp", 0.6) }
      or { variations = ft.takes("consume-" .. n, 0.6) }
    t.capsule_action = table.deepcopy(data.raw.capsule["raw-fish"].capsule_action)
    t.capsule_action.attack_parameters.ammo_type = { target_type = "position", action = { type = "direct", action_delivery = { type = "instant", target_effects = {
      { type = "create-sticker", sticker = "ft-well-fed-" .. n }, { type = "play-sound", sound = bite } } } } }
    t.localised_description = { description, tostring(eat[1] * 100), tostring(eat[2]) }
    data:extend{{ type = "sticker", name = "ft-well-fed-" .. n, flags = { "not-on-map" }, hidden = true, duration_in_ticks = eat[2] * 60, target_movement_modifier = 1 + eat[1], target_movement_max = 0.27, single_particle = true }}
  end
  data:extend{ t }
end
for _, n in ipairs(ft.ordered(D.fluids)) do
  local d = D.fluids[n]; local c = ft.hex(d.color)
  data:extend{{ type = "fluid", name = ft.id(n), icon = ft.icon(n), icon_size = 128, subgroup = "ft-liquid-" .. d.phase, order = string.format("%03d", d.n), base_color = c, flow_color = { math.min(255, c[1] + 20), math.min(255, c[2] + 20), math.min(255, c[3] + 20) }, default_temperature = 15, auto_barrel = false }}
end
for _, n in ipairs(ft.ordered(D.machines)) do
  local d = D.machines[n]
  data:extend{{ type = "item", name = ft.id(n), icon = ft.icon(n), icon_size = 128, subgroup = ft.carry_group[n] or "ft-machines-" .. d.phase, order = string.format("%03d", d.n), stack_size = (d.size == 1 or d.kind == "splitter") and (ft.carry_group[n] == "ft-belts" or n == "copper-pipe") and 100 or 50, place_result = ft.id(n) }}
end
