"""
Every model in The Garden (Robyn Robin): detailed, textured and built to the exact sizes and positions in
GardenLevel.cs. The building blocks are in garden_kit.py; the textures and materials come from garden_textures.py.

World-placed models (oak, shed, pond...) are made in the game's own coordinates and lined up using bounds.txt. Unit
models (crate, plank, leaf lift, mushroom, tap handle) fill the shape they're attached to. The rest (trees, bushes,
flowers, animals, houses) stand on the ground at the origin and are placed by Scenery.cs and GardenDress.cs.

Run:  blender -b --factory-startup -P garden_level.py -- <Resources/FreeAssets> <pictures_dir> [model names or "all"] [nopics]
"""
import sys, os
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from garden_kit import *

args = sys.argv[sys.argv.index("--") + 1:]; FREE, PICS = args[0], args[1]; ONLY = [a for a in args[2:] if a not in ("all", "nopics", "nobounds")]
OUT = os.path.join(FREE, "Models", "Custom", "Garden"); os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True); read_materials(FREE)
R = random.uniform
COLOURS = ["G_Pink", "G_Yellow", "G_Lilac", "G_PetalWhite", "G_Orange", "G_Blue"]      # the same order as FlowerColors in GardenLevel.cs
WORLD, UNIT, PROPS = {}, {}, {}
def world(f): WORLD[f.__name__] = f; return f
def prop(f): PROPS[f.__name__] = f; return f
def unit(*size): return lambda f: UNIT.setdefault(f.__name__, (f, size)) and f

# ---------------------------------------------------------------- plants
def daisy(m, at, h, col, k=1.0):
    x, y, z = at; lean = V3(R(-.06, .06), 0, R(-.06, .06)) * h / .45; top = V3(x, y + h, z) + lean
    m.tube([(x, y, z), V3(x, y + h * .5, z) + lean * .3, top], [.014 * k, .010 * k], "G_Stalk", 5, 3, (False, False), wind=.5)
    for ring, (n, L, up, dy) in enumerate(((13, .145, .18, 0), (10, .115, .42, .008))):
        for i in range(n):
            a = (i + ring * .5) / n * math.tau + R(-.06, .06); d = V3(math.cos(a), up, math.sin(a)); m.sheet(top + V3(math.cos(a), 0, math.sin(a)) * .025 * k + V3(0, dy, 0), d, (0, 1, 0), L * k * R(.92, 1.05), .052 * k, col, -.55, .25, lambda t: math.sin(math.pi * min(1, .14 + t * .78)) ** .55, 3, 6, (.5, .5))
    m.ball(top + V3(0, .012, 0), (.082 * k, .045 * k, .082 * k), "G_Yellow", 8); m.pieces[-1]["w"][:] = .5
    for s in (0, 1):
        a = R(0, math.tau); m.sheet((x, y + h * R(.08, .3), z), (math.cos(a), .9, math.sin(a)), (0, 1, 0), h * .42, .055 * k, "G_Leaf", -1.0, .3, None, 3, 4, (0, .3))

def poppy(m, at, h, col, k=1.0):
    x, y, z = at; lean = V3(R(-.08, .08), 0, R(-.08, .08)) * h / .45; top = V3(x, y + h, z) + lean
    m.tube([(x, y, z), V3(x, y + h * .6, z) + lean * 1.3, top], [.012 * k, .010 * k], "G_Stalk", 5, 3, (False, False), wind=.6)
    for ring in (0, 1):
        for i in range(3):
            a = (i + ring * .5) / 3 * math.tau + R(-.1, .1); m.sheet(top, (math.cos(a), .55 - ring * .2, math.sin(a)), (0, 1, 0), .15 * k * (1.05 - ring * .08), .20 * k, col, .75, .5, lambda t: math.sin(math.pi * min(1, .15 + t * .72)) ** .55, 8, 8, (.6, .6))
    m.ball(top + V3(0, .03 * k, 0), (.05 * k, .05 * k, .05 * k), "G_Leaf", 12); m.pieces[-1]["w"][:] = .6
    for i in range(9):
        a = i / 9 * math.tau; m.sheet(top + V3(0, .02, 0), (math.cos(a) * .7, 1, math.sin(a) * .7), (0, 1, 0), .06 * k, .012 * k, "G_Yellow", 0, 0, lambda t: .4 + t, 2, 2, (.6, .6))
    for s in range(3):
        a = R(0, math.tau); m.sheet((x, y, z), (math.cos(a), 1.3, math.sin(a)), (0, 1, 0), h * .5, .07 * k, "G_Leaf", -.9, .3, None, 3, 4, (0, .3))

def tulip(m, at, h, col, k=1.0):
    x, y, z = at; top = V3(x + R(-.02, .02), y + h * .82, z + R(-.02, .02)); m.tube([(x, y, z), top], [.016 * k, .013 * k], "G_Stalk", 6, 3, (False, False), wind=.5)
    for ring in (0, 1):
        for i in range(3):
            a = (i + ring * .5) / 3 * math.tau; m.sheet(top + V3(math.cos(a), 0, math.sin(a)) * .012, (math.cos(a) * (1.1 - ring * .2), .75, math.sin(a) * (1.1 - ring * .2)), (0, 1, 0), .17 * k, .13 * k, col, 1.15, .75, lambda t: math.sin(math.pi * min(1, .18 + t * .80)) ** .6, 6, 8, (.5, .5))
    for i in range(3):
        a = i / 3 * math.tau + R(-.4, .4); m.sheet((x, y, z), (math.cos(a) * .35, 1, math.sin(a) * .35), (0, 1, 0), h * R(.6, .8), .075 * k, "G_Leaf", -.6, .6, None, 3, 5, (0, .35))
FLOWERS = [daisy, poppy, tulip]
def bloom(m, at, h, i, k=1.0): FLOWERS[i % 3](m, at, h, COLOURS[i % 6], k)

def rose(m, c, out, k=1.0, col="G_Rose"):
    out = V3(*out) / np.linalg.norm(out); a, b = frame(out)
    for ring, (n, L, W, open_) in enumerate(((5, .12, .13, .95), (4, .095, .10, .55), (3, .075, .08, .2))):
        for i in range(n):
            g = (i + ring * .4) / n * math.tau; s = a * math.cos(g) + b * math.sin(g); m.sheet(V3(*c) + s * .012 * k, s * open_ + out, out, L * k, W * k, col, .5, .7, lambda t: math.sin(math.pi * min(1, .2 + t * .68)) ** .5, 3, 4, (.2, .2), 1 - ring * .14)

def lettuce(m, c, k=1.0):
    for ring, (n, L, up) in enumerate(((8, .22, .35), (7, .17, .9), (5, .12, 1.8))):
        for i in range(n): a = (i + ring * .5) / n * math.tau; m.sheet(c, (math.cos(a), up, math.sin(a)), (0, 1, 0), L * k, .17 * k, "G_Leaf", .55, .5, lambda t: min(1, .35 + t) * (1 - max(0, t - .8) * 1.3), 4, 4, (0, .1), .75 + ring * .12)

def ivy(m, spots, size=.6, mat="G_IvySpray", wind=.15):
    for c, n in spots: m.card(V3(*c) + V3(*n) * R(.02, .07), size * R(.75, 1.2), V3(*n) + V3(R(-.35, .35), R(-.25, .35), R(-.35, .35)), mat, n, wind=wind, tint=R(.8, 1))

def canopy(m, balls, mat, core, size, density, low=-9.0, wind=.8):
    """Round masses of leaves: a dark leafy core in each with sprays all over the outside, lighter at the top."""
    ys = [c[1] for c, _ in balls]; lo, hi = min(ys) - max(d for _, d in balls) / 2, max(c[1] + d / 2 for c, d in balls)
    for (c, d) in balls:
        c = V3(*c); m.rock(c, (d * .76, d * .70, d * .76), core, .12, 2, smooth=180, tint=.75); n = int(density * d * d)
        for i in range(n):
            yy = 1 - (i + .5) / n * 2; a = i * 2.39996 + R(-.2, .2); r = math.sqrt(1 - yy * yy); u = V3(math.cos(a) * r, yy, math.sin(a) * r); p = c + u * d * R(.40, .49)
            if p[1] < low or any(np.linalg.norm(p - V3(*c2)) < d2 * .40 for c2, d2 in balls if c2 is not c and tuple(c2) != tuple(c)): continue
            up = (p[1] - lo) / (hi - lo); m.card(p, size * R(.8, 1.2), u + V3(R(-.6, .6), R(-.4, .6), R(-.6, .6)), mat, u + V3(0, .25, 0), wind=wind * (.5 + up * .5), tint=.55 + .45 * up * R(.85, 1))

def hedge(m, c, s, size=.62, density=6.0):
    """A clipped hedge: flat on top where you walk, leafy all round."""
    c, s = V3(*c), V3(*s); m.box(c - V3(0, .01, 0), s - V3(.10, .02, .10), "G_HedgeLeaves", .10, smooth=60); top = c[1] + s[1] / 2
    for ax, sg in ((0, -1), (0, 1), (2, -1), (2, 1)):
        o = 2 if ax == 0 else 0; n = np.zeros(3); n[ax] = sg; k = int(s[o] * s[1] * density)
        for i in range(k):
            p = c.copy(); p[ax] += sg * (s[ax] / 2 - .02); p[o] += R(-.5, .5) * (s[o] - .1); p[1] += R(-.5, .5) * (s[1] - .25) - .06; up = (p[1] - c[1]) / s[1] + .5
            m.card(p, size * R(.75, 1.15), n + V3(R(-.45, .45), R(-.3, .5), R(-.45, .45)), "G_HedgeSpray", n + V3(0, .35, 0), wind=.25, tint=.60 + .40 * up)
    for i in range(int(s[0] * s[2] * density * .75)):              # the top stays flat
        m.card((c[0] + R(-.5, .5) * (s[0] - .15), top - .012 + R(0, .045), c[2] + R(-.5, .5) * (s[2] - .15)), size * R(.7, 1), (R(-.16, .16), 1, R(-.16, .16)), "G_HedgeSpray", (0, 1, 0), wind=.1, tint=1, dome=.05)

# ---------------------------------------------------------------- the Old Oak: trunk (14, 0, 22) r 1.2, h 12; five branch platforms
def bark_trunk(m, c, radius, h, mat="G_Bark", seg=40, rows=44, flare=.55, roots=6, lean=(0, 0), top=.86, repeat=3, tip=None):
    ph = R(0, 6); rings = []
    for j in range(rows + 1):
        y = h * (j / rows) ** 1.25; t = y / h; fl = math.exp(-y / (radius * .75)) * flare; ring = []; base = radius * (1 - (1 - top) * t) * 1.02
        for i in range(seg):
            a = i / seg * math.tau; but = (.5 + .5 * math.cos(roots * a + ph + .6 * math.sin(2 * a))) ** 1.5
            r = base * (1 + fl * (.25 + 1.1 * but)) * (1 + .035 * math.sin(9 * a + y * .5 + ph) + .05 * noise.noise(Vector((math.cos(a) * 1.4, y * .45, math.sin(a) * 1.4 + ph))))
            ring.append((c[0] + math.cos(a) * r + lean[0] * t * t, c[1] + y - .08 * (j == 0), c[2] + math.sin(a) * r + lean[1] * t * t))
        rings.append(ring)
    m.loft(rings, mat, repeat=repeat, tile=radius * math.tau / repeat, cap=(False, True), smooth=70)

def half_log(m, c, s, long):
    """A split log: flat sawn top exactly where you land, bark underneath."""
    c, s = V3(*c), V3(*s); L, W, H = s[long], s[2 - long], s[1]; top = c[1] + H / 2; n = 12; rings = []; prof = [(math.cos(math.pi * k / n), -math.sin(math.pi * k / n)) for k in range(n + 1)]
    for j in range(9):
        t = j / 8 - .5; ring = []
        for k, (u, v) in enumerate(prof):
            w = 1 + .06 * noise.noise(Vector((t * 4, u * 2, c[1]))) if 0 < k < n else 1; p = c.copy(); p[long] += t * L; p[2 - long] += u * W / 2 * w; p[1] = top - .014 + v * H * 1.55 * w; ring.append(p)
        rings.append(ring)
    m.loft(rings, "G_Bark", repeat=1, tile=1.3, cap=(True, True), smooth=60, capm="G_Rings")
    size = [0, .07, 0]; size[long], size[2 - long] = L - .03, W - .10; m.box((c[0], top - .035, c[2]), size, "G_OldBoards", .015)

@world
def garden_oak():
    m = Model("garden_oak"); bark_trunk(m, (14, 0, 22), 1.2, 12.0, flare=.55)
    for i in range(7):                                             # roots running out into the grass
        a = i / 7 * math.tau + .25; d = V3(math.cos(a), 0, math.sin(a)); L = R(2.3, 3.0); s = V3(-d[2], 0, d[0]) * R(-.35, .35)
        m.tube([V3(14, .55, 22) + d * 1.1, V3(14, .20, 22) + d * 1.7, V3(14, .05, 22) + d * (L - .3) + s, V3(14, -.15, 22) + d * L + s * 1.5], [.36, .24, .13, .05], "G_Bark", 10, 4, (False, False), .15, repeat=1, tile=1.4)
    for bc, bs, long in (((14, 3.6, 20.2), (2.2, .3, 1.2), 0), ((16, 4.95, 22), (1.6, .3, 2.2), 2), ((14, 6.3, 24), (2.2, .3, 1.6), 0), ((12, 7.65, 22), (1.6, .3, 2.2), 2), ((14, 9, 20), (2.2, .3, 1.6), 0)):
        half_log(m, bc, bs, long); x, y, z = bc; out = V3(x - 14, 0, z - 22); out /= np.linalg.norm(out); side = V3(-out[2], 0, out[0])
        root = V3(14, y - 1.25, 22) + out * .9
        for g in (-.55, .55): m.tube([root, V3(x, y - .75, z) - out * .35 + side * g * .5, V3(x, y - .28, z) + out * .1 + side * g], [.30, .20, .13], "G_Bark", 10, 4, (False, True), .12, repeat=1, tile=1.4)
        tip = V3(x, y - .30, z) + out * (bs[2 - long] / 2 - .05); m.tube([V3(x, y - .3, z), tip, tip + out * .5 + V3(0, -.05, 0) + side * .15], [.11, .08, .03], "G_Bark", 7, 3, (False, True), repeat=1, tile=1)
        for k in range(5): p = tip + out * R(.15, .55) + side * R(-.45, .45) + V3(0, R(-.32, -.12), 0); m.card(p, R(.65, .9), out + V3(R(-.5, .5), R(.0, .8), R(-.5, .5)), "G_OakSpray", out + V3(0, .6, 0), wind=.6, tint=R(.75, .95))
    # A forked bough holds up the nest at (16.4, 9.9, 21).
    for a, b in (((15.4, 9.45, 21.35), (16.4, 9.80, 21.0)), ((15.5, 9.35, 21.5), (17.1, 9.80, 21.5)), ((15.4, 9.35, 21.2), (16.5, 9.80, 20.2))):
        m.tube([(14.7, 8.3, 21.7), a, b], [.34, .22, .12], "G_Bark", 10, 4, (False, True), .1, repeat=1, tile=1.4)
    for q in ((11.4, 14.6, 22), (17.2, 14.8, 22.6), (14, 14.6, 24.8), (13.8, 15, 19.2), (14.2, 16.6, 22)): m.tube([(14, 11.4, 22), V3(14, 12.9, 22) * .6 + V3(*q) * .4, q], [.85, .5, .16], "G_Bark", 12, 5, (False, False), .1, repeat=2, tile=1.6)
    canopy(m, [((14, 15.5, 22), 7.0), ((10.8, 14.5, 22), 5.0), ((17.6, 14.8, 22.5), 5.0), ((14, 14.3, 25.2), 5.0), ((14, 14.5, 18.6), 5.0)], "G_OakSpray", "G_TreeLeaves", 1.9, 5.0, 12.2)
    ivy(m, [((14 + math.cos(a) * r, y, 22 + math.sin(a) * r), (math.cos(a), .1, math.sin(a))) for a, y, r in [(R(2.6, 4.2), yy, 1.30 + .45 * math.exp(-yy / .9)) for yy in np.linspace(.3, 3.0, 26)]], .75)
    for a, y in ((5.4, .35), (.2, .3), (1.9, .4)): m.rock((14 + math.cos(a) * 1.75, y - .1, 22 + math.sin(a) * 1.75), (.8, .35, .7), "G_Moss", .12, 2, smooth=180)
    return m

# ---------------------------------------------------------------- the shed: 11..17 x 0..3 x 5.5..10.5, flat top at 3.3, and the pots
def pot(m, c, h, r=.6, plant=True):
    """A thrown clay pot; the rim is exactly where you land."""
    x, y, z = c; m.lathe(c, [(.74 * r, 0), (.80 * r, .02), (.98 * r, h - .24), (1.0 * r, h - .19), (1.12 * r, h - .17), (1.13 * r, h - .03), (1.10 * r, h), (.99 * r, h), (.96 * r, h - .03), (.93 * r, h - .10)], "G_Terracotta", 36, cap=(True, False), repeat=2, smooth=35)
    m.lathe((x, y + h - .07, z), [(.95 * r, 0), (.55 * r, .03), (.05 * r, .045), (0, .045)], "G_Soil", 24, lambda a, yy: 1 + .02 * math.sin(a * 7), cap=(False, False), smooth=180)
    if plant:
        for i in range(9):
            a = R(0, math.tau); b = V3(x + math.cos(a) * r * .72, y + h - .06, z + math.sin(a) * r * .72)
            for k in range(4): g = a + R(-1.4, 1.4); m.sheet(b, (math.cos(g), R(.5, 1.4), math.sin(g)), (0, 1, 0), R(.12, .2), .06, "G_Leaf", -.6, .4, None, 3, 4, (0, .15))

def window(m, c, w, h, out=-1, trim="G_White", bars=True, sill=True, depth=.05):
    """A window looking along z (out = -1 faces the front)."""
    x, y, z = c; m.box((x, y, z + out * .005), (w, h, .02), "G_Glass", .002)
    for sx in (-1, 1): m.box((x + sx * (w / 2 + .04), y, z + out * depth / 2), (.11, h + .19, .09), trim, .015)
    for sy in (-1, 1): m.box((x, y + sy * (h / 2 + .04), z + out * depth / 2), (w + .02, .11, .085), trim, .015)
    if bars: m.box((x, y, z + out * .03), (.045, h, .04), trim, .008); m.box((x, y, z + out * .028), (w, .045, .038), trim, .008)
    if sill: m.box((x, y - h / 2 - .10, z + out * (depth / 2 + .06)), (w + .34, .07, .20), trim, .02)

@world
def garden_shed():
    m = Model("garden_shed"); m.box((14, 1.5, 8), (5.94, 2.98, 4.94), "G_ShedPaint", .02); n = 12; bh = 2.94 / n
    for k in range(n):                                             # overlapping weatherboards on all four walls
        y = .04 + (k + .5) * bh
        for sg in (-1, 1):
            m.box((14, y, 8 + sg * 2.505), (5.86, bh * 1.12, .035), "G_ShedPaint", .010, (0, sg * 3.2, 0)); m.box((14 + sg * 3.005, y, 8), (.035, bh * 1.12, 4.86), "G_ShedPaint", .010, (0, 0, -sg * 3.2 if sg > 0 else 3.2))
    for x in (11, 17):
        for z in (5.5, 10.5): m.box((x, 1.49, z), (.20, 2.98, .20), "G_White", .025)
    m.box((14, .07, 8), (6.16, .16, 5.16), "G_Stone", .03)
    m.box((14, 3.19, 8), (6.96, .22, 5.96), "G_Shingles", .03)      # shingled top at exactly 3.3
    for sg in (-1, 1): m.box((14, 3.15, 8 + sg * 2.985), (7.0, .24, .05), "G_White", .012); m.box((14 + sg * 3.485, 3.15, 8), (.05, .24, 5.94), "G_White", .012)
    for k in range(8): m.box((11 + .25 + k * .785, 3.0, 5.22), (.09, .12, .5), "G_White", .01); m.box((11 + .25 + k * .785, 3.0, 10.78), (.09, .12, .5), "G_White", .01)
    m.tube([(10.55, 3.02, 4.93), (17.45, 3.02, 4.93)], .065, "G_Iron", 10, 2); m.tube([(17.3, 3.0, 4.93), (17.25, 2.8, 5.1), (17.17, 2.6, 5.33), (17.17, 1.2, 5.33), (17.17, .2, 5.33), (17.25, .08, 5.1)], .045, "G_Iron", 8, 4)
    # Door: planks, frame, ledges and a brace, with iron hinges and a latch.
    for k in range(6): m.box((14.1 + k * .2, 1.12, 5.445), (.192, 2.12, .045), "G_DoorPaint", .010)
    for y in (.45, 1.75): m.box((14.6, y, 5.41), (1.14, .16, .04), "G_DoorPaint", .012); m.box((15.0, y, 5.385), (.42, .055, .015), "G_Iron", .004); m.ring((15.21, y, 5.385), .03, .012, "G_Iron", "y", 12, 6)
    m.box((14.6, 1.10, 5.412), (1.55, .14, .035), "G_DoorPaint", .012, (0, 0, 50))
    for sx in (-1, 1): m.box((14.6 + sx * .67, 1.15, 5.44), (.13, 2.30, .10), "G_White", .02)
    m.box((14.6, 2.29, 5.43), (1.62, .14, .13), "G_White", .02); m.box((14.6, .06, 5.25), (1.5, .12, .5), "G_Stone", .03)
    m.ball((14.12, 1.12, 5.385), (.075, .075, .05), "G_Brass", 12); m.tube([(14.12, 1.12, 5.40), (14.12, 1.12, 5.36), (14.25, 1.11, 5.35)], .014, "G_Brass", 8, 4)
    window(m, (12.4, 1.85, 5.47), 1.1, .8)
    m.box((12.4, 1.20, 5.25), (1.35, .05, .30), "G_TimberDark", .01)  # window box
    for z in (5.10, 5.40): m.box((12.4, 1.29, z), (1.35, .22, .035), "G_TimberDark", .01)
    for x in (11.74, 13.06): m.box((x, 1.29, 5.25), (.035, .22, .28), "G_TimberDark", .01)
    m.box((12.4, 1.31, 5.25), (1.28, .10, .26), "G_Soil", .02)
    for k in range(7): bloom(m, (11.88 + k * .175, 1.34, 5.25 + R(-.06, .04)), R(.13, .20), k, .72)
    ivy(m, [((11 + R(-.05, .75), y, 5.42), (0, .1, -1)) for y in np.linspace(.15, 1.2, 9)] + [((10.93, y, 5.6 + R(0, 1.6) * (1 - y / 2.6)), (-1, .1, 0)) for y in np.linspace(.1, 2.3, 22)], .55)
    for x, z, h in ((6, 4, .8), (7.6, 3, 1.6), (9.3, 3.6, 2.5)): pot(m, (x, 0, z), h)
    return m

@world
def garden_bird_bath():
    m = Model("garden_bird_bath"); c = (0, 0, -4)
    m.lathe(c, [(.50, 0), (.55, .02), (.55, .09), (.50, .13), (.40, .15), (.37, .19), (.30, .22)], "G_Stone", 48, repeat=2, smooth=40)
    m.lathe(c, [(.29, .20), (.24, .27), (.215, .33), (.20, .55), (.185, .74), (.20, .80), (.25, .84), (.26, .88), (.22, .91), (.30, .96), (.42, 1.0)], "G_Stone", 48, lambda a, y: 1 + (.05 * math.cos(a * 12) if .30 < y < .76 else 0), repeat=2, smooth=50)
    m.lathe(c, [(.40, .98), (.62, 1.03), (.80, 1.11), (.90, 1.20), (.95, 1.25), (.95, 1.285), (.925, 1.30), (.86, 1.30), (.82, 1.28), (.76, 1.24), (.5, 1.18), (0, 1.17)], "G_Stone", 64, repeat=3, smooth=45, cap=(True, False))
    m.lathe(c, [(.835, 1.283), (0, 1.283)], "G_Water", 40, cap=(False, False), smooth=180)
    for a in (.5, 2.4, 4.4): m.rock((math.cos(a) * .5, .072, -4 + math.sin(a) * .5), (.34, .14, .28), "G_Moss", .12, 2, smooth=180)
    for i in range(14): a = R(0, math.tau); m.sheet((math.cos(a) * .55, 0, -4 + math.sin(a) * .55), (math.cos(a) * .4, 1, math.sin(a) * .4), (0, 1, 0), R(.12, .24), .025, "G_Leaf", -.6, .2, None, 2, 4, (0, .3))
    return m

# ---------------------------------------------------------------- the pond at (-14, 0, 0), r 6
@world
def garden_pond():
    m = Model("garden_pond"); C = V3(-14, 0, 0); a = 0.0
    while a < math.tau - .10:                                       # stones shoulder to shoulder round the bank
        s = R(.75, 1.35); p = C + V3(math.cos(a + s / 13), 0, math.sin(a + s / 13)) * R(6.05, 6.25); m.rock(p + V3(0, .08, 0), (R(.75, .95), R(.42, .62), s * 1.06), random.choice(["G_Rock", "G_Rock", "G_RockDark"]), .16, 3, flat=.45, turn=(-math.degrees(a + s / 13), 0, 0))
        if random.random() < .35: m.rock(p + V3(0, .30, 0), (.5, .12, .55), "G_Moss", .15, 2, smooth=180, turn=(R(0, 360), 0, 0))
        a += s / 6.15
    for i in range(26): a = R(0, math.tau); p = C + V3(math.cos(a), 0, math.sin(a)) * R(6.55, 6.95); m.rock(p, (R(.18, .4), R(.12, .25), R(.18, .4)), random.choice(["G_Rock", "G_RockDark"]), .15, 2, turn=(R(0, 360), 0, 0))
    pads = [(-10, -2), (-12.5, .5), (-15, -1.5), (-17, 1.5), (-11.5, 3.5)]
    for x, z in pads:                                               # giant lily pads with turned-up rims, flat at 0.25
        ph = R(0, 6); wob = lambda a, y: 1 + .015 * math.sin(a * 5 + ph)
        m.lathe((x, 0, z), [(.70, .02), (.84, .05), (.90, .12), (.925, .20), (.925, .29), (.905, .295), (.89, .26), (.86, .248)], "G_LeafBig", 40, wob, 6, 60, (False, False)); m.lathe((x, 0, z), [(.875, .25), (.6, .250), (.3, .249), (.01, .245)], "G_Lily", 40, wob, 1, 180, (False, False), radial=True)
    def waterlily(c, k=1.0):
        for ring, (n, L, up) in enumerate(((9, .24, .25), (8, .20, .75), (6, .15, 1.7))):
            for i in range(n): g = (i + ring * .5) / n * math.tau; m.sheet(V3(*c) + V3(math.cos(g), 0, math.sin(g)) * .03 * k, (math.cos(g), up, math.sin(g)), (0, 1, 0), L * k, .085 * k, "G_LilyPetal", .55, .5, None, 3, 5, (0, 0), .85 + ring * .07)
        m.ball(V3(*c) + V3(0, .06 * k, 0), (.09 * k, .09 * k, .09 * k), "G_Yellow", 10)
    waterlily((-10.45, .25, -1.45)); waterlily((-15.4, .06, .35), .9); waterlily((-12.1, .06, -3.1), .8); waterlily((-17.5, .06, -1.2), .75)
    for i in range(16):                                             # little floating leaves
        g, r = R(0, math.tau), R(1.2, 5.3); p = C + V3(math.cos(g) * r, .055, math.sin(g) * r)
        if min(math.hypot(p[0] - x, p[2] - z) for x, z in pads + [(-14, 3)]) > 1.25: m.lathe(p, [(R(.18, .32), 0), (.01, .004)], "G_Lily", 14, None, 1, 180, (False, False), radial=True)
    m.rock((-14, -.2, 3), (2.02, 2.0, 2.02), "G_Rock", .07, 4, 4); m.rock((-14.1, .62, 3.15), (1.35, .34, 1.15), "G_Moss", .12, 3, 5, smooth=180); m.rock((-13.1, -.05, 2.3), (.9, .6, .8), "G_RockDark", .14, 3, 8); m.rock((-15.05, -.08, 3.4), (.7, .5, .9), "G_Rock", .14, 3, 9)
    for clump in (200, 214, 232, 250, 122, 134):                     # bulrushes and long leaves on the far bank
        for k in range(5):
            g = math.radians(clump + R(-3.5, 3.5)); r = R(6.45, 7.0); p = C + V3(math.cos(g) * r, 0, math.sin(g) * r); h = R(1.2, 1.95); ln = V3(R(-.14, .14), 0, R(-.14, .14))
            if k < 3: m.tube([p, p + V3(0, h * .5, 0) + ln * .3, p + V3(0, h, 0) + ln], [.020, .012], "G_Stalk", 5, 3, (False, True), wind=.6); t = p + ln + V3(0, h * .84, 0); m.tube([t - V3(0, .17, 0), t - V3(0, .15, 0), t + V3(0, .15, 0), t + V3(0, .17, 0)], [.02, .052, .052, .02], "G_Reed", 8, 1); m.pieces[-1]["w"][:] = .5
            for q in range(3): u = R(0, math.tau); m.sheet(p, (math.cos(u) * .22, 1, math.sin(u) * .22), (0, 1, 0), h * R(.7, 1), .06, "G_Leaf", -R(.3, 1.0), .5, lambda t: (1 - t) ** .5, 3, 6, (0, .8), R(.8, 1))
    return m

# ---------------------------------------------------------------- path, raised beds, low hedge
@world
def garden_beds():
    m = Model("garden_beds"); z = -26.0; i = 0
    while z <= -5.99:
        m.rock((math.sin(z) * .3, .005, z), (R(1.15, 1.32), .11, R(1.05, 1.2)), "G_Rock" if i % 3 else "G_RockDark", .10, 3, 20 + i, .25, (R(0, 360), 0, 0)); i += 1
        for k in range(5): a = R(0, math.tau); m.sheet((math.sin(z) * .3 + math.cos(a) * .62, 0, z + math.sin(a) * .58), (math.cos(a) * .5, 1, math.sin(a) * .5), (0, 1, 0), R(.1, .2), .022, "G_Leaf", -.7, .2, None, 2, 4, (0, .3))
        z += 2
    for x in (-6, 6):
        for k in range(2):
            y, mt = .125 + k * .25, ("G_TimberDark", "G_Timber")[k]
            for zz in (-16.93, -15.07): m.box((x, y, zz), (3.98, .243, .13), mt, .018)
            for xx in (x - 1.93, x + 1.93): m.box((xx, y, -16), (.13, .243, 1.74), mt, .018)
        for sx in (-1, 1):
            for sz in (-1, 1): m.box((x + sx * 1.93, .26, -16 + sz * .93), (.17, .54, .17), "G_TimberDark", .025); m.ball((x + sx * 1.93, .42, -16 + sz * 1.018), (.035, .035, .02), "G_Iron", 8)
        nx, nz = 30, 14; P, U, F = [], [], []                         # soil, raked into low ridges
        for j in range(nz + 1):
            for q in range(nx + 1): u, v = q / nx, j / nz; e = min(1, min(u, 1 - u, v, 1 - v) * 9); px, pz = x + (u - .5) * 3.74, -16 + (v - .5) * 1.74; P.append((px, .455 + e * (.045 + .018 * math.cos(v * math.tau * 3) + .022 * noise.noise(Vector((px * 5, pz * 5, 1)))), pz)); U.append((px / 1.3, pz / 1.3))
        for j in range(nz):
            for q in range(nx): b = j * (nx + 1) + q; F.append([b, b + nx + 1, b + nx + 2, b + 1])
        U = np.array(U); nn = np.zeros((len(P), 3)); m.add(P, F, [U[f] for f in F], "G_Soil", 180, True)
        for q in range(6): bloom(m, (x - 1.5 + q * .6, .48, -16 + (-.5 if q % 2 == 0 else .5)), .45, q + (2 if x > 0 else 0))
        for q in range(5): lettuce(m, (x - 1.2 + q * .6, .49, -16.0 + R(-.05, .05)), R(.85, 1.1))
        for q in range(4): bloom(m, (x - 1.2 + q * .75, .48, -16 + (.55 if q % 2 == 0 else -.55)), R(.24, .32), q * 5 + 1, .8)
    hedge(m, (20, .6, -16), (8, 1.2, 1.2), .52, 8.5); return m

# ---------------------------------------------------------------- tall hedge and rose trellis
@world
def garden_hedge_trellis():
    m = Model("garden_hedge_trellis"); hedge(m, (-13, 2, 18), (14, 4, 2), .72, 5.0)
    for x in (-6.3, -1.7):
        for z in (25.7, 27.3): m.box((x, 2.48, z), (.19, 4.96, .19), "G_Timber", .025); m.box((x, .10, z), (.27, .20, .27), "G_Stone", .03)
    for z in (25.62, 27.38): m.box((-4, 4.96, z), (5.0, .20, .10), "G_TimberDark", .02)
    for k in range(12): m.box((-6.29 + k * .4164, 5.143, 26.5), (.395, .164, 2.0), "G_Timber", .014)   # the top, flat at 5.225
    for x, a in ((-6.3, 1), (-1.7, -1)):
        for z in (25.7, 27.3): m.box((x + a * .33, 4.62, z), (.09, .95, .09), "G_TimberDark", .015, (0, 0, a * 45 * -1))
    x0, x1, y0, y1 = -6.2, -1.8, .35, 4.8; zz = 27.32                 # lattice, trimmed to its frame
    for s, dz in ((1, 0), (-1, .035)):
        for k in range(-7, 12):
            c = x0 + k * .62; pts = []
            for y in np.linspace(y0, y1, 60):
                x = c + (y - y0) if s > 0 else x0 + x1 - (c + (y - y0))
                if x0 <= x <= x1: pts.append((x, y))
            if len(pts) > 3: a, b = V3(*pts[0], zz + dz), V3(*pts[-1], zz + dz); L = np.linalg.norm(b - a); m.box((a + b) / 2, (.075, L, .03), "G_Timber", .008, (0, 0, -45 * s))
    for y in (y0 - .03, y1 + .03): m.box((-4, y, zz + .017), (4.5, .09, .08), "G_TimberDark", .015)
    for k in range(6):                                               # climbing rose stems, leaves and blooms
        x = -6.0 + k * .8; P = [(x, 0, 27.45)] + [(x + math.sin(k * 2 + j) * .34, j * .82, 27.45 + R(-.02, .05)) for j in range(1, 6)]; m.tube(P, [.038, .02, .012], "G_BarkSmooth", 7, 4, (False, True), .1, repeat=1, tile=.6)
        for q in curve(P, 3)[2:]: m.card(q + V3(R(-.3, .3), R(-.15, .15), .05), R(.45, .75), (R(-.4, .4), R(-.1, .5), 1), "G_BushSpray", (0, .3, 1), wind=.3, tint=R(.7, .95)); m.card(q + V3(R(-.3, .3), R(-.15, .15), -.16), R(.4, .6), (R(-.4, .4), R(-.1, .5), -1), "G_BushSpray", (0, .3, -1), wind=.3, tint=R(.65, .9))
    for i in range(14):
        x, y = -6.3 + (i % 7) * .77, 1.2 + (i // 7) * 2 + math.sin(i) * .4; x = min(max(x, -6.1), -1.9)
        for q in range(2): rose(m, (x + R(-.2, .2), y + R(-.25, .25), 27.62), (R(-.3, .3), R(0, .5), 1), R(1.5, 1.9))
        rose(m, (x + R(-.2, .2), y + R(-.3, .3), 27.14), (R(-.3, .3), R(0, .5), -1), R(1.4, 1.8))
    for x, z in ((-6.3, 25.7), (-1.7, 25.7)): ivy(m, [((x + n[0] * .1, y, z + n[2] * .1), n) for y in np.linspace(.2, 3.6, 13) for n in [random.choice([(0, .1, -1), (1, .1, 0), (-1, .1, 0)])]], .42, "G_BushSpray", .2)
    return m

# ---------------------------------------------------------------- tap, reel, hose, wheelbarrow, fence
@world
def garden_hose():
    m = Model("garden_hose"); m.box((18.4, .60, 6.2), (.36, 1.20, .36), "G_TimberDark", .035); m.box((18.4, .08, 6.2), (.52, .18, .52), "G_Stone", .04); m.box((18.4, 1.225, 6.2), (.42, .045, .42), "G_Timber", .015)
    m.tube([(18.56, .92, 6.2), (18.60, .92, 6.2)], .085, "G_Brass", 16, 1); m.tube([(18.58, .92, 6.2), (18.74, .92, 6.2), (18.83, .90, 6.2), (18.86, .82, 6.2), (18.86, .74, 6.2)], [.045, .045, .05, .045, .05], "G_Brass", 14, 4); m.tube([(18.86, .76, 6.2), (18.86, .71, 6.2)], .062, "G_Brass", 14, 1); m.tube([(18.72, .92, 6.2), (18.72, 1.02, 6.2)], .03, "G_Brass", 10, 1)
    for zz in (4.74, 5.06):                                          # the reel: spoked wheels, coils and a stand
        m.ring((18.4, .52, zz), .40, .028, "G_ReelPaint", "z", 36, 8)
        for k in range(6): a = k / 6 * math.tau; m.tube([(18.4, .52, zz), (18.4 + math.cos(a) * .39, .52 + math.sin(a) * .39, zz)], .016, "G_ReelPaint", 6, 1)
    m.tube([(18.4, .52, 4.62), (18.4, .52, 5.16)], .035, "G_Iron", 10, 1); m.tube([(18.4, .52, 5.14), (18.52, .60, 5.18), (18.52, .60, 5.30)], .018, "G_Iron", 8, 3); m.tube([(18.4, .52, 4.76), (18.4, .52, 5.04)], .15, "G_ReelPaint", 16, 1)
    for lay, r in enumerate((.19, .255, .315)):
        for k in range(4 - lay % 2): m.ring((18.4, .52, 4.80 + (k + (lay % 2) * .5) * .067), r, .034, "G_Hose", "z", 36, 8)
    for zz in (4.68, 5.12): m.tube([(18.12, 0, zz), (18.4, .52, zz)], .024, "G_Iron", 8, 1); m.tube([(18.68, 0, zz), (18.4, .52, zz)], .024, "G_Iron", 8, 1)
    m.tube([(18.12, .02, 4.68), (18.12, .02, 5.12)], .022, "G_Iron", 8, 1); m.tube([(18.68, .02, 4.68), (18.68, .02, 5.12)], .022, "G_Iron", 8, 1)
    m.tube([(18.86, .72, 6.2), (18.88, .4, 6.2), (18.95, .08, 6.3), (19.3, .045, 6.65), (19.8, .045, 6.5), (20.2, .045, 7.0), (20.5, .045, 7.5), (20.9, .045, 7.5), (21.02, .06, 7.8), (21, .10, 7.98)], .042, "G_Hose", 10, 7)
    m.tube([(18.7, .36, 5.0), (18.78, .08, 5.3), (18.9, .045, 5.8), (18.6, .045, 5.65), (18.55, .045, 5.35)], .034, "G_Hose", 8, 5)
    m.lathe((21, 0, 8), [(.20, 0), (.20, .03), (.12, .05), (.075, .10), (.075, .16), (.095, .17), (.095, .22), (.07, .23), (.055, .33), (.065, .34), (.065, .36), (.035, .36), (.035, .30)], "G_Brass", 20, cap=(True, True), smooth=35)
    return m

@world
def garden_wheelbarrow():
    m = Model("garden_wheelbarrow")
    def tray(w, d, y, grow=0.0): return [(9 + sx * (w / 2 + grow), y, -3 + sz * (d / 2 + grow)) for sx, sz in _round]
    _round = []; q = .80                                             # a rounded rectangle, 24 points
    for cx, cz, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
        for k in range(6): a = math.radians(a0 + k * 18); _round.append((cx * q + math.cos(a) * (1 - q), cz * q + math.sin(a) * (1 - q)))
    m.loft([tray(.78, 1.05, .53), tray(.86, 1.14, .55), tray(1.14, 1.52, .93), tray(1.20, 1.60, .955), tray(1.20, 1.60, .975), tray(1.14, 1.54, .975), tray(1.11, 1.49, .94), tray(.88, 1.16, .60)], "G_BarrowPaint", cap=(True, True), smooth=50, repeat=2, tile=2)
    rings = [tray(1.11, 1.48, .90)] + [[(9 + (p[0] - 9) * k, .90 + h + .018 * noise.noise(Vector((p[0] * 6, p[2] * 6, k))), -3 + (p[2] + 3) * k) for p in tray(1.11, 1.48, 0)] for k, h in ((.85, .035), (.6, .055), (.3, .062), (.02, .065))]; m.loft(rings, "G_Soil", cap=(False, False), smooth=180, repeat=3)
    m.ring((9, .30, -1.9), .235, .065, "G_Rubber", "x", 36, 12); m.ring((9, .30, -1.9), .175, .022, "G_Metal", "x", 30, 8); m.tube([(8.86, .30, -1.9), (9.14, .30, -1.9)], .045, "G_Metal", 12, 1)
    for k in range(8): a = k / 8 * math.tau; m.tube([(9, .30, -1.9), (9, .30 + math.cos(a) * .175, -1.9 + math.sin(a) * .175)], .011, "G_Metal", 6, 1)
    for s in (-1, 1):
        m.tube([(9 + s * .13, .30, -1.88), (9 + s * .22, .42, -2.3), (9 + s * .40, .50, -3.1), (9 + s * .46, .64, -4.0), (9 + s * .47, .76, -4.6)], .034, "G_Timber", 10, 5, repeat=1, tile=1.2); m.tube([(9 + s * .47, .75, -4.55), (9 + s * .47, .84, -5.0)], [.045, .042, .046], "G_Rubber", 12, 4)
        m.tube([(9 + s * .40, .52, -3.35), (9 + s * .44, .25, -3.62), (9 + s * .44, .02, -3.66), (9 + s * .44, .02, -3.85), (9 + s * .45, .60, -3.95)], .02, "G_Iron", 8, 5); m.tube([(9 + s * .15, .30, -1.9), (9 + s * .30, .62, -2.25)], .014, "G_Iron", 8, 1)
    m.tube([(8.56, .28, -3.64), (9.44, .28, -3.64)], .016, "G_Iron", 8, 1)
    for k, (dx, dz) in enumerate(((-.42, .55), (.42, .52), (-.44, -.05), (.44, -.12), (-.38, -.58), (.36, -.6), (0, .62))): bloom(m, (9 + dx, .93, -3 + dz), R(.16, .24), k * 2 + 1, .72)
    for k in range(4): lettuce(m, (9 + R(-.3, .3), .955, -3 + (k - 1.5) * .3), .45)
    return m

@world
def garden_fence():
    m = Model("garden_fence"); e = 30.8
    def picket(c, along, h, lean):
        w, d = .13, .032; out = [(-w, 0), (w, 0), (w, h - .15), (w * .55, h - .05), (0, h), (-w * .55, h - .05), (-w, h - .15)]; P, b = [], .012
        for dd, k in ((-d, .93), (-d + b, 1), (d - b, 1), (d, .93)):
            for u, y in out: p = V3((u * k + y * lean), .02 + h / 2 + (y - h / 2) * (1 - (1 - k) * .25), dd); P.append(V3(p[0], p[1], p[2]) if along else V3(p[2], p[1], p[0]))
        P = np.array(P) + V3(*c); n = 7; F, U = [], []; off = R(0, 1); uv = lambda i: (P[i][1] / 2.2 + off, (P[i][0] if along else P[i][2]) / 2.2 + P[i][2 if along else 0] / 2.2)
        for j in range(3): F += [[j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i] for i in range(n)]
        F += [list(range(n))[::-1], list(range(3 * n, 4 * n))]
        nn = np.array([0, 0, 0]); m.add(P, F, [np.array([uv(i) for i in f]) for f in F], "G_White", 40)
    n = 3                                                            # pickets to a metre
    for side in range(4):
        along, sg = side < 2, 1 if side % 2 == 0 else -1; at = lambda a, y, off=0.0: (a, y, sg * (e + off)) if along else (sg * (e + off), y, a)
        for k in range(185): picket(at(-e + (k + .5) * 2 * e / 185, 0), along, 1.28 + R(-.03, .03), R(-.012, .012))
        for y in (.38, .93):
            for k in range(8): L = 2 * (e + .10) / 8; c = at(-e - .10 + (k + .5) * L, y, .075); m.box(c, (L - .01, .13, .06) if along else (.06, .13, L - .01), "G_White", .012)
        for k in range(0 if along else 1, 9 if along else 8): c = at((-e + k * 2 * e / 8) * (1.0045 if k in (0, 8) else 1), .60, .14); m.box(c, (.15, 1.24, .15), "G_White", .02); m.box((c[0], 1.24, c[2]), (.21, .05, .21), "G_White", .015); m.ball((c[0], 1.30, c[2]), (.13, .13, .13), "G_White", 10)
    return m

# ---------------------------------------------------------------- pieces that fill a moving or stacked shape
@unit(1.2, 1.2, 1.2)
def garden_crate():
    m = Model("garden_crate"); m.box((0, 0, 0), (1.08, 1.10, 1.08), "G_TimberDark", .01, tint=.45); h = .6
    for k in range(5): y = -.48 + k * .24; [(m.box((0, y, s * .575), (1.04, .205, .045), "G_Timber", .010), m.box((s * .575, y, 0), (.045, .205, 1.04), "G_Timber", .010)) for s in (-1, 1)]
    for x in (-1, 1):
        for z in (-1, 1): m.box((x * .545, -.0225, z * .545), (.11, 1.155, .11), "G_TimberDark", .015)
    for s in (-1, 1):
        for y in (-.48, .48):
            for x in (-.545, .545): m.ball((x, y, s * .600), (.03, .03, .0), "G_Iron", 6); m.ball((s * .600, y, x), (.0, .03, .03), "G_Iron", 6)
    for k in range(5): m.box((-.48 + k * .24, .5775, 0), (.228, .045, 1.2), "G_Timber", .010)
    return m

@unit(2.2, .3, 2.0)
def garden_plank():
    m = Model("garden_plank")
    for k in range(6): m.box((-.9175 + k * .367, .055, 0), (.352, .19, 2.0), "G_Timber" if k % 2 else "G_OldBoards", .018)
    for z in (-.68, .68): m.box((0, -.095, z), (2.2, .11, .17), "G_TimberDark", .02); [m.ball((-.9175 + k * .367 + d, .150, z), (.035, .0, .035), "G_Iron", 6) for k in range(6) for d in (-.09, .09)]
    return m

@unit(2.2, .25, 2.2)
def garden_leaf_lift():
    """One big leaf, almost as broad as it is long, with a raised rib and turned-down edges."""
    m = Model("garden_leaf_lift"); nu, nv = 17, 21
    def edge(t): return 1.10 * min(1.0, (math.sin(math.pi * min(1, max(0, t * .93 + .055))) ** .42))
    for side in (1, 0):
        P, U = [], []
        for j in range(nv):
            t = j / (nv - 1); w = edge(t)
            for i in range(nu):
                u = i / (nu - 1) * 2 - 1; q = abs(u); y = .095 - .05 * max(0, q - .72) ** 2 * 13 * .5 + .022 * max(0, 1 - q * 9) + .006 * math.cos((t * 9 - q * 2.5) * math.tau) * (1 - q) - .05 * max(0, abs(t - .5) * 2 - .85) * 3; P.append((u * w, y - (0 if side else .045 * (1 - q ** 4)), (t - .5) * 2.2)); U.append((i / (nu - 1), t))
        U = np.array(U); F = [[j * nu + i, j * nu + i + 1, (j + 1) * nu + i + 1, (j + 1) * nu + i] for j in range(nv - 1) for i in range(nu - 1)]; F = F if side == 0 else [f[::-1] for f in F]
        pc = m.add(P, F, [U[f] for f in F], "G_LeafBig", 180, True); ns = np.zeros((len(P), 3)); ns[:] = (0, 1 if side else -1, 0); pc["closed"] = False; pc["n"] = None
        if side: P2 = np.array(P); gx = np.gradient(P2[:, 1].reshape(nv, nu), axis=1).ravel(); gz = np.gradient(P2[:, 1].reshape(nv, nu), axis=0).ravel(); ns = np.column_stack([-gx / .13, np.ones(len(P)), -gz / .11]); ns /= np.linalg.norm(ns, axis=1, keepdims=True)
        pc["n"] = ns
    m.tube([(0, .02, -1.05), (0, -.03, -.5), (0, -.05, .3), (0, .03, 1.0)], [.055, .045, .03, .012], "G_LeafBig", 8, 4); m.tube([(0, -.04, -.35), (.04, -.09, -.2), (0, -.125, 0)], [.045, .05, .06], "G_LeafBig", 8, 3)
    return m

@unit(2.4, .7, 2.4)
def garden_mushroom_cap():
    m = Model("garden_mushroom_cap"); dome = [(1.2 * math.sin(a), -.19 + .54 * math.cos(a) ** .9) for a in np.linspace(0, math.pi / 2 - .02, 16)]
    m.lathe((0, 0, 0), [(.004, .35)] + dome[1:] + [(1.2, -.205), (1.185, -.235), (1.15, -.245)], "G_Cap", 56, lambda a, y: 1 if y > -.1 else 1 + .0 * a, 3, 180, (False, False)); m.lathe((0, 0, 0), [(1.155, -.245), (1.0, -.215), (.6, -.16), (.33, -.14)], "G_Gills", 56, None, 3, 180, (False, False), radial=True)
    m.lathe((0, 0, 0), [(.33, -.12), (.32, -.25), (.33, -.35)], "G_Stem", 24)
    for i in range(24):                                              # raised flaky spots
        t = .10 + .84 * math.sqrt((i + .3) / 24); a = i * 2.39996; k = int(t * 15); r, y = np.interp(t * 15, range(16), [d[0] for d in dome]), np.interp(t * 15, range(16), [d[1] for d in dome]); s = R(.15, .27) * (1.1 - t * .5)
        tilt = math.degrees(math.atan2(dome[min(k + 1, 15)][1] - dome[max(k - 1, 0)][1], dome[min(k + 1, 15)][0] - dome[max(k - 1, 0)][0])); m.rock((math.cos(a) * r, y - .004, math.sin(a) * r), (s, .045, s * R(.8, 1)), "G_CapSpot", .14, 2, 60 + i, turn=(-math.degrees(a), 0, tilt), smooth=70)
    return m

@unit(.7, .8, .7)
def garden_mushroom_stem():
    m = Model("garden_mushroom_stem"); m.lathe((0, 0, 0), [(.27, -.4), (.34, -.36), (.35, -.28), (.31, -.16), (.265, 0), (.25, .18), (.27, .4)], "G_Stem", 32, lambda a, y: 1 + .012 * math.sin(a * 11), 2)
    m.lathe((0, 0, 0), [(.26, .20), (.30, .17), (.345, .08), (.35, .06), (.335, .07), (.28, .15), (.25, .17)], "G_CapSpot", 40, lambda a, y: 1 + (.03 * math.sin(a * 9) if y < .1 else 0), 2, 60, (False, False)); return m

@unit(.5, .1, .12)
def garden_tap_handle():
    m = Model("garden_tap_handle"); m.tube([(-.21, .0, 0), (0, .012, 0), (.21, .0, 0)], [.034, .028, .034], "G_BarrowPaint", 12, 5)
    for s in (-1, 1): m.ball((s * .20, 0, 0), (.10, .085, .12), "G_BarrowPaint", 14)
    m.lathe((0, 0, 0), [(.055, -.05), (.055, .02), (.035, .035), (.03, .05)], "G_Brass", 18); return m

# ---------------------------------------------------------------- trees, bushes and flowers
def tree(name, seed, balls, mat, h, lean):
    random.seed(seed); m = Model(name); bark_trunk(m, (0, 0, 0), .40, h, "G_BarkSmooth", 22, 18, .5, 5, lean, .62, 1)
    for c, d in balls: m.tube([V3(lean[0] * .7, h * .84, lean[1] * .7), V3(lean[0], h * .98, lean[1]) * .6 + V3(*c) * .4, c], [.20, .13, .05], "G_BarkSmooth", 8, 4, (False, False), .1, repeat=1, tile=1.2)
    canopy(m, balls, mat, "G_TreeLeaves", 1.5, 4.0); return m
@prop
def tree_a(): return tree("tree_a", 21, [((0, 6.1, 0), 3.9), ((1.35, 5.0, .7), 2.9), ((-1.3, 5.2, -.6), 3.0), ((.2, 4.9, -1.4), 2.6), ((-.4, 4.7, 1.4), 2.6)], "G_TreeSpray", 4.3, (.15, .1))
@prop
def tree_b(): return tree("tree_b", 22, [((.1, 6.4, 0), 3.2), ((1.1, 5.1, -.7), 3.1), ((-1.2, 4.7, .5), 2.9), ((.1, 4.2, 1.1), 2.4)], "G_OakSpray", 3.9, (-.2, .15))

def shrub(name, balls, flower=None):
    m = Model(name)
    for (c, d) in balls: [m.tube([(R(-.1, .1), 0, R(-.1, .1)), V3(*c) * .5, c], [.05, .035, .02], "G_BarkSmooth", 6, 3, (False, False), repeat=1, tile=.5)]
    canopy(m, balls, "G_BushSpray", "G_HedgeLeaves", .72, 14.0, .05, .5)
    if flower:
        for i in range(26): (c, d) = random.choice(balls); a, u = R(0, math.tau), R(-.1, 1); r = math.sqrt(1 - u * u) if abs(u) < 1 else 0; n = V3(math.cos(a) * r, u, math.sin(a) * r); p = V3(*c) + n * d * .56; p[1] > .15 and rose(m, p, n, R(1.0, 1.5), flower)
    return m
@prop
def bush_a(): return shrub("bush_a", [((0, .75, 0), 1.5), ((.65, .58, .3), 1.1), ((-.6, .6, .25), 1.15), ((.1, .52, -.65), 1.0)])
@prop
def bush_b(): return shrub("bush_b", [((0, .70, 0), 1.35), ((.5, .5, -.35), .95), ((-.5, .52, .3), 1.0)], "G_Pink")

@prop
def grass_tuft():
    m = Model("grass_tuft")
    for i in range(4): a = i / 4 * math.pi + R(-.1, .1); c = V3(R(-.18, .18), 0, R(-.18, .18)); s, h, d = R(.30, .38), R(.5, .7), V3(math.cos(a), 0, math.sin(a)); P = [c - d * s - V3(0, .02, 0), c + d * s - V3(0, .02, 0), c - d * s + V3(0, h, 0), c + d * s + V3(0, h, 0)]; m.add(P, [[0, 1, 3, 2]], [np.array([(0, 0), (1, 0), (1, 1), (0, 1)])], "G_Grass", 180, False, [0, 0, .9, .9], [.9, .9, 1, 1], np.tile((0, 1.0, 0), (4, 1)), False)
    for i in range(54): a, q = i * 2.39996, .42 * math.sqrt((i + .5) / 54); m.sheet((math.cos(a) * q, -.02, math.sin(a) * q), (math.cos(a) * (.15 + q * 1.4) + R(-.2, .2), 1, math.sin(a) * (.15 + q * 1.4) + R(-.2, .2)), (math.cos(a), 0, math.sin(a)), R(.38, .82) * (1.15 - q), .036, "G_Leaf" if i % 3 else "G_LeafBig", -.9, .5, lambda t: (1 - t) ** .6, 3, 5, (0, .9), tint=R(.72, 1))
    return m
def single(name, f): m = Model(name); f(m, (0, 0, 0), .45, "G_Pink"); return m
@prop
def flower_daisy(): return single("flower_daisy", daisy)
@prop
def flower_poppy(): return single("flower_poppy", poppy)
@prop
def flower_tulip(): return single("flower_tulip", tulip)
def clump(name, cols, f):
    m = Model(name)
    for i in range(9): a, r = i * 2.39996, .055 + .034 * i; f(m, (math.cos(a) * r, 0, math.sin(a) * r), R(.42, .78), cols[i % len(cols)], 1.05)
    for i in range(16): a = R(0, math.tau); m.sheet((math.cos(a) * R(.05, .3), 0, math.sin(a) * R(.05, .3)), (math.cos(a) * .4, 1, math.sin(a) * .4), (0, 1, 0), R(.25, .5), .04, "G_Leaf", -.8, .4, None, 3, 5, (0, .5))
    return m
@prop
def clump_red(): return clump("clump_red", ["G_Rose", "G_Pink", "G_Rose", "G_Orange"], poppy)
@prop
def clump_yellow(): return clump("clump_yellow", ["G_Yellow", "G_PetalWhite", "G_Yellow"], daisy)

@prop
def toadstools():
    m = Model("toadstools")
    for x, z, h, r, lean in ((0, 0, .62, .30, .03), (.34, .12, .42, .21, -.05), (-.28, .20, .34, .18, .05), (.08, -.32, .26, .15, .02), (-.22, -.24, .18, .11, -.02)):
        m.tube([(x, 0, z), (x + lean * .4, h * .5, z), (x + lean, h * .82, z)], [r * .36, r * .22, r * .24], "G_Stem", 14, 4, repeat=1); c = (x + lean, h * .70, z); dome = [(r * math.sin(a), h * .30 * math.cos(a)) for a in np.linspace(.02, math.pi / 2, 9)]
        m.lathe(c, dome + [(r * .99, -.02), (r * .95, -.028)], "G_Cap", 28, None, 1, 180, (True, False)); m.lathe(c, [(r * .96, -.026), (r * .5, .01), (r * .2, .02)], "G_Gills", 28, None, 1, 180, (False, False), radial=True); m.lathe((c[0], h * .55, z), [(r * .25, .05), (r * .42, 0), (r * .24, .03)], "G_CapSpot", 16, cap=(False, False))
        for i in range(9): t = .2 + .72 * i / 9; a = i * 2.4; m.rock((c[0] + math.cos(a) * r * math.sin(t * 1.5), c[1] + h * .30 * math.cos(t * 1.5), z + math.sin(a) * r * math.sin(t * 1.5)), (r * .24, .022, r * .22), "G_CapSpot", .12, 2, i, turn=(-math.degrees(a), 0, -math.degrees(t * 1.5) * .8), smooth=80)
    for i in range(12): a = R(0, math.tau); m.sheet((math.cos(a) * R(.1, .45), 0, math.sin(a) * R(.1, .45)), (math.cos(a) * .4, 1, math.sin(a) * .4), (0, 1, 0), R(.12, .28), .025, "G_Leaf", -.7, .3, None, 2, 4, (0, .4))
    return m

# ---------------------------------------------------------------- odds and ends
@prop
def rocks():
    m = Model("rocks"); m.rock((0, .32, 0), (1.25, .85, 1.0), "G_Rock", .16, 4, 31); m.rock((.62, .16, .35), (.62, .45, .55), "G_RockDark", .16, 3, 32); m.rock((-.55, .13, .42), (.5, .36, .45), "G_Rock", .16, 3, 33); m.rock((-.05, .66, .05), (.75, .2, .6), "G_Moss", .13, 3, 34, smooth=180)
    for i in range(9): a = R(0, math.tau); m.sheet((math.cos(a) * .65, 0, math.sin(a) * .55), (math.cos(a) * .4, 1, math.sin(a) * .4), (0, 1, 0), R(.15, .35), .03, "G_Leaf", -.7, .3, None, 2, 4, (0, .4))
    return m
@prop
def stump():
    m = Model("stump"); ph = 1.0; rings = []
    for y in (-.05, .06, .16, .30, .48, .60, .64):
        rings.append([(math.cos(a) * r, y, math.sin(a) * r) for a in np.linspace(0, math.tau, 32, endpoint=False) for r in [.46 * (1 + .55 * math.exp(-max(y, 0) / .14) * (.3 + max(0, math.cos(5 * a + ph))) + .04 * math.sin(7 * a)) * (.97 if y > .62 else 1)]])
    m.loft(rings, "G_Bark", repeat=2, tile=1.5, smooth=50, capm="G_Rings", cap=(False, True))
    for a, y, r in ((-1.45, .38, .17), (-1.05, .27, .13), (-1.85, .24, .12), (-1.3, .17, .10)): m.lathe((.45 * math.cos(a), y, .45 * math.sin(a)), [(r * .55, 0), (r * .98, .018), (r, .032), (r * .62, .058), (.004, .066)], "G_CapSpot", 24, lambda b, yy: 1 + .06 * math.sin(b * 5), cap=(True, False), smooth=80)
    m.rock((-.38, .12, -.25), (.5, .28, .4), "G_Moss", .12, 2, 43, smooth=180); ivy(m, [((math.cos(a) * .52, y, math.sin(a) * .52), (math.cos(a), .2, math.sin(a))) for a, y in ((3.3, .15), (3.6, .3), (3.9, .2), (4.2, .38), (4.4, .15))], .36); return m
@prop
def log():
    m = Model("log"); m.tube([(-1.05, .32, 0), (-.4, .33, .04), (.4, .32, -.02), (1.05, .33, .03)], [.33, .30, .31, .28], "G_Bark", 26, 5, (True, True), .10, 1, capm="G_Rings", tile=1.7); m.tube([(.25, .5, 0), (.35, .72, .1), (.42, .84, .14)], [.10, .08, .07], "G_Bark", 10, 3, (False, True), .1, 1, capm="G_Rings", tile=.8)
    m.rock((-.35, .60, .02), (.95, .14, .42), "G_Moss", .13, 3, 51, smooth=180); [m.rock((x, .30 + y, -.30), (.24, .05, .22), "G_CapSpot", .08, 2, smooth=60) for x, y in ((-.7, .05), (-.52, .12), (.62, .02))]
    for i in range(14): x = R(-1, 1); s = random.choice([-1, 1]); m.sheet((x, 0, s * .32), (R(-.3, .3), 1, s * .4), (0, 1, 0), R(.15, .35), .03, "G_Leaf", -.7, .3, None, 2, 4, (0, .4))
    return m
@prop
def signpost():
    m = Model("signpost"); m.box((0, .80, 0), (.13, 1.62, .13), "G_TimberDark", .02); m.box((0, 1.63, 0), (.19, .05, .19), "G_Timber", .015)
    for y, s, yaw in ((1.38, 1, 6), (1.05, -1, -9)):
        W, H, D = .95, .23, .045; o = [(-W * .42, -H / 2), (W * .42, -H / 2), (W * .58, 0), (W * .42, H / 2), (-W * .42, H / 2), (-W * .38, 0)]; P = np.array([(s * u, v, z) for z in (-D / 2, D / 2) for u, v in o]) @ rot(yaw).T + V3(0, y, -.09); n = 6; F = [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)] + [list(range(n))[::-1], list(range(n, 2 * n))]; b = random.randrange(11)
        m.add(P, F, [np.array([((P[i][0]) / 2 + .3, (b + .1 + .8 * (P[i][1] - y + H / 2) / H) / 11) for i in f]) for f in F], "G_Timber", 30); [m.ball(V3(x, y, -.12) @ np.eye(3), (.035, .035, .02), "G_Iron", 8) for x in (-.04, .04)]
    ivy(m, [((R(-.05, .05), h, -.08), (R(-1, 1), .1, -1)) for h in np.linspace(.08, .75, 8)], .30); [m.rock((x, .05, z), (.26, .18, .22), "G_Rock", .15, 2) for x, z in ((.15, .1), (-.14, .12), (.02, -.17))]; return m
@prop
def planter():
    m = Model("planter"); m.box((0, .27, 0), (1.32, .44, .50), "G_TimberDark", .02, tint=.6)
    for k in range(3): y = .12 + k * .15; [(m.box((0, y, s * .27), (1.40, .138, .045), "G_Timber", .012), m.box((s * .69, y, 0), (.045, .138, .50), "G_Timber", .012)) for s in (-1, 1)]
    for sx in (-1, 1):
        for sz in (-1, 1): m.box((sx * .66, .26, sz * .25), (.11, .52, .11), "G_TimberDark", .015)
    m.box((0, .47, 0), (1.28, .06, .46), "G_Soil", .03)
    for i in range(11): bloom(m, (-.55 + i * .11, .48, R(-.14, .14)), R(.26, .5), i, .95)
    for i in range(10): m.card((-.6 + i * .13, .50, R(.18, .25) * random.choice([-1, 1])), .3, (0, .4, 1 if i % 2 else -1), "G_BushSpray", (0, .8, .4), wind=.2)
    return m
@prop
def bird_house():
    m = Model("bird_house"); m.box((0, .72, 0), (.10, 1.46, .10), "G_TimberDark", .015)
    for a in (0, 90, 180, 270): d = rot(a) @ V3(0, 0, 1); m.box(V3(0, 1.30, 0) + d * .11, (.05, .30, .05), "G_Timber", .01, (a, 45, 0))
    m.box((0, 1.445, 0), (.54, .04, .54), "G_Timber", .01)
    for k in range(4): y = 1.52 + k * .102; [(m.box((0, y, s * .185), (.42, .098, .025), "G_ShedPaint", .006), m.box((s * .20, y, 0), (.025, .098, .37), "G_ShedPaint", .006)) for s in (-1, 1)]
    for s in (-1, 1):
        P = np.array([(x, y, s * .185 + z) for z in (-.0125, .0125) for x, y in ((-.21, 1.875), (.21, 1.875), (0, 2.11))]); F = [[0, 1, 2], [5, 4, 3], [0, 3, 4, 1], [1, 4, 5, 2], [2, 5, 3, 0]]; m.add(P, F, m.box_uv(P, F, "G_ShedPaint"), "G_ShedPaint", 30); m.box((s * .165, 2.005, 0), (.42, .035, .56), "G_Shingles", .008, (0, 0, -s * 48))
    m.tube([(0, 2.145, -.29), (0, 2.145, .29)], .025, "G_TimberDark", 8, 1); m.tube([(0, 1.72, -.195), (0, 1.72, -.203)], .062, "G_Eye", 20, 1); m.ring((0, 1.72, -.203), .068, .012, "G_White", "z", 24, 8); m.tube([(0, 1.60, -.19), (0, 1.60, -.32)], .013, "G_Timber", 8, 1)
    ivy(m, [((math.cos(a) * .06, y, math.sin(a) * .06), (math.cos(a), .1, math.sin(a))) for a, y in ((i * 1.7, .08 + i * .09) for i in range(10))], .28); return m
@prop
def garden_gnome():
    m = Model("garden_gnome")
    for s in (-1, 1): m.moulded([((s * .085, .045, -.03), (.12, .09, .20)), ((s * .085, .10, .03), (.11, .16, .12))], "G_GlazeBrown", .012, 420, 4)
    m.lathe((0, 0, 0), [(.12, .11), (.225, .12), (.235, .16), (.225, .27), (.205, .36), (.17, .46), (.11, .54), (.06, .56)], "G_GlazeBlue", 36, lambda a, y: 1 + (.018 * math.cos(a * 9) if y < .3 else 0), 1, 70); m.lathe((0, 0, 0), [(.232, .275), (.240, .282), (.238, .325), (.226, .332)], "G_GlazeBrown", 36, None, 1, 40, (False, False))
    m.box((0, .305, -.238), (.095, .075, .018), "G_Brass", .008); m.box((0, .305, -.243), (.055, .040, .016), "G_GlazeBrown", .004)
    m.moulded([((0, .62, -.01), (.27, .27, .26)), ((-.075, .60, -.10), (.10, .09, .07)), ((.075, .60, -.10), (.10, .09, .07)), ((-.135, .625, 0), (.05, .09, .07)), ((.135, .625, 0), (.05, .09, .07))], "G_GlazeSkin", .014, 900, 4); m.ball((0, .615, -.155), (.085, .075, .085), "G_GlazeSkin", 14)
    m.moulded([((0, .50, -.13), (.27, .20, .12)), ((0, .41, -.17), (.19, .20, .10)), ((0, .32, -.19), (.11, .18, .07)), ((-.09, .55, -.09), (.12, .16, .10)), ((.09, .55, -.09), (.12, .16, .10)), ((-.05, .575, -.155), (.11, .045, .05), (0, 0, 18)), ((.05, .575, -.155), (.11, .045, .05), (0, 0, -18))], "G_GlazeWhite", .012, 1200, 3)
    for s in (-1, 1):
        m.ball((s * .052, .655, -.125), (.034, .040, .022), "G_Eye", 10); m.tube([(s * .085, .695, -.115), (s * .05, .705, -.128), (s * .02, .692, -.13)], [.010, .013, .008], "G_GlazeWhite", 6, 3)
        m.tube([(s * .15, .47, 0), (s * .25, .38, -.03), (s * .235, .32, -.14)], [.062, .058, .054], "G_GlazeBlue", 12, 4); m.ring((s * .235, .322, -.137), .046, .014, "G_GlazeWhite", "z", 16, 8); m.ball((s * .23, .315, -.175), (.082, .082, .082), "G_GlazeSkin", 12)
    m.lathe((0, .715, -.005), [(.150, -.035), (.168, -.02), (.170, .01), (.155, .03)], "G_GlazeRed", 32, None, 1, 60, (False, False)); m.tube([(0, .73, -.005), (0, .87, .01), (.02, 1.0, .05), (.05, 1.10, .11), (.055, 1.13, .19)], [.152, .115, .070, .035, .012], "G_GlazeRed", 24, 5, repeat=1)
    m.tube([(.235, .02, -.185), (.235, .72, -.175)], .014, "G_Timber", 8, 1, repeat=1, tile=.8); m.tube([(.235, .74, -.175), (.235, .72, -.175)], .02, "G_TimberDark", 8, 1); m.box((.235, .06, -.187), (.11, .15, .012), "G_Metal", .005); m.lathe((0, 0, 0), [(.27, 0), (.28, .015), (.26, .04), (.0, .045)], "G_Stone", 28, cap=(True, False)); return m

# ---------------------------------------------------------------- animals
def face(m, c, r, eye, gap, nose, mat="G_FurPink", y=0.0, out=.0):
    for s in (-1, 1): m.ball((c[0] + s * gap, c[1] + y, c[2] - r), (eye, eye * 1.12, eye * .6), "G_Eye", 14); m.ball((c[0] + s * gap - .15 * eye, c[1] + y + eye * .25, c[2] - r - eye * .27), (eye * .24, eye * .24, eye * .15), "G_GlazeWhite", 8)
@prop
def bunny():
    m = Model("bunny"); f = "G_FurBrown"
    m.moulded([((0, .30, .10), (.44, .50, .56)), ((0, .26, -.12), (.32, .40, .34)), ((-.17, .20, .16), (.20, .36, .42)), ((.17, .20, .16), (.20, .36, .42)), ((0, .55, -.24), (.29, .28, .33)), ((0, .50, -.36), (.18, .16, .16)), ((-.09, .53, -.32), (.12, .13, .14)), ((.09, .53, -.32), (.12, .13, .14)), ((0, .42, -.12), (.26, .24, .26)),
                ((-.08, .84, -.13), (.095, .46, .055), (12, 14, 7)), ((.08, .84, -.13), (.095, .46, .055), (-12, 14, -7)), ((-.09, .06, -.26), (.10, .11, .20)), ((.09, .06, -.26), (.10, .11, .20)), ((-.17, .045, -.02), (.12, .09, .34)), ((.17, .045, -.02), (.12, .09, .34))], f, .020, 3000, 5)
    m.moulded([((0, .27, -.255), (.22, .32, .10)), ((0, .485, -.405), (.13, .085, .10))], "G_FurCream", .016, 500, 4); m.moulded([((0, .27, .40), (.19, .19, .17)), ((.02, .32, .43), (.12, .12, .11))], "G_FurCream", .018, 260, 3)
    for s in (-1, 1): m.ball((s * .083, .85, -.163), (.050, .34, .022), "G_FurPink", 14, (-s * 12, 14, -s * 7)); m.ball((s * .118, .585, -.345), (.045, .055, .05), "G_Eye", 14); m.ball((s * .125, .600, -.366), (.012, .012, .012), "G_GlazeWhite", 8); [m.tube([(s * .05, .485, -.445), (s * .20, .485 + d, -.43)], [.003, .001], "G_FurCream", 4, 2) for d in (-.03, .01, .05)]
    m.ball((0, .525, -.452), (.045, .032, .03), "G_FurPink", 10); return m
@prop
def cat():
    m = Model("cat"); f = "G_FurGinger"
    m.moulded([((0, .27, .10), (.34, .46, .40)), ((0, .42, -.02), (.26, .46, .28), (0, -14, 0)), ((-.13, .15, .08), (.18, .28, .36)), ((.13, .15, .08), (.18, .28, .36)), ((-.075, .22, -.17), (.095, .44, .10)), ((.075, .22, -.17), (.095, .44, .10)), ((-.075, .035, -.20), (.10, .07, .15)), ((.075, .035, -.20), (.10, .07, .15)), ((-.15, .035, -.06), (.10, .07, .20)), ((.15, .035, -.06), (.10, .07, .20)),
                ((0, .72, -.10), (.29, .26, .27)), ((0, .675, -.21), (.15, .11, .10)), ((-.095, .855, -.08), (.095, .15, .045), (0, 0, 14)), ((.095, .855, -.08), (.095, .15, .045), (0, 0, -14)), ((0, .58, -.06), (.19, .20, .19))], f, .016, 3200, 4)
    m.tube([(0, .08, .26), (.18, .06, .34), (.30, .06, .16), (.27, .07, -.05), (.20, .09, -.14)], [.050, .052, .050, .044, .030], f, 12, 5, repeat=1, tile=.5); m.moulded([((0, .43, -.155), (.17, .28, .10)), ((-.035, .655, -.245), (.085, .065, .055)), ((.035, .655, -.245), (.085, .065, .055)), ((0, .625, -.215), (.09, .05, .06))], "G_FurCream", .013, 600, 4)
    for s in (-1, 1): m.ball((s * .066, .745, -.213), (.060, .058, .040), "G_LeafBig", 14); m.ball((s * .067, .745, -.231), (.020, .046, .014), "G_Eye", 10); m.ball((s * .062, .757, -.238), (.010, .010, .008), "G_GlazeWhite", 6); m.ball((s * .094, .850, -.104), (.050, .095, .012), "G_FurPink", 10, (0, 0, -s * 14)); [m.tube([(s * .05, .655, -.265), (s * .20, .655 + d, -.255)], [.003, .001], "G_FurCream", 4, 2) for d in (-.03, 0, .035)]; m.moulded([((s * .075, .04, -.245), (.088, .062, .075))], "G_FurCream", .012, 140, 2)
    m.ball((0, .688, -.268), (.034, .024, .02), "G_FurPink", 10); m.ring((0, .575, -.075), .108, .014, "G_BarrowPaint", "y", 28, 8); m.ball((0, .553, -.190), (.045, .045, .04), "G_Brass", 12); return m
@prop
def dog():
    m = Model("dog"); f = "G_FurGolden"
    m.moulded([((0, .50, .05), (.34, .36, .72)), ((0, .53, -.24), (.33, .42, .34)), ((-.115, .27, -.27), (.12, .50, .14)), ((.115, .27, -.27), (.12, .50, .14)), ((-.12, .33, .32), (.17, .38, .24)), ((.12, .33, .32), (.17, .38, .24)), ((-.125, .15, .38), (.10, .30, .12)), ((.125, .15, .38), (.10, .30, .12)), ((-.115, .04, -.31), (.12, .08, .19)), ((.115, .04, -.31), (.12, .08, .19)), ((-.125, .04, .34), (.12, .08, .19)), ((.125, .04, .34), (.12, .08, .19)),
                ((0, .73, -.34), (.25, .38, .26), (0, 24, 0)), ((0, .92, -.44), (.29, .27, .30)), ((0, .87, -.62), (.17, .14, .24)), ((0, .97, -.53), (.20, .10, .12))], f, .022, 3400, 5)
    for s in (-1, 1): m.moulded([((s * .155, .90, -.40), (.055, .25, .15), (0, 8, s * 10)), ((s * .14, 1.0, -.41), (.09, .08, .12))], "G_FurBrown", .014, 420, 3); m.ball((s * .070, .955, -.577), (.044, .046, .034), "G_Eye", 14); m.ball((s * .064, .966, -.594), (.011, .011, .010), "G_GlazeWhite", 6)
    m.moulded([((0, .54, .43), (.12, .12, .14)), ((0, .64, .52), (.10, .22, .13), (0, 35, 0)), ((0, .77, .60), (.085, .18, .10), (0, 15, 0))], f, .018, 420, 3); m.moulded([((0, .50, -.40), (.21, .32, .10)), ((0, .845, -.68), (.13, .08, .10))], "G_FurCream", .016, 420, 4)
    m.ball((0, .905, -.735), (.062, .045, .045), "G_Eye", 14); m.sheet((0, .812, -.66), (0, -.25, -1), (0, 1, 0), .13, .06, "G_LilyPetal", -.9, .4, lambda t: min(1, 1.3 - t * .5), 3, 4); m.tube([(-.13, .72, -.39), (0, .665, -.49), (.13, .72, -.39), (.10, .82, -.27), (0, .85, -.235), (-.10, .82, -.27), (-.13, .72, -.39)], .020, "G_ReelPaint", 8, 5); m.ball((0, .635, -.505), (.055, .055, .02), "G_Brass", 14); return m

# ---------------------------------------------------------------- the neighbours' houses, seen over the fence
def house(name, wall, roof, w, d, h, rise, trim, door):
    m = Model(name); m.box((0, h / 2, 0), (w, h, d), wall, .02); m.box((0, .15, 0), (w + .14, .32, d + .14), "G_Stone", .03); a = math.degrees(math.atan2(rise, d / 2)); L = math.hypot(rise, d / 2) + .55
    for s in (-1, 1):
        P = np.array([(s * w / 2 + x, y, z) for x in (-.02, .02) for y, z in ((h, -d / 2), (h, d / 2), (h + rise, 0))]); F = [[0, 1, 2], [5, 4, 3], [0, 3, 4, 1], [1, 4, 5, 2], [2, 5, 3, 0]]; m.add(P, F, m.box_uv(P, F, wall), wall, 30)
        c = V3(0, h + rise / 2 - .02, s * d / 4) + V3(0, -.12, s * .15); m.box(c, (w + .9, .16, L), roof, .02, (0, s * a, 0)); m.box((0, h - .22, s * (d / 2 + .36)), (w + .9, .16, .05), trim, .01); m.tube([(-w / 2 - .45, h - .26, s * (d / 2 + .45)), (w / 2 + .45, h - .26, s * (d / 2 + .45))], .09, "G_Iron", 8, 1); m.tube([(w / 2 - .15, h - .3, s * (d / 2 + .3)), (w / 2 - .15, h - .8, s * (d / 2 + .08)), (w / 2 - .15, .1, s * (d / 2 + .08))], .06, "G_Iron", 8, 2)
        for q in (-1, 1): m.box((s * (w / 2 + .42), h + rise / 2 - .06, q * d / 4 + q * .1), (.07, .24, L), trim, .01, (0, q * a, 0))
    m.tube([(-w / 2 - .46, h + rise + .06, 0), (w / 2 + .46, h + rise + .06, 0)], .11, roof, 8, 1); m.box((w * .28, h + rise + .15, d * .10), (.8, 1.9, .7), "G_Bricks", .02); m.box((w * .28, h + rise + 1.12, d * .10), (.94, .14, .84), "G_Stone", .02); [m.lathe((w * .28 + x, h + rise + 1.18, d * .10), [(.13, 0), (.11, .34), (.14, .36), (.14, .42)], "G_Terracotta", 12) for x in (-.2, .2)]
    for s in (-1, 1):
        for x in (-w * .32, 0, w * .32): window(m, (x, h * .74, s * (d / 2 + .01)), 1.05, 1.25, s, trim, depth=.10)
        for x in (-w * .32, w * .32): window(m, (x, h * .27, s * (d / 2 + .01)), 1.35, 1.35, s, trim, depth=.10)
    m.box((0, 1.12, -d / 2 - .03), (1.0, 2.1, .10), door, .02); [m.box((x, 1.2, -d / 2 - .05), (.14, 2.4, .16), trim, .02) for x in (-.58, .58)]; m.box((0, 2.32, -d / 2 - .05), (1.3, .16, .16), trim, .02); m.box((0, 2.62, -d / 2 - .45), (1.9, .10, .95), roof, .02, (0, 14, 0)); m.box((0, .10, -d / 2 - .5), (1.6, .2, .9), "G_Stone", .03); m.ball((.36, 1.1, -d / 2 - .1), (.09, .09, .09), "G_Brass", 10)
    spots = [(-w / 2 + R(.05, 2.1) * (1 - y / h), y) for y in np.linspace(.2, h * .85, 90)]
    clear = lambda x, y: all(abs(x + w * .32) > ww / 2 + .42 or abs(y - h * hh) > ww / 2 + .55 for ww, hh in ((1.35, .27), (1.05, .74)))
    ivy(m, [((x, y, -d / 2 - .03), (0, .1, -1)) for x, y in spots if clear(x, y)] + [((-w / 2 + R(.0, .3), y, -d / 2 - .03), (-.3, .1, -1)) for y in np.linspace(.2, h * .9, 16)], .72, "G_IvySpray", .1); return m
@prop
def house_a(): return house("house_a", "G_Bricks", "G_RoofTiles", 8.4, 6.4, 5.6, 2.6, "G_White", "G_DoorPaint")
@prop
def house_b(): return house("house_b", "G_Render", "G_Slate", 7.4, 6.8, 5.4, 3.2, "G_White", "G_BarrowPaint")

# ---------------------------------------------------------------- build and export
def exists(n): return not ONLY or n in ONLY
bounds = {}; old = os.path.join(OUT, "bounds.txt")
if ONLY and os.path.exists(old): bounds = {l.split()[0]: l.strip() for l in open(old) if l.strip()}
made = {}; total = 0
for kind, table in (("world", WORLD), ("unit", UNIT), ("prop", PROPS)):
    for name, f in table.items():
        if not exists(name): continue
        random.seed(sum(map(ord, name)) * 7); size = None
        if kind == "unit": f, size = f
        m = f(); o = m.build(ground=kind != "unit", unit=size); made[name] = (kind, o, size); total += m.tris; mw = np.array([v.co[:] for v in o.data.vertices]); lo, hi = mw.min(0), mw.max(0); c, s = (lo + hi) / 2, hi - lo
        if kind != "prop": bounds[name] = "%s %.4f %.4f %.4f %.4f %.4f %.4f" % (name, c[0], c[2], c[1], s[0], s[2], s[1])
        print("MODEL %-22s %6d tris %2d materials  %.2f x %.2f x %.2f" % (name, m.tris, len(o.data.materials), s[0], s[2], s[1]))
        if "nobounds" in args: continue                          # pictures only
        bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o
        bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, name + ".fbx"), use_selection=True, apply_scale_options="FBX_SCALE_ALL", axis_forward="-Z", axis_up="Y", object_types={"MESH"}, mesh_smooth_type="OFF", bake_space_transform=True, colors_type="LINEAR", path_mode="STRIP")
if "garden_bird_bath" in bounds:                                    # CustomDress.cs measures this one to learn how Unity imports Blender's models
    b = [float(x) for x in bounds["garden_bird_bath"].split()[1:]]; assert abs(b[4] - 1.3) < .002 and abs(b[2] + 4) < .02, b
if "nobounds" not in args:
  with open(old, "w", newline="\n") as fh: fh.write("\n".join(bounds.values()) + "\n")
print("TOTAL", len(made), "models", total, "tris")

if "nopics" not in args:
    exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "garden_pictures.py"), encoding="utf-8").read())
