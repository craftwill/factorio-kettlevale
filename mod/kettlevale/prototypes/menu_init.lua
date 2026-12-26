-- A clean, independent sandbox per shot. Never run this code on a player's surface.
-- This module is a string because Factorio executes a simulation's init in its console.
return [==[
local s = game.surfaces[1]
game.tick_paused=false
local f = game.forces.player
local function id(n) return "ft-" .. n end
local function pos(x,y) return {x+.5,y+.5} end
local function key(x,y) return x .. "/" .. y end
s.freeze_daytime = true
s.daytime = scene.day
s.min_brightness = .39
s.generate_with_lab_tiles = true
s.request_to_generate_chunks({0,0},3)
s.force_generate_chunk_requests()
local area = {{-96,-64},{96,64}}
for _,e in pairs(s.find_entities(area)) do if e.valid and e.type ~= "character" then e.destroy() end end
s.destroy_decoratives{area=area}
local tiles = {}
for j,row in ipairs(scene.tiles) do
  local x = -96
  for count,c in row:gmatch("(%d+)(%a)") do
    local name = id(scene.legend[c])
    for i=1,tonumber(count) do
      tiles[#tiles+1]={name=name,position={x,j-65}}
      x=x+1
    end
  end
end
s.set_tiles(tiles,true)
local decor = {}
for _,a in ipairs(scene.deco) do decor[#decor+1]={name=id(a[1]),position=pos(a[2],a[3]),amount=1} end
s.create_decoratives{check_collision=true,decoratives=decor}
local placed,posts = {},{}
for i,a in ipairs(scene.entities) do
  local opts = {name=id(a.n),position=pos(a.x,a.y),force=a.neutral and "neutral" or "player",
    direction=a.d or 0,create_build_effect_smoke=false,raise_built=false}
  if a.ore then opts.amount=a.ore end
  if a.r then f.recipes[id(a.r)].enabled=true end
  local e=s.create_entity(opts)
  if e then
    placed[i]=e
    if e.type=="electric-pole" then posts[key(a.x,a.y)]=e end
    if e.type=="assembling-machine" then e.set_recipe(id(a.r)) end
    if a.filter then e.set_filter(1,id(a.filter)); e.use_filters=true end
    if a.fuel then e.get_fuel_inventory().insert{name=id("firewood"),count=a.fuel} end
    if a.stock then e.insert{name=id(a.stock),count=180} end
    if a.start then
      local inv=e.get_inventory(defines.inventory.crafter_input)
      for _,part in ipairs(a.start) do inv.insert{name=id(part[1]),count=part[2]} end
    end
  end
end
local copper=defines.wire_connector_id.pole_copper
for _,pair in ipairs(scene.wires) do
  local a,b=posts[key(pair[1],pair[2])],posts[key(pair[3],pair[4])]
  if a and b then a.get_wire_connector(copper,true).connect_to(b.get_wire_connector(copper,true)) end
end
-- Preload the line once. From here on the engines, inserters and recipes do the work.
for i,a in ipairs(scene.entities) do
  local e=placed[i]
  if e then
    if a.fluid and e.type=="storage-tank" then e.insert_fluid{name=id(a.fluid),amount=4200} end
    if a.wort then e.insert_fluid{name=id("wort"),amount=60} end
    if a.buffer then e.insert_fluid{name=id(a.buffer),amount=90} end
    if a.item then
      local item={name=id(a.item),count=1}
      if a.density>=1 or i%2==0 then e.get_transport_line(1).insert_at_back(item) end
      if a.density>1 or (a.density==1 and i%3==0) then e.get_transport_line(2).insert_at_back(item) end
    end
  end
end
local view=game.simulation
if view then
  view.camera_position=scene.camera[1]
  view.camera_zoom=scene.zoom
  view.camera_alt_info=false
  view.camera_show_alerts=false
end
]==]

