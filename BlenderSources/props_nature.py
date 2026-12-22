"""Textured stand-ins for the borrowed Kenney models: plants, rocks, camping, winter, graveyard. Everything stands on y = 0 and faces -z."""
from level_table import *
_src = open(os.path.join(HERE, "garden_level.py"), encoding="utf-8").read(); _a = _src.index("# ---------------------------------------------------------------- plants"); _b = _src.index("# ---------------------------------------------------------------- the neighbours' houses")
GAR = dict(globals()); GAR.update(WORLD={}, UNIT={}, PROPS={}, COLOURS=["G_Pink", "G_Yellow", "G_Lilac", "G_PetalWhite", "G_Orange", "G_Blue"])
exec("def world(f): WORLD[f.__name__] = f; return f\ndef prop(f): PROPS[f.__name__] = f; return f\ndef unit(*size): return lambda f: UNIT.setdefault(f.__name__, (f, size)) and f\n" + _src[_a:_b], GAR); GP = GAR["PROPS"]
ITEMS = {}
def item(*paths):
    def keep(f): ITEMS.update({p: f for p in paths}); return f
    return keep
def add(path, f): ITEMS[path] = f
def put(m, f, size, c=(0, 0, 0), turn=(0, 0, 0), k=1.0, **kw):
    """One of the level pieces, standing with its middle at c."""
    n = len(m.pieces); f(m, *size, **kw); m.move(n, turn, c, k); return n
def paint(m, n=0, **to):
    for p in m.pieces[n:]:
        for a, b in to.items():
            if p["m"].startswith(a): p["m"] = b
def take(m, g, turn=(0, 0, 0), c=(0, 0, 0), k=1.0): n = len(m.pieces); m.pieces += g.pieces; m.move(n, turn, c, k); return n
def blades(m, n, r, L, W=.03, mat="G_Leaf", c=(0, 0, 0)): [m.sheet((c[0] + cos(a) * q, c[1], c[2] + sin(a) * q), (cos(a) * .5 + R(-.3, .3), 1, sin(a) * .5 + R(-.3, .3)), (cos(a), 0, sin(a)), L * R(.6, 1), W, mat, -.9, .4, None, 2, 5, (0, .5)) for a, q in [(R(0, TAU), r * math.sqrt(R(0, 1))) for _ in range(n)]]

# ---------------------------------------------------------------- flowers and mushrooms
def head(m, c, f, k, mat, layers=((13, 1.0, .20), (13, .84, .55)), eye="G_Yellow"):
    c, f = V3(*c), V3(*f) / np.linalg.norm(f); x, y = frame(f)
    for q, (n, L, up) in enumerate(layers):
        for j in range(n): b = (j + q * .5) / n * TAU; m.sheet(c, x * cos(b) + y * sin(b) + f * up, f, k * L, k * L * 5.2 / n, mat, -.55, .35, lambda t: sin(pi * min(1, .10 + t * .80)) ** .6, 5, 7, (.4, .5))
    m.dome(c, k * .22, k * .12, eye, 18, 4); p = m.pieces[-1]; M = np.column_stack([x, f, y]); p["v"] = (p["v"] - c) @ M.T + c
def cup(m, c, k, mat):
    for ring, (n, L, up) in enumerate(((3, 1.0, 1.6), (3, .95, 2.2))): [m.sheet(c, (cos(a), up, sin(a)), (0, 1, 0), k * 1.5 * L, k * .95, mat, .75, .6, lambda t: sin(pi * min(1, .20 + t * .74)) ** .7, 6, 8, (.4, .5)) for a in [(i + ring * .5) / n * TAU for i in range(n)]]
def bigdaisy(mat):
    def f(m):
        for i, (x, z, h, lean) in enumerate(((0, 0, 1.0, .06), (.16, .10, .72, .16), (-.15, .06, .60, -.18))): m.tube([(x * .3, 0, z * .3), (x * .8, h * .5, z), (x + lean, h, z)], [.022, .017, .014], "G_Stalk", 8, 5, (False, False), wind=.5); head(m, (x + lean, h, z), (lean * 2.4, 1, -.55), .24 - .03 * i, mat)
        for a in np.linspace(0, TAU, 8)[:-1]: m.sheet((0, .02, 0), (cos(a), 1.1, sin(a)), (0, 1, 0), R(.36, .52), .12, "G_LeafBig", -1.2, .35, None, 5, 7, (0, .3))
    return f
def bigtulips(mat):
    def f(m):
        for i, (x, z, h) in enumerate(((0, 0, .82), (.18, .05, .66), (-.17, .08, .70), (.03, -.16, .56))): m.tube([(x * .4, 0, z * .4), (x, h * .6, z), (x * 1.15, h, z * 1.1)], [.022, .018, .016], "G_Stalk", 8, 4, (False, False), wind=.5); cup(m, (x * 1.15, h, z * 1.1), .13, mat)
        for a in np.linspace(.3, TAU + .3, 8)[:-1]: m.sheet((cos(a) * .03, 0, sin(a) * .03), (cos(a) * .5, 1, sin(a) * .5), (cos(a), 0, sin(a)), R(.45, .62), .10, "G_LeafBig", -.7, .5, None, 5, 7, (0, .4))
    return f
for c, mat in (("purple", "G_Lilac"), ("yellow", "G_Yellow"), ("red", "G_Rose")): add("Nature/flower_%sA" % c, bigdaisy(mat)); add("Nature/flower_%sC" % c, bigtulips(mat))
add("Nature/mushroom_redGroup", lambda m: take(m, GP["toadstools"]()))
@item("Nature/mushroom_tanGroup")
def tan(m): take(m, GP["toadstools"]()); paint(m, 0, G_CapSpot="G_Bone"); [p.__setitem__("m", "G_Crust") for p in m.pieces if p["m"] == "G_Cap"]
@item("Nature/mushroom_redTall")
def redtall(m):
    for x, z, k in ((0, 0, 1.0), (.26, .10, .55)):
        n = len(m.pieces); m.tube([(0, 0, 0), (.03, .35, 0), (.0, .74, 0)], [.13, .085, .075], "G_Stem", 20, 5, repeat=1); prof = [(.36 * sin(a), .72 + .30 * cos(a)) for a in np.linspace(.02, pi / 2, 12)]; m.lathe((0, 0, 0), prof + [(.35, .70), (.33, .695)], "G_Cap", 36, None, 1, 180, cap=(False, False)); m.lathe((0, 0, 0), [(.335, .698), (.18, .74), (.08, .75)], "G_Gills", 36, None, 1, 180, cap=(False, False), radial=True); m.lathe((0, .54, 0), [(.08, .05), (.15, -.03), (.145, -.035), (.08, .02)], "G_Stem", 24, lambda a, y: 1 + .04 * sin(a * 9), cap=(False, False))
        for i in range(14): t = .25 + 1.15 * i / 14; a = i * 2.4; m.rock((.36 * sin(t) * cos(a), .72 + .30 * cos(t), .36 * sin(t) * sin(a)), (.085, .03, .08), "G_CapSpot", .12, 2, i, turn=(-math.degrees(a), 0, -math.degrees(t)), smooth=80)
        m.move(n, c=(x, 0, z), k=k)
    blades(m, 14, .3, .3)
def grass(m, k=1.0):
    for i in range(70): a = i * 2.4; q = .32 * math.sqrt(i / 70); m.sheet((cos(a) * q, 0, sin(a) * q), (cos(a) * (.25 + q) + R(-.2, .2), 1, sin(a) * (.25 + q) + R(-.2, .2)), (cos(a), 0, sin(a)), R(.45, .85) * k, .035, "G_Leaf" if i % 3 else "G_LeafBig", -1.0, .5, lambda t: (1 - t) ** .6, 3, 6, (0, .8), tint=R(.75, 1))
add("Nature/grass_large", grass)

# ---------------------------------------------------------------- trees and bushes
def leafy(seed, balls, mat, h=4.1, lean=(.1, .1)): return lambda m: take(m, GAR["tree"]("t", seed, balls, mat, h, lean))
add("Nature/tree_default", leafy(31, [((0, 6.0, 0), 3.7), ((1.3, 4.9, .6), 2.8), ((-1.2, 5.0, -.7), 2.9), ((.1, 4.7, 1.3), 2.5)], "G_TreeSpray"))
add("Nature/tree_oak", leafy(32, [((0, 5.8, 0), 3.8), ((1.9, 4.9, .5), 2.8), ((-1.8, 5.0, -.4), 2.9), ((.4, 4.7, -1.8), 2.6), ((-.4, 4.6, 1.8), 2.6)], "G_OakSpray", 3.6, (.0, .15)))
add("Nature/tree_fat", leafy(33, [((0, 5.0, 0), 4.6), ((1.5, 4.0, .6), 3.0), ((-1.5, 4.1, -.5), 3.0), ((.2, 3.8, 1.5), 2.8), ((0, 3.9, -1.5), 2.8)], "G_OakSpray", 3.1, (.0, .0)))
add("Nature/tree_detailed", leafy(34, [((.2, 6.8, 0), 3.0), ((1.2, 5.6, -.4), 2.7), ((-1.3, 5.3, .4), 2.8), ((.2, 4.6, 1.2), 2.3), ((-.2, 4.5, -1.3), 2.3)], "G_TreeSpray", 4.6, (-.2, .1)))
add("Nature/tree_tall", leafy(35, [((0, 8.3, 0), 2.6), ((.5, 6.9, .3), 2.9), ((-.6, 6.0, -.3), 2.7), ((.4, 5.0, -.5), 2.3)], "G_TreeSpray", 5.8, (.1, .0)))
add("Survival/tree-autumn", leafy(36, [((0, 6.0, 0), 3.7), ((1.4, 5.0, .5), 2.8), ((-1.3, 5.1, -.5), 2.9), ((.2, 4.8, -1.3), 2.5), ((-.3, 4.7, 1.4), 2.5)], "G_AutumnSpray"))
def fir(H, snow=False, slim=1.0, seed=1):
    def f(m):
        random.seed(seed); GAR["bark_trunk"](m, (0, 0, 0), .26, H * .92, "G_Bark", 18, 16, .5, 5, (0, 0), .15, 2); rows = round(H * 1.5)
        for j in range(rows):
            t = j / (rows - 1); y = H * (.16 + .80 * t); r = (H * .30 * slim) * (1 - t) ** .85 + .15; n = max(5, round(r * 5.5)); m.lathe((0, y, 0), [(r * .62, -.10), (r * .30, .22), (.04, .46 - .34 * t)], "G_PineCore", 12, lambda a, yy: 1 + .12 * sin(a * 5 + j), cap=(False, False), tint=.55)
            for i in range(n):
                a = (i + R(-.25, .25) + (j % 2) * .5) / n * TAU; d = V3(cos(a), 0, sin(a)); L = r * R(.88, 1.12); q = d * L * .52 + V3(0, y - L * .12, 0)
                m.sheet((d[0] * .1, y + .1, d[2] * .1), (d[0], -.12 + .55 * t, d[2]), (0, 1, 0), L, L * .80 + .15, "G_SnowSpray" if snow and i % 4 else "G_PineSpray", -.55, -.25, lambda u: 1, 3, 4, (0, .35), tint=.72 + .28 * t)
        if snow:
            for j in range(round(H * 5)): a = j * 2.4; t = j / (H * 5); r = H * .30 * slim * (1 - t) ** .85 * R(.5, .95) + .05; m.rock((cos(a) * r, H * (.16 + .80 * t) - r * .10 + .06, sin(a) * r), (R(.25, .5), .10, R(.25, .5)), "G_Snow", .10, 2, smooth=180)
            m.lathe((0, H * .96, 0), [(.12, -.06), (.07, .06), (.01, .22)], "G_Snow", 10, cap=(False, False), smooth=180)
        else: m.card((0, H * .98, 0), .5, (0, 0, 1), "G_PineSpray"); m.card((0, H * .98, 0), .5, (1, 0, 0), "G_PineSpray")
    return f
add("Nature/tree_pineTallA_detailed", fir(10, seed=4)); add("Holiday/tree-snow-a", fir(6.5, True, seed=5)); add("Holiday/tree-snow-b", fir(5.5, True, 1.15, seed=6)); add("Holiday/tree-snow-c", fir(7.5, True, .85, seed=7)); add("Platformer/treeSnow", fir(5, True, 1.0, seed=8))
def palm(H, lean, seed=3):
    def f(m):
        random.seed(seed); P = [(lean * (t ** 1.7), H * .80 * t, 0) for t in np.linspace(0, 1, 7)]; C = curve(P, 6); rings = []; n = len(C)
        for i, c in enumerate(C):
            for e in (.0, 1): k = i / n; rr = (.30 - .13 * k + .22 * math.exp(-k * 14)) * (1.10 if e else .92); rings.append([(c[0] + cos(a) * rr, c[1] + e * H * .80 / n * .85, c[2] + sin(a) * rr) for a in np.linspace(0, TAU, 18, endpoint=False)])
        m.loft(rings, "G_Bark", repeat=2, tile=1.0, cap=(False, True), smooth=40); top = V3(lean, H * .80, 0)
        for i in range(17): a = i * 2.4; up = 1.1 - i / 17 * 1.25; m.sheet(top + V3(cos(a) * .12, .05, sin(a) * .12), (cos(a), up, sin(a)), (0, 1, 0), H * R(.34, .42), H * .15, "G_Palm", -1.35, -.35, lambda t: 1, 5, 9, (0, .9), tint=R(.85, 1))
        [m.egg(top + V3(cos(a) * .22, -.12, sin(a) * .22), (.25, .29, .25), "G_FurDark", 14) for a in (.3, 1.7, 3.0, 4.6)]
    return f
add("Nature/tree_palmTall", palm(8, .9, 3)); add("Pirate/palm-detailed-straight", palm(8, .15, 4))
add("Nature/plant_bush", lambda m: take(m, GP["bush_a"]())); add("Nature/plant_bushDetailed", lambda m: take(m, GP["bush_b"]()))
@item("Nature/plant_flatTall")
def reeds(m): [m.sheet((cos(a) * R(0, .16), 0, sin(a) * R(0, .16)), (cos(a) * .45, 1, sin(a) * .45), (cos(a), 0, sin(a)), R(.7, 1.05), .075, "G_LeafBig", -.85, .5, lambda t: (1 - t) ** .5, 3, 7, (0, .7), tint=R(.8, 1)) for a in np.arange(26) * 2.4]
def potted(H, kind="leaves", potmat="G_Terracotta"):
    def f(m):
        ph = H * .30; pw = H * .30; n = put(m, pot, (pw, ph, pw), (0, ph / 2, 0)); paint(m, n, B_Glaze=potmat, G_Terracotta=potmat); q = len(m.pieces)
        if kind == "palm": palmplant(m, H * .75, H * .8, H * .75)
        elif kind == "spike": [m.sheet((cos(a) * H * .03, 0, sin(a) * H * .03), (cos(a) * .28, 1, sin(a) * .28), (cos(a), 0, sin(a)), H * R(.45, .75), H * .085, "G_LeafBig", -.25, .6, lambda t: (1 - t) ** .45, 5, 7, (0, .2), tint=R(.8, 1)) for a in np.arange(13) * 2.4]
        elif kind == "flower": blades(m, 14, H * .06, H * .4, H * .06, "G_LeafBig"); [(m.tube([(0, 0, 0), (cos(a) * r * .6, h * .6, sin(a) * r * .6), (cos(a) * r, h, sin(a) * r)], [.012 * H, .008 * H], "G_Stalk", 6, 4, (False, False)), head(m, (cos(a) * r, h, sin(a) * r), (cos(a) * .8, 1, sin(a) * .8 - .4), H * .11, "G_Pink", ((8, 1, .25), (8, .8, .6)))) for a, r, h in ((0, H * .06, H * .52), (2.2, H * .16, H * .42), (4.3, H * .17, H * .40), (5.4, H * .08, H * .33))]
        else: plantleaves(m, H * 1.0, H * .9, H * 1.0, n=26)
        m.move(q, c=(0, ph * .95 if kind in ("spike", "flower") else ph * .95 + H * (.36 if kind == "palm" else .45), 0))
        m.lathe((0, 0, 0), [(pw * .62, 0), (pw * .66, .02 * H), (pw * .60, .025 * H)], potmat, 32)
    return f
add("Furniture/pottedPlant", potted(4.5, "leaves", "G_GlazeWhite")); add("Furniture/plantSmall1", potted(2, "spike", "G_GlazeBlue")); add("Furniture/plantSmall2", potted(2, "leaves", "G_Terracotta")); add("Furniture/plantSmall3", potted(2, "flower", "G_GlazeRed"))
add("Nature/pot_large", lambda m: (put(m, pot, (2.3, 2.5, 2.3), (0, 1.25, 0)), paint(m, 0, B_="G_Terracotta"), [m.egg((cos(a) * 1.05, 1.5, sin(a) * 1.05), (.18, .3, .18), "G_Terracotta", 10) for a in np.linspace(0, TAU, 9)[:-1]]))
add("Suburban/planter", lambda m: take(m, GP["planter"](), k=1.9))

# ---------------------------------------------------------------- rocks and wood
def boulders(mat, spots, moss=0, cap=None, seed=1):
    def f(m):
        random.seed(seed)
        for (x, z), s in spots: put(m, stone, s, (x, s[1] * .47, z), (R(0, 360), 0, 0), mat=mat, flat=False, rough=.24); [m.rock((x, s[1] * .90, z), (s[0] * .72, s[1] * .26, s[2] * .72), cap, .14, 3, smooth=180) if cap else None]
        if moss: blades(m, moss, max(s[0] for _, s in spots) * .6, .35)
    return f
add("Nature/rock_largeA", boulders("G_Rock", [((0, 0), (2.4, 2.0, 2.0)), ((1.2, .5), (1.1, .9, 1.0)), ((-1.2, .4), (.8, .6, .8))], 14, "G_Moss", 11)); add("Nature/stone_tallC", boulders("G_RockDark", [((0, 0), (1.5, 3.0, 1.3)), ((.8, .3), (.9, 1.5, .8)), ((-.7, .3), (.8, .8, .7))], 14, None, 12))
add("Holiday/rocks-medium", boulders("G_Rock", [((0, 0), (1.6, 1.2, 1.4)), ((.9, .3), (.8, .7, .7))], 0, "G_Snow", 13)); add("Pirate/rocks-sand-a", boulders("G_Crag", [((0, 0), (2.0, 1.6, 1.6)), ((1.0, -.3), (1.1, .9, .9)), ((-.9, .5), (.7, .5, .6))], 0, "G_Sand", 14))
add("Space/rocks", boulders("G_Moon", [((0, 0), (1.9, 1.5, 1.6)), ((1.1, .2), (1.0, .8, .9)), ((-.9, .5), (.7, .5, .7))], 0, None, 15)); add("Space/rocksTall", boulders("G_Moon", [((0, 0), (1.9, 4.0, 1.7)), ((1.0, .3), (1.2, 2.4, 1.1)), ((-1.0, .2), (1.0, 1.4, 1.0))], 0, None, 16))
@item("Space/rocksOre")
def ore(m):
    boulders("G_Moon", [((0, 0), (1.9, 1.2, 1.6)), ((1.0, .3), (.9, .7, .8))], 0, None, 17)(m)
    for i in range(9): a = i * 2.4; r = .15 + .07 * i; p = V3(cos(a) * r, .95 - r * .6, sin(a) * r); L = R(.45, .85); n = len(m.pieces); m.lathe((0, 0, 0), [(.10, -.2), (.13, L * .6), (.001, L)], "G_GlowBlue" if i % 3 else "G_GlowGreen", 6, cap=(False, False), smooth=5); m.move(n, (-math.degrees(a), 0, -R(12, 40)), p)
@item("Space/meteorFull")
def meteor(m):
    m.rock((0, 1.0, 0), (2.1, 1.9, 2.0), "G_RockDark", .14, 4, 21, smooth=60)
    for i in range(9): y = R(-.5, .9); a = i * 2.4; f = V3(cos(a) * math.sqrt(1 - y * y), y, sin(a) * math.sqrt(1 - y * y)); r = R(.14, .30); n = len(m.pieces); m.lathe((0, 0, 0), [(r * 1.5, -.05), (r * 1.15, .07), (r * .95, .05), (r * .6, -.06), (.001, -.08)], "G_RockDark", 20, lambda b, yy: 1 + .06 * sin(b * 5), cap=(False, False), smooth=70); x, y_ = frame(f); M = np.column_stack([x, f, y_]); [p.__setitem__("v", p["v"] @ M.T + V3(0, 1.0, 0) + f * V3(1.05, .95, 1.0) * .93) for p in m.pieces[n:]]
@item("Nature/stump_old")
def oldstump(m): put(m, stump, (1.5, 1.1, 1.5), (0, .55, 0)); [put(m, lambda q, w, h, d: q.lathe((0, 0, 0), [(w * .5, 0), (w * .52, h * .4), (w * .3, h), (.01, h)], "G_CapSpot", 18, lambda a, y: 1 + .08 * sin(a * 4), cap=(True, False), smooth=80), (s, .09, s), (cos(a) * .74, y, sin(a) * .74)) for a, y, s in ((-1.4, .62, .42), (-1.1, .45, .34), (-1.75, .40, .30))]; m.rock((-.5, .20, .55), (.8, .45, .6), "G_Moss", .12, 3, 5, smooth=180); blades(m, 20, 1.0, .35)
def woodpile(rows, L=1.6, r=.24):
    def f(m):
        for j, n in enumerate(rows): [m.tube([(-L / 2 + R(-.06, .06), r + j * r * 1.72, (i - (n - 1) / 2) * r * 2.02), (L / 2 + R(-.06, .06), r + j * r * 1.72, (i - (n - 1) / 2) * r * 2.02)], r, "G_Bark", 18, 2, rough=.06, capm="G_Rings") for i in range(n)]
    return f
add("Nature/log_stack", woodpile((4, 3, 2), 2.2, .30)); add("Survival/resource-wood", woodpile((3, 2), 1.4, .24)); add("Survival/tree-log", lambda m: take(m, GP["log"]()))

# ---------------------------------------------------------------- camping
def tent(m, cloth="G_ClGreen", trim="G_ClCream", W=2.9, H=2.4, L=3.2):
    """A canvas ridge tent, door flaps folded back, facing -z."""
    n = 9
    for s in (-1, 1):
        P, T = [], []
        for j in range(n + 1):
            for i in range(9): t = j / n; z = (i / 8 - .5) * L; P.append((s * W / 2 * t - s * .10 * sin(pi * t), H * (1 - t) - .10 * sin(pi * t) - .05 * sin(pi * i / 8) * (1 - t), z)); T.append((z / 1.2, t * 2.2))
        P, T = np.array(P), np.array(T); F = [[j * 9 + i, j * 9 + i + 1, (j + 1) * 9 + i + 1, (j + 1) * 9 + i] for j in range(n) for i in range(8)]; [m.add(P * V3(k, k, 1), [f if e else f[::-1] for f in F], [T[f] for f in F], cloth, 180, False) for e, k in ((0, 1), (1, .985))]
        m.sheet((0, H * .97, -L / 2 - .02), (s * .50, -.86, -.0), (0, 0, -1), H * 1.02, W * .24, trim, .25, .4, lambda t: .25 + .75 * t, 5, 7); [m.rod((s * W / 2, .05, z), (s * (W / 2 + .45), 0, z), .012, "G_Rope", 5) for z in (-L * .45, 0, L * .45)]; [m.rod((s * (W / 2 + .45), .16, z), (s * (W / 2 + .47), -.05, z), .022, "G_Steel", 6) for z in (-L * .45, 0, L * .45)]
    m.plate([(-W / 2 * .95, .02), (W / 2 * .95, .02), (0, H * .96)], cloth, .02, (0, 0, L / 2 - .04)); m.box((0, .02, 0), (W * .95, .04, L * .97), "G_ClCream", .01); [m.rod((0, 0, z), (0, H + .15, z), .04, "G_Timber", 10) for z in (-L / 2 + .02, L / 2 - .02)]; m.rod((0, H + .02, -L / 2 - .1), (0, H + .02, L / 2 + .1), .035, "G_Timber", 10); m.soft((-.55, .14, .2), (.8, .2, 2.2), "G_ClBlue", .09, 3); m.soft((-.55, .22, 1.05), (.6, .16, .4), "G_ClWhite", .07, 3)
add("Nature/tent_smallOpen", lambda m: tent(m, "G_ClRed")); add("Survival/tent", tent)
def campfire(m, stones=11, k=1.0):
    n = len(m.pieces); m.lathe((0, 0, 0), [(.62, 0), (.5, .04), (.01, .05)], "G_Coal", 24, cap=(False, False)); [m.rock((cos(a) * .72, .12, sin(a) * .72), (R(.28, .38), R(.22, .3), R(.26, .34)), "G_Rock", .16, 3) for a in np.linspace(0, TAU, stones + 1)[:-1]]
    for i in range(6): a = i / 6 * TAU; m.tube([(cos(a) * .52, .07, sin(a) * .52), (-cos(a) * .03, .62, -sin(a) * .03)], [.07, .055], "G_Bark", 9, 2, capm="G_Rings", rough=.08)
    [m.flame((cos(a) * r, .10, sin(a) * r), h) for a, r, h in ((0, 0, 1.0), (1, .2, .7), (2.5, .22, .62), (4, .2, .72), (5.3, .2, .55))]; m.move(n, k=k)
add("Nature/campfire_stones", campfire); add("Survival/campfire-pit", lambda m: (campfire(m, 9), [m.rod((s * 1.0, 0, 0), (s * .86, 1.25, 0), .04, "G_Bark", 8) for s in (-1, 1)], m.rod((-1.0, 1.2, 0), (1.0, 1.2, 0), .035, "G_Bark", 8), put(m, cauldron, (.5, .36, .5), (0, .86, 0)), m.rod((0, 1.05, 0), (0, 1.2, 0), .015, "G_Iron")))
@item("Survival/tool-axe")
def axe(m): put(m, stump, (.95, .5, .95), (0, .25, 0)); n = len(m.pieces); m.tube([(-.10, 0, 0), (.45, .02, 0), (1.05, -.03, 0)], [.040, .033, .044], "G_Timber", 10, 4); m.plate([(-.09, .10), (.09, .10), (.10, -.10), (-.10, -.10)], "G_Iron", .11, bevel=.1); m.plate([(-.08, -.06), (.08, -.06), (.17, -.33), (0, -.37), (-.17, -.33)], "G_Steel", .055, bevel=.1); m.move(n, (24, 0, 24), (-.05, .78, 0))
def shovel(m): m.lathe((0, 0, 0), [(.55, 0), (.42, .12), (.2, .24), (.01, .28)], "G_Sand", 28, lambda a, y: 1 + .06 * sin(a * 5), cap=(False, False), smooth=180); n = len(m.pieces); m.rod((0, .3, 0), (0, 1.25, 0), .03, "G_Timber", 10); m.torus((0, 1.33, 0), .08, .022, "G_Timber", "z", 16, 7); m.plate([(-.13, .36), (.13, .36), (.12, .05), (0, -.08), (-.12, .05)], "G_Steel", .025, bevel=.1); m.lathe((0, .3, 0), [(.045, 0), (.035, .16)], "G_Steel", 10); m.move(n, (15, 0, -10), (0, .12, 0))
add("Survival/tool-shovel", shovel)
def prop_barrel(k=1.3, mat="G_Timber"): return lambda m: (put(m, barrel, (k * .84, k, k * .84), (0, k / 2, 0), mat=mat))
for p in ("Survival/barrel", "Pirate/barrel"): add(p, prop_barrel())
def pail(m): put(m, bucket, (.80, .72, .80), (0, .36, 0)); paint(m, 0, B_="G_Steel"); m.disc((0, .55, 0), .355, "G_Pane", 24)
add("Survival/bucket", pail)
add("Survival/signpost", lambda m: take(m, GP["signpost"](), k=1.15))
@item("Survival/workbench")
def workbench(m): put(m, bench, (2.4, 1.1, .95), (0, .55, 0)); paint(m, 0, B_="G_Timber"); m.box((0, 1.45, .44), (2.4, .7, .05), "G_Timber", .015); [m.rod((x, 1.68, .42), (x, 1.62, .34), .014, "G_Iron", 5) for x in (-.8, -.4, .1, .6)]; m.plate([(-.42, .0), (.05, .07), (.05, .22), (-.42, .10)], "G_Steel", .015, (-.2, 1.40, .40)); m.plate([(.03, .02), (.2, .0), (.22, .24), (.04, .24)], "G_Timber", .04, (-.2, 1.40, .40)); m.rod((.6, 1.62, .38), (.6, 1.28, .38), .02, "G_Timber"); m.box((.6, 1.60, .38), (.20, .08, .07), "G_Iron", .015); m.box((-.75, 1.22, -.1), (.5, .22, .28), "G_PlRed", .02); m.handle((-.75, 1.33, -.1), .25, "G_Steel", (0, 1, 0)); m.box((.75, 1.17, -.38), (.32, .13, .2), "G_Iron", .02); m.rod((.55, 1.13, -.52), (.95, 1.13, -.52), .015, "G_Steel"); m.box((.15, 1.12, -.1), (.7, .05, .12), "G_Pine", .01, (18, 0, 0)); m.rod((.3, 1.2, .2), (.3, 1.42, .2), .05, "G_GlazeWhite", 12)
def cardbox_(w, h, d, open_=False):
    def f(m):
        m.box((0, h / 2, 0), (w, h, d), "G_Card", .02); m.pic("fragile", (w * .24, h * .32, -d / 2 - .003), w * .36, w * .36); [m.box((0, h * .5, s * d / 2), (w * .16, h * .999, .012), "G_Paper", .002, tint=.8) for s in (-1, 1)] if not open_ else None
        if open_:
            m.box((0, h - .02, 0), (w * .94, .05, d * .94), "G_Matt", .005); [m.box((s * (w / 2 + .14 * w), h - .10 * w, 0), (w * .34, .025, d * .98), "G_Card", .008, (0, 0, -s * 38)) for s in (-1, 1)]; [m.box((0, h - .08 * d, s * (d / 2 + .13 * d)), (w * .98, .025, d * .32), "G_Card", .008, (0, s * 34, 0)) for s in (-1, 1)]; [m.soft((R(-.3, .3) * w, h + .03, R(-.3, .3) * d), (w * .34, h * .2, d * .28), c, .06, 3, (R(0, 90), R(-20, 20), R(-20, 20))) for c in ("G_ClBlue", "G_ClYellow", "G_ClWhite", "G_ClRed")]
        else: m.box((0, h + .002, 0), (w * 1.0, .012, w * .10), "G_Paper", .002, tint=.8)
    return f
add("Furniture/cardboardBoxOpen", cardbox_(2.2, 1.7, 1.9, True)); add("Furniture/cardboardBoxClosed", cardbox_(2.2, 2.0, 1.9)); add("Survival/box-open", cardbox_(1.9, 1.6, 1.9, True)); add("Survival/box-large", cardbox_(2.7, 2.3, 2.2))

# ---------------------------------------------------------------- winter
def snowman(m, hat=True, grumpy=False):
    """Three balls of packed snow with a scarf and stick arms, facing -z."""
    for y, r, s in ((.62, .74, 1), (1.62, .52, 2), (2.32, .36, 3)): m.rock((0, y, 0), (r * 2, r * 1.86, r * 2), "G_Snow", .035, 4, s, smooth=180)
    m.lathe((0, 0, 0), [(1.05, 0), (.8, .08), (.5, .16)], "G_Snow", 32, lambda a, y: 1 + .06 * sin(a * 5), cap=(False, False), smooth=180); m.torus((0, 2.04, 0), .37, .11, "G_KnitRed", "y", 32, 10); m.sheet((.22, 2.02, -.32), (.12, -1, -.18), (0, 0, -1), .78, .22, "G_KnitRed", .15, .2, lambda t: 1, 4, 7); m.rod((0, 2.32, -.33), (0, 2.27, -.78), .058, "G_Carrot", 12, .01); [m.rock((s * .13, 2.45, -.315), (.085, .095, .07), "G_Coal", .1, 2) for s in (-1, 1)]; [m.rock((sin(a) * .20, (2.08 + cos(a) * .09) if grumpy else 2.26 - cos(a) * .10, -.325 + abs(a) * .03), (.05, .05, .05), "G_Coal", .1, 1) for a in np.linspace(-1.1, 1.1, 6)]; [m.rock((0, y, -z), (.10, .10, .07), "G_Coal", .1, 2) for y, z in ((1.82, .47), (1.58, .52), (1.32, .46))]
    for s in (-1, 1): m.tube([(s * .45, 1.7, 0), (s * .85, 1.86, -.06), (s * 1.18, 2.12, -.05)], [.042, .035, .022], "G_Bark", 8, 4, rough=.1); [m.tube([(s * 1.05, 2.0, -.05), (s * (1.05 + dx), 2.0 + dy, -.05 + dz)], [.02, .010], "G_Bark", 6, 1) for dx, dy, dz in ((.05, .28, 0), (.26, .06, -.05))]
    if hat: m.lathe((0, 2.60, 0), [(.46, 0), (.46, .035), (.28, .05), (.27, .42), (.29, .48), (.28, .50), (.01, .50)], "G_PlBlack", 32, cap=(True, False)); m.lathe((0, 2.60, 0), [(.285, .05), (.285, .16)], "G_ClRed", 32, cap=(False, False)); m.pieces and [m.egg((.24, 2.72, -.16), (.1, .1, .1), "G_PlRed", 10), m.sheet((.24, 2.72, -.16), (.6, .6, -.3), (0, 0, -1), .22, .10, "G_LeafBig"), m.sheet((.24, 2.72, -.16), (-.3, .8, -.3), (0, 0, -1), .20, .10, "G_LeafBig")]
add("Holiday/snowman", snowman)
@item("Holiday/reindeer")
def reindeer(m):
    f = "G_FurBrown"; k = 1.0; m.moulded([((0, 1.45, .08), (.66, .72, 1.45)), ((0, 1.50, -.45), (.60, .78, .6)), ((0, 1.92, -.72), (.36, .85, .40), (0, 28, 0)), ((0, 2.38, -.92), (.38, .40, .48)), ((0, 2.26, -1.20), (.24, .22, .40), (0, 12, 0))] + [((s * .20, .95, z), (.24, .80, .28)) for s in (-1, 1) for z in (-.45, .58)] + [((s * .20, .42, z + .03), (.14, .75, .16)) for s in (-1, 1) for z in (-.45, .58)] + [((s * .30, 2.50, -.80), (.30, .12, .16), (0, 0, s * 18)) for s in (-1, 1)], f, .04, 3600, 5)
    m.moulded([((0, 1.70, -.86), (.34, .62, .22), (0, 22, 0)), ((0, 1.62, .84), (.20, .26, .22))], "G_FurCream", .035, 400, 3); [m.lathe((s * .20, 0, z), [(.11, 0), (.10, .06), (.07, .18)], "G_Matt", 12) for s in (-1, 1) for z in (-.45, .60)]; m.egg((0, 2.27, -1.40), (.17, .15, .14), "G_PlRed", 14); m.eyes((0, 2.44, -1.06), .30, .045, (0, .1, -1))
    for s in (-1, 1): m.tube([(s * .10, 2.52, -.86), (s * .24, 2.85, -.78), (s * .46, 3.12, -.72), (s * .44, 3.42, -.76)], [.045, .038, .03, .012], "G_Bark", 8, 4); [m.tube([a, b], [.028, .010], "G_Bark", 6, 2) for a, b in (((s * .24, 2.85, -.78), (s * .20, 3.12, -.92)), ((s * .40, 3.05, -.74), (s * .66, 3.22, -.74)), ((s * .45, 3.2, -.73), (s * .32, 3.40, -.70)))]
    m.torus((0, 1.98, -.70), .26, .045, "G_LeatherRed", "y", 24, 7); m.egg((0, 1.86, -.98), (.13, .14, .13), "G_Gold", 12); m.soft((0, 1.80, .10), (.70, .10, .70), "G_ClRed", .05, 3); [m.soft((s * .345, 1.60, .10), (.06, .44, .70), "G_ClRed", .03, 2, (0, 0, s * 6)) for s in (-1, 1)]
@item("Holiday/sled")
def sled(m):
    for s in (-1, 1): m.tube([(s * .42, .05, 1.0), (s * .42, .05, -.6), (s * .42, .20, -.98), (s * .42, .55, -1.10), (s * .42, .70, -.92)], .045, "G_PlRed", 10, 5); [m.rod((s * .42, .05, z), (s * .36, .44, z), .032, "G_PlRed") for z in (-.55, .1, .75)]
    [m.box(((i - 2) * .20, .47, .08), (.17, .05, 1.75), "G_Pine", .02) for i in range(5)]; [m.box((0, .43, z), (.95, .05, .12), "G_Timber", .015) for z in (-.55, .1, .75)]; m.tube([(-.42, .68, -.94), (0, .60, -1.35), (.42, .68, -.94)], .018, "G_Rope", 6, 5); n = len(m.pieces); m.soft((0, .74, .35), (.75, .50, .62), "G_FoilSilver", .03, 2); m.box((0, .74, .35), (.77, .52, .12), "G_ClGreen", .01); m.box((0, .74, .35), (.12, .52, .64), "G_ClGreen", .01); m.bow((0, 1.02, .35), .5, "G_ClGreen", (0, .4, -1))
def cane(mat):
    def f(m):
        P = curve([(0, 0, 0), (0, 1.0, 0), (0, 1.95, 0), (.12, 2.38, 0), (.45, 2.58, 0), (.80, 2.40, 0), (.92, 2.05, 0)], 9); n, sg = len(P), 20; d = np.gradient(P, axis=0); rings = []
        for i in range(n): t = d[i] / np.linalg.norm(d[i]); a = V3(0, 0, 1); b = np.cross(t, a); rings.append([P[i] + (a * cos(g) + b * sin(g)) * .17 * (1 if 0 < i < n - 1 else .75) for g in np.linspace(0, TAU, sg, endpoint=False)])
        s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; V = np.vstack(rings); N = V - np.repeat(P, sg, axis=0); N /= np.linalg.norm(N, axis=1, keepdims=True)
        for mt, pick in ((mat, 0), ("G_GlazeWhite", 1)): F = [[i * sg + k, i * sg + (k + 1) % sg, (i + 1) * sg + (k + 1) % sg, (i + 1) * sg + k][::-1] for i in range(n - 1) for k in range(sg) if (int(math.floor(s[i] / .42 + k / sg)) % 2) == pick]; F = [f if np.dot(np.cross(V[f[1]] - V[f[0]], V[f[2]] - V[f[0]]), N[f[0]]) > 0 else f[::-1] for f in F]; m.add(V, F, [np.array([(q % sg / sg, s[q // sg]) for q in f]) for f in F], mt, 180, False, normals=N)
        [m.egg(P[e], (.30, .12, .30) if e == 0 else (.30, .14, .30), mat, 14) for e in (0, -1)]; m.bow((0, 1.55, -.18), .75, "G_ClGreen" if "Red" in mat else "G_ClRed", (0, 0, -1)); m.rock((0, .04, 0), (1.0, .24, .9), "G_Snow", .08, 3, 2, smooth=180)
    return f
add("Holiday/candy-cane-red", cane("G_CandyRed")); add("Holiday/candy-cane-green", cane("G_CandyGreen"))
def ginger(skirt):
    def f(m):
        def outline(k): return [(x * k, 1.30 + (y - 1.30) * k) for x, y in curve([(0, 2.62), (.42, 2.45), (.52, 2.05), (.34, 1.70), (.60, 1.62), (1.02, 1.72), (1.16, 1.50), (1.02, 1.28), (.56, 1.18), (.55 + .25 * skirt, .70 + .02 * skirt), (.60, .16), (.36, .0), (.14, .14), (0, .56), (-.14, .14), (-.36, 0), (-.60, .16), (-.55 - .25 * skirt, .70 + .02 * skirt), (-.56, 1.18), (-1.02, 1.28), (-1.16, 1.50), (-1.02, 1.72), (-.60, 1.62), (-.34, 1.70), (-.52, 2.05), (-.42, 2.45), (0, 2.62)], 4)[:-1]]
        m.plate(outline(1), "G_Ginger", .30, bevel=.05); S = outline(.90); m.loop([(x, y, -.155) for x, y in S], .030, "G_IcingWhite", 7); [m.egg((s * .17, 2.22, -.16), (.11, .13, .08), "G_Matt", 12) for s in (-1, 1)]; m.tube([(-.20, 1.98, -.16), (0, 1.88, -.16), (.20, 1.98, -.16)], .028, "G_IcingWhite", 7, 4); [m.egg((s * .32, 2.06, -.16), (.12, .10, .05), "G_IcingPink", 12) for s in (-1, 1)]; [m.dome((0, y, -.15), .001, .001, "G_CandyRed") for y in ()]; [m.egg((0, y, -.17), (.15, .15, .10), c, 14) for y, c in ((1.45, "G_CandyRed"), (1.18, "G_CandyGreen"), (.92, "G_CandyRed"))]
        if skirt: m.tube([(x, .62 + .05 * sin(x * 14), -.17) for x in np.linspace(-.62, .62, 18)], .03, "G_IcingPink", 7, 2); m.bow((.02, 2.58, -.12), .55, "G_ClPink", (0, .2, -1), False)
        else: m.bow((0, 1.68, -.17), .50, "G_ClRed", (0, 0, -1), False)
    return f
add("Holiday/gingerbread-man", ginger(0)); add("Holiday/gingerbread-woman", ginger(1))
@item("Holiday/nutcracker")
def nutcracker(m):
    m.cyl((0, 0, 0), .55, .52, .18, "G_OakDark", 32, .03)
    for s in (-1, 1): m.lathe((s * .20, .18, 0), [(.17, 0), (.18, .12), (.15, .18), (.15, .72), (.17, .80), (.15, .86), (.15, 1.10)], "G_PlBlack", 18); m.soft((s * .20, .25, -.14), (.26, .16, .36), "G_PlBlack", .07, 3); m.lathe((s * .20, 1.02, 0), [(.16, 0), (.16, .28)], "G_PlWhite", 18); m.lathe((s * .50, 1.62, 0), [(.10, 0), (.12, .45), (.14, .72), (.10, .80), (.01, .82)], "G_PlRed", 16); m.lathe((s * .50, 1.56, 0), [(.12, 0), (.13, .12)], "G_Gold", 16); m.egg((s * .50, 1.52, -.02), (.18, .20, .18), "G_GlazeSkin", 12); m.lathe((s * .40, 2.40, 0), [(.20, 0), (.20, .05), (.12, .09), (.01, .10)], "G_Gold", 18); [m.rod((s * .40 + cos(a) * .17, 2.40, sin(a) * .17), (s * .40 + cos(a) * .19, 2.27, sin(a) * .19), .016, "G_Gold", 5) for a in np.linspace(0, TAU, 11)[:-1]]
    m.lathe((0, 1.28, 0), [(.40, 0), (.42, .06), (.35, .30), (.38, .85), (.36, 1.10), (.20, 1.18)], "G_PlRed", 28); m.lathe((0, 1.55, 0), [(.37, 0), (.385, .02), (.385, .12), (.37, .14)], "G_PlBlack", 28, cap=(False, False)); m.box((0, 1.62, -.37), (.17, .15, .04), "G_Gold", .02); [m.egg((s * .13, y, -.345), (.075,) * 3, "G_Gold", 10) for s in (-1, 1) for y in (1.88, 2.06, 2.24)]; m.box((0, 2.05, -.33), (.05, .5, .06), "G_Gold", .01)
    m.lathe((0, 2.46, 0), [(.26, 0), (.31, .10), (.33, .36), (.30, .55)], "G_GlazeSkin", 28); m.box((0, 2.56, -.27), (.26, .13, .10), "G_PlWhite", .03); m.box((0, 2.63, -.30), (.24, .02, .08), "G_Matt", .003); [m.box(((i - 1.5) * .06, 2.665, -.315), (.05, .055, .03), "G_Tooth", .008) for i in range(4)]; [m.tube([(s * .02, 2.74, -.33), (s * .14, 2.71, -.34), (s * .25, 2.78, -.27)], [.035, .035, .008], "G_FurDark", 7, 4) for s in (-1, 1)]; m.egg((0, 2.80, -.35), (.085, .10, .09), "G_GlazeSkin", 12); m.eyes((0, 2.89, -.305), .23, .034, (0, 0, -1), True); [m.tube([(s * .07, 2.965, -.31), (s * .18, 2.975, -.29)], .015, "G_FurDark", 5, 2) for s in (-1, 1)]; m.moulded([((0, 2.50, -.27), (.32, .24, .14)), ((0, 2.36, -.30), (.20, .24, .10)), ((-.29, 2.75, .05), (.12, .5, .4)), ((.29, 2.75, .05), (.12, .5, .4)), ((0, 2.72, .24), (.5, .55, .2))], "G_FurWhite", .03, 700, 3)
    m.lathe((0, 3.00, 0), [(.36, 0), (.36, .03), (.33, .05), (.35, .52), (.30, .58), (.01, .60)], "G_PlBlack", 28); m.lathe((0, 3.05, 0), [(.342, 0), (.355, .02), (.355, .09), (.342, .11)], "G_Gold", 28, cap=(False, False)); m.star((0, 3.32, -.345), .13, "G_Gold", "z", .04); m.lathe((0, 3.6, 0), [(.05, -.02), (.07, .1), (.05, .28), (.01, .36)], "G_CandyRed", 12); m.box((0, 2.98, -.36), (.42, .03, .16), "G_PlBlack", .01, (0, 10, 0))
def gift(paper, ribbon, w, h, d, round_=False):
    def f(m):
        if round_: r = w / 2; m.lathe((0, 0, 0), [(r * .95, 0), (r * .96, h * .74)], paper, 44, cap=(True, False)); m.lathe((0, h * .70, 0), [(r, 0), (r, h * .26), (r * .97, h * .30), (.01, h * .30)], paper, 44, cap=(False, False)); [m.box((0, h * .5, 0) if False else (cos(a) * r * .965, h * .36, sin(a) * r * .965), (.03, h * .72, w * .12), ribbon, .008, (-math.degrees(a), 0, 0)) for a in np.linspace(0, TAU, 5)[:-1]]; [m.box((cos(a) * r * 1.003, h * .85, sin(a) * r * 1.003), (.03, h * .30, w * .12), ribbon, .008, (-math.degrees(a), 0, 0)) for a in np.linspace(0, TAU, 5)[:-1]]; [m.box((0, h + .006, 0), (w * 1.0, .02, w * .12) if e else (w * .12, .02, w * 1.0), ribbon, .006) for e in (0, 1)]
        else: m.soft((0, h * .41, 0), (w * .96, h * .82, d * .96), paper, .03, 2); m.soft((0, h * .88, 0), (w, h * .24, d), paper, .04, 2); rw = min(w, d) * .13; m.box((0, h * .5, 0), (rw, h * 1.012, d * 1.012), ribbon, .012); m.box((0, h * .5, 0), (w * 1.012, h * 1.008, rw), ribbon, .012)
        k = min(w, d); m.bow((0, h + .02, -.02), k * .62, ribbon, (0, .55, -1)); m.bow((0, h + .02, 0), k * .50, ribbon, (1, .7, 0), False); m.box((w * .22, h * .72, -d * .52), (k * .18, k * .12, .015), "G_Paper", .005, (0, 0, -14))
    return f
add("Holiday/present-a-round", gift("G_PlRed", "G_ClYellow", 1.4, 1.1, 1.4, True)); add("Holiday/present-b-round", gift("G_PlBlue", "G_ClWhite", 1.4, 1.1, 1.4, True)); add("Holiday/present-a-cube", gift("G_FoilRed" if "G_FoilRed" in SPEC else "G_CandyRed", "G_ClYellow", 1.2, 1.1, 1.2)); add("Holiday/present-b-cube", gift("G_CandyGreen", "G_ClRed", 1.2, 1.1, 1.2)); add("Holiday/present-a-rectangle", gift("G_PlBlue", "G_ClWhite", 2.0, 1.0, 1.2)); add("Holiday/present-b-rectangle", gift("G_FoilSilver", "G_ClRed", 2.0, 1.0, 1.2))
add("Holiday/snow-pile", lambda m: ([m.rock((x, h * .22, z), (w, h, d), "G_Snow", .08, 4, i, smooth=180) for i, (x, z, w, h, d) in enumerate(((0, 0, 2.6, 1.7, 2.0), (1.0, .3, 1.5, .9, 1.3), (-1.0, -.2, 1.4, 1.0, 1.2), (.2, -.8, 1.3, .7, 1.0)))], [p["v"].__setitem__((slice(None), 1), np.maximum(p["v"][:, 1], -.03)) for p in m.pieces]))
def parkbench(m, broken=False):
    for s in (-1, 1): m.tube([(s * .95, 0, -.42), (s * .95, .52, -.36), (s * .95, .80, -.40), (s * .95, .84, .16)], .042, "G_Iron", 9, 4); m.tube([(s * .95, 0, .30), (s * .95, .5, .22), (s * .95, 1.45, .48)], .045, "G_Iron", 9, 4); m.rod((s * .95, .50, -.36), (s * .95, .50, .22), .035, "G_Iron")
    for i in range(4):
        if broken and i == 1: m.box((-.45, .50, -.10), (.95, .045, .12), "G_OldBoards" if False else "G_TimberDark", .012, (0, 0, -14)); continue
        m.box((0, .55, -.33 + i * .16), (2.1, .045, .13), "G_TimberDark" if broken else "G_Timber", .015, tint=R(.88, 1))
    for i in range(3): m.box((.0 if not (broken and i == 2) else .1, .82 + i * .22, .31 + i * .065), (2.1, .15, .04), "G_TimberDark" if broken else "G_Timber", .015, (0, 15, 0 if not (broken and i == 2) else 9), tint=R(.88, 1))
add("Holiday/bench", lambda m: (parkbench(m), [m.rock((x, .62, -.1), (R(.6, .9), .16, .6), "G_Snow", .08, 3, smooth=180) for x in (-.6, 0, .6)], m.rock((0, 1.42, .47), (2.0, .16, .2), "G_Snow", .06, 3, 5, smooth=180))); add("Graveyard/bench-damaged", lambda m: parkbench(m, True))
def handlantern(m, snow=False, H=1.6):
    n = len(m.pieces); m.lathe((0, 0, 0), [(.46, 0), (.48, .06), (.40, .14), (.36, .20)], "G_Iron", 28); [m.rod((cos(a) * .36, .18, sin(a) * .36), (cos(a) * .33, 1.05, sin(a) * .33), .028, "G_Iron") for a in np.linspace(.4, TAU + .4, 7)[:-1]]; m.lathe((0, 1.02, 0), [(.44, 0), (.45, .05), (.30, .22), (.14, .34), (.12, .42), (.16, .46), (.05, .50)], "G_Iron", 28); m.candle((0, .20, 0), .13, .42); [m.torus((0, y, 0), .35, .018, "G_Iron", "y", 28, 5) for y in (.45, .75)]; m.torus((0, 1.62, 0), .15, .025, "G_Iron", "z", 22, 7); m.rock((.02, 1.24, 0), (.74, .16, .7), "G_Snow", .08, 3, 3, smooth=180) if snow else None
add("Holiday/lantern", lambda m: handlantern(m, True)); add("Graveyard/lantern-candle", handlantern)
def trainprop(car):
    def f(m):
        if car: put(m, traincar, (1.5, 1.0, 2.0), (0, .95, 0)); paint(m, 0, B_="G_PlGreen"); [put(m, block, (.5, .5, .5), (x, 1.70, z), (R(-20, 20), 0, 0)) for x, z in ((-.35, -.4), (.35, -.2), (0, .45))]; [p.__setitem__("m", "G_PlYellow") for p in m.pieces if p["m"].startswith("B_")]; Z = (-.62, .62)
        else: put(m, engine, (2.0, 1.1, 1.3), (0, 1.0, -.35), (90, 0, 0)); put(m, cab, (.9, 1.2, 1.4), (0, 1.35, .85), (90, 0, 0)); put(m, chimney, (.45, .7, .45), (0, 1.85, -.95)); paint(m, 0, B_="G_PlRed"); Z = (-.75, 0, .75)
        m.box((0, .45, 0), (1.05, .18, 2.3), "G_PlBlue", .04); [m.wheel((s * .62, .36, z), .36, .16, "x", "G_Matt", "G_PlYellow", 6, "G_PlYellow", 24, .2) for s in (-1, 1) for z in Z]
    return f
add("Holiday/train-locomotive", trainprop(False)); add("Holiday/train-wagon", trainprop(True))

# ---------------------------------------------------------------- graveyard
def mound(m, L=1.0): m.rock((0, .02, -.55 * L), (1.0, .28, 1.3 * L), "G_Soil", .10, 3, 4, smooth=180); blades(m, 26, .75, .28)
def grave(kind):
    def f(m):
        S = {"round": [(-.5, 0), (.5, 0), (.5, .95)] + [(cos(a) * .5, .95 + sin(a) * .5) for a in np.linspace(.15, pi - .15, 12)] + [(-.5, .95)], "decor": [(-.55, 0), (.55, 0), (.55, .9), (.42, 1.0), (.42, 1.2)] + [(cos(a) * .3, 1.28 + sin(a) * .32) for a in np.linspace(0, pi, 10)] + [(-.42, 1.2), (-.42, 1.0), (-.55, .9)], "broken": [(-.5, 0), (.5, 0), (.5, .62), (.32, .74), (.20, .66), (.02, .90), (-.15, .84), (-.30, 1.05), (-.5, 1.0)]}[kind]
        n = len(m.pieces); m.plate(S, "G_Stone", .24, bevel=.04); m.pieces[-1]["s"] = 30; top = 1.45 if kind != "broken" else .9; [m.box((x, y, -.125), (w_, .035, .02), "G_Matt", .003, tint=.9) for y, w_, x in ((.78 if kind == "broken" else 1.0, 0.001, 0),)]
        if kind != "broken":
            for x, S2 in ((-.20, [((0, 0), (0, .24)), ((0, .24), (.10, .20)), ((.10, .20), (.10, .14)), ((.10, .14), (0, .11)), ((.03, .11), (.11, 0))]), (0, [((0, 0), (0, .24))]), (.13, [((0, 0), (0, .24)), ((0, .24), (.10, .20)), ((.10, .20), (.10, .14)), ((.10, .14), (0, .11))])): [m.rod((x + a[0], .92 + a[1], -.128), (x + b[0], .92 + b[1], -.128), .016, "G_Coal", 5) for a, b in S2]
        [m.box((0, y, -.124), (.56 - i * .1, .025, .015), "G_Coal", .003) for i, y in enumerate((.70, .58, .46) if kind != "broken" else (.5, .38))]; m.move(n, (0, -4, R(-5, 5))); m.soft((0, .07, 0), (1.25, .18, .46), "G_Stone", .05, 3); m.rock((.34, .2, -.10), (.5, .36, .24), "G_Moss", .13, 3, 6, smooth=180); mound(m)
        if kind == "broken": put(m, stone, (.55, .22, .42), (.55, .10, -.45), (30, 0, 0), mat="G_Stone", detail=3, flat=False)
        if kind == "decor": m.torus((0, 1.28, -.12), .17, .03, "G_Stone", "z", 20, 6)
    return f
add("Graveyard/gravestone-round", grave("round")); add("Graveyard/gravestone-decorative", grave("decor")); add("Graveyard/gravestone-broken", grave("broken"))
@item("Graveyard/gravestone-cross")
def gravecross(m): m.soft((0, 1.10, 0), (.26, 1.8, .24), "G_Stone", .04, 3); m.soft((0, 1.45, 0), (1.05, .26, .24), "G_Stone", .04, 3); m.torus((0, 1.45, 0), .34, .06, "G_Stone", "z", 28, 7); m.soft((0, .15, 0), (.85, .30, .55), "G_Stone", .05, 3); m.soft((0, .36, 0), (.6, .16, .42), "G_Stone", .04, 3); m.rock((-.2, .42, -.1), (.4, .2, .3), "G_Moss", .12, 3, 2, smooth=180); GAR["ivy"](m, [((R(-.13, .13), y, -.12), (R(-1, 1), .1, -1)) for y in np.linspace(.4, 1.5, 12)], .30); mound(m)
@item("Graveyard/cross-wood")
def woodcross(m): m.box((0, .95, 0), (.20, 1.95, .13), "G_TimberDark", .025, (0, 0, 4)); m.box((-.03, 1.42, -.06), (1.05, .20, .10), "G_TimberDark", .025, (0, 0, -6)); [m.tube([(-.16, 1.30, -.14), (.12, 1.54, -.14)] if s > 0 else [(.12, 1.30, -.14), (-.16, 1.54, -.14)], .03, "G_Rope", 7, 2) for s in (-1, 1)]; mound(m, .9); [m.rock((R(-.4, .4), .06, R(-.3, .2)), (.24, .18, .2), "G_Rock", .14, 2) for _ in range(6)]
def jack(tall):
    def f(m):
        w, h = (1.2, 1.35) if tall else (1.45, 1.15); n = put(m, pumpkin, (w, h, w), (0, h / 2, 0), (180, 0, 0)); m.tube([(0, h * .92, 0), (.03, h * 1.08, 0), (.14, h * 1.2, .04)], [.11, .07, .08], "G_Stalk", 9, 4); m.tube([(0, h * .97, 0), (.3, h * 1.08, .1), (.5, h * .85, .2), (.75, h * .4, .3), (.95, .05, .2)], [.03, .015], "G_Stalk", 6, 5); [m.sheet(p, d, (0, 1, 0), .5, .45, "G_LeafBig", -.8, .3, None, 5, 6) for p, d in (((.3, h * 1.05, .1), (1, .3, -.6)), ((.85, .12, .28), (.8, .2, .8)))]
    return f
add("Graveyard/pumpkin-carved", jack(False)); add("Graveyard/pumpkin-tall-carved", jack(True))
add("Food/pumpkin", lambda m: (put(m, pumpkin, (1.6, 1.2, 1.6), (0, .6, 0), face=False), m.tube([(0, 1.1, 0), (.03, 1.28, 0), (.15, 1.4, .04)], [.13, .08, .09], "G_Stalk", 9, 4), [m.sheet((0, 1.12, 0), (cos(a), .15, sin(a)), (0, 1, 0), .55, .45, "G_LeafBig", -.9, .3, None, 5, 6) for a in (.5, 3)]))
add("Graveyard/candle", lambda m: (m.lathe((0, 0, 0), [(.32, 0), (.36, .05), (.33, .08), (.16, .08)], "G_Brass", 28), m.torus((.38, .10, 0), .09, .02, "G_Brass", "z", 16, 6), m.candle((0, .07, 0), .15, .62)))
add("Graveyard/candle-multiple", lambda m: (m.lathe((0, 0, 0), [(.5, 0), (.48, .04), (.2, .07), (.01, .07)], "G_GlazeWhite", 26, lambda a, y: 1 + .10 * sin(a * 4) + .06 * sin(a * 7)), [m.candle((x, .04, z), r, h) for x, z, r, h in ((0, .1, .15, .95), (-.26, -.05, .12, .55), (.25, -.08, .13, .70), (.02, -.28, .10, .34))]))
add("Graveyard/urn-round", lambda m: (m.lathe((0, 0, 0), [(.34, 0), (.36, .06), (.22, .16), (.20, .24), (.46, .50), (.58, .82), (.52, 1.10), (.34, 1.26), (.33, 1.34), (.46, 1.40), (.45, 1.45), (.30, 1.45), (.28, 1.30)], "G_Stone", 36), m.lathe((0, 1.44, 0), [(.40, 0), (.36, .07), (.12, .17), (.10, .22), (.14, .29), (.01, .36)], "G_Stone", 28), [m.torus((0, y, 0), r, .025, "G_Stone", "y", 32, 6) for y, r in ((.60, .51), (1.02, .555))], [m.tube([(s * .50, 1.08, 0), (s * .74, 1.02, 0), (s * .70, .72, 0), (s * .54, .66, 0)], .05, "G_Stone", 8, 5) for s in (-1, 1)], m.rock((.2, .5, -.38), (.3, .4, .12), "G_Moss", .12, 2, 3, smooth=180)))
@item("Graveyard/coffin-old")
def oldcoffin(m): put(m, coffin, (1.3, .75, 2.7), (0, .38, 0)); paint(m, 0, B_="G_TimberDark"); n = len(m.pieces); put(m, coffinlid, (1.34, .10, 2.75), (0, 0, 0)); paint(m, n, B_="G_TimberDark"); put(m, coffincross, (.28, .04, 1.2), (0, .06, -.2)); m.move(n, (9, 0, -9), (.30, .86, .05)); m.box((-.2, .73, 0), (.7, .02, 2.2), "G_Matt", .003)
@item("Graveyard/character-ghost")
def ghostprop(m):
    pr = [(.02, 2.30), (.26, 2.25), (.46, 2.05), (.56, 1.75), (.58, 1.35), (.62, .9), (.72, .45), (.80, .12)]; m.lathe((0, 0, 0), [(r, y) for r, y in pr[::-1]], "G_ClWhite", 60, lambda a, y: 1 + (.10 * sin(a * 9) + .04 * sin(a * 5 + 1)) * max(0, 1 - y / 1.7), cap=(False, False), smooth=180); m.lathe((0, 0, 0), [(.78, .13), (.55, .6), (.01, .8)], "G_ClWhite", 60, lambda a, y: 1 + .13 * sin(a * 9) * max(0, 1 - y / 1.2), cap=(False, False), smooth=180, tint=.55); [m.moulded([((s * .56, 1.42, -.12), (.42, .36, .36), (0, 0, s * 24)), ((s * .78, 1.52, -.24), (.30, .26, .28))], "G_ClWhite", .04, 360, 4) for s in (-1, 1)]; [m.egg((s * .19, 1.78, -.475), (.17, .26, .10), "G_Matt", 16) for s in (-1, 1)]; [m.egg((s * .19 - .03, 1.84, -.525), (.05, .06, .02), "G_EyeWhite", 8) for s in (-1, 1)]; m.egg((0, 1.46, -.545), (.17, .22, .08), "G_Matt", 14); [m.egg((s * .32, 1.58, -.485), (.13, .08, .04), "G_PlPink", 10, (s * 26, 0, 0)) for s in (-1, 1)]
def skel(m, k=1.0, hat=None):
    """A friendly skeleton, 2.3 m tall, facing -z."""
    b = "G_Bone"; n = len(m.pieces); m.moulded([((0, 1.98, .02), (.50, .48, .50)), ((0, 1.76, -.10), (.34, .24, .32)), ((0, 1.86, -.20), (.36, .12, .16))], b, .022, 1500, 4); [m.egg((s * .115, 1.95, -.225), (.15, .17, .09), "G_Matt", 14) for s in (-1, 1)]; [m.egg((s * .115, 1.95, -.262), (.05, .05, .03), "G_GlowWarm", 8) for s in (-1, 1)]; m.plate([(-.035, 1.80), (.035, 1.80), (0, 1.87)], "G_Matt", .04, (0, 0, -.265)); [m.box((x, 1.715, -.258), (.035, .05, .03), "G_Tooth", .008) for x in np.linspace(-.10, .10, 6)]; m.box((0, 1.69, -.245), (.24, .01, .04), "G_Matt", .002)
    [m.egg((0, y, .05), (.10, .07, .10), b, 10) for y in np.arange(.92, 1.66, .085)]; [m.tube([(0, y, .06), (s * .20 * w, y - .01, .04), (s * .25 * w, y - .05, -.08), (s * .10 * w, y - .10, -.17), (0, y - .10, -.18)], .024, b, 7, 4) for s in (-1, 1) for y, w in ((1.52, .8), (1.42, 1.0), (1.32, 1.05), (1.22, .92))]; m.box((0, 1.33, -.18), (.05, .36, .03), b, .012); m.moulded([((-.12, .88, 0), (.22, .22, .20)), ((.12, .88, 0), (.22, .22, .20)), ((0, .82, 0), (.16, .12, .16))], b, .02, 400, 3)
    for s in (-1, 1):
        m.rod((0, 1.60, -.02), (s * .30, 1.60, -.02), .022, b)
        for a, c in (((s * .30, 1.58, 0), (s * .40, 1.22, .02)), ((s * .40, 1.22, .02), (s * .42, .90, -.16)), ((s * .13, .80, 0), (s * .15, .44, -.03)), ((s * .15, .44, -.03), (s * .15, .08, .02))): m.rod(a, c, .028, b, 8); [m.egg(q, (.085, .075, .085), b, 8) for q in (a, c)]
        [m.rod((s * (.40 + i * .018), .88, -.17), (s * (.40 + i * .03), .76, -.20), .011, b, 5) for i in range(-1, 3)]; m.soft((s * .15, .04, -.07), (.12, .07, .26), b, .03, 3)
    m.move(n, k=k)
add("Graveyard/character-skeleton", skel)
@item("Graveyard/fire-basket")
def firebasket(m): [m.tube([(cos(a) * .55, 0, sin(a) * .55), (cos(a) * .18, .55, sin(a) * .18), (cos(a) * .22, .95, sin(a) * .22), (cos(a) * .55, 1.45, sin(a) * .55), (cos(a) * .62, 1.55, sin(a) * .62)], .032, "G_Iron", 7, 4) for a in np.linspace(0, TAU, 9)[:-1]]; [m.torus((0, y, 0), r, .03, "G_Iron", "y", 28, 6) for y, r in ((.55, .19), (1.12, .33), (1.42, .53))]; [m.rock((cos(a) * r, 1.12 + .05 * (i % 3), sin(a) * r), (.24, .20, .22), "G_Coal", .2, 2) for i, (a, r) in enumerate([(i * 2.4, .06 * i ** .9) for i in range(9)])]; [m.flame((cos(a) * r, 1.18, sin(a) * r), h) for a, r, h in ((0, 0, .85), (1, .18, .6), (3, .2, .65), (5, .19, .5))]
@item("Nature/statue_head")
def statuehead(m): m.moulded([((0, 1.35, 0), (1.05, 1.55, 1.0)), ((0, 1.55, -.30), (.95, .32, .60)), ((0, 1.18, -.52), (.24, .55, .32), (0, -8, 0)), ((0, .68, -.36), (.62, .40, .40)), ((0, .86, -.48), (.50, .13, .22)), ((0, .74, -.47), (.44, .11, .20)), ((-.55, 1.25, .05), (.16, .55, .28)), ((.55, 1.25, .05), (.16, .55, .28)), ((0, .30, .05), (.75, .70, .72)), ((-.30, 1.10, -.38), (.26, .30, .26)), ((.30, 1.10, -.38), (.26, .30, .26))], "G_Stone", .055, 2600, 3); m.soft((0, .10, 0), (1.45, .24, 1.25), "G_Stone", .05, 3); m.rock((.2, 2.08, .05), (.7, .16, .6), "G_Moss", .1, 3, 1, smooth=180); GAR["ivy"](m, [((.46 + R(-.1, .1), y, -.25 + R(-.15, .3)), (1, .1, -.4)) for y in np.linspace(.2, 1.8, 16)], .34)
