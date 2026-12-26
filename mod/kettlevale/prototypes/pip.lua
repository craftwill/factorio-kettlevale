-- These are drawing layers, with no entity or collision on the map.
local function pose(sheet, frame, d, y)
  return {type="sprite",name="ft-"..sheet.."-"..frame.."-"..d,
    filename=ft.G.."vale/"..sheet..".png",x=d*80,y=y*80,
    width=80,height=80,scale=0.5,shift={0,-0.1875},priority="medium"}
end
for row=0,19 do
  for d=0,7 do
    data:extend{pose("pip",row,d,row)}
    if row>=8 and row<=14 then data:extend{pose("pip-paws",row,d,row-8)} end
  end
end
