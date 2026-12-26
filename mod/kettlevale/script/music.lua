local goals=require("prototypes.design").goals
local ids={"dew","orchard","sugar","feast"}
local duration={dew=180,orchard=162,sugar=120,feast=192,dusk=240,toast=24,mill=144,window=192}
local M={}
-- Called once per second. No extra work in an empty world, no changes to the
-- gameplay random stream. A save can predate all of the music bookkeeping.
function M.update()
  if #game.connected_players==0 then return end
  local tick=game.tick
  local goal=goals[storage.goal]
  local phase=goal and tonumber(goal[1]) or 4
  storage.vale_music=storage.vale_music or {}
  for _,p in pairs(game.connected_players) do
    local index=p.index
    local s=p.surface
    if s.name=="nauvis" then
      local cue=storage.vale_music[index] or {due=tick+180,count=0}
      storage.vale_music[index]=cue
      local finale=storage.win_at and not storage.won and not cue.toast
      if finale or (tick>=cue.due and p.current_music=="") then
        local id=finale and "toast" or (s.darkness>.25 and "dusk" or ids[phase])
        -- Keep the first theme for each phase. Visit both new pieces between
        -- returns to it, with an earlier harvest on every third daytime break.
        if not finale and id=="dusk" then
          if cue.last=="dusk" then id="window" end
        elseif not finale then
          -- A night between two days shouldn't restart the daytime sequence.
          if id==cue.last or id==cue.last_day then
            local n=cue.day_break or 0
            local slot=n%(phase>1 and 3 or 2)
            if slot==2 then id=ids[1+(math.floor(n/3)+index-1)%(phase-1)]
            else id=slot==0 and "mill" or "window" end
            if id==cue.last then id="mill" end
            cue.day_break=n+1
          end
          cue.last_day=id
        end
        p.play_music{name="ft-vale-"..id,skip_natural_pause=true,
          delay_duration=0,fade_out_duration=finale and 66 or 120,
          pause_duration=0,fade_in_duration=finale and 12 or 54}
        if finale then cue.toast=true end
        cue.count=cue.count+1
        cue.last=id
        cue.due=tick+60*(duration[id]+47+(cue.count*29+index*17)%49)
      end
    else
      storage.vale_music[index]=nil
    end
  end
end
return M
