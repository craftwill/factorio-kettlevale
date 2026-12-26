-- Pip works only from an explicit player order. LuaEntity identity survives a save
-- and keeps a replacement ghost at the same coordinates from inheriting the order.
local J = {}
local PATH = "ft-garden-path"
local DRY = { ["ft-meadow"]=true, ["ft-loam"]=true, ["ft-clover"]=true,
              ["ft-salt-flat"]=true, ["ft-barley-grass"]=true }
local placeable, names = {}, {}
for slug in ([[
  gatherer kiln millstone kneader brick-oven tasting-table spring-pump tinkers-bench
  market-stall range-engine powered-gatherer dairy-barn churn cheese-press orchard
  pastry-table sugar-boiler glasshouse roaster conche chocolatier import-store
  export-store hen-house stand-mixer tunnel-oven decorating-table grand-banquet
  brew-kettle fermenting-tub fruit-press barrel-cellar pot-still vineyard
  riddling-rack samovar espresso-bar
  conveyor cellar-chute sorting-gate marble-conveyor marble-chute marble-gate
  tongs-arm ladle-arm quick-tongs produce-crate pantry-cupboard copper-pipe
  cellar-pipe copper-vat line-post lantern
]]):gmatch("%S+") do
  placeable["ft-"..slug]=true
  names[#names+1]="ft-"..slug
end

local function distance(a,b)
  return (a.x-b.x)^2 + (a.y-b.y)^2
end
local function adjacent(pos,box)
  if not pos then return false end
  local a,b=box.left_top,box.right_bottom
  local dx=math.max(a.x-pos.x,0,pos.x-b.x)
  local dy=math.max(a.y-pos.y,0,pos.y-b.y)
  return dx*dx+dy*dy <= 1.75^2
end
local function tile_key(surface,q)
  return surface..":"..math.floor(q.x)..":"..math.floor(q.y)
end
local function site_key(e)
  local q=e.position
  return e.surface.index..":"..e.type..":"..q.x..":"..q.y
end
local function queue(index)
  storage.pip_orders=storage.pip_orders or {}
  storage.pip_claims=storage.pip_claims or {}
  local q=storage.pip_orders[index]
  if not q then
    q={cursor=1}
    storage.pip_orders[index]=q
  end
  return q
end
local function retire(j)
  if storage.pip_claims[j.key]==j then storage.pip_claims[j.key]=nil end
  j.closed=true
end
function J.on_removed(index)
  local q=storage.pip_orders and storage.pip_orders[index]
  if q then
    for _,j in ipairs(q) do retire(j) end
    storage.pip_orders[index]=nil
  end
end
function J.cancel(event)
  local e=event.entity or event.ghost
  if not (e and e.valid and storage.pip_claims) then return end
  local j=storage.pip_claims[site_key(e)]
  if j and j.entity==e then retire(j) end
end

-- Keep the quality and underlying soil for observed paths. In older saves
-- only a real mineable path over native dry land can be a candidate.
function J.path(event)
  storage.pip_paths=storage.pip_paths or {}
  for _,t in pairs(event.tiles or {}) do
    local k=tile_key(event.surface_index,t.position)
    local mark
    if event.tile and event.tile.name==PATH then
      mark={owner=event.player_index, soil=t.old_tile and t.old_tile.name,
            quality=event.quality and event.quality.name or "normal"}
    end
    storage.pip_paths[k]=mark
  end
end
local function path_info(e,index)
  local t=e.surface.get_tile(e.position)
  if t.name~=PATH or not DRY[t.hidden_tile] or t.double_hidden_tile then return end
  local mark=storage.pip_paths and storage.pip_paths[tile_key(e.surface.index,e.position)]
  if mark and (mark.owner~=index or mark.soil~=t.hidden_tile) then return end
  return t.hidden_tile, mark and mark.quality or "normal"
end
local function bounds(e,proto,tile)
  local q=e.position
  if tile then
    local x,y=math.floor(q.x),math.floor(q.y)
    return {left_top={x=x,y=y},right_bottom={x=x+1,y=y+1}}
  end
  -- Include the whole occupied tile area, even for a narrow belt or pole.
  local w,h=proto.tile_width/2,proto.tile_height/2
  if e.direction%8==4 then w,h=h,w end
  local a,b=e.bounding_box.left_top,e.bounding_box.right_bottom
  return {left_top={x=math.min(q.x-w,a.x),y=math.min(q.y-h,a.y)},
          right_bottom={x=math.max(q.x+w,b.x),y=math.max(q.y+h,b.y)}}
end
local function one_item(proto,item,tile)
  local options=proto.items_to_place_this
  if not (options and #options==1 and options[1].name==item and options[1].count==1) then return false end
  local ip=prototypes.item[item]
  if not ip or ip.type~="item" then return false end
  local result=tile and ip.place_as_tile_result and ip.place_as_tile_result.result or ip.place_result
  return result and result.name==item
end

function J.record(event)
  local e,id=event.entity,event.player_index
  if not (e and e.valid and id) then return end
  local p=game.get_player(id)
  if not (p and p.valid and e.surface==p.physical_surface) then return end
  local kind,item,proto,soil,quality
  if event.name==defines.events.on_marked_for_deconstruction then
    if e.type=="deconstructible-tile-proxy" then
      soil,quality=path_info(e,id)
      if not soil then return end
      item,kind,proto=PATH,"unpath",prototypes.tile[PATH]
    elseif placeable[e.name] then
      item,kind,proto=e.name,"remove",e.prototype
    else return end
  elseif e.type=="entity-ghost" and placeable[e.ghost_name] then
    item,kind,proto=e.ghost_name,"build",e.ghost_prototype
  elseif e.type=="tile-ghost" and e.ghost_name==PATH then
    item,kind,proto=PATH,"path",e.ghost_prototype
    local tile=e.surface.get_tile(e.position)
    if not DRY[tile.name] or tile.hidden_tile or tile.double_hidden_tile then return end
    soil=tile.name
  else return end
  if e.force~=p.force and kind~="unpath" then return end
  if not one_item(proto,item,item==PATH) then return end
  local q=queue(id)
  local key=site_key(e)
  local old=storage.pip_claims[key]
  if old then
    if old.entity==e and old.owner==id then return end
    retire(old)
    if old.entity==e then return end -- ambiguous ownership
  end
  local j={owner=id,force=p.force.index,surface=e.surface.index,key=key,entity=e,
           kind=kind,item=item,quality=quality or e.quality.name,soil=soil,
           box=bounds(e,proto,item==PATH),pos=e.position,direction=e.direction}
  storage.pip_claims[key]=j
  q[#q+1]=j
end

-- 0.4.3 did not keep orders for crates, belts, poles, etc. A mark has no
-- separate player getter. Recover nearby orders only for a single-player
-- force and an exact last_user match. Live multiplayer relies on events.
local function recover(p,s)
  if s.pip_scan and s.pip_scan>game.tick and s.pip_scan_surface==p.physical_surface.index then return end
  s.pip_scan,s.pip_scan_surface=game.tick+180,p.physical_surface.index
  if game.is_multiplayer() or #p.force.players~=1 then return end
  local surface,center=p.physical_surface,p.physical_position
  local function add(list,marked)
    for _,e in pairs(list) do
      if e.valid and (not storage.pip_claims or not storage.pip_claims[site_key(e)])
          and e.last_user==p and (marked or not e.ghost_unit_number) then
        J.record{entity=e,player_index=p.index,name=marked and defines.events.on_marked_for_deconstruction
                                                   or defines.events.on_built_entity}
      end
    end
  end
  -- This slow pass is local and filtered to marked equipment. A fixed prefix
  -- repeatedly returned the same jobs on large cuts and starved the rest.
  add(surface.find_entities_filtered{position=center,radius=32,force=p.force,
      name=names,to_be_deconstructed=true},true)
  add(surface.find_entities_filtered{position=center,radius=32,force=p.force,
      type={"entity-ghost","tile-ghost"},limit=128},false)
end

local function placing(j) return j.kind=="build" or j.kind=="path" end
local function alive(j)
  if j.closed or not j.entity.valid or not storage.pip_claims or storage.pip_claims[j.key]~=j then return false end
  local e=j.entity
  if e.surface.index~=j.surface or distance(e.position,j.pos)>0 then return false end
  if e.direction~=j.direction then
    j.direction,j.retry=e.direction,nil
    j.box=bounds(e,placing(j) and e.ghost_prototype or e.prototype,j.item==PATH)
  end
  if j.kind=="unpath" then
    local soil,quality=path_info(e,j.owner)
    return soil==j.soil and quality==j.quality and e.surface.get_tile(j.pos).to_be_deconstructed(j.force)
  end
  if e.force.index~=j.force or e.quality.name~=j.quality then return false end
  if placing(j) then return e.ghost_name==j.item and not e.to_be_deconstructed() end
  return e.name==j.item and e.to_be_deconstructed()
end
function J.valid(p,s,j)
  if not (j and j.owner==p.index and j.force==p.force.index and j.surface==p.physical_surface.index)
      or (j.retry and j.retry>game.tick) or distance(j.pos,p.physical_position)>32^2 or not alive(j) then return false end
  if placing(j) then return j.entity.is_registered_for_construction() end
  return j.entity.is_registered_for_deconstruction(p.force)
end
function J.defer(p,s,j)
  if j and j.owner==p.index then j.retry=game.tick+120 end
end

local function removable(e,p)
  -- Native mining touches exactly this marked piece of equipment. Grass,
  -- nearby flowers and resources are not obstacles to picking it up.
  if not placeable[e.name] or e.force~=p.force or not e.to_be_deconstructed()
      or not e.minable or e.to_be_upgraded() or e.item_request_proxy then return false end
  -- A deconstruction mark pauses work, so waiting for an empty fuel buffer,
  -- finished craft or dry pipe can never succeed. Let native mining settle
  -- the partial recipe and fluid network exactly once into the trip buffer.
  return true
end
local function safe(p,j)
  local e,box=j.entity,j.box
  if j.kind=="remove" then return removable(e,p) end
  local a,b=box.left_top,box.right_bottom
  local surface=e.surface
  local ruin=storage.ruin
  if ruin and ruin.valid and ruin.surface==surface then
    local r=ruin.position
    if a.x<r.x+4.25 and b.x>r.x-4.25 and a.y<r.y+2.65 and b.y>r.y-2.65 then return false end
  end
  if j.kind=="path" then
    local t=surface.get_tile(j.pos)
    if t.name~=j.soil or t.hidden_tile or t.double_hidden_tile then return false end
  end
  -- FT equipment and paths retain ground decor in their prototypes.
  -- Scenery entities (trees, rocks, flowers, ruins) still block the site.
  local area={{a.x+.001,a.y+.001},{b.x-.001,b.y-.001}}
  local others=surface.find_entities_filtered{area=area,limit=65}
  if #others>=65 then return false end
  for _,other in pairs(others) do
    if other~=e and other.type~="resource" then
      return false
    end
  end
  return true
end

local function pocket(p)
  local character=p.character
  if character and character.valid then return character.get_main_inventory() end
  return p.get_main_inventory()
end
local function clean(stack,j)
  return stack.valid_for_read and stack.name==j.item and stack.quality.name==j.quality
     and stack.type=="item" and not stack.item_number and stack.health==1 and stack.spoil_tick==0
end
local function source(inv,j)
  if not inv then return end
  local a=inv.find_item_stack{name=j.item,quality=j.quality}
  if not a then return end
  if clean(a,j) then return a end
  for i=1,#inv do if clean(inv[i],j) then return inv[i] end end
end
local function cargo(s)
  if not s.cargo or not s.cargo.valid then s.cargo=game.create_inventory(1) end
  return s.cargo[1]
end
function J.carried(s)
  local a=s.cargo and s.cargo.valid and s.cargo[1]
  if a and a.valid_for_read then return a.name,a.count,a.quality.name end
  if s.overflow and s.overflow.valid and not s.overflow.is_empty() then
    for i=1,#s.overflow do
      local v=s.overflow[i]
      if v.valid_for_read then return v.name,v.count,v.quality.name end
    end
  end
end
local function give(inv,stack)
  if not stack.valid_for_read or not inv then return end
  -- transfer_stack moves actual objects and leaves every unaccepted item in place.
  for i=1,#inv do
    local slot=inv[i]
    if slot.valid_for_read and slot.name==stack.name and slot.quality.name==stack.quality.name then
      slot.transfer_stack(stack)
      if not stack.valid_for_read then return end
    end
  end
  local slot=inv.find_empty_stack{name=stack.name,quality=stack.quality.name}
  if slot then slot.transfer_stack(stack) end
end
function J.refund(p,s)
  s.pip_batch=nil
  s.collect=nil
  local inv=pocket(p)
  if s.cargo and s.cargo.valid then give(inv,s.cargo[1]) end
  if s.overflow and s.overflow.valid then
    for i=1,#s.overflow do give(inv,s.overflow[i]) end
    if s.overflow.is_empty() then s.overflow.destroy();s.overflow=nil end
  end
  return J.carried(s)==nil
end

-- Rotate a bounded window through the owner's queue. Invalid references are
-- discarded without inspecting the player's base or any other player's jobs.
local function candidates(p,s,match)
  local list,seen={},{}
  local q=storage.pip_orders and storage.pip_orders[p.index]
  if not q then return list end
  for _=1,math.min(128,#q) do
    if q.cursor>#q then q.cursor=1 end
    local i=q.cursor
    local j=q[i]
    if not alive(j) then
      retire(j)
      q[i]=q[#q];q[#q]=nil
    else
      q.cursor=i+1
      -- A swap from the tail after wrapping can revisit an earlier entry.
      if not seen[j] and (not match or (j~=match and j.kind==match.kind and j.item==match.item and j.quality==match.quality))
          and J.valid(p,s,j) then
        list[#list+1]=j
        seen[j]=true
      end
    end
  end
  return list
end
-- Removal starts with empty paws. Once a piece is picked up, stay in
-- removal mode and visit the nearest matching mark. Never reuse a mined
-- stack to fill an unrelated ghost on the way home.
local function collecting(s,j)
  local c=s.collect
  if not c then return not J.carried(s) end
  local a=s.cargo and s.cargo.valid and s.cargo[1]
  return c.kind==j.kind and c.item==j.item and c.quality==j.quality and c.count<10
      and a and clean(a,j) and a.count==c.count and a.count<a.prototype.stack_size
end
function J.next(p,s)
  if J.carried(s) then
    if s.collect then
      if not collecting(s,s.collect) then return nil end
      local list=candidates(p,s,s.collect)
      table.sort(list,function(a,b)
        local x,y=distance(a.pos,s.pos),distance(b.pos,s.pos)
        if x==y then return a.key<b.key end
        return x<y
      end)
      for i=1,#list do
        local j=list[i]
        if safe(p,j) then return j end
        J.defer(p,s,j)
      end
      return nil
    end
    local j=s.pip_batch and s.pip_batch[1]
    if j and J.valid(p,s,j) and clean(s.cargo[1],j) and safe(p,j) then return j end
    return nil
  end
  s.pip_batch,s.collect=nil,nil
  recover(p,s)
  local q=storage.pip_orders and storage.pip_orders[p.index]
  if not q or #q==0 then return nil end
  local list=candidates(p,s)
  local origin=p.physical_position
  local priority={}
  for _,j in ipairs(list) do
    if j.kind=="remove" and j.entity.type=="container" then
      priority[j]=j.entity.has_items_inside() and 1 or 2
    end
  end
  table.sort(list,function(a,b)
    if priority[a]~=priority[b] then
      return (priority[a] or 0)>(priority[b] or 0)
    end
    local x,y=distance(a.pos,origin),distance(b.pos,origin)
    if x==y then return a.key<b.key end
    return x>y
  end)
  local inv=pocket(p)
  -- candidates already limits this scan to 128. A second truncation here
  -- lets recurring blocked ghosts permanently hide a valid cut behind them.
  for i=1,#list do
    local j=list[i]
    if (not placing(j) or source(inv,j)) and safe(p,j) then return j end
    J.defer(p,s,j)
  end
end
function J.pickup(p,s,j)
  if J.carried(s) or not J.valid(p,s,j) or not safe(p,j) then return false end
  if not placing(j) then return true end
  if not s.pos or distance(s.pos,p.physical_position)>4 then return false end
  local stack=source(pocket(p),j)
  if not stack then return false end
  local planned={j}
  local pool=candidates(p,s,j)
  local limit=math.min(10,stack.count)
  local checked=0
  while #planned<limit and #pool>0 and checked<24 do
    local last,nearest=planned[#planned].pos,1
    for i=2,#pool do
      local x,y=distance(pool[i].pos,last),distance(pool[nearest].pos,last)
      if x<y or (x==y and pool[i].key<pool[nearest].key) then nearest=i end
    end
    local other=table.remove(pool,nearest)
    if safe(p,other) then planned[#planned+1]=other else J.defer(p,s,other) end
    checked=checked+1
  end
  local load=cargo(s)
  if not load.transfer_stack(stack,#planned) then J.refund(p,s);return false end
  s.pip_batch=planned
  return true
end

local function build(p,s,j)
  local a=cargo(s)
  if not s.pip_batch or s.pip_batch[1]~=j or not clean(a,j) then return false end
  if not s.overflow or not s.overflow.valid then s.overflow=game.create_inventory(16) end
  local hit,created=j.entity.silent_revive{raise_revive=true,overflow=s.overflow}
  if hit==nil and not created then return false end
  if a.count==1 then a.clear() else a.count=a.count-1 end
  table.remove(s.pip_batch,1)
  if created and created.valid then created.last_user=p end
  if j.kind=="path" then
    storage.pip_paths=storage.pip_paths or {}
    storage.pip_paths[tile_key(j.surface,j.pos)]={owner=p.index,soil=j.soil,quality=j.quality}
  end
  if s.overflow.is_empty() then s.overflow.destroy();s.overflow=nil else s.pip_batch=nil end
  return true
end
local function unpath(p,s,j)
  local tile=j.entity.surface.get_tile(j.pos)
  local surface,q=j.entity.surface,tile.position
  local load=cargo(s)
  if tile.name~=PATH or tile.hidden_tile~=j.soil or not tile.to_be_deconstructed(p.force) then return false end
  -- The sole occupant is the tile marker itself. Disable clearing of
  -- entities, decoratives and neighbour correction when restoring dry soil.
  surface.set_tiles({{name=j.soil,position=q}},false,false,false,true)
  local restored=surface.get_tile(q)
  if restored.name~=j.soil then return false end
  if j.entity.valid and restored.to_be_deconstructed(p.force) then restored.cancel_deconstruction(p.force) end
  if storage.pip_paths then storage.pip_paths[tile_key(j.surface,q)]=nil end
  if not load.valid_for_read then return load.set_stack{name=PATH,count=1,quality=j.quality} end
  load.count=load.count+1
  return true
end
local function mine(s,j)
  local e=j.entity
  -- Reserve room for every inventory slot before mining. Additional slots
  -- cover the building, inserter hand and the longest FT underground belt.
  local size=256
  for i=1,(e.get_max_inventory_index() or 0) do
    local inv=e.get_inventory(i)
    if inv then size=size+#inv end
  end
  if s.overflow and s.overflow.valid then
    -- Keep all contents already collected, including stacks of the same
    -- item as the container. Provide fresh space for this site too.
    size=size+#s.overflow
    if size>65535 then return false end
    s.overflow.resize(size)
    if #s.overflow<size then return false end
  elseif size<=65535 then s.overflow=game.create_inventory(size)
  else return false end
  local buffer=s.overflow
  local ok=e.mine{inventory=buffer,force=false,ignore_minable=false,raise_destroyed=true}
  -- Even a partial extraction must go home before another order. Do not
  -- reconstruct stacks from item counts, including blueprints and quality.
  if ok then
    local part=buffer.find_item_stack{name=j.item,quality=j.quality}
    if part then cargo(s).transfer_stack(part,1) end
  end
  if buffer.is_empty() then buffer.destroy();s.overflow=nil end
  return ok
end
function J.finish(p,s,j)
  if not J.valid(p,s,j) or not adjacent(s.pos,j.box) or not safe(p,j) then
    J.defer(p,s,j)
    return false
  end
  local success
  if placing(j) then success=build(p,s,j)
  elseif collecting(s,j) then
    s.pip_batch=nil
    if j.kind=="unpath" then success=unpath(p,s,j)
    else success=mine(s,j) end
    if success then
      s.collect={kind=j.kind,item=j.item,quality=j.quality,count=(s.collect and s.collect.count or 0)+1}
    end
  end
  if success then retire(j) else J.defer(p,s,j) end
  return success or false
end
return J


