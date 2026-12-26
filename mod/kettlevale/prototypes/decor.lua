-- the garden: bought with coins, needed by nothing
local D = ft.design
local SET = { ["flower-bed"] = "flower-bed", ["pumpkin-patch"] = "pumpkin-patch", ["old-oven"] = "old-oven" }
local BOX = { ["flower-bed"] = 0.45, ["pumpkin-patch"] = 0.45, ["old-oven"] = 0.9, ["garden-tree"] = 0.4 }
local i = 0
for _, n in ipairs(ft.sorted(D.decor)) do
  local d = D.decor[n]; i = i + 1
  local item = { type = "item", name = ft.id(n), icon = n == "garden-path" and (ft.G .. "icons/garden-path.png") or ft.icon(n), icon_size = 128, subgroup = "ft-decor", order = "a" .. i, stack_size = 100 }
  if n == "garden-path" then item.place_as_tile = { result = "ft-garden-path", condition_size = 1, condition = { layers = { water_tile = true } } }
  else
    item.place_result = ft.id(n)
    local P = {}
    if n == "garden-tree" then for r = 7, 9 do P[#P + 1] = { layers = { ft.shade("tree", r - 1), ft.cell("tree", r - 1) } } end
    else for r = 1, ft.art[SET[n]].rows do P[r] = { layers = { ft.shade(SET[n], r - 1), ft.cell(SET[n], r - 1) } } end end
    local b = BOX[n]
    data:extend{{ type = "simple-entity-with-owner", name = ft.id(n), icon = ft.icon(n), icon_size = 128, flags = { "placeable-neutral", "player-creation" }, minable = { mining_time = 0.3, result = ft.id(n) }, max_health = 60, collision_box = { { -b, -b }, { b, b } }, selection_box = { { -b - 0.05, -b - 0.05 }, { b + 0.05, b + 0.05 } }, drawing_box_vertical_extension = n == "garden-tree" and 4 or 1, render_layer = "object", pictures = P, random_variation_on_create = true }}
  end
  data:extend{ item, { type = "recipe", name = ft.id(n), categories = { "crafting" }, enabled = false, energy_required = 1, ingredients = { { type = "item", name = "ft-coin", amount = d.coins } }, results = { { type = "item", name = ft.id(n), amount = d.n } }, allow_decomposition = false, auto_recycle = false, allow_productivity = false } }
end
data:extend{{ type = "sprite", name = "ft-dish-shadow", filename = ft.G .. "set/dish-shadow.png", size = 64, scale = 0.5 }}
