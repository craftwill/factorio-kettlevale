-- The public ID gets one migration, even on farms that ran the old ones.
-- Park research without prerequisites so Factorio can load unfinished work.
local initial_costs = (storage.goal_version or 1) < 3
for _, force in pairs(game.forces) do
  local current, progress = force.current_research, force.research_progress
  local pending, changed = {}, false
  local function visible(tech)
    return force.technologies[(tech.name:gsub("^ft%-048%-", "ft-"))]
  end
  for i, tech in ipairs(force.research_queue) do
    pending[i] = visible(tech)
    if pending[i] ~= tech then changed = true end
  end
  local overflow = storage.tasting_queues and storage.tasting_queues[force.index]
  if overflow then
    for i, tech in ipairs(overflow) do overflow[i] = visible(tech) end
  end
  local paid = {}
  for _, id in ipairs{"imports","quick-carrying","full-trays","cake-decorating","the-grand-banquet"} do
    local old = force.technologies["ft-048-" .. id]
    local target = force.technologies["ft-" .. id]
    if old.researched then
      target.researched = true
    else
      local amount = old == current and progress or old.saved_progress
      if amount and amount > 0 then
        -- Since 0.3.3 the same number of paid units covers a larger fraction.
        if not initial_costs then
          amount = amount * old.research_unit_count / target.research_unit_count
        end
        paid[target.name] = amount
      end
    end
    old.enabled = false
  end
  if changed then force.research_queue = {} end
  for name, amount in pairs(paid) do
    force.technologies[name].saved_progress = amount
  end
  if changed then
    local queue, seen = {}, {}
    local function enqueue(tech)
      if seen[tech.name] or tech.researched then return end
      seen[tech.name] = true
      for _, parent in pairs(tech.prerequisites) do enqueue(parent) end
      queue[#queue+1] = tech
    end
    for _, tech in ipairs(pending) do enqueue(tech) end
    force.research_queue = queue
    if current and force.current_research == current and progress > 0 then
      force.research_progress = progress
    end
    if #force.research_queue < #queue then
      storage.tasting_queues = storage.tasting_queues or {}
      storage.tasting_queues[force.index] = queue
    end
  end
end
