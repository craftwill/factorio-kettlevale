-- Kettlevale occupies Nauvis. Preserve the underlying tracks.
-- An exclusively Nauvis track remains callable by other scripts.
for _,track in pairs(data.raw["ambient-sound"]) do
  if track.planets and (track.track_type=="main-track" or track.track_type=="interlude") then
    for i=#track.planets,1,-1 do
      if track.planets[i]=="nauvis" then
        table.remove(track.planets,i)
        if #track.planets==0 then
          track.planets=nil
          track.weight=nil
          track.track_type="script-track"
        end
      end
    end
  end
end

-- One sample = one complete strain. Every transition waits for the last
-- enabled player. No player-specific pauses, sublayers or pitch changes.
local function make_state(names,name,mask,destination)
  local layers,wait={},{}
  for i,n in ipairs(names) do
    local on=mask:find(tostring(i),1,true)~=nil
    layers[i]={enabled=on,variant=1,number_of_repetitions=1}
    if on then wait[#wait+1]=n end
  end
  local s={name=name,layers_properties=layers,next_state_trigger="layers-finished",
           next_state_layers_finished_layers=wait}
  if type(destination)=="string" then s.next_state=destination
  else s.next_states=destination end
  return s
end
local function choose(a,b,weight)
  return {{state=a,conditions={weight=weight}},{state=b,conditions={weight=1}}}
end
local function piece(id,title,bar,seconds)
  local quartet=id=="mill" or id=="window"
  local names=quartet and {"ground","air","bass","reply"} or {"ground","air","answer"}
  local function state(name,mask,destination)
    return make_state(names,name,mask,destination)
  end
  local layers={}
  for i,n in ipairs(names) do
    local samples={}
    for j=1,3 do
      samples[j]={filename="__kettlevale__/sound/music/"..id.."-"..i..j..".ogg",volume=.19}
    end
    layers[i]={name=n,composition_mode="randomized",variants={{variations=samples}}}
  end
  local states
  if id=="mill" then
    -- Harp, flute, plucked cellos, fiddle. Six eight-bar strains.
    states={state("wheel","1",choose("flute","step",2)),
            state("flute","12","strings"),state("step","13","flight"),
            state("strings","134","round"),state("flight","124","round"),
            state("round","123","together"),
            state("together","1234",choose("fiddle","whistle",1)),
            state("fiddle","14","rest"),state("whistle","12","rest")}
  elseif id=="window" then
    -- Upright, clarinet, bowed cellos, harp. Six ten-bar strains.
    states={state("lamp","1",choose("harp","reed",2)),
            state("harp","14","voices"),state("reed","12","voices"),
            state("voices","123",choose("low","high",1)),
            state("low","134","together"),state("high","124","together"),
            state("together","1234","evening"),state("evening","13","rest")}
  elseif id=="toast" then
    states={state("lift","12","all"),state("all","123","bow"),state("bow","13","rest")}
  else
    states={state("door","1",choose("call","reply",2)),
            state("call","12","meet"),state("reply","13","meet"),
            state("meet","123",choose("turn","return",1)),
            state("turn","13","dance"),state("return","12","dance"),
            state("dance","123","home"),state("home","12","rest")}
  end
  states[#states+1]={name="rest",type="stop"}
  data:extend{{type="ambient-sound",name="ft-vale-"..id,title=title,track_type="script-track",
    variable_sound={layers=layers,states=states,length_seconds=seconds,alignment_samples=bar}}}
end
piece("dew","Flour at First Light",110250,180)
piece("orchard","Under the Pear Trees",99225,162)
piece("sugar","Threads of Honey",55125,120)
piece("feast","Long Table, Open Door",117600,192)
piece("dusk","Lights Across the Water",220500,240)
piece("toast","The Last Place Set",88200,24)
piece("mill","Turn of the Mill",132300,144)
piece("window","Two Cups by the Window",141120,192)

-- The main menu plays the songs of the valley too. The short toast stays with the ending.
for _,id in ipairs{"dew","orchard","sugar","feast","dusk","mill","window"} do
  local song=table.deepcopy(data.raw["ambient-sound"]["ft-vale-"..id])
  song.name="ft-menu-"..id
  song.track_type="menu-track"
  data:extend{song}
end
