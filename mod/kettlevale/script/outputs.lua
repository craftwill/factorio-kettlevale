-- One pass per half second. Only inspect a recipe if the engine reports a blockage.
local M = {}
local status = defines.entity_status
local function clear(a)
  for _,o in ipairs{a.plate,a.icon} do if o.valid then o.destroy() end end
  a.plate,a.icon,a.since,a.next_check=nil,nil,nil,nil
end
local function cause(e)
  local recipe=e.get_recipe()
  if not recipe and e.type=="furnace" and e.previous_recipe then
    local name=e.previous_recipe.name
    recipe=type(name)=="string" and prototypes.recipe[name] or name
  end
  if not recipe then return end
  local inv=e.get_output_inventory()
  local best,ratio=nil,0
  for _,out in pairs(recipe.products) do
    local n,amount=out.name,out.amount or out.amount_max or 1
    if out.type=="fluid" then
      for j=1,e.fluids_count do
        local f=e.get_fluid(j)
        if f and f.name==n then
          local capacity=e.get_fluid_capacity(j)
          if f.amount+amount>capacity+0.001 then return "fluid/"..n end
          if f.amount>ratio*amount then best,ratio="fluid/"..n,f.amount/amount end
        end
      end
    elseif inv and inv.valid then
      local held=inv.get_item_count(n)
      local capacity=prototypes.item[n].stack_size
      if held>0 and (held+amount>capacity or not inv.can_insert{name=n,count=amount}) then return "item/"..n end
      if held>ratio*amount then best,ratio="item/"..n,held/amount end
    end
  end
  return best
end
local function inspect(a,tick)
  local e=a.entity
  local state=e.status
  if state~=status.full_output and state~=status.not_enough_space_in_output then
    if a.since then clear(a) end
    return
  end
  if not a.since then a.since=tick;return end
  if tick-a.since<180 or (a.next_check and tick<a.next_check) then return end
  local sprite=cause(e)
  a.next_check=tick+120
  if not sprite then clear(a);return end
  if a.icon and a.icon.valid then if a.icon.sprite~=sprite then a.icon.sprite=sprite end;return end
  local dy=e.prototype.selection_box.left_top.y-0.5
  local function draw(name,size,y)
    return rendering.draw_sprite{sprite=name,surface=e.surface,forces={e.force},target={entity=e,offset={0,y}},
      x_scale=size,y_scale=size,render_layer="entity-info-icon"}
  end
  a.plate=draw("ft-jam",0.46,dy)
  a.icon=draw(sprite,0.59,dy-0.045)
end
local keep={["ft-produce-crate"]=true,["ft-pantry-cupboard"]=true,["ft-copper-vat"]=true,["ft-grand-banquet"]=true}
function M.add(e)
  if not e or not e.valid or not e.unit_number then return end
  if keep[e.name] then storage.pantry[e.unit_number]=e end
  if e.type~="assembling-machine" and e.type~="furnace" then return end
  if e.name:sub(1,3)~="ft-" or e.name=="ft-grand-banquet" then return end
  local id=e.unit_number
  if storage.tracked[id] then return end
  storage.cursor=storage.cursor%30+1
  storage.tracked[id]=storage.cursor
  storage.groups[storage.cursor][id]={entity=e}
end
function M.init()
  storage.groups,storage.tracked,storage.cursor,storage.pantry={}, {},0,{}
  for i=1,30 do storage.groups[i]={} end
  for _,s in pairs(game.surfaces) do
    for _,e in pairs(s.find_entities_filtered{type={"assembling-machine","furnace","container","storage-tank"}}) do M.add(e) end
  end
end
function M.reset()
  if storage.groups then for _,group in ipairs(storage.groups) do for _,a in pairs(group) do clear(a) end end end
  M.init()
end
function M.update(tick)
  local group=storage.groups[tick%30+1]
  local enabled=settings.global["ft-full-output"].value
  for id,a in pairs(group) do
    if not a.entity.valid then clear(a);group[id]=nil;storage.tracked[id]=nil
    elseif enabled then inspect(a,tick)
    elseif a.since then clear(a) end
  end
end
return M
