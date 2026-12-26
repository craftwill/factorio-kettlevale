local C={}
local D=require("prototypes.design")
local food={"country-loaf","orchard-tart","praline-box","banquet-cake"}
local drinks={"valley-ale","cellar-cider","beet-rum","cherry-liqueur","valley-sparkling"}
local function stats() return game.forces.player.get_item_production_statistics(game.surfaces.nauvis) end
local function award(p,id)
  local a=storage.honours[p.index] or {}
  if a[id] then return end
  p.unlock_achievement("ft-"..id)
  a[id]=true
  storage.honours[p.index]=a
end
function C.eaten(ev)
  local n=ev.item.name:sub(4)
  if n=="apple" or not D.edible[n] then return end
  local seen=storage.tasted[ev.player_index] or {}
  seen[n]=true
  storage.tasted[ev.player_index]=seen
  for _,id in ipairs(food) do if not seen[id] then return end end
  award(game.get_player(ev.player_index),"taste")
end
function C.awards()
  if #game.connected_players==0 then return end
  local s=stats()
  local function made(n) return s.get_input_count("ft-"..n) end
  local all=true
  for _,n in ipairs(drinks) do if made(n)==0 then all=false end end
  local a={crust=made(food[1])>=1,hundred=made(food[1])>=100,orchard=made(food[2])>=1,
    gift=made(food[3])>=1,layers=made(food[4])>=1,pop=made(drinks[5])>=1,cellar=all,
    wash=s.get_output_count("ft-used-mould")>=100,welcome=next(storage.served)~=nil,feast=storage.win_at~=nil,
    home=storage.no_sales==true}
  for _,p in pairs(game.connected_players) do
    for id,earned in pairs(a) do if earned then award(p,id) end end
  end
end
function C.card(phase)
  for _,p in pairs(game.connected_players) do
    local old=p.gui.top.ft_card
    if old then old.destroy() end
    local f=p.gui.top.add{type="frame",direction="horizontal",name="ft_card",tags={ft_card=true,until_tick=game.tick+300}}
    f.style.vertical_align="center"
    local sprite=f.add{type="sprite",sprite="ft-card-"..phase.n,ignored_by_interaction=true}
    sprite.style.size=80
    local text=f.add{type="flow",direction="vertical",ignored_by_interaction=true}
    text.style.top_margin=16
    text.add{type="label",caption={"ft-phase.name-"..phase.n},style="caption_label",ignored_by_interaction=true}
    local name=text.add{type="label",caption=prototypes.item["ft-"..phase.goal].localised_name,style="frame_title",ignored_by_interaction=true}
    name.style.font_color={1,.79,.4}
    p.play_sound{path="ft-phase",volume_modifier=.56}
  end
end
function C.expire()
  for _,p in pairs(game.players) do
    local f=p.gui.top.ft_card
    if f and f.tags.until_tick<=game.tick then f.destroy() end
  end
end
function C.report()
  local s=stats()
  local function made(n) return math.floor(s.get_input_count("ft-"..n)) end
  local litres,served=0,0
  -- For the ledger only, one fluid unit going into a drink is counted as one litre.
  for _,r in ipairs(D.recipes) do
    if D.items[r.id] and D.items[r.id].group=="drink" then
      for n,a in pairs(r.inp) do
        if D.fluids[n] then litres=litres+made(r.id)*a/r.out[r.id] end
      end
    end
  end
  for _,sit in ipairs(D.feast.sittings) do
    for n,a in pairs(sit.inp) do if n~="fine-china" then served=served+(storage.served["ft-sitting-"..sit.id] or 0)*a end end
  end
  -- The native win dialog already shows the exact play time.
  return {{"ft-vale.bakery",made("country-loaf"),made("banquet-cake")},{"ft-vale.cellar",math.floor(litres+.5)},
    {"ft-vale.served",served},{"ft-vale.coins",made("coin")}}
end
local function glow(t,x,y,z)
  local q={entity=t,offset={x,-y-.7071*z}}
  rendering.draw_light{sprite="utility/light_small",target=q,surface=t.surface,scale=.53,intensity=.94,
    color={1,.56,.16},minimum_darkness=0,time_to_live=540}
  rendering.draw_sprite{sprite="utility/light_small",target=q,surface=t.surface,x_scale=.14,y_scale=.14,
    tint={1,.73,.38,.63},render_layer="higher-object-above",time_to_live=540}
end
function C.finish(t)
  storage.no_sales=stats().get_input_count("ft-coin")==0
  C.awards()
  if not (t and t.valid) then return end
  local s=t.surface
  storage.party={table=t,surface=s,start=game.tick,day=s.daytime}
  rendering.draw_light{sprite="utility/light_medium",target={entity=t,offset={0,.5}},surface=s,scale=.88,
    intensity=.97,color={1,.85,.59},minimum_darkness=0,time_to_live=540}
  if not s.always_day and not s.freeze_daytime then s.daytime=.405 end
  for _,x in ipairs{-2.75,-.95,.95,2.75} do glow(t,x,2.35,1.105) end
  for _,side in ipairs{-1,1} do
    for _,y in ipairs{-2.26,.98} do glow(t,side*2.78,y,1.105) end
    for j=1,3 do
      local u=j/4
      glow(t,side*4.1*u,4.1,2.25-1.68*u*(1-u))
      glow(t,side*4.1,.2-4.3*u,2.25-1.68*u*(1-u))
    end
    for j=1,2 do glow(t,side*4.1,4.1-3.9*j/3,1.895) end
  end
end
return C
