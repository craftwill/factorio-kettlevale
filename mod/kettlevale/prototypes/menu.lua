-- A 35-second pan. Keep the camera still during the brief off-screen warmup.
local initialise = require("prototypes.menu_init")
local lead, duration=120, 2100
return function(layout,path,id)
  local pan = ([==[
local u=math.min(1,math.max(0,(game.tick-%d)/%d))
u=u*u*(3-2*u)
local v=1-u
game.simulation.camera_position={v*v*(%g)+2*u*v*(%g)+u*u*(%g),v*v*(%g)+2*u*v*(%g)+u*u*(%g)}
]==]):format(lead,duration,path[1][1],path[2][1],path[3][1],path[1][2],path[2][2],path[3][2])
  if id=="14" or id=="18" then
    -- Start the long seasonal batches at different ages before the camera moves.
    pan=pan..[==[
if game.tick==90 then
  for _,e in pairs(game.surfaces[1].find_entities_filtered{name={"ft-vineyard","ft-fermenting-tub"}}) do
    if e.is_crafting() then
      local p=e.position
      e.crafting_progress=e.name=="ft-fermenting-tub" and .71 or .32+(p.x+22)*.022+(p.y+6)*.027
    end
  end
end
]==]
  end
  return {
    checkboard=false,generate_map=false,mods={},length=duration,init_update_count=lead,
    init=layout.."\n"..initialise,update=pan,
    mute_alert_sounds=true,mute_wind_sounds=true,volume_modifier=.14
  }
end
