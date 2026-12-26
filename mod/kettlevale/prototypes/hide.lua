-- prototypes/hide.lua
local H, old = {}, {}
local keep_item = { ["blueprint"]=true, ["blueprint-book"]=true, ["deconstruction-planner"]=true, ["upgrade-planner"]=true, ["copy-paste-tool"]=true, ["cut-paste-tool"]=true, ["selection-tool"]=true }
local keep_entity = { character=true, ["character-corpse"]=true, ["entity-ghost"]=true, ["tile-ghost"]=true, ["item-entity"]=true, ["item-request-proxy"]=true, ["deconstructible-tile-proxy"]=true, ["highlight-box"]=true }
function H.snapshot() -- FIRST line of data.lua, before our own prototypes
  for _, base in pairs{ "item", "entity", "recipe", "fluid", "technology", "tile", "decorative", "autoplace-control", "equipment" } do
    for kind in pairs(defines.prototypes[base]) do old[kind] = {}; for name in pairs(data.raw[kind] or {}) do old[kind][name] = true end end
  end
  -- the lessons and prizes of the normal game go at once, ours come later
  data.raw["tips-and-tricks-item"], data.raw["tips-and-tricks-item-category"], data.raw.tutorial = nil, nil, nil
  for kind in pairs(defines.prototypes.achievement) do data.raw[kind] = nil end
  for _, f in pairs(data.raw.fluid) do f.auto_barrel = false end -- base/data-updates.lua then makes no barrels
end
local function each(base, f)
  for kind in pairs(defines.prototypes[base]) do for name in pairs(old[kind] or {}) do local p = data.raw[kind][name]; if p then f(p, kind) end end end
end
local function hide(p) p.hidden = true; p.hidden_in_factoriopedia = true end
function H.apply() -- data-final-fixes.lua
  local menu = data.raw["utility-constants"].default
  menu.main_menu_simulations = require("prototypes.menu_plans")
  menu.main_menu_background_image_location = "__kettlevale__/graphics/menu.jpg"
  -- Inherit Factorio's vignette. Low intensity values dim even the center of the scene.
  each("recipe", function(r) hide(r); r.enabled = false; r.hide_from_player_crafting = true end)
  each("technology", function(t) hide(t); t.enabled = false; t.visible_when_disabled = false end)
  each("item", function(i, kind) if not keep_item[kind] then hide(i) end end)
  each("fluid", hide); each("equipment", hide); each("autoplace-control", hide)
  each("entity", function(e, kind) e.next_upgrade = nil; e.autoplace = nil; if not keep_entity[kind] then hide(e) end end)
  each("tile", function(t) hide(t); t.autoplace = nil end)
  each("decorative", function(d) hide(d); d.autoplace = nil end)
  for _, s in pairs(data.raw.shortcut) do s.technology_to_unlock = nil; s.unavailable_until_unlocked = nil end
  for _, n in pairs{ "toggle-personal-roboport", "toggle-equipment-movement-bonus", "give-copper-wire", "give-red-wire", "give-green-wire", "give-spidertron-remote", "give-discharge-defense-remote", "give-artillery-targeting-remote", "give-upgrade-planner", "cut" } do data.raw.shortcut[n] = nil end
  data.raw["map-gen-presets"].default = { type = "map-gen-presets", name = "default", default = { default = true, order = "a" } }
  local m = data.raw["map-settings"]["map-settings"]
  m.pollution.enabled, m.enemy_evolution.enabled, m.enemy_expansion.enabled = false, false, false
end
return H
