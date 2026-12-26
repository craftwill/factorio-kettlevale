data:extend{{ type = "tips-and-tricks-item-category", name = "ft-kitchen", order = "a" }}
-- each lesson arrives when the player meets it
local WHEN = { starter = "first-flour", ["by-products"] = "first-copper", cream = "dairy", ["line-power"] = "line-shafts", stalls = "market-day", moulds = "chocolate-work", cellar = "brewing", banquet = "wine-growing" }
for i, n in ipairs{ "first-loaf", "starter", "by-products", "cream", "line-power", "stalls", "moulds", "cellar", "banquet" } do
  data:extend{{ type = "tips-and-tricks-item", name = "ft-" .. n, category = "ft-kitchen", order = "a" .. i, is_title = i == 1, indent = i == 1 and 0 or 1, starting_status = i == 1 and "unlocked" or "locked", trigger = WHEN[n] and { type = "research", technology = "ft-" .. WHEN[n] } or nil, icon = ft.icon(({ "country-loaf", "levain", "bran", "cream", "range-engine", "coin", "used-mould", "valley-ale", "banquet-cake" })[i]), icon_size = 128 }}
end
