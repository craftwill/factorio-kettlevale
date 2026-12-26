local V = ft.G.."vale/"
data:extend{
  {type="simple-entity",name="ft-bakehouse",icon=ft.icon("old-oven"),icon_size=128,
   flags={"placeable-neutral","placeable-off-grid","not-blueprintable","not-on-map"},hidden_in_factoriopedia=true,
   collision_mask={layers={}},collision_box={{-4.3,-2.7},{4.3,2.7}},selection_box={{-4.25,-2.65},{4.25,2.65}},
   max_health=30,minable={mining_time=0.18,results={}},render_layer="lower-object",
   picture={filename=V.."kitchen.png",width=640,height=512,scale=0.5}},
  {type="sprite",name="ft-jam",filename=V.."jam.png",size=64},
}
for i,n in ipairs{"wing","bee","swift","leaf","paper"} do
  data:extend{{type="animation",name="ft-"..n,filename=V.."flight.png",size=64,y=(i-1)*64,
    frame_count=8,line_length=8,animation_speed=({0.46,0.92,0.12,0.16,0.24})[i]}}
end
for i,n in ipairs{"crust","hundred","orchard","wash","gift","layers","pop","cellar","taste","welcome","feast","home"} do
  data:extend{{type="achievement",name="ft-"..n,order=string.format("ft-%02d",i),allowed_without_fight=true,
    icon=V.."prize-"..n..".png",icon_size=128}}
end
for _,id in ipairs{"country-loaf","cheese","butter","valley-ale","orchard-tart","cellar-cider","praline-box","beet-rum","banquet-cake","valley-sparkling","cherry-liqueur","fine-china","vanilla-coffee","spirit-coffee","cherry-tea","blossom-tea"} do
  data:extend{{type="sprite",name="ft-ready-"..id,filename=V.."ready-"..id..".png",size=128,scale=.25,flags={"gui-icon"}}}
end
for i,key in ipairs{"crust","orchard","gift","layers"} do
  data:extend{{type="sprite",name="ft-card-"..i,filename=V.."prize-"..key..".png",size=128,scale=.625,flags={"gui-icon"}}}
end
