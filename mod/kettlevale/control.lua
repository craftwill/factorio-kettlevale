local groves=require("script.groves")
local music=require("script.music")
local valley=require("script.valley")
local outputs=require("script.outputs")
local goals = require("script.goals")
local banquet = require("script.banquet")
local pip = require("script.pip")
local START = {}; for n, a in pairs(require("prototypes.design").start) do START["ft-" .. n] = a end

local function no_vanilla_start()
  if remote.interfaces.freeplay then
    remote.call("freeplay", "set_created_items", START)
    remote.call("freeplay", "set_respawn_items", {})
    remote.call("freeplay", "set_disable_crashsite", true)
    remote.call("freeplay", "set_skip_intro", true)
  end
  if remote.interfaces.silo_script then remote.call("silo_script", "set_no_victory", true) end
end
local function setup()
  storage.pip=storage.pip or {}
  storage.served = storage.served or {}
  storage.dishes = storage.dishes or {}
  if not storage.tables then
    storage.tables = {}
    for _, surface in pairs(game.surfaces) do
      for _, t in pairs(surface.find_entities_filtered{name="ft-grand-banquet"}) do
        banquet.built{entity=t}
      end
    end
  end
  storage.goal = storage.goal or 1
  -- The original list ended with sparkling wine, table and service at
  -- 63–65. Recheck only the new drink targets for those late saves.
  if not storage.goal_version then
    if storage.won or storage.goal>65 then storage.goal=#goals.list+1
    elseif storage.goal>=63 then storage.goal=63 end
    storage.goal_version=2
  end
  -- Liqueur now precedes the first cake. Recheck just that pair for old saves.
  if storage.goal_version==2 then
    if storage.goal==56 then storage.goal=55 end
    -- Do not ask old farms to make drinks for research they already finished.
    local tech=game.forces.player.technologies
    if tech["ft-the-grand-banquet"].researched and storage.goal>=60 and storage.goal<=65 then
      storage.goal=66
    end
    if tech["ft-cake-decorating"].researched then storage.old_cake_research=true end
    storage.goal_version=3
  end
  if storage.goal_version==3 then
    -- Preserve the exact old task. Visit only the new lines before resuming it.
    local old=storage.goal
    if storage.won or storage.win_at then
      storage.old_feast=true
      storage.goal=#goals.list+1
    elseif old>=28 then
      storage.resume_goal=old
      storage.goal=28
    end
    storage.goal_version=4
  end
  storage.counted=nil
  storage.folded = storage.folded or {}
  storage.reached = storage.reached or {}
  storage.cards=storage.cards or {}
  if storage.win_at and not storage.won and storage.no_sales==nil then
    storage.no_sales=game.forces.player.get_item_production_statistics(game.surfaces.nauvis).get_input_count("ft-coin")==0
  end
  storage.honours=storage.honours or {}
  storage.tasted=storage.tasted or {}
  storage.flights=storage.flights or {}
  groves.start()
  outputs.reset()
  no_vanilla_start()
end
-- Factorio 2.1 transfers the old mod's private data when it is replaced in one load.
local function restore_farm()
  local previous = storage._migrated and storage._migrated.farmtorio
  if not previous then return false end
  storage._migrated.farmtorio = nil
  if not next(storage._migrated) then storage._migrated = nil end
  for key, value in pairs(previous) do storage[key] = value end
  return true
end
script.on_init(function()
  -- On an existing farm, run setup once after research migration. Keep the
  -- original goal version available to the migration and never place a new ruin.
  if restore_farm() then return end
  setup()
  local s = game.surfaces.nauvis
  storage.new_valley=true
  s.min_brightness = 0.35 -- it never gets fully dark
  game.forces.player.chart(s, { { -300, -300 }, { 300, 300 } }) -- the sixth patch can be more than 200 tiles away
end)
script.on_configuration_changed(function()
  setup()
  banquet.close()
  for _, p in pairs(game.players) do goals.draw(p) end
end)
script.on_event(defines.events.on_player_created, function(e)
  local p = game.get_player(e.player_index)
  p.print({ "ft-message.welcome" })
  goals.draw(p)
end)
script.on_event(defines.events.on_gui_click, goals.click)
script.on_event(defines.events.on_player_used_capsule,require("script.celebrate").eaten)
script.on_event(defines.events.on_tick,function(e)
  valley.update(e.tick)
  outputs.update(e.tick)
  pip.tick(e.tick)
end)
script.on_event(defines.events.on_marked_for_deconstruction,pip.jobs.record)
script.on_event({defines.events.on_cancelled_deconstruction,defines.events.on_pre_ghost_deconstructed},pip.jobs.cancel)
script.on_event({defines.events.on_player_built_tile,defines.events.on_player_mined_tile,
  defines.events.on_robot_built_tile,defines.events.on_robot_mined_tile,defines.events.script_raised_set_tiles},pip.jobs.path)
script.on_event({defines.events.on_pre_player_left_game,defines.events.on_pre_player_died,
  defines.events.on_player_changed_surface,defines.events.on_player_changed_force,defines.events.on_player_controller_changed},pip.pause)
script.on_event(defines.events.on_pre_player_removed,pip.before_removal)
local function resume_tastings()
  if not storage.tasting_queues then return end
  for id,plan in pairs(storage.tasting_queues) do
    local f=game.forces[id]
    local q=f and f.research_queue or {}
    local visible=math.min(7,#plan)
    while plan[1] and plan[1].valid and plan[1].researched do
      table.remove(plan,1)
      visible=visible-1
    end
    -- A shorter prefix also counts as an edit. Only a completed head
    -- frees a slot that we may refill without undoing a cancellation.
    local same=f and #q==visible
    for i,t in ipairs(q) do if t~=plan[i] then same=false end end
    if same then
      for j=#q+1,math.min(7,#plan) do
        if not plan[j].valid or not f.add_research(plan[j]) then same=false;break end
      end
    end
    if not same or #f.research_queue>=#plan then storage.tasting_queues[id]=nil end
  end
  if not next(storage.tasting_queues) then storage.tasting_queues=nil end
end
script.on_nth_tick(60, function() resume_tastings(); groves.update(); goals.check(); music.update(); banquet.ending() end)
script.on_event(defines.events.on_research_finished, function() banquet.close(); for _, p in pairs(game.players) do goals.draw(p) end end)
script.on_event(banquet.events, banquet.course)

-- Market recipes alone raise these events. No polling and no sound on a stalled sale.
local sales = {}
for _,name in ipairs(require("prototypes.design").sell) do
  local recipe = prototypes.recipe["ft-sell-" .. name]
  if recipe and recipe.on_crafted_event then sales[#sales+1] = recipe.on_crafted_event end
end
script.on_event(sales,function(event)
  local stall = event.entity
  if stall and stall.valid and stall.name == "ft-market-stall" then
    stall.surface.play_sound{path="ft-market-coin",position=stall.position}
  end
end)
for _, e in ipairs{ defines.events.on_player_mined_entity, defines.events.on_robot_mined_entity, defines.events.on_entity_died, defines.events.script_raised_destroy } do
  script.on_event(e,function(ev)
    local entity=ev.entity
    if entity.unit_number then storage.pantry[entity.unit_number]=nil end
    if entity.name=="ft-grand-banquet" then banquet.removed(ev) end
  end,{{filter="name",name="ft-grand-banquet"},{filter="name",name="ft-produce-crate"},
       {filter="name",name="ft-pantry-cupboard"},{filter="name",name="ft-copper-vat"}})
end
for _, e in ipairs{ defines.events.on_built_entity, defines.events.on_robot_built_entity, defines.events.script_raised_built, defines.events.script_raised_revive } do script.on_event(e,function(ev)
  if ev.name==defines.events.on_built_entity then pip.jobs.record(ev) end
  valley.build(ev.entity)
  outputs.add(ev.entity)
  banquet.built(ev)
end) end
script.on_event(defines.events.on_entity_cloned,function(ev)
  valley.build(ev.destination)
  outputs.add(ev.destination)
  banquet.built(ev)
end)
script.on_event(defines.events.on_technology_effects_reset, banquet.close)
script.on_event(defines.events.on_player_joined_game, function(e) goals.draw(game.get_player(e.player_index)) end)
script.on_event(defines.events.on_player_removed, function(e) pip.removed(e.player_index); if storage.vale_music then storage.vale_music[e.player_index]=nil end; storage.folded[e.player_index] = nil; storage.honours[e.player_index]=nil;storage.tasted[e.player_index]=nil end)
-- only for the test mods: lays the whole table for a picture
if script.active_mods["ft-shots"] then remote.add_interface("ft-banquet-test", { dress = function(t) for _, r in ipairs(banquet.sittings) do storage.served[r] = r=="ft-sitting-cups" and 5 or 15 end; banquet.dress(t) end }) end
if script.active_mods["ft-shots"] then remote.add_interface("ft-test-tutorial", {
  -- The headless benchmark has a force but no GUI or connected player.
  read = function()
    local g, w = goals.list[storage.goal], goals.now()
    return storage.goal, w.key, w.machines, g and goals.done(g)
  end,
  goals = function() return goals.list end,
  show = function(i, tech)
    if tech then local t = game.forces.player.technologies["ft-" .. tech]; t.researched = false; t.saved_progress = 0.4 end
    storage.goal = i; for _, p in pairs(game.players) do goals.draw(p) end
  end,
  -- The shot mod cannot look up this mod's GUI roots. Resolve the real
  -- widgets here and invoke the registered handlers in their own context.
  panel = function(index, target)
    local p = game.get_player(index)
    local f = p.gui.left.ft_goals
    if target == "join" then
      local id = defines.events.on_player_joined_game
      script.get_event_handler(id){name = id, tick = game.tick, player_index = index}
      assert(not f.valid, "join handler did not redraw the panel")
    elseif target then
      local el = type(target) == "number" and f.use.row.children[target] or f.ft_goals_head[target]
      local id = defines.events.on_gui_click
      script.get_event_handler(id){name = id, tick = game.tick, player_index = index, element = assert(el),
        button = defines.mouse_button_type.left, alt = false, control = false, shift = false, cursor_display_location = {x=0,y=0}}
    end
    f = p.gui.left.ft_goals
    local state = {key = f.tags.key, folded = storage.folded[index] or false, inner = f.inner ~= nil,
      glyph = f.ft_goals_head.ft_goals_fold.sprite, machines = {}}
    if f.use then
      for i, button in ipairs(f.use.row.children) do
        if button.tags.ft_machine then
          assert(button.sprite == "entity/" .. button.tags.ft_machine)
          state.machines[i] = button.tags.ft_machine
        end
      end
    end
    return state
  end
}) end
