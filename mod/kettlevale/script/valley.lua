-- The whole ruin clears together. Never move an existing entity, change a tile or reroll a patch.
local V={}
local wet={"ft-spring-shallows","ft-spring-deeps"}
function V.start()
  local s=game.surfaces.nauvis
  local q=game.forces.player.get_spawn_position(s)
  local function try(x,y)
    local u,v=math.floor(q.x)+x,math.floor(q.y)+y
    local box={{u-5,v-4},{u+5,v+4}}
    if not s.is_chunk_generated({math.floor((u-5)/32),math.floor((v-4)/32)}) or
       not s.is_chunk_generated({math.floor((u+5)/32),math.floor((v+4)/32)}) then return end
    if s.count_tiles_filtered{area=box,name=wet,limit=1}>0 or s.count_entities_filtered{area=box,limit=1}>0 then return end
    storage.ruin=s.create_entity{name="ft-bakehouse",position={u,v},force="neutral",create_build_effect_smoke=false}
    return storage.ruin
  end
  for r=8,60,2 do
    for _,side in ipairs{1,-1} do
      for _,j in ipairs{-4,4,0,-7,7} do
        if try(r*side,j) or try(j,-r*side) then storage.new_valley=nil;return end
      end
    end
  end
end
function V.build(e)
  local ruin=storage.ruin
  if not ruin or not ruin.valid or not e or not e.valid or e.surface~=ruin.surface then return end
  if e.type=="entity-ghost" or e.type=="tile-ghost" then return end
  local box=e.bounding_box
  local q=ruin.position
  if box.left_top.x<q.x+4.25 and box.right_bottom.x>q.x-4.25 and box.left_top.y<q.y+2.65 and box.right_bottom.y>q.y-2.65 then
    ruin.destroy()
  end
end
local function fly(s,n,x,y,size,life,seed,p,tint)
  local o=rendering.draw_animation{animation="ft-"..n,surface=s,target={x,y},x_scale=size,y_scale=size,
    render_layer=n=="swift" and "decals" or "higher-object-above",time_to_live=life,
    players=p and {p} or nil,tint=tint,animation_offset=seed%8}
  local a=storage.flights
  a[#a+1]={obj=o,name=n,x=x,y=y,tick=game.tick,seed=seed}
end
local function visit(p,tick)
  local s,q=p.physical_surface,p.physical_position
  if s.name~="nauvis" then return end
  local i=math.floor(tick/300)+p.index
  local night=s.darkness>.25
  local function near(name,r)
    return s.get_closest(q,s.find_entities_filtered{name=name,position=q,radius=r})
  end
  local function sound(n,v,where)
    p.play_sound{path="ft-"..n,position=where or q,volume_modifier=v}
  end
  if i%17==4 or i%17==13 then
    local hen=i%17==4
    local e=near(hen and "ft-hen-house" or "ft-dairy-barn",16)
    if e then sound(hen and "hen" or "cow",.16,e.position) end
  elseif i%5==2 then
    local stream=s.find_tiles_filtered{name=wet,position=q,radius=9,limit=1}[1]
    if stream then sound("water",.15,stream.position)
    elseif i%10==2 then sound("wind",.085) end
  elseif i%5==0 then sound(night and "night" or "birds",.095) end
  if night then
    for j=1,3 do
      local x,y=q.x+12*math.sin(i+j),q.y+7*math.cos(i-2*j)
      local o=rendering.draw_sprite{sprite="utility/light_small",surface=s,target={x,y},players={p},tint={.78,1,.24,.84},x_scale=.08,y_scale=.08,time_to_live=233,render_layer="higher-object-above"}
      storage.flights[#storage.flights+1]={obj=o,name="glow",x=x,y=y,tick=tick,seed=i+j}
    end
    return
  end
  if i%9==6 then fly(s,"swift",q.x-24,q.y+7,.72,243,i,p) end
  local tree=near({"ft-oak","ft-birch","ft-wild-apple-tree","ft-garden-tree"},21)
  if tree and i%2==1 then fly(s,"leaf",tree.position.x-.5,tree.position.y-1.7,.12,137,i,p) end
  local e=near({"ft-flower-bed","ft-bakehouse"},20)
  local x,y
  if e then
    x,y=e.position.x,e.position.y
    if e.name=="ft-bakehouse" then x,y=x-2.7,y+.84 end
  else
    local flowers=s.find_decoratives_filtered{position=q,radius=13,name={"ft-poppies","ft-cornflowers","ft-daisies"},limit=9}
    if #flowers==0 then return end
    local d=flowers[1+i%#flowers]
    x,y=d.position.x,d.position.y
  end
  fly(s,"wing",x,y-.22,.18,259,i,p)
  fly(s,"bee",x+.41,y+.05,.12,205,i+2,p)
end
local paper={{1,.35,.17},{1,.86,.17},{.65,.94,1},{1,.68,.77}}
function V.update(tick)
  if storage.new_valley and tick%60==1 then V.start() end
  if tick%300==31 then for _,p in pairs(game.connected_players) do visit(p,tick) end end
  if tick%2~=0 then return end
  local party=storage.party
  if party and party.table.valid and tick-party.start<385 and tick%6==0 then
    local t=party.table
    local i=tick/6
    for j=-1,1,2 do
      fly(t.surface,"paper",t.position.x+j*(1.6+2.1*math.sin(i*7)),t.position.y-6+.85*math.sin(i*13),.16,142,j*i,nil,paper[1+(i+j)%4])
    end
  end
  local a=storage.flights
  for k=#a,1,-1 do
    local b=a[k]
    local o,x,y=b.obj,b.x,b.y
    if not o.valid then a[k]=a[#a];a[#a]=nil
    else
      local t,u=tick-b.tick,b.seed
      local n=b.name
      local v=t*.046+u
      if n=="swift" then x=x+t*.2;y=y-.058*t+.47*math.sin(v*.44);o.orientation=.205
      elseif n=="paper" then
        x=x+math.sin(v)*.56+t*.006;y=y+t*.065+.20*math.cos(v*2);o.orientation=v*.21
      elseif n=="leaf" then
        x=x+math.sin(v)*.46+.006*t;y=y+t*.013;o.orientation=.25*math.cos(v)
      elseif n=="glow" then
        x=x+.44*math.sin(v*.35);y=y+.28*math.cos(v*.54)
        local scale=.063+.038*math.cos(v)
        o.x_scale=scale;o.y_scale=scale
      else
        local r=n=="bee" and .51 or .82
        x=x+r*math.sin(v);y=y+.38*math.cos(v*1.6)+.11*math.sin(v*3.7)
        local dx=r*math.cos(v)
        local dy=-.608*math.sin(v*1.6)+.407*math.cos(v*3.7)
        o.orientation=(math.atan2(dx,-dy)/(2*math.pi))%1
      end
      o.target={x,y}
    end
  end
end
return V
