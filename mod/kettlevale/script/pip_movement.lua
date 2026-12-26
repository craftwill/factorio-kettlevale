-- Pip is a drawing. Only pip_jobs touches items, orders or the world.
local jobs = require("script.pip_jobs")
local movement = {}
local floor, abs, min, max, sqrt = math.floor, math.abs, math.min, math.max, math.sqrt
local sprint, recall = 30 / 60, 14 / 60
local carrying = 30 / 60
local directions = {{0,-1},{1,0},{0,1},{-1,0},{1,-1},{1,1},{-1,1},{-1,-1}}
local function distance(a,b)
  return sqrt((a.x-b.x)^2 + (a.y-b.y)^2)
end
local function face(s, x, y)
  if x == 0 and y == 0 then return end
  if abs(x) < abs(y)*0.414214 then s.dir = y < 0 and 0 or 4
  elseif abs(y) < abs(x)*0.414214 then s.dir = x < 0 and 6 or 2
  elseif x > 0 then s.dir = y < 0 and 1 or 3
  else s.dir = y < 0 and 7 or 5 end
end
local function look(s, point)
  face(s, point.x-s.pos.x, point.y-s.pos.y)
end
local function random(m, n)
  -- Persist an independent stream, so looking for a tree never advances world RNG.
  m.seed = (m.seed * 48271) % 2147483647
  return 1 + m.seed % n
end
local function clear(surface, x, y)
  local tile = surface.get_tile(x,y)
  if tile.name == "out-of-map" or tile.collides_with("water_tile") then return false end
  return surface.count_entities_filtered{
    area={{x+0.22,y+0.22},{x+0.78,y+0.78}}, collision_mask="player", limit=1
  } == 0
end

-- Cross the actual grid boundaries along a segment, checking both sides
-- of an exact diagonal corner. A clear run has a single heading, even
-- when the search found a staircase of adjacent tile centres.
local function straight(surface,a,b)
  local x,y,tx,ty=floor(a.x),floor(a.y),floor(b.x),floor(b.y)
  local dx,dy=b.x-a.x,b.y-a.y
  local ix,iy=dx>0 and 1 or -1,dy>0 and 1 or -1
  local ux,uy=dx==0 and math.huge or 1/abs(dx),dy==0 and math.huge or 1/abs(dy)
  local u=dx==0 and math.huge or abs((ix>0 and x+1 or x)-a.x)*ux
  local v=dy==0 and math.huge or abs((iy>0 and y+1 or y)-a.y)*uy
  while x~=tx or y~=ty do
    if x==tx or v<u-1e-7 and y~=ty then y=y+iy;v=v+uy
    elseif y==ty or u<v-1e-7 then x=x+ix;u=u+ux
    else
      if not clear(surface,x+ix,y) or not clear(surface,x,y+iy) then return false end
      x,y=x+ix,y+iy;u,v=u+ux,v+uy
    end
    if not clear(surface,x,y) then return false end
  end
  return true
end
local function smooth(surface,start,points)
  if #points<2 then return points end
  local result,at,i={},start,#points
  while i>0 do
    local j=max(1,i-15)
    while j<i and not straight(surface,at,points[j]) do j=j+1 end
    at=points[j]
    table.insert(result,1,at)
    i=j-1
  end
  return result
end

-- Bounded eight-way A*. Cache terrain only for this search, never in the save.
-- A working destination is the ring of tiles sharing a face with the footprint.
-- For a moving pocket we accept any reachable tile centre within reach.
local function path(p, start, target, box, radius, explored, removing)
  local surface, force = p.physical_surface, p.force
  local sx,sy = floor(start.x),floor(start.y)
  local l,t,r,b
  if box then
    l,t = floor(box.left_top.x),floor(box.left_top.y)
    r,b = math.ceil(box.right_bottom.x)-1,math.ceil(box.right_bottom.y)-1
  else
    l,t = floor(target.x-radius),floor(target.y-radius)
    r,b = floor(target.x+radius),floor(target.y+radius)
  end
  local function goal(x,y)
    if not box then return (x+0.5-target.x)^2+(y+0.5-target.y)^2 <= radius*radius end
    if removing then
      -- The owner can cut a machine between rows of unmarked equipment.
      -- Reach over one tile or from a corner, still from solid, free ground.
      local dx=max(l-x-.5,0,x-r-.5)
      local dy=max(t-y-.5,0,y-b-.5)
      return (dx>0 or dy>0) and dx*dx+dy*dy<=1.75^2
    end
    return ((x==l-1 or x==r+1) and y>=t and y<=b)
        or ((y==t-1 or y==b+1) and x>=l and x<=r)
  end
  local function estimate(x,y)
    local dx,dy = max(l-x,0,x-r),max(t-y,0,y-b)
    return max(dx,dy) + 0.414214 * min(dx,dy)
  end
  local function key(x,y) return (y-sy)*512 + x-sx end
  local free,charted = {},{}
  local function pass(x,y)
    local k = key(x,y)
    if free[k] == nil then
      if explored then
        local cx,cy = floor(x/32),floor(y/32)
        local ck = key(cx,cy)
        if charted[ck] == nil then charted[ck] = force.is_chunk_charted(surface,{cx,cy}) end
        if not charted[ck] then free[k]=false return false end
      end
      free[k] = clear(surface,x,y)
    end
    return free[k]
  end
  local initial = {x=sx,y=sy,g=0,f=0}
  local best, open = {[key(sx,sy)]=0}, {initial}
  local minx,maxx, miny,maxy = min(l,sx)-6,max(r,sx)+6,min(t,sy)-6,max(b,sy)+6
  for _=1,256 do
    if #open == 0 then break end
    local i = 1
    for j=2,#open do
      if open[j].f < open[i].f then i=j end
    end
    local n = open[i]
    open[i] = open[#open]
    open[#open] = nil
    if n.g == best[key(n.x,n.y)] then
      if goal(n.x,n.y) and pass(n.x,n.y) then
        local points = {}
        repeat
          points[#points+1] = {x=n.x+0.5,y=n.y+0.5}
          n=n.parent
        until not n or not n.parent
        return smooth(surface,start,points)
      end
      for d,v in ipairs(directions) do
        local x,y = n.x+v[1],n.y+v[2]
        local k,g = key(x,y),n.g+(d<=4 and 1 or 1.414214)
        if (not best[k] or g < best[k]-0.00001) and x>=minx and x<=maxx and y>=miny and y<=maxy
          and pass(x,y) and (d<=4 or (pass(n.x,y) and pass(x,n.y))) then
          best[k] = g
          open[#open+1] = {x=x,y=y,g=g,f=g+estimate(x,y),parent=n}
        end
      end
    end
  end
end

local function turn(m, mode, ticks)
  m.mode,m.ticks,m.duration,m.route,m.aim = mode,ticks,ticks,nil,nil
end
local function pose(s,m,name)
  s.pose = name
  m.ticks = m.ticks-1
  s.phase = 1-m.ticks/m.duration
  return m.ticks<=0
end
local function walk(p,s,m,speed)
  -- Keep unused distance at corners within a tick. Discard it on arrival.
  local route = m.route
  local cycle=0
  while route and #route>0 do
    local point = route[#route]
    local x,y = floor(point.x),floor(point.y)
    local d = distance(s.pos,point)
    local nextpoint=point
    if d>speed then
      nextpoint={x=s.pos.x+(point.x-s.pos.x)*speed/d,y=s.pos.y+(point.y-s.pos.y)*speed/d}
    end
    if not clear(p.physical_surface,x,y) or not straight(p.physical_surface,s.pos,nextpoint) then
      m.route = nil
      return "blocked"
    end
    s.pose = s.item and "carry" or "run"
    if d>.001 then look(s,point) end
    local delta=min(1/16-cycle,min(speed,d)*.38)
    cycle=cycle+delta
    s.step = (s.step + delta) % 1
    s.pos=nextpoint
    if d > speed then
      return "moving"
    end
    speed = speed-d
    route[#route]=nil
  end
  m.route = nil
  return "arrived"
end

-- Pick a free landing close enough for a real handoff. If the character is
-- boxed in, the spot under their feet is safe for a noncolliding mouse.
local function landing(p,s,m,owner)
  local bx,by=floor(owner.x),floor(owner.y)
  local best,score
  for x=bx-2,bx+2 do
    for y=by-2,by+2 do
      local pt={x=x+.5,y=y+.5}
      local d=distance(pt,owner)
      if d<=1.48 and d>.55 and clear(p.physical_surface,x,y) then
        local cost=abs(d-1.3)+.18*((pt.x-owner.x)*m.dx+(pt.y-owner.y)*m.dy)
        if not score or cost<score then best,score=pt,cost end
      end
    end
  end
  return best or {x=owner.x,y=owner.y}
end
-- Two unsuccessful searches let Pip duck under the foundations. Only a
-- return to the player can use this escape. No job can start or finish
-- underground, and the carried stack stays in its original inventory.
local function stuck(m,tick)
  m.misses=(m.misses or 0)+1
  m.route,m.aim=nil,nil
  m.retry=tick+12
  if m.misses>=2 then m.burrow=tick end
end
local function rejoin(p,s,m,owner,tick)
  local age=tick-m.burrow
  if age<5 then s.pose="play" return end
  s.hidden=true
  local d=distance(s.pos,owner)
  if d>1.48 and age<150 then
    local v=min(recall,d)
    s.pos.x=s.pos.x+(owner.x-s.pos.x)*v/d
    s.pos.y=s.pos.y+(owner.y-s.pos.y)*v/d
    return
  end
  s.pos=landing(p,s,m,owner)
  s.hidden=nil
  m.burrow,m.misses,m.retry,m.route,m.aim,m.stalled=nil,nil,nil,nil,nil,nil
  look(s,owner)
  s.pose="peek"
  if not m.job and m.mode~="refund" then
    turn(m,"follow")
    m.poll=tick+1
  end
end
local function near_owner(p,s,m,owner,tick,speed)
  if distance(s.pos,owner)<=1.5 then m.misses=nil return true end
  if m.aim and distance(owner,m.aim)>1 then m.route=nil end
  if not m.route and tick>=(m.retry or 0) then
    m.aim = owner
    m.route = path(p,s.pos,owner,nil,1.5)
    if not m.route then stuck(m,tick) end
  end
  if m.route then
    if walk(p,s,m,speed)=="blocked" then stuck(m,tick) else m.misses=nil end
  end
  return distance(s.pos,owner)<=1.5
end
local function idle(m,tick)
  turn(m,"idle")
  m.job,m.outing,m.retry = nil,nil,nil
  m.choice = tick+1079+random(m,1321)
end
local function pocket(m)
  turn(m,"refund")
  m.job,m.retry = nil,nil
end
local function stop_job(p,s,m,tick,blocked)
  if blocked and m.job then jobs.defer(p,s,m.job) end
  if blocked and s.collect and jobs.carried(s) then
    -- A boxed-in mark need not end a trip if the next one is reachable.
    m.job,m.poll=nil,tick+1
    turn(m,"collect")
    return
  end
  if jobs.carried(s) then pocket(m) else idle(m,tick) end
  m.poll = tick+6
end
local function request(p,s,m,tick,continuing)
  m.poll = tick+6
  local job = s.help and jobs.next(p,s)
  local item = jobs.carried(s)
  if not job then
    if item then pocket(m)
    elseif continuing then
      m.job = nil
      turn(m,"check",15)
    end
    return
  end
  m.job,m.outing,m.retry = job,nil,nil
  if item or job.kind=="remove" or job.kind=="unpath" then
    turn(m,"deliver")
  else
    m.speed = (continuing or distance(s.pos,p.physical_position)<=4) and sprint or recall
    turn(m,"recall")
  end
end
local function work(p,s,m,tick,owner)
  if m.mode=="refund" then
    if near_owner(p,s,m,owner,tick,sprint) then
      look(s,owner)
      if tick>=(m.poll or 0) then
        if jobs.refund(p,s) then idle(m,tick)
        else m.poll=tick+30 end
      end
    end
    return
  end
  local job = m.job
  if not s.help or not jobs.valid(p,s,job) then
    stop_job(p,s,m,tick)
    return
  end
  if m.mode=="recall" then
    if not near_owner(p,s,m,owner,tick,m.speed) then return end
    turn(m,"pickup",3)
    look(s,owner)
    return
  end
  if m.mode=="pickup" then
    if distance(s.pos,owner)>1.9 then turn(m,"recall") return end
    look(s,owner)
    if pose(s,m,"pickup") then
      local route = path(p,s.pos,job.pos,job.box)
      if not route then stop_job(p,s,m,tick,true)
      elseif jobs.pickup(p,s,job) then
        turn(m,"deliver")
        m.route = route
      else stop_job(p,s,m,tick) end
    end
    return
  end
  if m.mode=="deliver" then
    if not m.route then m.route=path(p,s.pos,job.pos,job.box,nil,nil,job.kind=="remove") end
    if not m.route then stop_job(p,s,m,tick,true) return end
    local result = walk(p,s,m,(job.kind=="build" or job.kind=="path") and carrying or sprint)
    if result=="blocked" then stop_job(p,s,m,tick,true)
    elseif result=="arrived" then
      turn(m,"contact",s.count==1 and 6 or 2)
      look(s,job.pos)
    end
    return
  end
  if not clear(p.physical_surface,floor(s.pos.x),floor(s.pos.y)) then
    stop_job(p,s,m,tick,true)
    return
  end
  if pose(s,m,"place") then
    if jobs.finish(p,s,job) then request(p,s,m,tick,true)
    else stop_job(p,s,m,tick) end
  end
end

local weights = {42,18,14,14,12}
local gestures = {"sleep","watch","peek","groom","play"}
local visits = {"assembling-machine","furnace","transport-belt","container","tree","simple-entity-with-owner"}
local function kind_of(e)
  if e.name=="ft-brick-oven" or e.name=="ft-tunnel-oven" then return 1 end
  if e.type=="tree" or e.name=="ft-garden-tree" then return 4 end
  if e.type=="container" then return 3 end
  if e.type~="simple-entity-with-owner" then return 2 end
end
local function outing(p,s,m,tick,owner)
  local far = tick>=m.far and m.last~=4 and m.before~=4 and random(m,8)==1
  local radius=far and 32 or 8
  local candidates={{},{},{},{},{}}
  local found = p.physical_surface.find_entities_filtered{
    position=owner,radius=radius,type=far and "tree" or visits,limit=96
  }
  for _,e in ipairs(found) do
    if e.valid then
      local k,pos=kind_of(e),e.position
      local id=pos.x..","..pos.y
      if k and id~=m.last_id and (not far or distance(pos,owner)>=18)
        and p.force.is_chunk_charted(p.physical_surface,{floor(pos.x/32),floor(pos.y/32)}) then
        local list=candidates[k]
        list[#list+1]={pos=pos,box=e.bounding_box,id=id,entity=e}
        if k==1 and m.favourite==id then list[#list+1]=list[#list] end
      end
    end
  end
  local total, odds = 0,{}
  for k,w in ipairs(weights) do
    local eligible = (k==1 or k==5 or #candidates[k]>0) and k~=m.last and k~=m.before
    odds[k] = eligible and w or 0
    total = total + odds[k]
  end
  local k,roll = 1,random(m,max(1,total))
  while k<5 and roll>odds[k] do roll=roll-odds[k] k=k+1 end
  if total==0 then k=1 elseif far and #candidates[4]>0 then k=4 end
  local list=candidates[k]
  local choice = #list>0 and list[random(m,#list)]
  if k==1 and random(m,3)>1 then choice=nil end
  local gesture=gestures[k]
  if k==1 and not choice then gesture=({"idle","groom","sleep"})[random(m,3)] end
  if k==5 then
    local offset=directions[random(m,8)]
    choice={pos={x=owner.x+offset[1]*3,y=owner.y+offset[2]*3}}
  end
  local route = choice and path(p,s.pos,choice.pos,choice.box,0.85,true)
  if choice and not route then idle(m,tick) return end
  local duration = k==1 and (90+random(m,180)) or (50+random(m,110))
  turn(m,route and "outing" or "gesture",duration)
  m.route,m.outing,m.gesture = route,choice,gesture
  m.before,m.last = m.last,k
  if choice and choice.id then m.last_id=choice.id end
  if k==1 and choice then m.favourite=choice.id end
  if far and k==4 then m.far=tick+3600 end
  m.choice=tick+1079+random(m,1321)
end
local function leisure(p,s,m,tick,owner,moving)
  local d=distance(s.pos,owner)
  -- Two different distances prevent pacing back and forth at the boundary.
  -- Short trips among adjacent machines leave a resting Pip where it is.
  if moving then m.choice=max(m.choice or 0,tick+480) end
  if d>=8 and m.mode~="follow" and (moving or not m.outing) then
    turn(m,"follow")
    m.outing = nil
  end
  if m.outing and m.outing.entity and not m.outing.entity.valid then idle(m,tick) end
  if m.mode=="outing" then
    local result=walk(p,s,m,4.5/60)
    if result=="arrived" then
      look(s,m.outing.pos)
      m.mode="gesture"
    elseif result=="blocked" then idle(m,tick) end
  elseif m.mode=="gesture" or m.mode=="check" then
    if pose(s,m,m.mode=="check" and "check" or m.gesture) then
      if m.mode=="check" then idle(m,tick)
      else m.mode,m.outing="idle",nil end
    end
  elseif m.mode=="follow" then
    if d<=4 and d>=1.55 then idle(m,tick) return end
    if m.aim and distance(m.aim,owner)>2.5 then m.route=nil end
    if not m.route and tick>=(m.retry or 0) then
      local dx,dy=m.dx,m.dy
      local behind={x=owner.x-2*dx+dy*1.2,y=owner.y-2*dy-dx*1.2}
      m.aim=owner
      if d>=4 and d<64 then
        local pt={x=owner.x+3.5*(s.pos.x-owner.x)/d,y=owner.y+3.5*(s.pos.y-owner.y)/d}
        if straight(p.physical_surface,s.pos,pt) then m.route={pt} end
      end
      m.route=m.route or path(p,s.pos,behind,nil,0.8,true) or path(p,s.pos,owner,nil,2.5,true)
      if not m.route then stuck(m,tick) return end
    end
    if m.route then
      local result=walk(p,s,m,min(recall,(moving and 6 or 3)/60+d/105))
      if result=="blocked" then stuck(m,tick)
      else
        m.misses=nil
        if result=="arrived" then idle(m,tick) m.retry=tick+2 end
      end
    end
  elseif tick>=m.choice then outing(p,s,m,tick,owner) end
end

function movement.reset(s)
  s.hidden=nil
  s.motion,s.pos,s.item,s.quality = nil,nil,nil,nil
  s.pose,s.dir,s.phase,s.step,s.count = "idle",4,0,0,0
end
function movement.tick(p,s,tick)
  local owner = p.physical_position
  if not s.motion then
    s.pos = s.pos or {x=owner.x,y=owner.y}
    s.dir,s.step = s.dir or 4,s.step or 0
    s.motion={seed=(tick+7919*p.index)%2147483646+1,previous=owner,dx=0,dy=-1,
      far=tick+3600,poll=tick}
    idle(s.motion,tick)
    if distance(s.pos,owner)<1.5 then turn(s.motion,"follow") end
  end
  local m=s.motion
  local shift=distance(m.previous,owner)
  if shift>0 then
    m.dx,m.dy=(owner.x-m.previous.x)/shift,(owner.y-m.previous.y)/shift
    m.previous=owner
  end
  s.pose,s.phase="idle",0
  if m.burrow then
    rejoin(p,s,m,owner,tick)
    return
  end
  -- Also catch a route that keeps getting rebuilt as its target moves.
  -- An idle outing or waiting for room in a full inventory is intentional.
  local d=distance(s.pos,owner)
  local home=m.mode=="follow" or m.mode=="recall" or m.mode=="refund"
  if d>4 and home then
    local mark=m.stalled
    if not mark or distance(mark,s.pos)>.7 then
      m.stalled={x=s.pos.x,y=s.pos.y,tick=tick}
    elseif tick-mark.tick>60 then
      m.burrow=tick
      return
    end
  else m.stalled=nil end
  if not m.job and m.mode~="refund" and tick>=m.poll then request(p,s,m,tick,false) end
  if m.job or m.mode=="refund" then work(p,s,m,tick,owner)
  else leisure(p,s,m,tick,owner,shift>0) end
  s.item,s.count,s.quality=jobs.carried(s)
  s.count=s.count or 0
end

return movement
