local D = ft.design
local packs, phase = {}, { ["country-loaf"] = 1, ["orchard-tart"] = 2, ["praline-box"] = 3, ["banquet-cake"] = 4 }
local SHOW = { ["tea-house"]="samovar", ["tea-break"]="green-tea", ["tea-basket"]="apple-tea", ["coffee-house"]="espresso-bar", barista="milk-coffee", ["coffee-break"]="mocha", ["evening-tea"]="blossom-tea", ["evening-coffee"]="spirit-coffee", ["after-dinner"]="vanilla-coffee", ["strong-hands"] = "crank", ["deep-pockets"] = "pantry-cupboard", ["keen-palate"] = "tasting-table", ["refined-palate"] = "tasting-table", ["sure-grip"] = "tongs-arm", ["full-trays"] = "quick-tongs", ["generous-harvest"] = "powered-gatherer" }
for i, t in ipairs(D.techs) do
  local fx = {}
  local function unlock(n, quiet) assert(data.raw.recipe[n], "no recipe " .. n .. " for " .. t.id); fx[#fx + 1] = { type = "unlock-recipe", recipe = n, hidden = quiet or nil } end
  for _, g in ipairs(t.gives) do if data.raw.recipe[ft.id(g)] then if not data.raw.recipe[ft.id(g)].enabled then unlock(ft.id(g)) end end end
  if t.id == "market-day" then for _, n in ipairs(D.sell) do unlock("ft-sell-" .. n, true) end end
  if t.decor then for _, n in ipairs(ft.sorted(D.decor)) do unlock("ft-" .. n) end end
  for _, g in ipairs(t.gives) do
    if g == "export-store" then for _, n in ipairs(D.export) do unlock("ft-export-" .. n, true) end end
    if g == "grand-banquet" then for _, s in ipairs(D.feast.sittings) do unlock("ft-sitting-" .. s.id, true) end end
  end
  for _, n in ipairs(t.imports or {}) do unlock("ft-import-" .. n) end
  if t.effect then fx[#fx + 1] = table.deepcopy(t.effect) end
  local req = {}; for _, q in ipairs(t.req) do req[#req + 1] = ft.id(q) end
  local first = SHOW[t.id]; if not first then for _, g in ipairs(t.gives) do if not first and (D.machines[g] or D.items[g] or D.fluids[g]) then first = g end end end
  local p = { type = "technology", name = ft.id(t.id), icon = ft.icon(first or "country-loaf"), icon_size = 128, prerequisites = req, effects = fx, order = string.format("%03d", i) }
  if t.trigger then p.research_trigger = { type = "craft-item", item = ft.id(t.trigger[1]), count = t.trigger[2] }
  else
    local ing = {}; for _, n in ipairs(t.packs) do ing[#ing + 1] = { ft.id(n), 1 } end
    p.unit = { ingredients = ing, time = t.time }; if t.infinite then p.unit.count_formula = t.infinite; p.max_level = "infinite" else p.unit.count = t.count end
  end
  data:extend{ p }
end

-- Old counts let the engine deserialize paid work even if it exceeds
-- the new total. The one-time migration transfers it to the visible tree.
for id,count in pairs{imports=40,["quick-carrying"]=60,["full-trays"]=200,["cake-decorating"]=250,["the-grand-banquet"]=400} do
  local old=table.deepcopy(data.raw.technology["ft-"..id])
  old.name="ft-032-"..id
  old.localised_name={"technology-name.ft-"..id}
  old.hidden=true
  old.hidden_in_factoriopedia=true
  old.unit.count=count
  old.prerequisites=nil
  old.effects={}
  data:extend{old}
  -- Older saves may already contain ft-032-* research. Never merge a live
  -- technology into one of those occupied slots during the mod ID change.
  local transfer=table.deepcopy(old)
  transfer.name="ft-048-"..id
  data:extend{transfer}
end

local parked=table.deepcopy(data.raw.technology["ft-032-the-grand-banquet"])
parked.name="ft-034-the-grand-banquet"
parked.unit.count=140
data:extend{parked}
