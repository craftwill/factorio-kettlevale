local G, art = ft.G, ft.art
function ft.icon(n) return G .. "icons/" .. n .. ".png" end
function ft.id(n) return "ft-" .. n end
-- one picture or sheet from art.lua (written by source/pack.py)
function ft.pic(a, extra)
  local t = { filename = G .. a.file .. ".png", width = a.w, height = a.h, shift = a.shift, scale = a.scale or 0.5, priority = "high" }
  if a.frames then t.frame_count = a.frames; t.line_length = a.cols end
  if a.x then t.x = a.x end
  if a.y then t.y = a.y end
  for k, v in pairs(extra or {}) do t[k] = v end
  return t
end
local function placeholder(n, size) return { filename = ft.icon(n), size = 128, scale = size / 4 * 0.9, priority = "high" } end
-- the whole picture of a building: shadow, the parts that stand still, the parts that move
function ft.anim(n, speed, size)
  local m = art[n]
  if not m then return { layers = { placeholder(n, size or 3) } } end
  local L, frames = {}, m.anims and #m.anims > 0 and m.anims[1].frames or 1
  if m.shadow then L[1] = ft.pic(m.shadow, { draw_as_shadow = true, repeat_count = frames, animation_speed = speed }) end
  if m.base then L[#L + 1] = ft.pic(m.base, { repeat_count = frames, animation_speed = speed }) end
  for _, a in ipairs(m.anims or {}) do L[#L + 1] = ft.pic(a, { animation_speed = speed }) end
  return { layers = L }
end
-- the same building with its fire out. nil when it has no fire: then the game simply holds the last picture
function ft.off(n, speed)
  local m = art[n]
  if not m or not m.off then return nil end
  local frames, L = m.anims and #m.anims > 0 and m.anims[1].frames or 1, {}
  if m.shadow then L[1] = ft.pic(m.shadow, { draw_as_shadow = true, repeat_count = frames, animation_speed = speed }) end
  L[#L + 1] = ft.pic(m.off, { repeat_count = frames, animation_speed = speed })
  return { layers = L }
end
-- one still picture with its shadow
function ft.still(n, size, which)
  local m = art[n]
  if not m then return { layers = { placeholder(n, size or 1) } } end
  return { layers = { ft.pic(m.shadow, { draw_as_shadow = true }), ft.pic(which and m[which] or m.whole or m.base) } }
end
-- the food inside a machine, painted by the recipe that is running
function ft.tinted(n, speed)
  local m = art[n]
  if not m or not m.tint then return nil end
  local L = {}
  for _, a in ipairs(m.tint) do L[#L + 1] = ft.pic(a, { animation_speed = speed }) end
  return { apply_recipe_tint = "primary", fadeout = true, animation = { layers = L } }
end
-- one picture of a set with rows and columns (belts, pipes, trees)
function ft.cell(set, row, col, extra)
  local s = art[set]
  local t = { filename = G .. s.file .. ".png", width = s.w, height = s.h, x = (col or 0) * s.w, y = (row or 0) * s.h, shift = s.shift, scale = s.scale or 0.5, priority = "extra-high" }
  for k, v in pairs(extra or {}) do t[k] = v end
  return t
end
function ft.shade(set, row, extra)
  local s = art[set].shadow
  local t = { filename = G .. s.file .. ".png", width = s.w, height = s.h, y = row * s.h, shift = s.shift, scale = s.scale or 1, priority = "extra-high", draw_as_shadow = true }
  for k, v in pairs(extra or {}) do t[k] = v end
  return t
end
function ft.sorted(t) local k = {}; for n in pairs(t) do k[#k + 1] = n end; table.sort(k); return k end
-- by the order they have in the design
function ft.ordered(t) local k = {}; for n in pairs(t) do k[#k + 1] = n end; table.sort(k, function(a, b) return t[a].n < t[b].n end); return k end
function ft.hex(s) return { tonumber(s:sub(2, 3), 16), tonumber(s:sub(4, 5), 16), tonumber(s:sub(6, 7), 16) } end
function ft.takes(id, volume)
  local list = {}
  for i = 1, 5 do
    local file = i == 1 and id or id .. "-" .. i
    list[i] = { filename = "__kettlevale__/sound/" .. file .. ".ogg", volume = volume }
  end
  return list
end
function ft.snd(files, vol, extra)
  local v = {}
  for _, f in ipairs(type(files) == "table" and files or { files }) do v[#v + 1] = { filename = "__base__/sound/" .. f .. ".ogg", volume = vol } end
  local t = { variations = v }
  for k, x in pairs(extra or {}) do t[k] = x end
  return t
end
function ft.loud(files, vol, n) return { sound = ft.snd(files, vol, { audible_distance_modifier = 0.6 }), fade_in_ticks = 8, fade_out_ticks = 24, max_sounds_per_prototype = n or 3 } end
