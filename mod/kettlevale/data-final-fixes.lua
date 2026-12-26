ft.hide.apply()
-- only songs of Kettlevale in the main menu. Other tracks stay callable by scripts
for name,track in pairs(data.raw["ambient-sound"]) do
  if track.track_type=="menu-track" and not name:find("^ft%-") then track.track_type="script-track" track.weight=nil end
end
require("prototypes.hand")
-- Keep ground details under the floor and equipment. A tuft or a pebble
-- should neither block a blueprint nor be destroyed when its ghost revives.
for kind in pairs(defines.prototypes.entity) do
  for name,entity in pairs(data.raw[kind] or {}) do
    local item=data.raw.item[name]
    if name:sub(1,3)=="ft-" and item and item.place_result==name then
      entity.remove_decoratives="false"
    end
  end
end
data.raw.tile["ft-garden-path"].decorative_removal_probability=0
