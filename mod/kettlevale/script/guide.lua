local H={}
local D=require("prototypes.design")
local water="spring-water"
local wood,pots,stone="fallen-timber","old-kitchenware","fieldstone"
local land={
  [1]={stone},[2]={pots,wood},[3]={pots,"wheat"},[4]={"wheat"},[5]={water},[6]={water},
  [7]={water},[8]={"salt",water},[9]={stone},[12]={wood},[15]={wood},[17]={"wheat"},[18]={water},
  [21]={"wheat",water},[23]={"salt"},[24]={water},[28]={"sugar-beet"},[29]={"sugar-beet",water},
  [34]={"salt"},[35]={water},[36]={water},[42]={water},[44]={"wheat",water},[45]={water},[50]={water},
  [52]={water},[57]={water}
}
-- The numbered hints predate the two branch insertions. Anchor those
-- hints to their original tasks, so an unrelated step cannot shift a pin.
local original=land
land={}
local extra={["tea-leaf"]={"tea-leaf"},["green-tea"]={"tea-leaf",water},
  ["rolled-tea"]={"tea-leaf"},["black-tea"]={water},["milk-tea"]={water},["apple-tea"]={water},
  ["coffee-cherry"]={"coffee-cherry"},["green-coffee"]={"coffee-cherry",water},
  ["roasted-coffee"]={},espresso={water},["milk-coffee"]={water},mocha={water},["caramel-coffee"]={water},
  ["vanilla-coffee"]={water},["spirit-coffee"]={water},["blossom-tea"]={water},["cherry-tea"]={water}}
local j=0
for i,g in ipairs(D.goals) do
  if extra[g[2]] then land[i]=extra[g[2]] else j=j+1;land[i]=original[j] end
end
function H.land(row,key)
  if key~="step-"..storage.goal then return end
  for _,id in ipairs(land[storage.goal] or {}) do
    local n="ft-"..(id==wood and "firewood" or id)
    local b=row.add{type="sprite-button",style="slot_button",sprite=(id==water and "fluid/" or "item/")..n,
      tooltip={"ft-vale.map",id==water and prototypes.fluid[n].localised_name or prototypes.item[n].localised_name},tags={ft_land=id}}
    b.style.size=54
  end
end
function H.find(p,id)
  local s=game.surfaces.nauvis
  local grove=storage.groves and storage.groves[id]
  if grove and s.find_entity("ft-"..id,{grove.x,grove.y}) then return {x=grove.x,y=grove.y} end
  local q=p.physical_surface==s and p.physical_position or p.force.get_spawn_position(s)
  local cx,cy=math.floor(q.x/32),math.floor(q.y/32)
  local best,dist=nil,math.huge
  local function check(x,y)
    local a,b=x*32,y*32
    if not p.force.is_chunk_charted(s,{x,y}) then return end
    local area={{a,b},{a+32,b+32}}
    local hits
    if id==water then hits=s.find_tiles_filtered{area=area,name={"ft-spring-shallows","ft-spring-deeps"}}
    else hits=s.find_entities_filtered{area=area,name="ft-"..id,type="resource"} end
    for _,hit in pairs(hits) do
      local u=hit.position
      if id==water then u={x=u.x+.5,y=u.y+.5} end
      if math.floor(u.x/32)==x and math.floor(u.y/32)==y then
        local d=(u.x-q.x)^2+(u.y-q.y)^2
        if d<dist then dist,best=d,u end
      end
    end
  end
  -- Expanding squares. Stop only after the closest candidate beats every unvisited chunk.
  check(cx,cy)
  for r=1,12 do
    for k=-r,r do
      check(cx+k,cy-r);check(cx+k,cy+r)
      if math.abs(k)<r then check(cx-r,cy+k);check(cx+r,cy+k) end
    end
    if dist<=(32*r)^2 then return best end
  end
  for c in s.get_chunks() do
    local dx,dy=math.max(0,math.abs(c.x*32+16-q.x)-16),math.max(0,math.abs(c.y*32+16-q.y)-16)
    if dx*dx+dy*dy<dist then check(c.x,c.y) end
  end
  return best
end
function H.open(p,id)
  local where=H.find(p,id)
  if not where then p.create_local_flying_text{text={"ft-vale.missing"},create_at_cursor=true};return end
  p.set_controller{type=defines.controllers.remote,surface="nauvis",position=where}
  p.zoom=.38
  rendering.draw_circle{surface="nauvis",target=where,radius=3,width=4,color={1,.77,.19},players={p},time_to_live=300,draw_on_ground=true}
end
local order={"country-loaf","cheese","butter","valley-ale","orchard-tart","cellar-cider","praline-box","beet-rum","banquet-cake","valley-sparkling","cherry-liqueur","fine-china","vanilla-coffee","spirit-coffee","cherry-tea","blossom-tea"}
function H.count()
  local cached=storage.counted
  if cached and cached.tick==game.tick then return cached.have,cached.need end
  local have,need={},{}
  for _,s in ipairs(D.feast.sittings) do
    local left=math.max(0,s.courses-(storage.served["ft-sitting-"..s.id] or 0))
    if storage.old_feast and s.id=="cups" then left=0 end
    for n,a in pairs(s.inp) do need[n]=(need[n] or 0)+left*a end
  end
  local function add(name,a)
    local id=name:sub(4)
    if need[id] then have[id]=(have[id] or 0)+a end
  end
  for unit,e in pairs(storage.pantry) do
    if not e.valid then storage.pantry[unit]=nil
    elseif e.force==game.forces.player and e.surface==game.surfaces.nauvis then
      if e.type=="storage-tank" then
        for n,a in pairs(e.get_fluid_contents()) do add(n,a) end
      else
        local table=e.name=="ft-grand-banquet"
        local inv=e.get_inventory(table and defines.inventory.crafter_input or defines.inventory.chest)
        for _,v in pairs(inv.get_contents()) do add(v.name,v.count) end
        -- The engine removes one batch from input at the start of a craft.
        if table and e.is_crafting() then
          local r=e.get_recipe()
          if r then for _,v in pairs(r.ingredients) do add(v.name,v.amount) end end
        end
      end
    end
  end
  storage.counted={tick=game.tick,have=have,need=need}
  return have,need
end
function H.stock(f,make)
  if not make and not f.stock then return end
  local row=f.stock
  if not row then
    row=f.add{type="table",name="stock",column_count=4}
    row.style.horizontal_spacing=3;row.style.vertical_spacing=0;row.style.top_margin=4
    for _,id in ipairs(order) do
      local cell=row.add{type="flow",direction="vertical"}
      cell.style.width=76;cell.style.horizontal_align="center";cell.style.vertical_spacing=0
      local b=cell.add{type="sprite-button",name="dish",style="slot_button",sprite="item/ft-"..id,ignored_by_interaction=false,
        tooltip={"ft-vale.stock",prototypes.item["ft-"..id].localised_name},tags={ft_stock=id}}
      b.style.size=44
      local l=cell.add{type="label",name="amount"}
      l.style.font="default-small-semibold";l.style.height=16
    end
  end
  local have,need=H.count()
  for i,id in ipairs(order) do
    local cell=row.children[i]
    local a,b=have[id] or 0,need[id]
    cell.amount.caption=(a>9999 and math.floor(a/1000).."k" or a).." / "..b
    cell.amount.style.font_color=a>=b and {.55,1,.53} or {1,.93,.79}
    local sprite=(a>=b and "ft-ready-" or "item/ft-")..id
    if cell.dish.sprite~=sprite then cell.dish.sprite=sprite end
  end
end
return H
