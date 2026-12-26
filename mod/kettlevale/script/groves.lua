-- Two guaranteed gathering sites. The same survey runs on newly generated
-- chunks and existing terrain. No regeneration, clearing or tile replacement.
local G={}
local crops={{id="tea-leaf",side=1,length=384},{id="coffee-cherry",side=-1,length=480}}
local wet={"ft-spring-shallows","ft-spring-deeps","out-of-map"}
local function area(c,width)
  local edge=c.side*(c.length+width)
  return {{math.min(-32,edge),-width},{math.max(32,edge),width}}
end
local function request(s,c,width)
  local box=area(c,width)
  for x=box[1][1],box[2][1]-1,32 do
    for y=-width,width-1,32 do
      if not s.is_chunk_generated({x/32,y/32}) then s.request_to_generate_chunks({x+16,y+16},0) end
    end
  end
end
function G.start()
  local s=game.surfaces.nauvis
  storage.groves=storage.groves or {}
  storage.surveys=storage.surveys or {}
  for _,c in ipairs(crops) do
    if not storage.groves[c.id] then
      storage.surveys[c.id]=storage.surveys[c.id] or 96
      request(s,c,storage.surveys[c.id])
    end
  end
end
local function survey(s,c,width)
  local box=area(c,width)
  for x=box[1][1],box[2][1]-1,32 do
    for y=-width,width-1,32 do
      if not s.is_chunk_generated({x/32,y/32}) then
        s.request_to_generate_chunks({x+16,y+16},0)
        return
      end
    end
  end
  -- Conservative 4 by 4 cells. Every tile on the route is dry, with room
  -- to turn a belt. Trees can be cut by the player. Avoid all built tiles
  -- and all existing entities when placing resources, including ghosts.
  local blocked={}
  for _,tile in pairs(s.find_tiles_filtered{area=box,name=wet}) do
    local p=tile.position
    blocked[math.floor(p.x/4)*2048+math.floor(p.y/4)]=true
  end
  local queue={{0,0,0}}
  local at=1
  blocked[0]=true
  local steps={{1,0},{0,1},{-1,0},{0,-1}}
  local seed=s.map_gen_settings.seed%113
  local y0=(seed%21-10)*4
  local best=math.huge
  local size=width==96 and 9 or width<320 and 6 or 4
  local centre
  while queue[at] do
    local x,y,d=table.unpack(queue[at])
    at=at+1
    local u,v=x*4+2,y*4+2
    local score=math.abs(c.side*u-c.length)*2+math.abs(v-y0)+d*.09
    if c.side*u>=c.length-48 and math.abs(v)<width-14 and score<best and d*4<c.length+width*2+176 then
      local region={{u-size,v-size},{u+size+1,v+size+1}}
      if s.count_entities_filtered{area=region,limit=1}==0 and
         s.count_tiles_filtered{area=region,name={"ft-spring-shallows","ft-spring-deeps","ft-garden-path","out-of-map"},limit=1}==0 then
        centre={x=u,y=v,length=d*4}
        best=score
      end
    end
    for _,step in ipairs(steps) do
      local a,b=x+step[1],y+step[2]
      local key=a*2048+b
      if not blocked[key] and a*4>=box[1][1] and a*4<box[2][1] and b*4>=-width and b*4<width then
        blocked[key]=true
        queue[#queue+1]={a,b,d+1}
      end
    end
  end
  if not centre then return false end
  local name="ft-"..c.id
  local tiles={}
  local extent=size-1
  local scale=extent/8
  for i=-extent,extent do for j=-extent,extent do
    local r=(i/(7.6*scale))^2+(j/(6.7*scale))^2
    if r<1+.12*math.sin(j+seed)+.12*math.cos(i*1.54+j) then
      local p={x=centre.x+i+.5,y=centre.y+j+.5}
      tiles[#tiles+1]={name=name,position=p,amount=math.floor((1440+1530*math.max(0,1-r))/scale^2),create_build_effect_smoke=false}
    end
  end end
  local placed={}
  for _,args in ipairs(tiles) do
    local plant=s.create_entity(args)
    if not plant then
      -- Only the plants from this attempt are ours to undo.
      for _,e in ipairs(placed) do if e.valid then e.destroy() end end
      return false
    end
    placed[#placed+1]=plant
  end
  centre.x=centre.x+.5
  centre.y=centre.y+.5
  game.forces.player.chart(s,{{centre.x-18,centre.y-18},{centre.x+18,centre.y+18}})
  log("Kettlevale "..name.." at "..centre.x..","..centre.y.." dry route "..centre.length.." tiles")
  return centre
end
function G.update()
  if storage.groves_done then return end
  local s=game.surfaces.nauvis
  local f=game.forces.player
  local done=true
  for _,c in ipairs(crops) do
    local pos=storage.groves[c.id]
    local width=storage.surveys[c.id]
    if not pos and width then
      local r=survey(s,c,width)
      if r then
        storage.groves[c.id]=r
        storage.surveys[c.id]=nil
        pos=r
      elseif r==false then
        if width<416 then
          width=width+128
          storage.surveys[c.id]=width
          request(s,c,width)
        else
          storage.surveys[c.id]=nil
          log("Kettlevale: no free ground for "..c.id..". Additional wild crops grow beyond 900 tiles.")
        end
      end
    end
    if pos and not pos.tagged then
      pos.tagged=f.add_chart_tag(s,{position={x=pos.x,y=pos.y},icon={type="item",name="ft-"..c.id}})~=nil
      if pos.tagged then log("Kettlevale "..c.id.." flag at tick "..game.tick) end
    end
    if storage.surveys[c.id] or (pos and not pos.tagged) then done=false end
  end
  storage.groves_done=done
end
return G
