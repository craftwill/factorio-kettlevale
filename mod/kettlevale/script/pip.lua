local jobs = require("script.pip_jobs")
local movement = require("script.pip_movement")
local grip = require("script.pip_anchors")
local pip = {}

-- Only the owner sees Pip. Reuse the same drawing objects between ticks.
local function erase(s,k)
  local o=s[k]
  if o and o.valid then o.destroy() end
  s[k]=nil
end
local function show(s,p,k,sprite,x,y,layer,scale)
  local o=s[k]
  if o and o.valid then
    if o.sprite~=sprite then o.sprite=sprite end
    o.target={x,y}
  else
    s[k]=rendering.draw_sprite{sprite=sprite,surface=p.physical_surface,players={p},target={x,y},
      render_layer=layer,x_scale=scale or 1,y_scale=scale or 1}
  end
end
local function pose(s,tick,loaded)
  local k,t=s.pose,s.phase or 0
  if k=="pickup" then return 12 end
  if k=="place" then return t<.45 and 13 or 14 end
  if k=="run" or k=="carry" then return (loaded and 8 or 4)+math.floor((s.step or 0)*4)%4 end
  if loaded then return 8 end
  if k=="check" then return 15 end
  if k=="sleep" then return 16 end
  if k=="watch" then return t<.7 and 3 or 15 end
  if k=="peek" then return t<.15 and 3 or t<.85 and 18 or 0 end
  if k=="play" then return t<.67 and 19 or 15 end
  if k=="groom" then return math.floor(t*7)%2==0 and 17 or 2 end
  if tick%203<7 then return 2 end
  return math.floor(tick/39)%2
end
local function draw(p,s,tick)
  if s.hidden then
    for _,key in ipairs{"body","load","paws","middle","back"} do erase(s,key) end
    return
  end
  if not s.pos then return end
  local x,y=s.pos.x,s.pos.y
  local name,count=jobs.carried(s)
  local d=s.dir or 4
  local frame=pose(s,tick,name)
  local suffix=frame.."-"..d
  show(s,p,"body","ft-pip-"..suffix,x,y,"lower-object-above-shadow")
  if name and grip[frame] then
    local offset=grip[frame][d]
    local u,v=x+offset[1],y+offset[2]
    local item="item/"..name
    if count>5 then show(s,p,"back",item,u-.066,v-.074,"lower-object-overlay",.28)
    else erase(s,"back") end
    if count>1 then show(s,p,"middle",item,u+.048,v-.042,"lower-object-overlay",.28)
    else erase(s,"middle") end
    show(s,p,"load",item,u,v,"lower-object-overlay",.30)
    show(s,p,"paws","ft-pip-paws-"..suffix,x,y,"object-under")
  else
    erase(s,"load")
    erase(s,"paws")
    erase(s,"middle")
    erase(s,"back")
  end
end

local function rest(p,s)
  for _,k in ipairs{"body","paws","load","middle","back"} do erase(s,k) end
  movement.reset(s)
  s.surface=nil
  s.returning=not jobs.refund(p,s)
end
function pip.pause(e)
  local s=storage.pip and storage.pip[e.player_index]
  local p=game.get_player(e.player_index)
  if s and p then rest(p,s) end
end
function pip.before_removal(e)
  local p=game.get_player(e.player_index)
  local s=storage.pip and storage.pip[e.player_index]
  if not s or not p then return end
  rest(p,s)
  -- Only permanent player deletion can strand a nonempty inventory.
  -- Leave the remainder on the ground, never on a moving belt.
  for _,key in ipairs{"cargo","overflow"} do
    local inv=s[key]
    if inv and inv.valid then
      for i=1,#inv do
        if inv[i].valid_for_read then
          local items=p.physical_surface.spill_item_stack{position=p.physical_position,stack=inv[i],
            allow_belts=false,enable_looted=true,use_start_position_on_failure=true}
          if #items>0 then inv[i].clear() end
        end
      end
      if inv.is_empty() then inv.destroy()
      else
        storage.pip_unclaimed=storage.pip_unclaimed or {}
        table.insert(storage.pip_unclaimed,inv)
      end
    end
  end
end
function pip.removed(index)
  if storage.pip then storage.pip[index]=nil end
  jobs.on_removed(index)
end
function pip.update(p,tick)
  local mode=p.mod_settings["ft-pip"].value
  local states=storage.pip
  local s=states[p.index]
  if not s then s={};states[p.index]=s end
  local active=mode~="home" and p.character and p.character.valid and p.physical_controller_type==defines.controllers.character
  if s.surface and (s.surface~=p.physical_surface.index or not active or s.mode~=mode) then rest(p,s) end
  if s.returning and p.character then s.returning=not jobs.refund(p,s) end
  if not active or s.returning then return end
  s.surface=p.physical_surface.index
  s.mode=mode
  s.help=mode=="help"
  movement.tick(p,s,tick)
  draw(p,s,tick)
end
function pip.tick(tick)
  for _,p in pairs(game.connected_players) do pip.update(p,tick) end
end
pip.jobs=jobs
return pip
