"""Natural ground for the ten Kettlevale menu scenes. Coordinates denote tile centres."""
import numpy as np
from scipy import ndimage as nd


LEGEND = dict(m="meadow", c="clover", b="barley-grass", o="loam", s="salt-flat",
              w="spring-shallows", d="spring-deeps", p="garden-path")
Y, X = np.mgrid[-64:64, -96:96].astype(float)


def _mask(points):
    a = np.zeros(X.shape, bool)
    for x, y in points:
        if -96 <= x < 96 and -64 <= y < 64:
            a[y+64, x+96] = True
    return a


def _distance(a):
    return nd.distance_transform_edt(~a) if a.any() else np.full(X.shape, 300.)


def landscape(sid, occupied, paths):
    rng = np.random.default_rng(817447 + 509*int(sid))
    path = _mask(paths)
    town = _mask(occupied) | path
    clearance = _distance(town)

    def noise(w, h=None, tilt=0):
        # Smooth value noise, with an independent lattice offset for each octave.
        u, v = (X+tilt*Y)/w+rng.random(), (Y-tilt*X)/(h or w)+rng.random()
        i, j = np.floor(u).astype(int), np.floor(v).astype(int)
        a, b = u-i, v-j
        a, b = a*a*(3-2*a), b*b*(3-2*b)
        i, j = i-i.min(), j-j.min()
        t = rng.uniform(-1, 1, (j.max()+2, i.max()+2))
        return ((1-b)*((1-a)*t[j, i]+a*t[j, i+1]) +
                b*((1-a)*t[j+1, i]+a*t[j+1, i+1]))

    dx = 2.6*noise(12, 9) + .85*noise(4)
    dy = 2.3*noise(10, 8) + .72*noise(4)
    u, v = X+dx, Y+dy

    def grove(x, y, w, h, slope=0):
        return np.exp(-((u-x)/w)**2 - ((v-y-slope*(u-x))/h)**2)

    def pool(x, y, w, h, slope=0):
        a, b = X+.58*dx-x, Y+.58*dy-y
        return min(w, h)*(1-np.hypot(a/w, (b-slope*a)/h))

    # Distant land continues beyond camera travel. Local water height is a
    # signed field so a protected footprint changes its bank, not a single tile.
    depth = np.maximum(pool(-69, 4, 15, 10, -.5), pool(62, -28, 17, 12, .3))
    rich = .73*noise(11, 7, .3) + .32*noise(5) - .31
    straw = .75*noise(16, 8, -.36) + .23*noise(5) - .54
    earth = .61*noise(9, 6, .6) + .29*noise(4) - .62
    stone = .38*noise(14, 8) + .18*noise(4) - .73
    woods = .15 + .59*noise(12, 8) + .31*noise(5)
    forms = np.maximum.reduce

    if sid == "01":  # The mill clearing, straw curling away into blue verges.
        straw += forms([1.37*grove(-15, -8, 17, 8, -.25), .85*grove(14, 6, 15, 5, -.4)])
        rich += .6*grove(-16, 10, 13, 6)
        depth = np.maximum(depth, pool(33, 16, 13, 7, -.52))
        woods += forms([grove(-26, 12, 10, 6), grove(23, -14, 13, 7), grove(-9, -21, 9, 6)])
        birch, apple, flowers = .64, .06, ("cornflowers", "daisies")
    elif sid == "02":  # A sunny baking garden below a stand of oak.
        rich += .46*grove(-7, 4, 24, 12, -.16)
        earth += .88*grove(18, -1, 11, 7)
        straw += .82*grove(-12, -11, 19, 5, .3)
        depth = np.maximum(depth, pool(-31, 16, 10, 7, .38))
        woods += forms([1.5*grove(-20, -13, 15, 9, -.27), grove(21, 15, 12, 6)])
        birch, apple, flowers = .22, .16, ("poppies", "daisies")
    elif sid == "03":  # Pale plaza, fringed with bright green patches.
        stone += 1.64*grove(0, 0, 22, 13)
        rich += .47
        straw -= .17
        woods += forms([grove(-24, 0, 6, 16), grove(20, -13, 13, 7), grove(10, 16, 13, 6)])
        birch, apple, flowers = .33, .54, ("daisies", "poppies")
    elif sid == "05":  # A scalloped watering pond and two detached pools.
        depth = forms([depth, pool(0, 1, 8, 6, -.19), pool(-5, -1, 4, 3, .38),
                       pool(5, 3, 4, 3), pool(21, -14, 5, 3, .32), pool(-24, 13, 4, 2.65, -.56)])
        rich += .43*grove(-10, 0, 25, 14)
        straw += .45*grove(15, -5, 9, 11)
        woods += forms([grove(-6, -9, 9, 5), grove(9, 9, 6, 4), grove(-30, -8, 8, 9),
                        grove(25, 10, 9, 10), grove(16, -18, 11, 7)])
        birch, apple, flowers = .49, .32, ("daisies", "cornflowers")
    elif sid == "09":  # Cream limestone cut into a heavily wooded slope.
        stone += forms([1.42*grove(-10, 1, 14, 12, .3), 1.52*grove(12, -1, 14, 13, -.24)])
        depth = np.maximum(depth, pool(28, -19, 12, 7, -.35))
        woods += forms([1.3*grove(-22, -11, 13, 9, .32), 1.35*grove(17, 14, 15, 8, -.15),
                        grove(0, -17, 10, 6), grove(-29, 9, 6, 13)])
        straw -= .18
        earth += .54*woods
        birch, apple, flowers = .29, .04, ("cornflowers", "daisies")
    elif sid == "12":  # A deep inlet in the west becomes a small forest creek.
        width = 1.85 + 4.45/(1+np.exp((u-4)/5.6))
        creek = 15.1 + 1.63*np.sin((u+4)/6.1) + .55*dy
        depth = np.maximum(depth, width-np.abs(Y-creek))
        woods += forms([1.2*grove(2, -15, 43, 10, -.06), 1.3*grove(26, 0, 10, 12),
                        grove(-25, 5, 9, 6), grove(-8, 21, 33, 7)])
        rich += .32
        straw -= .42
        earth += forms([1.11*grove(-16, -7, 12, 7, .3), .61*woods])
        birch, apple, flowers = .19, .12, ("daisies", "cornflowers")
    elif sid == "14":  # Ribboned dry slopes beneath the vineyard treeline.
        straw += .36 + .43*np.sin((v-.39*u)/3.8)
        earth += .79*grove(-16, -1, 15, 8, .28)
        rich += .35*grove(17, 2, 13, 6, .38)
        woods += forms([1.47*grove(0, -15, 43, 6, .09), grove(25, 9, 6, 16),
                        grove(-26, 14, 11, 7, .3)])
        depth = np.maximum(depth, pool(11, 23, 11, 5, .47))
        birch, apple, flowers = .46, .15, ("poppies", "cornflowers")
    elif sid == "16":  # A rolling sugar river, kept wide enough for a dark current.
        channel = 13.65 + 2.18*np.sin((u-5)/7.2) + .62*np.sin(u/3) + .36*dy
        depth = np.maximum(depth, 3.17+.57*noise(7)-np.abs(Y-channel))
        earth += 1.02*grove(-16, -8, 14, 8, -.36)
        straw += .81*grove(18, -8, 20, 10, .44)
        woods += forms([grove(-22, 12, 14, 4, -.1), grove(26, 5, 6, 14),
                        grove(7, 19, 12, 5), grove(-3, -17, 10, 7)])
        birch, apple, flowers = .72, .03, ("cornflowers", "poppies")
    elif sid == "18":  # Lake at twilight with broken stone under the brewery.
        depth = np.maximum(depth, -12.45+2*np.sin(u/7)+.75*dy-Y)
        stone += forms([1.28*grove(-13, 2, 12, 10), 1.31*grove(9, -2, 15, 10, .16)])
        straw += .33
        rich -= .24
        woods += forms([1.22*grove(-24, -3, 8, 13), grove(24, -8, 11, 7),
                        1.15*grove(5, 16, 16, 7, -.24)])
        birch, apple, flowers = .17, .1, ("poppies", "daisies")
    elif sid == "19":  # Orchard on three sides of the patisserie garden.
        rich += .33
        straw += .73*grove(-11, -1, 19, 8, -.23)
        stone += 1.28*grove(16, 1, 10, 9, .06)
        woods += forms([1.18*grove(-24, 0, 8, 22), grove(9, -14, 21, 7, -.1),
                        grove(23, 10, 8, 10), grove(-8, 16, 13, 5)])
        depth = np.maximum(depth, pool(-33, -16, 10, 6, -.42))
        birch, apple, flowers = .22, .71, ("poppies", "cornflowers")
    else:
        raise ValueError(f"no landscape for {sid!r}")

    depth = np.minimum(depth+.35*noise(2.7), clearance-1.45+.32*noise(4))
    wet = (nd.gaussian_filter(depth.clip(-3, 3), .64) > 0) & (clearance > 1)
    if sid == "12":
        wet &= Y >= 6
    wet = nd.binary_opening(wet, border_value=0) | (wet & ((abs(Y) >= 62) | (abs(X) >= 94)))
    islands, _ = nd.label(wet)
    wet &= np.bincount(islands.ravel())[islands] >= 7
    water = _distance(wet)
    deep = wet & (_distance(~wet) > 1.97 + .34*noise(6))
    rich += .52*np.maximum(0, 1-water/4)
    # Smooth the patch boundaries at tile scale before resolving the winner.
    scores = [np.zeros_like(X), rich, straw, earth, stone]
    ground = np.array(list("mcbos"))[np.argmax([nd.gaussian_filter(s, .89) for s in scores], axis=0)]
    ground[wet], ground[deep], ground[path] = "w", "d", "p"

    # Reserve two tiles in every direction plus two more north of the trunk,
    # since the tops of the taller birches reach almost four tiles up-screen.
    buffer = nd.maximum_filter(town, 5)
    blocked = buffer.copy()
    blocked[1:] |= buffer[:-1]
    blocked[2:] |= buffer[:-2]
    falloff = np.exp(-(np.maximum(0, abs(X)-29)/17)**2 - (np.maximum(0, abs(Y)-17)/11)**2)
    density = (.006 + .37*np.clip(woods-.19, 0, 1.1)**1.7)*falloff
    candidates = ~blocked & ~wet & (ground != "s") & (rng.random(X.shape) < density)
    birches = (birch+.26*noise(11)+.13*(water <= 3)).clip(.03, .94)
    apples = (apple+.27*noise(9)).clip(0, .95)
    trunks = np.zeros_like(wet)
    # Stable per-tile draws keep the rest of the view unchanged if a path moves.
    def shuffled(mask):
        rows, cols = np.nonzero(mask)
        order = np.argsort(rng.random(X.shape)[rows, cols])
        return np.column_stack((rows[order], cols[order])).tolist()

    trees = []
    species = rng.random(X.shape)
    for j, i in shuffled(candidates):
        if trunks[max(j-1, 0):j+2, max(i-1, 0):i+2].any():
            continue
        trunks[j, i] = True
        draw = species[j, i]
        name = "wild-apple-tree" if draw < apples[j, i] else "birch" if draw > 1-birches[j, i] else "oak"
        trees.append(dict(n=name, x=i-96, y=j-64))
        if len(trees) == 350:
            break

    # Separate drifts of flowers from the finer grass texture. Reeds grow on
    # the dry side of the bank and lily pads only in the light water.
    shade = _distance(trunks)
    drift = noise(7, 4, .42)
    verge = noise(5, 4, -.23)
    flower = noise(8)
    p = .075 + .28*np.clip(drift+.05, 0, 1) + .063*(ground == "c")
    p[ground == "s"] *= .46
    p[shade < 2] *= .68
    bank = ~wet & (water < 1.5)
    p[bank] = .29 + .27*verge[bank]
    p[wet] = .13 + .15*verge[wet]
    scatter = (~town & ~deep & ~trunks) & (rng.random(X.shape) < p*falloff)
    deco = []
    accent = rng.random(X.shape)
    for j, i in shuffled(scatter)[:950]:
        draw = accent[j, i]
        tile = ground[j, i]
        if tile == "w":
            name = "lilies"
        elif bank[j, i] and draw < .82:
            name = "reeds"
        elif tile == "s":
            name = "pebbles"
        elif shade[j, i] < 2.9 and draw < .27:
            name = "mushrooms"
        elif (sid in ("02", "03", "18") and clearance[j, i] > 2 and water[j, i] > 2
              and shade[j, i] > 2 and tile in "bo" and draw < .065):
            name = "pumpkins"
        elif (tile == "o" or water[j, i] < 3) and draw < .42:
            name = "pebbles"
        elif draw < .28 + .65*drift[j, i]:
            name = flowers[int(flower[j, i] < -.3)]
        else:
            name = "dry-tuft" if tile in "bo" else "tuft"
        deco.append([name, i-96, j-64])
    return ["".join(row) for row in ground.tolist()], LEGEND.copy(), trees, deco
