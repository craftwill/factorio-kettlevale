-- the tutorial at the top left: the next step in one short sentence, and the machines for it. a click on its header hides it
local G = {}
local guide=require("script.guide")
local celebrate=require("script.celebrate")
local D = require("prototypes.design")
G.list = D.goals
local FRAME = "ft_goals"
-- how much of a goal is done: things made, buildings standing, moulds washed or courses served
local function done(goal)
  local id, force, s = goal[2], game.forces.player, game.surfaces.nauvis
  if id == "courses" then local n = 0; for _, v in pairs(storage.served) do n = n + v end; return n end
  if id == "mould-washing" then return math.floor(force.get_item_production_statistics(s).get_output_count("ft-used-mould")) end
  if id == "conveyor" then return math.floor(force.get_item_production_statistics(s).get_input_count("ft-" .. id)) end
  if id == "gatherer" then return force.get_entity_count("ft-gatherer")+force.get_entity_count("ft-powered-gatherer") end
  if D.machines[id] then return force.get_entity_count("ft-" .. id) end
  if D.fluids[id] then return math.floor(force.get_fluid_production_statistics(s).get_input_count("ft-" .. id)) end
  return math.floor(force.get_item_production_statistics(s).get_input_count("ft-" .. id))
end
G.done = done
local function goal_count(g)
  -- A completed pre-0.3.3 cake technology did not spend any liqueur.
  if storage.old_cake_research and g[2]=="cherry-liqueur" then return g[3]-165 end
  return g[3]
end
-- the first research that still stands between the player and this step
local TECH, GIVEN = {}, {}
for _, t in ipairs(D.techs) do TECH[t.id] = t; for _, g in ipairs(t.gives) do GIVEN[g] = t end end
local function missing(id)
  local all = game.forces.player.technologies
  local function first(t)
    if all["ft-" .. t.id].researched then return end
    for _, r in ipairs(t.req) do local q = first(TECH[r]); if q then return q end end
    return t
  end
  local t = GIVEN[id] and first(GIVEN[id])
  if id=="grand-banquet" or id=="courses" then t=first(TECH["after-dinner"]) or t end
  if t and not all["ft-" .. t.id].prototype.research_trigger then return t.id end
end
-- what the panel shows now: a key that changes with the step, the sentence, how far it is, the machines
local function now()
  local g, f = D.goals[storage.goal], game.forces.player
  if not g then return { key = "all", text = { "ft-goal.all" }, machines = {} } end
  local t = missing(g[2])
  if t then
    local n = "ft-" .. t; local cur = f.current_research
    return { key = "research-" .. t, text = { "ft-goal.research", { "", "[technology=" .. n .. "] ", { "technology-name." .. n } } }, part = cur and cur.name == n and f.research_progress or f.technologies[n].saved_progress, machines = { "tasting-table" } }
  end
  local target = goal_count(g)
  local n = math.min(done(g), target)
  return { key = "step-" .. storage.goal, text = { "ft-goal.step-" .. storage.goal }, part = target > 1 and n / target or nil, count = (tostring(g[1])=="4" and g[2]~="courses" and {"ft-vale.made",n,target} or n .. " / " .. target), machines = g[5] }
end
G.now = now
-- Flags for the six patches near the start.
local function pins()
  if storage.pinned or game.tick < 300 then return end
  storage.pins = storage.pins or {}
  local all = true
  local f, s = game.forces.player, game.surfaces.nauvis
  for _, p in ipairs(D.start_patch) do
    if not storage.pins[p] then
      local e = s.get_closest({ 0, 0 }, s.find_entities_filtered{ name = "ft-" .. p, position = { 0, 0 }, radius = 300 })
      if e then storage.pins[p] = f.add_chart_tag(s, { position = e.position, icon = { type = "item", name = p == "fallen-timber" and "ft-firewood" or "ft-" .. p } }) ~= nil end
      if not storage.pins[p] then all = false end
    end
  end
  storage.pinned = all or game.tick >= 1800
end
local HEAD = { ft_goals_head = true, ft_goals_title = true, ft_goals_gap = true, ft_goals_fold = true }
-- Keep the real per-player setting authoritative, even when the guide is folded.
local function pip_button(p, button)
  local mode = p.mod_settings["ft-pip"].value
  if button.tags.mode == mode then return end
  if mode ~= "home" then
    storage.pip_last_active = storage.pip_last_active or {}
    storage.pip_last_active[p.index] = mode
  end
  button.tags = { mode = mode }
  button.caption = { mode == "home" and "ft-pip-button.off" or "ft-pip-button.on" }
  -- The caption carries the persistent state. Keep the frame quiet when
  -- Pip is on and let the native button highlight only on interaction.
  button.toggled = false
  button.tooltip = { "ft-pip-button." .. mode }
end
local function click_pip(p, button, mouse)
  local mode = p.mod_settings["ft-pip"].value
  if mouse == defines.mouse_button_type.right then
    mode = mode == "follow" and "help" or "follow"
  elseif mode == "home" then
    mode = (storage.pip_last_active and storage.pip_last_active[p.index]) or "help"
  else
    storage.pip_last_active = storage.pip_last_active or {}
    storage.pip_last_active[p.index] = mode
    mode = "home"
  end
  p.mod_settings["ft-pip"] = {value = mode}
  pip_button(p, button)
end
function G.draw(p)
  local old = p.gui.left[FRAME]; if old then old.destroy() end
  local w, g, folded = now(), D.goals[storage.goal], storage.folded[p.index]
  local f = p.gui.left.add{ type = "frame", name = FRAME, direction = "vertical", tags = { key = w.key } }
  local top = f.add{ type = "flow", name = "ft_goals_head", direction = "horizontal", tooltip = { "ft-goal.fold" } }
  top.style.width = 316
  top.style.horizontal_spacing = 4
  top.style.vertical_align = "center"
  local phase = g and g[1] or 4
  local title = top.add{ type = "label", name = "ft_goals_title", caption = { "ft-goal.phase", phase, { "ft-phase.name-" .. phase } }, style = "frame_title", tooltip = { "ft-goal.fold" } }
  title.style.font = "heading-2"
  title.style.maximal_width = 212
  local gap = top.add{ type = "empty-widget", name = "ft_goals_gap", tooltip = { "ft-goal.fold" } }; gap.style.horizontally_stretchable = true; gap.style.height = 24
  local button = top.add{ type = "button", style = "frame_button", name = "ft_goals_pip", mouse_button_filter = {"left","right"} }
  button.style.font_color = {0.83,0.83,0.83}
  button.style.hovered_font_color = {0.1,0.1,0.1}
  button.style.clicked_font_color = {0.1,0.1,0.1}
  button.style.width = 68
  button.style.height = 24
  button.style.left_padding = 4
  button.style.right_padding = 4
  pip_button(p,button)
  top.add{ type = "sprite-button", name = "ft_goals_fold", style = "frame_action_button", sprite = "utility/" .. (folded and "expand" or "collapse"), tooltip = { "ft-goal.fold" } }
  if folded then return end
  local inner = f.add{ type = "frame", name = "inner", style = "inside_shallow_frame_with_padding", direction = "vertical" }; inner.style.width = 316; inner.style.padding = 8
  local text = inner.add{ type = "label", caption = w.text }; text.style.single_line = false; text.style.maximal_width = 296; text.style.font = "default-semibold"
  if w.part then
    local bar = inner.add{ type = "flow", name = "bar", direction = "horizontal" }; bar.style.vertical_align = "center"
    local pb = bar.add{ type = "progressbar", name = "progress", value = w.part }; pb.style.horizontally_stretchable = true
    if w.count then bar.add{ type = "label", name = "count", caption = w.count } end
    local product = g and D.items[g[2]]
    if w.count and ((product and product.group=="drink") or (g and tostring(g[1])=="4" and g[2]~="courses")) then
      local tip=tostring(g[1])=="4" and "ft-goal.drink-count" or "ft-goal.made-count"
      pb.tooltip = { tip }
      bar.count.tooltip = { tip }
    end
  end
  if #w.machines == 0 then return end
  local use = f.add{ type = "frame", name = "use", style = "inside_shallow_frame_with_padding", direction = "vertical" }; use.style.width = 316; use.style.padding = 8; use.style.top_margin = 4
  local row = use.add{ type = "table", name = "row", column_count = 5 }; row.style.horizontal_spacing = 4; row.style.vertical_spacing = 4
  for _, m in ipairs(w.machines) do -- inventory slots are 40 wide
    local b = row.add{ type = "sprite-button", style = "slot_button", sprite = "entity/ft-" .. m, elem_tooltip = { type = "entity", name = "ft-" .. m }, tags = { ft_machine = "ft-" .. m } }; b.style.size = 54
  end
  guide.land(row,w.key)
  if tostring(g[1])=="4" then guide.stock(f,true) end
end
function G.click(e)
  local el = e.element; if not (el and el.valid) then return end
  local p = game.get_player(e.player_index)
  if el.name == "ft_goals_pip" then click_pip(p,el,e.button); return end
  if el.tags.ft_card then el.destroy();return end
  if el.tags.ft_land then guide.open(p,el.tags.ft_land);return end
  if el.tags.ft_stock then p.open_factoriopedia_gui(prototypes.item["ft-"..el.tags.ft_stock]);return end
  if el.tags.ft_machine then p.open_factoriopedia_gui(prototypes.entity[el.tags.ft_machine]) return end
  if not HEAD[el.name] then return end
  storage.folded[e.player_index] = not storage.folded[e.player_index] or nil
  G.draw(p)
end
function G.check()
  pins()
  local g = D.goals[storage.goal]
  local moved = false
  while g and done(g) >= goal_count(g) and not ((g[2]=="grand-banquet" or g[2]=="courses") and missing(g[2])) do -- somebody who is ahead of the list skips several steps at once
    for _, p in ipairs(D.phases) do if p.goal == g[2] and not storage.reached[p.goal] then storage.reached[p.goal] = true; storage.cards[#storage.cards+1]=p.n end end
    storage.goal = storage.goal + 1
    local resume=storage.resume_goal
    if resume then
      if storage.goal==34 then
        if resume<40 then storage.goal=resume+6;storage.resume_goal=nil else storage.goal=46 end
      elseif storage.goal==53 then
        if resume<60 then storage.goal=resume+13;storage.resume_goal=nil else storage.goal=73 end
      elseif storage.goal==77 then
        storage.goal=math.min(67,resume)+17;storage.resume_goal=nil
      end
    end
    g=D.goals[storage.goal]; moved=true
  end
  celebrate.expire()
  celebrate.awards()
  if storage.cards[1] and game.tick>=(storage.next_card or 0) then
    celebrate.card(D.phases[table.remove(storage.cards,1)])
    storage.next_card=game.tick+300
  elseif moved and g then game.forces.player.play_sound{path="ft-step",volume_modifier=.40} end
  local w = now()
  for _, p in pairs(game.connected_players) do
    local f = p.gui.left[FRAME]
    if not moved and f and f.stock then guide.stock(f) end
    local button = f and f.ft_goals_head and f.ft_goals_head.ft_goals_pip
    if button then pip_button(p,button) end
    if moved or not button or f.tags.key ~= w.key then G.draw(p)
    elseif w.part and f.inner and f.inner.bar then f.inner.bar.progress.value = w.part; if w.count then f.inner.bar.count.caption = w.count end end
  end
end
return G
