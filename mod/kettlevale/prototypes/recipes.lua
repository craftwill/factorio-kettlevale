local D = ft.design
local fluid = D.fluids
-- which mouth of the machine a liquid uses. without this, pipes would swap sides from recipe to recipe
local MOUTH = { skimming = { cream = 1, ["skimmed-milk"] = 2 }, ["banquet-cake"] = { ["vanilla-cream"] = 1, chocolate = 2 }, ["raw-spirit"] = { ["raw-spirit"] = 1, tails = 2 }, ["second-run"] = { ["raw-spirit"] = 1 }, ["beet-wash"] = { ["beet-syrup"] = 1, ["spring-water"] = 2 }, ["cherry-liqueur"] = { ["raw-spirit"] = 1, chocolate = 2 }, ["valley-ale"] = { wort = 1 }, ["young-cider"] = { ["apple-must"] = 1 }, ["base-wine"] = { ["grape-must"] = 1 }, ["cellar-cider"] = { ["young-cider"] = 1 }, ["beet-rum"] = { ["raw-spirit"] = 1 } }
-- the colour of the food that is painted onto the machine (light grey pictures in art.lua carry the shape)
local TINT = { ["valley-ale"] = { 0.97, 0.90, 0.74 }, ["young-cider"] = { 0.98, 0.86, 0.50 }, ["beet-wash"] = { 0.86, 0.66, 0.42 }, ["base-wine"] = { 0.86, 0.52, 0.62 }, ["apple-must"] = { 0.92, 0.34, 0.16 }, ["grape-must"] = { 0.36, 0.12, 0.30 },
  ["country-loaf"] = { 0.80, 0.50, 0.22 }, ["orchard-tart"] = { 0.98, 0.72, 0.32 }, sponge = { 1, 0.84, 0.50 }, apple = { 1, 0.24, 0.13 }, cherry = { 0.73, 0.095, 0.17 }, hazelnut = { 0.72, 0.46, 0.22 }, ["cocoa-pod"] = { 1, 0.62, 0.16 }, vanilla = { 0.50, 0.68, 0.24 }, ["beet-syrup"] = { 0.90, 0.44, 0.10 }, sugar = { 1, 0.74, 0.34 }, caramel = { 0.92, 0.50, 0.14 }, ["cherry-jam"] = { 0.86, 0.10, 0.14 }, ["roasted-coffee"] = { 0.36, 0.20, 0.11 }, ["roasted-cocoa"] = { 0.42, 0.24, 0.14 }, ["roasted-hazelnut"] = { 0.90, 0.68, 0.40 } }
for _,r in ipairs(D.recipes) do
  if r.at=="steeping" or r.at=="espresso" then
    MOUTH[r.id]={}
    for n in pairs(r.inp) do
      if fluid[n] then MOUTH[r.id][n]=n=="spring-water" and 1 or 2 end
    end
  end
end
local function part(n, a, mouth) return { type = fluid[n] and "fluid" or "item", name = ft.id(n), amount = a, fluidbox_index = fluid[n] and mouth and mouth[n] or nil } end
local function list(t, mouth) local L = {}; for _, n in ipairs(ft.sorted(t)) do L[#L + 1] = part(n, t[n], mouth) end; return L end
for i, r in ipairs(D.recipes) do
  local t = { type = "recipe", name = ft.id(r.id), categories = { r.at == "crafting" and "crafting" or ft.id(r.at) }, enabled = false, energy_required = r.t, ingredients = list(r.inp, MOUTH[r.id]), results = list(r.out, MOUTH[r.id]), order = string.format("%03d", i), auto_recycle = false, allow_productivity = false }
  if TINT[r.id] then t.crafting_machine_tint = { primary = TINT[r.id] } end
  local many = 0; for _ in pairs(r.out) do many = many + 1 end
  if r.main then t.main_product = ft.id(r.main) elseif many == 1 then t.main_product = ft.id(next(r.out)) end
  if D.rname[r.id] then t.localised_name = { "recipe-name." .. ft.id(r.id) } end
  data:extend{ t }
end
-- what bare hands can make in the first minute
for _, n in ipairs{ "plank", "kiln", "copper-sheet", "hearth-brick", "crank", "kitchen-timer" } do data.raw.recipe["ft-" .. n].enabled = true end
-- market, export store and import store. one recipe for every food: these machines choose by what is put in
local function trade(kind, n, cat, sec, inp, out, icon, i)
  data:extend{{ type = "recipe", name = "ft-" .. kind .. "-" .. n, localised_name = { "recipe-name.ft-" .. kind, { fluid[n] and "fluid-name.ft-" .. n or "item-name.ft-" .. n } }, categories = { cat }, enabled = false, energy_required = sec, raise_on_crafted = kind == "sell", ingredients = inp, results = out, subgroup = "ft-" .. kind, order = string.format("%03d", i),
    icons = { { icon = ft.icon(icon), icon_size = 128 }, { icon = ft.icon(kind == "import" and "import-store" or "coin"), icon_size = 128, scale = 0.12, shift = { 9, 9 } } }, hide_from_player_crafting = true, allow_decomposition = false, unlock_results = false, auto_recycle = false, allow_productivity = false }}
end
for _, c in ipairs{ "ft-selling", "ft-exporting", "ft-importing", "ft-banquet" } do if not data.raw["recipe-category"][c] then data:extend{{ type = "recipe-category", name = c }} end end
local T = D.trade
for i, n in ipairs(D.sell) do local p = D.prices[n]; trade("sell", n, "ft-selling", T.sell_t, { part(n, p.sell_n) }, { part("coin", p.sell) }, n, i) end
for i, n in ipairs(D.export) do local p = D.prices[n]; trade("export", n, "ft-exporting", T.export_t, { part(n, p.crate_n) }, { part("coin", p.crate) }, n, i) end
for i, n in ipairs(ft.sorted(D.imports)) do local p = D.prices[n]; trade("import", n, "ft-importing", T.import_t, { part("coin", p.buy) }, { part(n, p.buy_n) }, n, i) end
-- the sittings of the banquet: nothing comes out, the game tells control.lua about every course
for i, s in ipairs(D.feast.sittings) do
  data:extend{{ type = "recipe", name = "ft-sitting-" .. s.id, localised_name = { "recipe-name.ft-sitting-" .. s.id }, categories = { "ft-banquet" }, enabled = false, energy_required = s.t or D.feast.t, ingredients = list(s.inp), results = {}, raise_on_crafted = true, icon = ft.icon(({ "country-loaf", "orchard-tart", "praline-box", "banquet-cake", "vanilla-coffee" })[i]), icon_size = 128, subgroup = "ft-sittings", order = tostring(i), hide_from_player_crafting = true, auto_recycle = false, allow_productivity = false }}
end
