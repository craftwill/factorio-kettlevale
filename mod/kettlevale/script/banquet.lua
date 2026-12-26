-- the Grand Banquet: counts the courses, fills the table with the dishes that were really cooked, and ends the game
local B = {}
local celebrate=require("script.celebrate")
local D = require("prototypes.design")
local limits,SIT,events,ALL={}, {}, {}, 0
for i, s in ipairs(D.feast.sittings) do ALL=ALL+s.courses; limits["ft-sitting-"..s.id]=s.courses; SIT[i] = "ft-sitting-" .. s.id; events[i] = prototypes.recipe[SIT[i]].on_crafted_event end
B.events = events
local cups=SIT[#SIT]
B.sittings = SIT
-- what each sitting puts on the table, one after the other: dish, size, and where it stands (x, y seen from the middle of the table)
local LAY = {
  { { "country-loaf", 0.58, { -2.18, 2.35 }, { -1.52, 2.31 } }, { "cheese", 0.58, { 1.52, 2.35 }, { 2.18, 2.31 } }, { "butter", 0.58, { -0.33, 2.35 }, { 0.33, 2.31 } }, { "valley-ale", 0.52, { -3.18, 2.33 }, { 3.18, 2.33 } } },
  { { "orchard-tart", 0.58, { -3.05, 0.76 }, { -2.94, 0.27 } }, { "orchard-tart", 0.58, { 2.95, 0.76 }, { 3.06, 0.27 } }, { "cheese", 0.58, { -3.05, -1.15 }, { -2.94, -1.59 } }, { "cellar-cider", 0.52, { -3.0, -0.22 }, { 3.0, -0.22 } } },
  { { "praline-box", 0.58, { 2.95, -1.15 }, { 3.06, -1.59 } }, { "praline", 0.58, { -3.05, -2.01 }, { -2.94, -2.48 } }, { "praline-box", 0.58, { 2.95, -2.01 }, { 3.06, -2.48 } }, { "beet-rum", 0.52, { -3.0, -2.95 }, { 3.0, -2.95 } } },
  { { "orchard-tart", 0.58, { -0.66, -1.30 } }, { "praline-box", 0.58, { 0.66, -1.30 } }, { "cherry-liqueur", 0.62, { 0.91, -0.80 } }, { "valley-sparkling", 0.70, { -0.91, -0.80 } }, { "banquet-cake", 1.7, { 0, -0.84 } } },
  { {"vanilla-coffee",.46,{-2.95,1.33}}, {"spirit-coffee",.46,{2.95,1.33}},
    {"cherry-tea",.46,{-2.95,-.68}}, {"blossom-tea",.46,{2.95,-.68}} },
}
local function total() local n = 0; for _, r in ipairs(SIT) do n = n + (storage.served[r] or 0) end; return n end
B.total = total
function B.close() -- a sitting that has been served stays closed, also after an update of the mod
  local open=total()-(storage.served[cups] or 0)>=ALL-limits[cups]
  for _,f in pairs(game.forces) do
    for _,r in ipairs(SIT) do
      local recipe=f.recipes[r]
      if recipe then
        if (storage.served[r] or 0)>=limits[r] then recipe.enabled=false
        elseif r==cups then
          recipe.enabled=open and not storage.old_feast and f.technologies["ft-after-dinner"].researched and f.technologies["ft-the-grand-banquet"].researched
        end
      end
    end
  end
end
-- The tabletop stands 0.67 tiles above the floor. The floor itself follows the map grid.
local TABLE_LIFT = 0.67 * math.sin(math.pi / 4)
local function serve(t, dish) -- the food itself, each piece with a soft shadow
  local size, out = dish[2], {}
  for k = 3, #dish do
    local x, y = dish[k][1], -dish[k][2] - TABLE_LIFT
    out[#out + 1] = rendering.draw_sprite{ sprite = "ft-dish-shadow", surface = t.surface, target = { entity = t, offset = { x + 0.10 * size, y } }, x_scale = size, y_scale = size, render_layer = "higher-object-under" }
    out[#out + 1] = rendering.draw_sprite{ sprite = "item/ft-" .. dish[1], surface = t.surface, target = { entity = t, offset = { x, y - size * 0.18 } }, x_scale = size, y_scale = size, render_layer = "higher-object-under" }
  end
  return out
end
function B.dress(t) -- lays the dishes of every sitting that has been served so far
  local shown = storage.dishes[t.unit_number] or {}
  for k, r in ipairs(SIT) do for j = 1, math.floor((storage.served[r] or 0) / limits[r] * #LAY[k]) do
    local i = k * 10 + j
    if not (shown[i] and shown[i][1].valid) then shown[i] = serve(t, LAY[k][j]) end
  end end
  storage.dishes[t.unit_number] = shown
end
function B.built(e)
  local t = e.entity or e.destination
  if t and t.valid and t.name == "ft-grand-banquet" then
    storage.tables[t.unit_number] = t
    B.dress(t)
  end
end
function B.course(e)
  local r = e.recipe and (type(e.recipe) == "string" and e.recipe or e.recipe.name)
  local prev = storage.served[r] or 0
  if prev >= limits[r] then return end
  storage.served[r] = prev + 1
  local n, t = total(), e.entity
  if t and t.valid then
    -- Sittings are shared, so every standing table gets the same course.
    storage.tables[t.unit_number] = t
    for i, id in ipairs(SIT) do
      if id == r and math.floor(prev / limits[r] * #LAY[i]) < math.floor((prev+1) / limits[r] * #LAY[i]) then
        for unit, table_entity in pairs(storage.tables) do
          if table_entity.valid then B.dress(table_entity)
          else storage.tables[unit] = nil; storage.dishes[unit] = nil end
        end
      end
    end
    if storage.served[r] >= limits[r] then B.close(); game.print({ "ft-message.sitting-" .. r }) end
  end
  if n >= ALL and not storage.win_at then storage.win_at = game.tick + 480; celebrate.finish(t) end -- eight seconds to look at the full table
end
function B.ending()
  if not storage.win_at or storage.won or game.tick < storage.win_at then return end
  storage.won = true
  local party=storage.party
  if party and party.surface.valid then
    local s=party.surface
    if not s.always_day and not s.freeze_daytime then s.daytime=(party.day+(game.tick-party.start)/s.ticks_per_day)%1 end
  end
  storage.party=nil
  game.set_win_ending_info{ bullet_points=celebrate.report(), title = { "ft-victory.title" }, message = { storage.old_feast and "ft-victory.classic" or "ft-victory.message" }, final_message = { "ft-victory.final" } }
  game.reset_game_state()
  game.set_game_state{ game_finished = true, player_won = true, can_continue = true }
end
function B.removed(e)
  storage.tables[e.entity.unit_number] = nil
  storage.dishes[e.entity.unit_number] = nil -- the drawings vanish with the table
  for u, d in pairs(storage.dishes) do local _, one = next(d); if one and not one[1].valid then storage.dishes[u] = nil end end
end
return B
