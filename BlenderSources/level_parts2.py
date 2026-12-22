"""Plants, stone, snow, spooky things, the moon base, the pirate ship and the circus. Same rules as level_parts.py."""
from level_parts import *

# ---------------------------------------------------------------- wood, stone and plants
def stone(m, w, h, d, mat="B_Crag", flat=True, moss=False, rough=.20, detail=3):
    """A chunky boulder that fills its shape: flat enough on top to stand on and broad at the bottom."""
    import bmesh; bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=max(3, detail + (max(w, h, d) > 3)), radius=1.0); V = np.array([v.co[:] for v in bm.verts]); F = [[v.index for v in f.verts] for f in bm.faces]; bm.free(); r = random.Random(R(0, 1)); off = Vector((R(0, 50), R(0, 50), R(0, 50)))
    V = V / (np.abs(V) ** 3.2).sum(1)[:, None] ** (1 / 3.2)
    for _ in range(7): q = V3(r.gauss(0, 1), r.gauss(0, .55), r.gauss(0, 1)); q /= np.linalg.norm(q); over = V @ q - r.uniform(.88, 1.06); V -= np.outer(np.maximum(over, 0) * .9, q)
    V *= np.array([1 + rough * .55 * noise.fractal(Vector(p) * 1.5 + off, 1.0, 2.0, 4) for p in V])[:, None]; V /= np.abs(V).max(0); V[:, [0, 2]] *= (1.0 - .10 * V[:, 1])[:, None]
    if flat: V[:, 1] = np.where(V[:, 1] > .80, .97 + (V[:, 1] - .80) * .15, V[:, 1] * (.97 / .80) * np.where(V[:, 1] > 0, 1, .80 / .97))
    V = V * V3(w, h, d) / 2; m.add(V, F, m.box_uv(V, F, mat), mat, 34)
    if moss: [m.card((cos(a) * k * w, h * .5 + R(-.04, .02), sin(a) * k * d), R(.4, .7), (R(-.3, .3), 1, R(-.3, .3)), "G_HedgeSpray", (0, 1, 0), wind=.05) for a, k in [(R(0, TAU), math.sqrt(R(.1, 1)) * .46) for _ in range(30)]]
def moonrock(m, w, h, d, flat=True): stone(m, w, h, d, "B_Moon", flat, rough=.16, detail=2 if max(w, d) < 3 else 3)
def stump(m, w, h, d):
    """A sawn stump whose roots spread out of the trunk itself."""
    r = w / 2; ph = R(0, 6); n = 60
    def wob(a, y): t = max(0, 1 - y / (h * .55)); return 1 + .035 * sin(a * 7 + ph) + .02 * sin(a * 13 + y * 3) + t ** 2.2 * (.10 + .62 * max(0, cos((a * 5 + ph) / 1.0)) ** 3)
    m.lathe((0, -h / 2, 0), [(r * 1.0, -.06), (r * .99, h * .06), (r * .97, h * .16), (r * .95, h * .3), (r * .93, h * .5), (r * .94, h * .92), (r * .90, h)], "G_Bark", n, wob, cap=(False, False), smooth=75); m.ringcap((0, h / 2 - .003, 0), r * .905, lambda a, y: wob(a, h), n=n)
def log(m, w, h, d):
    """Along the longest side."""
    s = (w, h, d); i = int(np.argmax(s)); L = s[i]; o = [k for k in range(3) if k != i]; ph = R(0, 6); rings = []; N = 26
    for t in np.linspace(-.5, .5, 13):
        ring = []
        for k in range(N): a = k / N * TAU; q = 1 + .035 * sin(a * 5 + ph) + .025 * sin(a * 9 + t * 14); p = [0, 0, 0]; p[i] = t * L; p[o[0]] = cos(a) * s[o[0]] / 2 * q; p[o[1]] = sin(a) * s[o[1]] / 2 * q; ring.append(p)
        rings.append(ring)
    m.loft(rings, "G_Bark", capm="G_Rings", smooth=70)
    for t, a in ((-.22, 1.9), (.12, 4.2), (.3, 1.2)):
        p = np.zeros(3); p[i] = t * L; q = np.zeros(3); q[o[0]], q[o[1]] = cos(a) * s[o[0]] / 2, sin(a) * s[o[1]] / 2
        if o[1] == 1 and q[1] > 0 or o[0] == 1 and q[0] > 9: q[1] *= .3
        m.tube([p + q * .8, p + q * 1.35], [w * .11, w * .09], "G_Bark", 8, 1, capm="G_Rings")
def bigtrunk(m, w, h, d):
    r = w / 2; ph = 1.3; wob = lambda a, y: 1 + .07 * sin(a * 4 + ph + y * .15) + .045 * sin(a * 9 - y * .3) + .02 * sin(a * 17)
    m.lathe((0, -h / 2, 0), [(r * 1.5, 0), (r * 1.22, .35), (r * 1.06, .9), (r, 2), (r * .98, h * .5), (r * .94, h * .8), (r * .80, h)], "G_Bark", 44, wob, smooth=70)
    for i in range(7): a = i / 7 * TAU + .3; m.tube([(cos(a) * r * .8, -h / 2 + 1.0, sin(a) * r * .8), (cos(a) * r * 1.35, -h / 2 + .3, sin(a) * r * 1.35), (cos(a) * r * 2.1, -h / 2 - .03, sin(a) * r * 2.1)], [.34, .28, .08], "G_Bark", 9, 4, (False, False))
def branchstep(m, w, h, d):
    """A branch to stand on: a split limb with a flat top."""
    wide = w >= d; L, K = (w, d) if wide else (d, w); n = len(m.pieces); rings = []; N = 18
    for t in np.linspace(-.5, .5, 9): rings.append([(t * L, h / 2 if sin(a) > -.05 else h / 2 + sin(a) * h * (.95 + .1 * sin(t * 9 + a * 3)), cos(a) * K / 2 * (1 + .04 * sin(t * 11))) for a in [k / N * TAU for k in range(N)]])
    m.loft(rings, "G_Bark", capm="G_Rings", smooth=60); m.box((0, h / 2 - .004, 0), (L * .97, .012, K * .84), "G_Timber", .003)
    if not wide: m.move(n, (90, 0, 0))
def leafball(m, w, h, d, spray="G_OakSpray", core="G_TreeLeaves", n=150, size=1.9):
    m.rock((0, 0, 0), (w * .80, h * .80, d * .80), core, .25, 3, smooth=80, tint=.62)
    for i in range(n): y = 1 - (i + .5) / n * 2; r = math.sqrt(1 - y * y); a = i * 2.39996; f = V3(cos(a) * r, y, sin(a) * r); m.card(f * V3(w, h, d) / 2 * R(.86, 1.0), size * R(.8, 1.2), f + V3(R(-.35, .35), R(-.1, .5), R(-.35, .35)), spray, f, wind=.6, tint=.72 + .28 * (y + 1) / 2)
def hedge(m, w, h, d):
    m.soft((0, -.03, 0), (w * .95, h * .95, d * .9), "G_HedgeLeaves", .2, 3, n=2, tint=.6); s = .62
    for ax, sg in ((2, -1), (2, 1), (1, 1), (0, -1), (0, 1)):
        o = [k for k in range(3) if k != ax]; S = (w, h, d); A, B = max(1, round(S[o[0]] / .42)), max(1, round(S[o[1]] / .42)); f = np.zeros(3); f[ax] = sg
        for i in range(A):
            for j in range(B): p = np.zeros(3); p[ax] = sg * S[ax] / 2 * .98; p[o[0]] = ((i + .5) / A - .5) * S[o[0]] + R(-.08, .08); p[o[1]] = ((j + .5) / B - .5) * S[o[1]] + R(-.08, .08); m.card(p, s * R(.85, 1.2), f + V3(R(-.3, .3), R(-.1, .4), R(-.3, .3)), "G_HedgeSpray", f, wind=.15, tint=.78 + .22 * (p[1] / h + .5))
def plantleaves(m, w, h, d, n=16):
    for i in range(n):
        a = i * 2.4; up = R(.5, 1.9); p = (0, -h * .5, 0); q = V3(cos(a) * w * .30, h * R(-.1, .25), sin(a) * w * .30); m.tube([p, q * V3(.6, .7, .6), q], [.03, .018], "G_Stalk", 5, 3, (False, False), wind=.2); m.sheet(q, (cos(a), up * .5, sin(a)), (0, 1, 0), h * R(.36, .5), w * .26, "G_LeafBig", -1.1, .35, lambda t: sin(pi * min(1, t * .9 + .1)) ** .8, 5, 7, (.2, .5))
def palmplant(m, w, h, d, n=13):
    for i in range(n): a = i * 2.4; u = 1.7 - i / n * 1.3; m.sheet((0, -h * .45, 0), (cos(a), u, sin(a)), (0, 1, 0), h * R(.85, 1.1), w * .34, "G_Palm", -1.5, .25, lambda t: 1, 3, 8, (0, .6))
def fern(m, w, h, d): [m.sheet((0, -h / 2, 0), (cos(i / 9 * TAU), .9, sin(i / 9 * TAU)), (0, 1, 0), w * .62, w * .26, "G_Fern", -1.4, .2, lambda t: 1, 2, 5, (0, .4)) for i in range(9)]
def stem(m, w, h, d): i = int(np.argmax((w, h, d))); m.bar("xyz"[i], -max(w, h, d) / 2, max(w, h, d) / 2, min(w, h, d) * .5, "G_Stalk", seg=10, bevel=0)
def leaf(m, w, h, d): m.sheet((-w / 2, 0, 0), (1, .25, 0), (0, 1, 0), w * 1.1, d * 1.25, "G_LeafBig", -.7, .35, None, 5, 7); m.sheet((-w / 2, -.004, 0), (1, .25, 0), (0, 1, 0), w * 1.1, d * 1.25, "G_LeafBig", -.7, .35, None, 5, 7)
def blossoms(m, w, h, d):
    """A bunch of small flowers in the shape's own colour, on stalks."""
    for i in range(5):
        a = i * 2.4; r = .30 * math.sqrt(i / 4); c = V3(cos(a) * r * w, h * (.34 - r * .5), sin(a) * r * d); f = V3(cos(a) * r * 1.9, 1, sin(a) * r * 1.9); x, y = frame(f); f = f / np.linalg.norm(f); m.tube([(0, -h * .5, 0), c * V3(.6, 0, .6), c], w * .018, "G_Stalk", 5, 3, (False, False))
        for q, (k, L, up) in enumerate(((7, .25, .22), (7, .19, .7))):
            for j in range(k): b = (j + q * .5) / k * TAU; m.sheet(c, x * cos(b) + y * sin(b) + f * up, f, w * L, w * L * .62, "B_Petal", -.55, .35, lambda t: sin(pi * min(1, .12 + t * .80)) ** .6, 4, 5, (.3, .3))
        m.egg(c + f * w * .025, (w * .10, w * .07, w * .10), "G_Yellow", 10)
    [m.sheet((cos(b) * w * .02, -h * .46, sin(b) * d * .02), (cos(b), 1.0, sin(b)), (0, 1, 0), w * .52, w * .2, "G_LeafBig", -1.1, .3, None, 4, 6) for b in np.linspace(0, TAU, 7)[:-1]]
def rosehead(m, w, h, d, mat="B_Petal"):
    for ring, (n, k, up) in enumerate(((5, .52, .5), (5, .44, 1.0), (4, .34, 1.9), (3, .22, 4))): [m.sheet((0, -h * .25, 0), (cos(i / n * TAU + ring), up, sin(i / n * TAU + ring)), (0, 1, 0), w * k * 1.35, w * k * 1.15, mat, .9, .6, lambda t: min(1, .35 + t * 1.4), 5, 5) for i in range(n)]
    m.sheet((0, -h * .1, 0), (.1, 1, 0), (1, 0, 0), h * .5, w * .16, mat, 1.5, 1, None, 4, 4)
def sunflower(m, w, h, d):
    r = w / 2; y = h / 2; m.lathe((0, -h / 2, 0), [(r * .25, 0), (r * .50, h * .4), (r * .56, h * .8), (r * .52, h * .97), (.01, h)], "G_Bark" if False else "G_Soil", 28, cap=(True, False))
    for ring, (n, L, dy, up) in enumerate(((20, .95, .55, .05), (20, .85, .72, .28))): [m.sheet((cos(a) * r * .45, -h / 2 + h * dy, sin(a) * r * .45), (cos(a), up, sin(a)), (0, 1, 0), r * L, r * .30, "G_Yellow", -.35, .35, None, 3, 5) for a in [(i + ring * .5) / n * TAU for i in range(n)]]
    for i in range(70): a = i * 2.39996; q = r * .5 * math.sqrt((i + .5) / 70); m.egg((cos(a) * q, h / 2 + .012, sin(a) * q), (.075, .05, .075), "G_Orange" if i > 48 else "G_FurDark", 5)
def gianttulip(m, w, h, d):
    for ring, (n, k, L, W, up) in enumerate(((3, .10, 1.05, .95, .85), (3, .06, .95, .85, 1.1))): [m.sheet((cos(a) * w * k, -h * .5, sin(a) * w * k), (cos(a), up, sin(a)), (0, 1, 0), h * 1.55 * L, w * .62 * W, "B_Petal", .95, .65, lambda t: sin(pi * min(1, .22 + t * .72)) ** .7, 7, 9) for a in [(i + ring * .5) / n * TAU for i in range(n)]]
    m.dome((0, -h * .5, 0), w * .22, h * .3, "G_LeafBig", 14, 3); [m.rod((cos(a) * .1, -h * .3, sin(a) * .1), (cos(a) * .2, h * .3, sin(a) * .2), .03, "G_Yellow", 6) for a in np.linspace(0, TAU, 6)]
def basket(m, w, h, d):
    r = w / 2; m.lathe((0, -h / 2, 0), [(r * .55, 0), (r * .85, h * .35), (r * .98, h * .8), (r, h), (r * .92, h), (r * .88, h * .8)], "G_Basket", 32, cap=(True, False)); m.torus((0, h / 2, 0), r * .98, .07, "G_Wicker", "y", 32, 8); m.dome((0, h * .3, 0), r * .9, .12, "G_Moss" if "G_Moss" in SPEC else "G_Soil", 20, 3)
    for i in range(3): a = i / 3 * TAU; m.rod((cos(a) * r, h / 2, sin(a) * r), (0, h / 2 + 1.9, 0), .015, "G_Iron", 5)
def trailing(m, w, h, d):
    for i in range(26): a = i * 2.4; r = R(.28, .5) * w; L = R(.6, 1.3) * h; P = [(cos(a) * r * .9, h * .75, sin(a) * r * .9), (cos(a) * r * 1.12, h * .5, sin(a) * r * 1.12), (cos(a) * r * 1.16, h * .5 - L, sin(a) * r * 1.16)]; m.tube(P, [.014, .006], "G_Stalk", 4, 3, (False, False)); Q = curve(P, 3); [m.sheet(q, (cos(a + s), -.2, sin(a + s)), (0, 1, 0), .16, .11, "G_LeafBig" if (k + i) % 3 else "B_Petal", -.5, .3, None, 3, 3) for k, q in enumerate(Q) for s in (-1, 1)]
    for i in range(18): a = i * 2.4; r = .46 * w * math.sqrt((i + .5) / 18); c = V3(cos(a) * r, h * .85 + .12 * cos(r * 3), sin(a) * r); [m.sheet(c, (cos(b), .4, sin(b)), (0, 1, 0), .13, .11, "B_Petal", -.4, .3, None, 3, 3) for b in np.linspace(0, TAU, 6)[:-1]]
def vase(m, w, h, d): r = w / 2; m.lathe((0, -h / 2, 0), [(r * .55, 0), (r * .58, h * .02), (r * .8, h * .12), (r, h * .34), (r * .86, h * .56), (r * .46, h * .78), (r * .44, h * .86), (r * .66, h * .99), (r * .62, h), (r * .4, h * .88)], "B_Glaze", 36, cap=(True, False)); [m.torus((0, -h / 2 + h * y, 0), r * k, .022, "G_Gold", "y", 36, 5) for y, k in ((.5, .93), (.8, .455), (.985, .65))]
def bucket(m, w, h, d, stripes=False): r = w / 2; m.lathe((0, -h / 2, 0), [(r * .74, 0), (r * .77, h * .05), (r * .97, h * .94), (r, h), (r * .94, h), (r * .74, h * .1)], "B_Metal" if not stripes else "B_Enamel", 32, cap=(True, False)); [m.torus((0, -h / 2 + h * y, 0), r * (.77 + .2 * y), .025, "G_Steel" if not stripes else "G_Gold", "y", 32, 6) for y in (.06, .35, .7, .985)]; m.tube([(-r, h * .42, 0), (-r * .85, h * .1, -r * .75), (0, -h * .02, -r * 1.12), (r * .85, h * .1, -r * .75), (r, h * .42, 0)], .022, "G_Iron", 6, 5)
def wateringcan(m, w, h, d): r = w / 2; m.lathe((0, -h / 2, 0), [(r * .96, 0), (r, .05), (r * .96, .1), (r * .94, h * .9), (r * .98, h * .95), (r * .6, h), (r * .5, h)], "B_Metal", 36); [m.torus((0, h * y, 0), r * .965, .03, "B_Metal", "y", 36, 6) for y in (-.2, .22)]
def cancurve(m, w, h, d): m.tube([(0, -h * 3, -d / 2), (0, h * .6, -d * .36), (0, h * 1.1, 0), (0, h * .6, d * .36), (0, -h * 3, d / 2)], .10, "B_Metal", 10, 5)
def canspout(m, w, h, d): m.bar("x", -w / 2, w / 2, h * .62, "B_Metal", r2=h * .36, seg=18, bevel=.0); m.lathe((0, 0, 0), [(h * .36, w / 2 - .02), (h * .95, w / 2 + .18), (h * .95, w / 2 + .22), (.01, w / 2 + .26)], "B_Metal", 20, cap=(False, False)); p = m.pieces[-1]; p["v"] = p["v"][:, [1, 0, 2]]
def crate(m, w, h, d, mat="B_Timber"):
    f = min(w, h, d); t = f * .055; b = f * .15; m.box((0, 0, 0), (w - t * 2, h - t * 2, d - t * 2), mat, .01, tint=.6); n = 5
    for ax in (0, 2):
        W = d if ax == 0 else w
        for s in (-1, 1):
            for i in range(n): u = (i - (n - 1) / 2) * (W - t * 2) / n; c = [0, 0, 0]; c[ax] = s * ((w, h, d)[ax] / 2 - t * 1.3); c[2 - ax] = u; z = [0, h - t * 2, 0]; z[ax] = t; z[2 - ax] = (W - t * 2) / n - .012; m.box(c, z, mat, .008, tint=R(.8, .95))
            for y in (-1, 1): c = [0, y * (h / 2 - b / 2), 0]; c[ax] = s * ((w, h, d)[ax] / 2 - t / 2); z = [0, b, 0]; z[ax] = t; z[2 - ax] = W; m.box(c, z, mat, .012)
            for q in (-1, 1): c = [0, 0, 0]; c[ax] = s * ((w, h, d)[ax] / 2 - t / 2); c[2 - ax] = q * (W / 2 - b / 2); z = [0, h - b * 2, 0]; z[ax] = t; z[2 - ax] = b; m.box(c, z, mat, .012); [m.egg((c[0] + (s * t * .5 if ax == 0 else 0), y * (h / 2 - b / 2), c[2] + (s * t * .5 if ax == 2 else 0)), (.035,) * 3, "G_Iron", 6) for y in (-1, 1)]
            c = [0, 0, 0]; c[ax] = s * ((w, h, d)[ax] / 2 - t * .6); L = math.hypot(W - b * 2, h - b * 2); A = math.degrees(math.atan2(h - b * 2, W - b * 2)); m.box(c, (L, b * .85, t * .8) if ax == 2 else (t * .8, b * .85, L), mat, .01, (0, 0, A) if ax == 2 else (0, A, 0), tint=.92)
    for s in (-1, 1): [m.box((0, s * (h / 2 - t / 2), (i - 2) * d / 5), (w, t, d / 5 - .012), mat, .008, tint=R(.88, 1)) for i in range(5)]
def barrel(m, w, h, d, mat="B_Timber"):
    r = w / 2; n = 18; prof = [(0, .82), (.08, .88), (.25, .96), (.5, 1), (.75, .96), (.92, .88), (1, .82)]; m.lathe((0, -h / 2, 0), [(r * b * .98, a * h) for a, b in prof], mat, n * 3, lambda a, y: 1 - .018 * (abs(((a / TAU * n) % 1) - .5) > .4), cap=(False, False), smooth=35)
    for e in (-1, 1): m.cyl((0, e * h / 2 - (.05 if e > 0 else 0), 0), r * .81, r * .81, .05, mat, 28, .004); [m.box((x, e * h / 2 + .001, 0), (.012, .006, 2 * math.sqrt(max(.01, (r * .80) ** 2 - x * x))), "G_Matt", .001) for x in np.linspace(-r * .55, r * .55, 5)]
    for y, k in ((.09, .90), (.30, .985), (.70, .985), (.91, .90)): m.lathe((0, -h / 2 + y * h, 0), [(r * k, -.04), (r * k * 1.02, -.035), (r * k * 1.02, .035), (r * k, .04)], "G_Iron", 32, cap=(False, False))
    m.egg((r * .99, 0, 0), (.06, .13, .13), "G_OakDark", 10)
def post(m, w, h, d, mat="B_Wood"): b = min(w, d) * .12; m.box((0, 0, 0), (w * .84, h, d * .84), mat, b); [m.soft((0, y, 0), (w * k, t, d * k), mat, b, 2) for y, t, k in ((-h / 2 + h * .045, h * .09, 1.1), (h / 2 - h * .025, h * .05, 1.1), (h / 2 - h * .075, h * .025, 1.0))]
def slab(m, w, h, d, mat="B_Stone"): m.soft((0, 0, 0), (w, h, d), mat, min(h * .35, .08), 3)
def column(m, w, h, d, mat="B_Marble", flutes=14):
    r = w / 2; q = min(.35, h * .12); m.box((0, -h / 2 + q * .25, 0), (w * 1.2, q * .5, d * 1.2), mat, .03); m.torus((0, -h / 2 + q * .72, 0), r * .92, q * .22, mat, "y", 28, 8); H = h - q * 2; m.lathe((0, -h / 2 + q, 0), [(r * .92, 0), (r * .92, .02), (r * .84, H)], mat, flutes * 4, lambda a, y: 1 - .055 * max(0, sin(a * flutes)) ** .6, cap=(False, False), smooth=50)
    m.torus((0, h / 2 - q * .8, 0), r * .88, q * .16, mat, "y", 28, 7); m.lathe((0, h / 2 - q * .75, 0), [(r * .84, 0), (r * 1.12, q * .35)], mat, 28, cap=(False, False)); m.box((0, h / 2 - q * .2, 0), (w * 1.22, q * .4, d * 1.22), mat, .03)
def lintel(m, w, h, d, mat="B_Wood"): m.box((0, -h * .08, 0), (w * .94, h * .62, d * .82), mat, .03); m.soft((0, h * .37, 0), (w * 1.06, h * .26, d * 1.08), mat, .06, 3); m.soft((0, h * .18, 0), (w * 1.0, h * .14, d * .94), mat, .04, 2); m.soft((0, -h * .42, 0), (w * .98, h * .16, d * .92), mat, .04, 2); [m.star((x, -h * .08, s * d * .42), h * .2, "G_Gold", "z", .06) for x in (-w * .38, w * .38) for s in (-1, 1)]
def fountain(m, w, h, d):
    r = w / 2; m.lathe((0, -h / 2, 0), [(r * .94, 0), (r * .96, h * .12), (r * .86, h * .25), (r * .88, h * .68), (r * .98, h * .78), (r, h * .86), (r, h * .96), (r * .97, h), (r * .87, h), (r * .85, h * .8)], "B_Marble", 56, cap=(True, False)); m.disc((0, h * .30, 0), r * .86, "G_TilePool" if False else "B_Marble", 40)
    for i in range(16): a = i / 16 * TAU; m.soft((cos(a) * r * .87, -h * .03, sin(a) * r * .87), (.06, h * .36, .34), "B_Marble", .02, 2, (-math.degrees(a), 0, 0))
def splash(m, w, h, d): [m.tube([(0, -h * .5, 0), (cos(a) * w * .25, h * .45, sin(a) * w * .25), (cos(a) * w * .75, h * .15, sin(a) * w * .75), (cos(a) * w * 1.0, -h * .75, sin(a) * w * 1.0)], [.035, .03, .022, .01], "G_Pane", 6, 5) for a in np.linspace(0, TAU, 11)[:-1]]; m.tube([(0, -h * .5, 0), (0, h * .9, 0)], [.05, .015], "G_Pane", 8, 2)
def plinth(m, w, h, d): column(m, w * .82, h, d * .82, "B_Marble", 16); m.cyl((0, h / 2 - .1, 0), w / 2, w / 2, .1, "B_Marble", 36, .03)
def roof(m, w, h, d, snow=False, mat="B_Boards"):
    """A slope of overlapping tiles running down along z; snow leaves the edge of them showing."""
    n = max(3, round(d / .42)); k = d / n
    if snow:
        m.box((0, -h * .30, 0), (w, h * .4, d), "G_Slate", .02); nx, nz = 24, 12; P = []; r2 = random.Random(3)
        for e in (1, 0):
            for j in range(nz + 1):
                for i in range(nx + 1): u, v = i / nx * 2 - 1, j / nz * 2 - 1; edge = min(1, (1 - max(abs(u), abs(v))) * 7); P.append((u * w * .515, (h * .5 if e else -h * .12) - (0 if not e else (1 - edge) ** 2 * h * .4), v * d * .508 + (.05 * sin(i * 1.7) if j in (0, nz) else 0)))
        s = (nx + 1) * (nz + 1); F = [[j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i] for j in range(nz) for i in range(nx)]; F += [[a + s for a in f][::-1] for f in F]; edge = [i for i in range(nx + 1)] + [j * (nx + 1) + nx for j in range(1, nz + 1)] + [nz * (nx + 1) + i for i in range(nx - 1, -1, -1)] + [j * (nx + 1) for j in range(nz - 1, 0, -1)]
        F += [[edge[q], edge[(q + 1) % len(edge)], edge[(q + 1) % len(edge)] + s, edge[q] + s][::-1] for q in range(len(edge))]; P = np.array(P); m.add(P, F, m.box_uv(P, F, "G_Snow"), "G_Snow", 80)
        for e in (-1, 1): [m.lathe((x, -h * .4, e * d * .505), [(.045 * R(.7, 1.2), 0), (.025, -.12), (.002, -R(.2, .45))], "G_Ice", 7, cap=(True, False)) for x in np.linspace(-w * .47, w * .47, 15) + r2.uniform(-.05, .05)]
        return
    m.box((0, -h * .25, 0), (w * .98, h * .5, d), mat, .01, tint=.6)
    for i in range(n): z = -d / 2 + k * (i + .5); m.box((0, h * .2, z), (w, h * .3, k * 1.12), mat, .01, (0, 5, 0), tint=R(.85, 1))
def cottage(m, w, h, d):
    """Plaster walls in a timber frame on a stone footing."""
    m.box((0, 0, 0), (w - .06, h, d - .06), "B_Plaster", .02); m.soft((0, -h / 2 + .18, 0), (w + .10, .40, d + .10), "G_Castle", .06, 2)
    for x in (-1, 1):
        for z in (-1, 1): m.box((x * w / 2, .1, z * d / 2), (.26, h - .3, .26), "G_OakDark", .03)
        for y in (h / 2 - .12, .15): m.box((0, y, x * d / 2), (w, .2, .12), "G_OakDark", .02); m.box((x * w / 2, y, 0), (.12, .2, d), "G_OakDark", .02)
        for k in (-1, 1): m.box((k * w * .33, -h * .16, x * d / 2), (.16, h * .5, .10), "G_OakDark", .02, (0, 0, k * 34)); m.box((k * w * .12, h * .25, x * d / 2), (.15, h * .42, .10), "G_OakDark", .02)
        for k in (-1, 1): n = len(m.pieces); window(m, .9, .9, .12, 2, 2, "G_White"); m.move(n, (0 if x < 0 else 180, 0, 0), (k * w * .33, h * .24, x * (d / 2 + .02)))
def gable(m, w, h, d): m.box((0, 0, 0), (w, h, d), "B_Plaster", .02); [m.box((s * w * .5 * 0 - w * .5 * (s < 0), h * .5 * (s > 0), z * d / 2), (.14, h, .1) if s < 0 else (w, .14, .1), "G_OakDark", .02) for s in (-1, 1) for z in (-1, 1)]
def brickchimney(m, w, h, d, snow=True): m.box((0, -.05, 0), (w, h - .1, d), "B_Brick", .02); m.soft((0, h / 2 - .12, 0), (w * 1.2, .18, d * 1.2), "G_Castle", .03, 2); m.box((0, h / 2 - .28, 0), (w * 1.1, .1, d * 1.1), "B_Brick", .01); [m.lathe((x, h / 2 - .05, 0), [(.14, 0), (.12, .28), (.15, .30), (.15, .36), (.10, .36), (.10, .1)], "G_Terracotta", 14, cap=(True, False)) for x in (-.17, .17)]
def snowcap(m, w, h, d): m.soft((0, 0, 0), (w * 1.08, max(h, .1) * 1.6, d * 1.08), "G_Snow", .06, 3)
def tier(m, w, h, d):
    """One layer of a snowy fir. The game puts snow, lights and baubles on it."""
    r = w / 2; m.lathe((0, -h / 2, 0), [(r * .75, h * .05), (r * .92, h * .30), (r * .97, h * .94), (r * .9, h), (.01, h)], "G_PineCore", 40, cap=(True, False), tint=.6)
    N = round(r * 15)
    for ring, (y, k, s, up) in enumerate(((.10, .84, 1.5, -.45), (.38, .93, 1.5, -.2), (.70, .97, 1.4, .1))): [m.card((cos(a) * r * k, -h / 2 + h * y, sin(a) * r * k), s * R(.9, 1.15), (cos(a) + R(-.2, .2), up + R(-.2, .3), sin(a) + R(-.2, .2)), "G_PineSpray" if (i + ring) % 4 else "G_SnowSpray", (cos(a), .25, sin(a)), wind=.12, tint=.8 + .2 * y) for i, a in enumerate(np.linspace(0, TAU, N + 1)[:-1] + ring * .3 / r)]
def snowlayer(m, w, h, d):
    r = w / 2; m.lathe((0, -h / 2, 0), [(r, -.06), (r * 1.01, -.02), (r * .97, h), (.01, h)], "G_Snow", 48, lambda a, y: 1 + .025 * sin(a * 7) + .02 * sin(a * 13 + 1), cap=(False, False), smooth=70); N = round(r * 9)
    [m.card((cos(a) * r * .98, -.02, sin(a) * r * .98), R(.9, 1.3), (cos(a), .8, sin(a)), "G_SnowSpray", (0, 1, .1), wind=.12) for a in np.linspace(0, TAU, N + 1)[:-1]]
def bauble(m, w, h, d): m.egg((0, 0, 0), (w, h, d), "B_Glaze", 16); m.cyl((0, h * .46, 0), w * .13, w * .12, h * .14, "G_Gold", 8, 0); m.torus((0, h * .66, 0), w * .07, w * .02, "G_Gold", "z", 8, 4)
def lamppost(m, w, h, d, mat="G_Iron"): r = w / 2; m.lathe((0, -h / 2, 0), [(r * 2.4, 0), (r * 2.4, .10), (r * 1.9, .16), (r * 1.7, .45), (r * 1.1, .60), (r * 1.3, .70), (r * .8, .82), (r * .72, h * .7), (r * 1.2, h * .72), (r * .7, h * .76), (r * .6, h * .95), (r * 1.6, h)], mat, 18, lambda a, y: 1 + (.05 * cos(a * 8) if y < .5 else 0)); m.rod((-.34, h * .27, 0), (.34, h * .27, 0), r * .3, mat); [m.egg((s * .36, h * .27, 0), (r * .9,) * 3, "G_Gold", 8) for s in (-1, 1)]
def lantern(m, w, h, d, mat="G_Iron"):
    m.box((0, 0, 0), (w * .84, h * .84, d * .84), "G_GlowWarm", .02); [m.box((x * w * .45, 0, z * d * .45), (w * .1, h, d * .1), mat, .008) for x in (-1, 1) for z in (-1, 1)]; [m.box((0, y * h * .47, 0), (w * 1.08, h * .1, d * 1.08), mat, .01) for y in (-1, 1)]; m.lathe((0, h / 2, 0), [(w * .78, 0), (w * .62, h * .12), (w * .2, h * .34), (w * .08, h * .40), (w * .1, h * .5), (.01, h * .56)], mat, 4 * 4); m.soft((0, h * .62, 0), (w * .8, h * .12, d * .8), "G_Snow", .03, 2) if False else None
def sleigh(m, w, h, d):
    m.soft((0, 0, 0), (w, h, d), "B_Enamel", .12, 3); [m.tube([(s * w * .5, h * .5, -d * .48), (s * w * .52, h * 1.0, -d * .2), (s * w * .52, h * 1.0, d * .12), (s * w * .5, h * 1.5, d * .34), (s * w * .44, h * 2.4, d * .48), (s * w * .40, h * 2.6, d * .40)], .05, "G_Gold", 8, 5) for s in (-1, 1)]; [m.plate([(-d * .46, h * .2), (d * .40, h * .2), (d * .30, h * 1.35), (d * .1, h * .98), (-d * .2, h * .98), (-d * .46, h * 1.4)], "B_Enamel", .08, (s * w * .48, 0, 0), "x") for s in (-1, 1)]; m.plate([(-w * .45, 0), (w * .45, 0), (w * .40, h * 1.9), (-w * .40, h * 1.9)], "B_Enamel", .07, (0, h * .1, d * .46), turn=(0, -14, 0)); m.soft((0, h * .62, -d * .18), (w * .84, h * .34, d * .4), "G_KnitRed", .08, 3); [m.star((s * (w / 2 + .03), h * .5, 0), .2, "G_Gold", "x", .04) for s in (-1, 1)]
def runner(m, w, h, d): m.tube([(0, 0, -d * .5), (0, 0, d * .36), (0, h * .8, d * .50), (0, h * 3.2, d * .56), (0, h * 4.2, d * .50), (0, h * 3.6, d * .46)], w * .5, "G_Gold", 10, 5); [m.rod((0, 0, z * d), (0, h * 2.2, z * d * .9), w * .32, "G_Gold", 8) for z in (-.3, 0, .28)]
def jingle(m, w, h, d): m.ball((0, 0, 0), (w, h, d), "G_Gold", 32); m.torus((0, 0, 0), w * .497, .045, "G_Gold", "y", 36, 7); [m.box((0, -h * .30, 0), (w * .74, .05, .07) if a else (.07, .05, d * .74), "G_Matt", .01) for a in (0, 1)]; [m.egg((x * w * .3, -h * .36, z * w * .3), (.13, .13, .13), "G_Matt", 8) for x, z in ((1, 0), (-1, 0), (0, 1), (0, -1))]; m.torus((0, h * .56, 0), .13, .04, "G_Gold", "z", 18, 7)
def ribbonbow(m, w, h, d): m.bow((0, 0, 0), max(w, d) * 1.1, "B_Cloth", (0, 0, -1) if w >= d else (-1, 0, 0))
def topbow(m, w, h, d): m.bow((0, h * .4, 0), max(w, d) * 1.2, "B_Cloth", (0, .6, -1)); n = len(m.pieces); m.bow((0, h * .4, 0), max(w, d) * 1.0, "B_Cloth", (1, .6, 0), False)
def wreath(m, w, h, d):
    """Thin along x."""
    r = h * .5; m.torus((0, 0, 0), r * .8, r * .2, "G_PineCore", "x", 20, 6); [m.card((w * s * .4, cos(a) * r * .8, sin(a) * r * .8), r * .95, (s, cos(a) * .4, sin(a) * .4), "G_PineSpray", (s, 0, 0), wind=0) for a in np.linspace(0, TAU, 13)[:-1] for s in (-1, 1)]; [m.egg((s * .1, cos(a) * r * .8, sin(a) * r * .8), (.08,) * 3, "G_PlRed", 8) for a in np.linspace(0, TAU, 7)[:-1] for s in (-1, 1)]; [m.bow((s * .12, -r * .8, 0), r * .9, "G_ClRed", (s, 0, 0)) for s in (-1, 1)]
def bigstar(m, w, h, d): m.star((0, 0, 0), w * .82, "B_Glaze", "z", d * 1.2); m.star((0, 0, 0), w * .55, "G_GlowWarm", "z", d * 1.6)

# ---------------------------------------------------------------- haunted
def piano(m, w, h, d):
    """An old upright, keyboard at the front (-z), the lid's top flat."""
    q = "B_Wood"; m.box((0, 0, d * .12), (w, h, d * .76), q, .04); m.box((0, h / 2 + .62, d * .28), (w, 1.24, d * .44), q, .05); m.soft((0, h / 2 + 1.27, d * .26), (w * 1.04, .10, d * .52), q, .04, 3); [m.box((x * w * .26, h / 2 + .66, d * .05), (w * .40, .78, .05), q, .02, tint=1.0) for x in (-1, 1)]; [m.soft((x * w * .26, h / 2 + .66, d * .04), (w * .33, .62, .05), q, .02, 2, tint=.85) for x in (-1, 1)]
    m.box((0, h * .10, -d * .33), (w * .98, .14, d * .34), q, .03); [m.box((s * w * .47, h * .24, -d * .32), (w * .06, .30, d * .36), q, .04) for s in (-1, 1)]; [m.lathe((s * w * .46, -h / 2, -d * .42), [(.07, 0), (.11, .08), (.06, .16), (.12, h * .4), (.08, h * .52), (.12, h * .58)], q, 14) for s in (-1, 1)]; m.pic("pianokeys", (0, h * .10 + .075, -d * .37), w * .88, d * .24, "+y"); [m.soft((s * .16, -h * .42, -d * .28), (.12, .05, .3), "G_Brass", .02, 2) for s in (-1, 1)]
    for s in (-1, 1): m.tube([(s * w * .40, h / 2 + .8, d * .04), (s * w * .40, h / 2 + .7, -.12), (s * w * .40, h / 2 + .85, -.16)], .025, "G_Brass", 6, 3); m.candle((s * w * .40, h / 2 + .86, -.16), .05, .22)
def grandclock(m, w, h, d):
    q = "B_Wood"; m.box((0, -h * .40, 0), (w, h * .20, d), q, .05); m.soft((0, -h * .485, 0), (w * 1.12, h * .03, d * 1.12), q, .05, 2); m.box((0, -h * .04, 0), (w * .76, h * .52, d * .8), q, .04); m.box((0, h * .33, 0), (w, h * .22, d), q, .05); m.soft((0, h * .455, 0), (w * 1.12, h * .03, d * 1.12), q, .05, 2); [m.soft((0, h * y, 0), (w * .96, h * .02, d * .94), q, .03, 2) for y in (.215, -.295)]
    m.plate([(-w * .5, 0), (w * .5, 0)] + [(cos(a) * w * .5 * (.2 + .8 * abs(cos(a))), sin(a) * h * .05 + .02) for a in np.linspace(.1, pi - .1, 10)], q, d * .5, (0, h * .465, 0)); [m.egg((x * w * .42, h * .50, -d * .2), (.13, .2, .13), "G_Brass", 10) for x in (-1, 0, 1)]
    m.box((0, -h * .04, -d * .405), (w * .54, h * .42, .02), "G_Matt", .003); m.box((0, -h * .04, -d * .43), (w * .5, h * .40, .01), "G_Pane", .002); [m.box((s * w * .27, -h * .04, -d * .42), (.07, h * .44, .07), q, .015) for s in (-1, 1)]; m.rod((0, h * .12, -d * .415), (0, -h * .14, -d * .415), .018, "G_Brass"); m.egg((0, -h * .16, -d * .415), (.30, .30, .06), "G_Brass", 18); [m.cyl((s * .16, -h * .02, -d * .41), .05, .05, .5, "G_Brass", 12) for s in (-1, 1)]
    n = len(m.pieces); clockface(m, w * .72, w * .72, .1); m.move(n, c=(0, h * .33, -d * .5)); [m.lathe((s * w * .46, h * .23, -d * .49), [(.05, 0), (.035, .1), (.035, h * .18), (.05, h * .2)], "G_Brass", 10) for s in (-1, 1)]
def cauldron(m, w, h, d):
    r = w / 2; m.lathe((0, -h / 2, 0), [(r * .4, .03), (r * .75, h * .10), (r * .99, h * .40), (r * .95, h * .66), (r * .80, h * .86), (r * .84, h * .92), (r * .94, h * .97), (r * .92, h), (r * .80, h * .98), (r * .78, h * .88)], "G_Coal", 36, cap=(True, False), smooth=70); [m.torus((0, h * y, 0), r * k, .03, "G_Iron", "y", 36, 6) for y, k in ((.05, .99), (-.2, .93))]; [m.torus((s * r * 1.0, h * .22, 0), .17, .04, "G_Iron", "x", 18, 7) for s in (-1, 1)]; [m.tube([(cos(a) * r * .6, -h * .36, sin(a) * r * .6), (cos(a) * r * .75, -h * .52, sin(a) * r * .75)], [.12, .07], "G_Iron", 8, 1) for a in (.5, 2.6, 4.7)]
def brew(m, w, h, d): m.cyl((0, -h / 2, 0), w / 2, w / 2, h, "G_GlowGreen", 28, 0); [m.dome((cos(a) * q * w, h / 2, sin(a) * q * w), r, r * .8, "G_GlowGreen", 12, 3) for a, q, r in ((.4, .2, .14), (2, .34, .1), (3.4, .16, .1), (4.4, .36, .15), (5.6, .3, .08))]
def chandelier(m, w, h, d):
    r = w / 2; m.torus((0, 0, 0), r * .92, .10, "G_Brass", "y", 48, 9); m.cyl((0, h / 2 - .06, 0), r * .98, r * .98, .06, "B_Wood", 48, .02); m.torus((0, -h * .30, 0), r * .45, .07, "G_Brass", "y", 32, 8); m.lathe((0, -h * .8, 0), [(.02, 0), (.14, .08), (.22, .3), (.12, .45), (.28, .55), (.12, .7)], "G_Brass", 18)
    for i in range(8): a = i / 8 * TAU; m.tube([(cos(a) * .15, -h * .3, sin(a) * .15), (cos(a) * r * .5, -h * .6, sin(a) * r * .5), (cos(a) * r * .92, 0, sin(a) * r * .92)], .045, "G_Brass", 7, 5); [m.egg((cos(a + b) * r * .92, -.18 - .13 * k, sin(a + b) * r * .92), (.08, .13, .08), "G_Pane", 6) for b in (.2, .39, .58) for k in range(2 if b != .39 else 3)]
def pumpkin(m, w, h, d, face=True):
    """A ribbed pumpkin with a glowing face towards +z, flat enough on top to bounce on."""
    N, rows = 60, 14; f = lambda a: 1 - .075 * (1 - abs(sin(a * 5)) ** .55); P = []
    for j in range(rows + 1): t = j / rows * pi; P.append([(sin(t) * cos(a) * w / 2 * f(a), -cos(t) * h / 2 * (1 - .10 * max(0, 1 - sin(t) * 2.2)), sin(t) * sin(a) * d / 2 * f(a)) for a in np.linspace(0, TAU, N, endpoint=False)])
    m.loft(P, "G_Pumpkin", cap=(False, False), smooth=180, repeat=2); k = min(w, h)
    if not face: return
    def on(x, y): return (x, y, d / 2 * math.sqrt(max(.02, 1 - (x / (w / 2)) ** 2 - (y / (h / 2)) ** 2)) * 1.006 + .004)
    def shape(tris):
        P, F_ = [], []
        for t in tris:
            A, B_, C = (V3(*q, 0) for q in t); n = 5; at = {}
            for a in range(n + 1):
                for b in range(n + 1 - a): v = (A * a + B_ * b + C * (n - a - b)) / n; at[a, b] = len(P); P.append(on(v[0] * k, v[1] * k))
            for a in range(n):
                for b in range(n - a): F_.append([at[a, b], at[a + 1, b], at[a, b + 1]]); (F_.append([at[a + 1, b], at[a + 1, b + 1], at[a, b + 1]]) if a + b < n - 1 else None)
        P = np.array(P); G = [f if np.cross(P[f[1]] - P[f[0]], P[f[2]] - P[f[0]])[2] > 0 else f[::-1] for f in F_]; m.add(P, G, [np.zeros((3, 2))] * len(G), "G_GlowFlame", 30, False, normals=np.tile((0., 0., 1.), (len(P), 1)), ao=False)
    shape([[(s * .13, .05), (s * .42, .05), (s * .28, .24)] for s in (-1, 1)] + [[(-.05, -.08), (.05, -.08), (0, .01)]])
    U = [(-.42, -.12), (-.27, -.18), (-.16, -.13), (0, -.20), (.16, -.13), (.27, -.18), (.42, -.12)]; L = [(-.42, -.12), (-.27, -.27), (-.12, -.25), (0, -.32), (.12, -.25), (.27, -.27), (.42, -.12)]
    shape([q for i in range(6) for q in ([U[i], U[i + 1], L[i]], [U[i + 1], L[i + 1], L[i]]) if len(set(q)) == 3])
def stalk(m, w, h, d): m.tube([(0, -h / 2, 0), (.02, 0, 0), (w * .5, h * .5, 0)], [w * .62, w * .42, w * .5], "G_Stalk", 7, 4); [m.sheet((0, -h * .45, 0), (cos(a), .15, sin(a)), (0, 1, 0), w * 1.6, w * 1.3, "G_LeafBig", -.8, .3, None, 4, 4) for a in (.5, 3.4)]
def crystal(m, w, h, d): m.lathe((0, -h / 2, 0), [(.01, 0), (w * .30, h * .28), (w * .5, h * .55), (w * .30, h * .78), (.01, h)], "G_Pane", 8, cap=(False, False), smooth=5); m.egg((0, 0, 0), (w * .35, h * .4, d * .35), "G_GlowWhite", 8)
def candle_(m, w, h, d): m.candle((0, -h / 2, 0), w / 2, h, False)
def candelabra(m, w, h, d): r = w / 2; m.lathe((0, -h / 2, 0), [(r * 1.3, 0), (r * 1.2, .05), (r * .5, .1), (r * .35, h * .3), (r * .7, h * .45), (r * .3, h * .6), (r * .5, h * .9), (r * .3, h)], "G_Brass", 18)
def candelarm(m, w, h, d): m.tube([(-w * .45, h * 2.2, 0), (-w * .42, -h * .8, 0), (-w * .2, -h * 1.6, 0), (0, h * .5, 0), (w * .2, -h * 1.6, 0), (w * .42, -h * .8, 0), (w * .45, h * 2.2, 0)], .025, "G_Brass", 7, 5); [m.lathe((x * w * .45, h * .6, 0), [(.03, 0), (.10, .05), (.09, .07), (.06, .06)], "G_Brass", 14) for x in (-1, 0, 1)]
def coffin(m, w, h, d): S = [(-w * .28, -d / 2), (w * .28, -d / 2), (w * .5, d * .18), (w * .34, d / 2), (-w * .34, d / 2), (-w * .5, d * .18)]; m.plate(S, "B_Wood", h, axis="y"); m.plate([(a * 1.04, b * 1.03) for a, b in S], "B_Wood", h * .16, (0, h * .42, 0), "y"); [m.handle((s * w * .44, 0, z * d), .3, "G_Brass", (s, 0, 0), (0, 0, 1)) for s in (-1, 1) for z in (-.1, .3)]
def coffinlid(m, w, h, d): m.plate([(-w * .28, -d / 2), (w * .28, -d / 2), (w * .5, d * .18), (w * .34, d / 2), (-w * .34, d / 2), (-w * .5, d * .18)], "B_Wood", h, axis="y", bevel=.05)
def coffincross(m, w, h, d): m.box((0, 0, 0), (w * .5, h, d), "G_Gold", .008); m.box((0, 0, d * .18), (w * 1.6, h, w * .5), "G_Gold", .008)
def cobweb(m, w, h, d):
    """One sagging strand (the game hangs three below each other) with threads down to the next."""
    n = 9; P = [(x * w, -.16 * (1 - (2 * x) ** 2), 0) for x in np.linspace(-.5, .5, n)]; m.tube(P, .012, "G_ClWhite", 4, 2, (False, False)); [m.tube([p, (p[0] * .86, p[1] - .33, 0)], .008, "G_ClWhite", 4, 1, (False, False)) for p in P[1:-1:2]]
def flatframe(m, w, h, d): f = .2; [m.soft((s * (w - f) / 2, 0, 0), (f, h, d), "G_Gold", .06, 3) for s in (-1, 1)]; [m.soft((0, 0, s * (d - f) / 2), (w, h, f), "G_Gold", .06, 3) for s in (-1, 1)]; m.box((0, -h * .1, 0), (w - f, h * .5, d - f), "G_OakDark", .01); m.pic("portrait", (0, h / 2 - .02, 0), w - f * 2, d - f * 2, "+y"); m.box((0, h / 2 - .012, 0), (w - f * 2, .01, d - f * 2), "G_Pane", .001) if False else None
def gothicwindow(m, w, h, d):
    """Tall leaded window in a stone surround, facing -z."""
    m.box((0, 0, d * .3), (w - .2, h - .2, .03), "G_GlowBlue", .004) if False else m.box((0, 0, d * .3), (w - .2, h - .2, .03), "G_Pane", .004); [m.box((s * (w / 2 - .02), 0, -.05), (.22, h + .2, .28), "G_Castle", .04) for s in (-1, 1)]; [m.box((0, s * (h / 2), -.05), (w + .2, .24, .28), "G_Castle", .04) for s in (-1, 1)]; m.box((0, 0, 0), (.12, h - .2, .16), "G_Castle", .03); [m.box((0, h * y, 0), (w - .2, .1, .12), "G_Castle", .02) for y in (-.17, .17)]
    for i in range(-12, 13): [m.box((x, i * .42, .01), (w * .52, .015, .02), "G_Matt", .002, (0, 0, a)) for x in (-w * .24, w * .24) for a in (45, -45) if abs(i * .42) < h / 2 - .45]

# ---------------------------------------------------------------- moon
def foil(m, w, h, d):
    """Crinkled gold foil over a panelled frame."""
    m.soft((0, 0, 0), (w * .97, h * .97, d * .97), "B_Foil", .14, 2, n=6); p = m.pieces[-1]; q = random.Random(4); p["v"] = p["v"] + np.array([[q.uniform(-.02, .02) for _ in range(3)] for _ in p["v"]]); [m.box((x * w * .49, 0, z * d * .49), (.09, h * 1.0, .09), "G_Steel", .015) for x in (-1, 1) for z in (-1, 1)]; [m.box((0, y * h * .48, z * d * .49), (w, .07, .07), "G_Steel", .012) for y in (-1, 1) for z in (-1, 1)]; [m.box((x * w * .49, y * h * .48, 0), (.07, .07, d), "G_Steel", .012) for y in (-1, 1) for x in (-1, 1)]
def rocket(m, w, h, d):
    r = w / 2; m.cyl((0, -h / 2, 0), r, r, h, "B_Enamel", 48, .02); [m.torus((0, -h / 2 + i * h / 6, 0), r, .03, "G_PlGrey", "y", 48, 5) for i in range(1, 6)]; [m.box((cos(a) * (r + .01), 0, sin(a) * (r + .01)), (.05, h * .97, .10), "G_PlGrey", .015, (-math.degrees(a), 0, 0)) for a in np.linspace(.4, TAU + .4, 7)[:-1]]; [m.egg((cos(a) * r, -h / 2 + y, sin(a) * r), (.06, .06, .06), "G_Steel", 5) for a in np.linspace(0, TAU, 25)[:-1] for y in (.15, h * .5 + .2, h - .15)]; m.lathe((0, -h / 2 - .75, 0), [(r * .62, 0), (r * .5, .3), (r * .35, .75), (r * .3, .75), (r * .5, .2), (r * .58, 0)], "G_Copper", 28, cap=(False, False)) if False else None
def nose(m, w, h, d): r = w / 2; m.cyl((0, -h / 2, 0), r, r * .985, h, "B_Enamel", 48, .0); m.torus((0, -h / 2, 0), r, .03, "G_PlGrey", "y", 48, 5)
def fin(m, w, h, d): m.plate([(-d * .5, -h * .5), (d * .62, -h * .62), (d * .5, -h * .1), (-d * .5, h * .55)], "B_Enamel", w * .8, axis="x", bevel=.06); m.box((0, -h * .5, d * .5), (w, h * .2, .12), "G_PlGrey", .03)
def porthole(m, w, h, d): r = w / 2; m.torus((0, 0, 0), r * .92, .10, "G_Chrome", "y", 32, 8); [m.dome((0, 0, 0), r * .86, s * .10, "G_Pane", 28, 3) for s in (-1, 1)]; [m.egg((cos(a) * r * .92, .08, sin(a) * r * .92), (.06,) * 3, "G_Steel", 6) for a in np.linspace(0, TAU, 9)[:-1]]
def grating(m, w, h, d):
    """Open steel flooring in a yellow-edged frame."""
    m.box((0, -h * .12, 0), (w * .96, h * .5, d * .96), "B_Metal", .01, tint=.45); [m.box((0, 0, s * (d / 2 - .05)), (w, h, .1), "G_PlYellow", .015) for s in (-1, 1)]; [m.box((s * (w / 2 - .05), 0, 0), (.1, h, d), "G_PlYellow", .015) for s in (-1, 1)]; n = round(w / .16); [m.box((-w / 2 + w / n * (i + .5), h / 2 - .035, 0), (.035, .07, d - .2), "B_Metal", .005) for i in range(n)]; k = round(d / .4); [m.box((0, h / 2 - .045, -d / 2 + d / k * (i + .5)), (w - .2, .05, .025), "B_Metal", .004) for i in range(k)]
def gantrypost(m, w, h, d): m.box((0, 0, 0), (w * .8, h, d * .8), "B_Metal", .02); [m.box((0, -h / 2 + h / 9 * (i + .5), 0), (w * 1.1, .14, d * 1.1), "G_PlYellow" if i % 2 else "B_Metal", .02) for i in range(9)]
def launchpad(m, w, h, d):
    r = w / 2; m.cyl((0, -h / 2, 0), r, r * .985, h, "B_Concrete", 56, .06); m.torus((0, h / 2 - .02, 0), r * .70, .02, "G_PlYellow", "y", 48, 4)
    for i in range(32): a = i / 32 * TAU; m.box((cos(a) * r * .88, h / 2 + .002, sin(a) * r * .88), (r * .14, .012, r * .19), "G_PlYellow" if i % 2 else "G_PlBlack", .002, (-math.degrees(a) , 0, 0))
    m.cyl((0, h / 2, 0), r * .30, r * .30, .01, "G_Iron", 32, 0); [m.box((cos(a) * r * 1.0, -h * .05, sin(a) * r * 1.0), (.06, h * .3, .5), "G_GlowRed" if i % 2 else "G_PlGrey", .02, (-math.degrees(a), 0, 0)) for i, a in enumerate(np.linspace(0, TAU, 17)[:-1])]
def controlbox(m, w, h, d): m.soft((0, 0, 0), (w, h, d), "B_Enamel", .1, 3); [m.pic("gauges", (0, 0, s * (d / 2 + .004)), w * .8, h * .62, "-z" if s < 0 else "+z") for s in (-1, 1)]; [m.pic("robotpanel", (s * (w / 2 + .004), 0, 0), d * .7, h * .7, "+x" if s > 0 else "-x") for s in (-1, 1)]; [m.egg((x * w * .46, y * h * .44, s * d * .5), (.07, .07, .05), "G_Steel", 6) for x in (-1, 1) for y in (-1, 1) for s in (-1, 1)]
def dish(m, w, h, d): r = w / 2; m.lathe((0, -h / 2, 0), [(.05, 0), (r * .5, h * .25), (r, h), (r * .97, h), (r * .48, h * .4), (.02, h * .15)], "B_Metal", 30, cap=(True, False), smooth=70); m.rod((0, 0, 0), (0, h * 2.0, 0), .02, "G_Steel"); m.egg((0, h * 2.0, 0), (.11,) * 3, "G_PlRed", 10)
def footpad(m, w, h, d): r = w / 2; m.lathe((0, -h / 2, 0), [(r * .85, 0), (r, h * .5), (r * .95, h * .8), (r * .3, h), (r * .14, h * 1.8)], "B_Metal", 24)
def strut(m, w, h, d): r = min(w, d) / 2; m.cyl((0, -h / 2, 0), r, r, h * .55, "G_Steel", 12, .01); m.cyl((0, 0, 0), r * .65, r * .65, h / 2, "G_Chrome", 12, .01); m.torus((0, h * .05, 0), r, r * .3, "G_Gold", "y", 12, 5)
def hatch(m, w, h, d): r = w / 2; m.cyl((0, -h / 2, 0), r, r * .96, h, "B_Metal", 30, .03); m.torus((0, h / 2 + .06, 0), r * .42, .04, "G_PlRed", "y", 24, 7); [m.rod((cos(a) * r * .42, h / 2 + .06, sin(a) * r * .42), (0, h / 2 + .05, 0), .025, "G_PlRed", 6) for a in np.linspace(0, TAU, 5)[:-1]]

# ---------------------------------------------------------------- pirate
def hull(m, w, h, d, ports=0):
    n = max(5, round(h / .38)); k = h / n; m.box((0, 0, 0), (w - .14, h - .02, d - .14), "B_Timber", .01, tint=.5)
    for i in range(n):
        y = -h / 2 + k * (i + .5)
        for s in (-1, 1):
            cuts = [-w / 2] + [-w / 2 + (j + (.5 if i % 2 else 1)) * 4.2 for j in range(int(w / 4.2)) if -w / 2 + (j + (.5 if i % 2 else 1)) * 4.2 < w / 2 - .8] + [w / 2]; [m.box(((a + b) / 2, y, s * (d / 2 - .05)), (b - a - .012, k - .014, .10), "B_Timber", .015, tint=R(.80, 1)) for a, b in zip(cuts, cuts[1:])]; m.box((s * (w / 2 - .05), y, 0), (.10, k - .014, d - .1), "B_Timber", .015, tint=R(.80, 1))
    for y, mt in ((.455, "G_Gold"), (.40, "B_Timber"), (.05, "B_Timber"), (-.30, "B_Timber")): t = .08 if mt == "G_Gold" else .16; m.soft((0, h * y, 0), (w + .10, t, d + .10), mt, .03, 2, tint=.75)
    for i in range(ports):
        x = -w / 2 + (i + .5) * w / ports
        for e in (-1, 1):
            z = e * (d / 2 + .01); [m.box((x + a * .40, h * .24, z), (.12, .86, .12), "B_Timber", .02, tint=.7) for a in (-1, 1)]; [m.box((x, h * .24 + b * .40, z), (.92, .12, .12), "B_Timber", .02, tint=.7) for b in (-1, 1)]; m.box((x, h * .24, z), (.7, .7, .03), "G_Matt", .003); m.box((x, h * .24 + .62, e * (d / 2 + .24)), (.84, .06, .52), "G_LeatherRed", .015, (0, e * 24, 0)); m.bar("z", e * (d / 2 - .1), e * (d / 2 + .48), .17, "G_Iron", (x, h * .24 - .05, 0), 16, .03, .14); m.torus((x, h * .24 - .05, e * (d / 2 + .46)), .14, .035, "G_Iron", "z", 16, 6)
def deck(m, w, h, d, mat="B_Timber"):
    n = max(3, round(d / .34)); k = d / n
    for i in range(n):
        z = -d / 2 + k * (i + .5); off = [0, 1.7, .8][i % 3]; cuts = [-w / 2] + [x for x in np.arange(-w / 2 + off + 1.4, w / 2 - .5, 3.1)] + [w / 2]
        for a, b in zip(cuts, cuts[1:]): m.box(((a + b) / 2, 0, z), (b - a - .010, h, k - .014), mat, .010, tint=R(.86, 1))
def cabinwall(m, w, h, d):
    m.box((0, -.04, 0), (w - .06, h - .08, d - .06), "B_Paint", .02); nx, nz = round(w / 1.0), round(d / 1.0)
    for s in (-1, 1): [m.box((x, 0, s * (d / 2 - .01)), (.05, h, .05), "B_Paint", .015, tint=.8) for x in np.linspace(-w / 2 + .1, w / 2 - .1, nx * 2 + 1)]; [m.box((s * (w / 2 - .01), 0, z), (.05, h, .05), "B_Paint", .015, tint=.8) for z in np.linspace(-d / 2 + .1, d / 2 - .1, nz * 2 + 1)]
    [m.box((x * w / 2, 0, z * d / 2), (.24, h, .24), "G_OakDark", .04) for x in (-1, 1) for z in (-1, 1)]; [m.soft((0, y, 0), (w + .14, t, d + .14), q, .03, 2) for y, t, q in ((h / 2 - .10, .20, "G_OakDark"), (h / 2 - .26, .07, "G_Gold"), (-h / 2 + .10, .20, "G_OakDark"))]
def rail(m, w, h, d):
    ax = w >= d; L, t = (w, d) if ax else (d, w); n = len(m.pieces); m.soft((0, h / 2 - .05, 0), (L, .10, t * 1.3), "B_Timber", .035, 3); m.box((0, -h / 2 + .04, 0), (L, .08, t), "B_Timber", .02); k = max(3, round(L / .42)); H = h - .18
    for i in range(k): m.lathe((-L / 2 + L / k * (i + .5), -h / 2 + .08, 0), [(t * .34, 0), (t * .34, .05), (t * .2, .09), (t * .38, H * .35), (t * .22, H * .6), (t * .17, H * .8), (t * .34, H * .92), (t * .34, H)], "B_Timber", 10, smooth=60)
    [m.box((s * (L / 2 - .08), 0, 0), (.16, h, t * 1.1), "B_Timber", .03) for s in (-1, 1)]
    if not ax: m.move(n, (90, 0, 0))
def sail(m, w, h, d):
    """Patched canvas bellied out towards +x."""
    rows, cols = 16, 20; bel = lambda u, v: sin(pi * u) ** .7 * sin(pi * (.12 + .8 * v)) * h * .22; W = lambda v: d * (1.02 - .10 * v); P, T = [], []
    for r in range(rows + 1):
        for c in range(cols + 1): u, v = c / cols, r / rows; P.append((bel(u, v) + .02 * sin(u * 25), -h / 2 + v * h + (.10 * h * sin(pi * u) if r == 0 else 0), (u - .5) * W(v))); T.append((u * d / 1.2, v * h / 1.2))
    P, T = np.array(P), np.array(T); F = [[r * (cols + 1) + c, r * (cols + 1) + c + 1, (r + 1) * (cols + 1) + c + 1, (r + 1) * (cols + 1) + c] for r in range(rows) for c in range(cols)]
    for mt, pick in (("G_ClCream", lambda c: c // 2 % 4 != 1), ("G_ClRed", lambda c: c // 2 % 4 == 1)):
        for e in (0, 1): G = [f if e else f[::-1] for i, f in enumerate(F) if pick(i % cols)]; m.add(P + V3(e * .03, 0, 0), G, [T[f] for f in G], mt, 180, False)
    for r in (0, rows): m.tube([P[r * (cols + 1) + c] for c in range(0, cols + 1, 4)], .045, "G_Rope", 6, 3)
    for c in (0, cols): m.tube([P[r * (cols + 1) + c] for r in range(0, rows + 1, 4)], .04, "G_Rope", 6, 3)
    for z in (-.4, -.2, 0, .2, .4): m.torus((0, h / 2 + .06, z * d * .92), .16, .025, "G_Rope", "z", 12, 5)
    m.box((bel(.7, .35) + .035, -h * .15, d * .2), (.02, .7, .6), "G_ClBlue", .005, (0, 0, -6))
def mast(m, w, h, d):
    r = w / 2; m.cyl((0, -h / 2, 0), r, r * .80, h, "B_Timber", 28, .02); [m.lathe((0, -h / 2 + y, 0), [(r * 1.0 - y / h * r * .2, -.09), (r * 1.06 - y / h * r * .2, -.08), (r * 1.06 - y / h * r * .2, .08), (r * 1.0 - y / h * r * .2, .09)], "G_Iron", 28, cap=(False, False)) for y in np.arange(1.0, h - .3, 1.9)]; m.soft((0, -h / 2 + .10, 0), (r * 3, .2, r * 3), "B_Timber", .05, 2); [m.torus((0, -h / 2 + 1.5 + i * .07, 0), r * 1.0, .04, "G_Rope", "y", 24, 6) for i in range(5)]
def yard(m, w, h, d): r = w / 2; m.lathe((0, -h / 2, 0), [(r * .5, 0), (r * .6, .05), (r * .9, h * .2), (r, h * .5), (r * .9, h * .8), (r * .6, h - .05), (r * .5, h)], "B_Timber", 18); [m.torus((0, h * y, 0), r * 1.0, .035, "G_Rope", "y", 16, 5) for y in (-.42, -.2, -.02, .02, .2, .42)]
def shipwheel(m, w, h, d):
    r = w / 2; m.lathe((0, 0, 0), [(r * .74, -h * .5), (r * .98, -h * .5), (r, -h * .3), (r, h * .3), (r * .98, h * .5), (r * .74, h * .5), (r * .72, h * .3), (r * .72, -h * .3), (r * .74, -h * .5)], "B_Timber", 40, cap=(False, False)); [m.torus((0, s * h * .5, 0), r * .86, .02, "G_Brass", "y", 36, 5) for s in (-1, 1)]; m.cyl((0, -h, 0), r * .22, r * .22, h * 2, "B_Timber", 20, .03); [m.dome((0, s * h, 0), r * .14, s * .05, "G_Brass", 14, 3) for s in (-1, 1)]
    for i in range(8): a = i / 8 * TAU; n = len(m.pieces); m.lathe((0, 0, 0), [(.035, r * .2), (.055, r * .35), (.03, r * .45), (.04, r * .72), (.04, r * 1.02), (.025, r * 1.06), (.05, r * 1.2), (.045, r * 1.36), (.02, r * 1.42)], "B_Timber", 10); m.lay(n, "x"); m.move(n, (-math.degrees(a), 0, 0))
def cargolift(m, w, h, d): planks(m, w, h, d); [m.tube([(x * w * .45, h / 2 - .05, z * d * .45), (0, 3.4, 0)], .035, "G_Rope", 7, 4) for x in (-1, 1) for z in (-1, 1)]; m.rod((0, 3.4, 0), (0, 4.4, 0), .045, "G_Rope", 7); m.torus((0, 3.4, 0), .10, .035, "G_Iron", "z", 14, 6); [m.torus((x * w * .45, h / 2, z * d * .45), .06, .02, "G_Iron", "y", 10, 5) for x in (-1, 1) for z in (-1, 1)]
def crowsnest(m, w, h, d):
    r = w / 2; n = 12
    for i in range(n): z = -r + 2 * r / n * (i + .5); L = 2 * math.sqrt(max(.10, r * r - (abs(z) + r / n) ** 2)) + .06; m.box((0, h * .2, z), (L * .985, h * .6, 2 * r / n - .012), "B_Timber", .01, tint=R(.86, 1))
    m.lathe((0, -h / 2, 0), [(r * .86, 0), (r * .98, h * .4), (r * 1.0, h * .95)], "B_Timber", 40, cap=(True, False), tint=.8); [m.torus((0, h * y, 0), r * 1.0, .035, "G_Iron", "y", 40, 6) for y in (-.05, .38)]; [m.box((cos(a) * r * .55, -h * .9, sin(a) * r * .55), (r * .9, .12, .12), "B_Timber", .02, (-math.degrees(a), 0, 24)) for a in np.linspace(0, TAU, 7)[:-1]]
def bigdrum(m, w, h, d): r = w / 2; m.cyl((0, -h / 2, 0), r * .94, r * .94, h, "B_Paint", 36, .02, top="G_ClCream"); [m.torus((0, s * (h / 2 - .07), 0), r * .955, .065, "G_Gold", "y", 40, 8) for s in (-1, 1)]; N = 12; [m.rod((cos(a / N * TAU) * r * .98, h / 2 - .08, sin(a / N * TAU) * r * .98), (cos((a + .5) / N * TAU) * r * .98, -h / 2 + .08, sin((a + .5) / N * TAU) * r * .98), .022, "G_Rope", 5) for a in range(N)]; [m.rod((cos((a + .5) / N * TAU) * r * .98, -h / 2 + .08, sin((a + .5) / N * TAU) * r * .98), (cos((a + 1) / N * TAU) * r * .98, h / 2 - .08, sin((a + 1) / N * TAU) * r * .98), .022, "G_Rope", 5) for a in range(N)]; [m.star((cos(a) * r * .95, 0, sin(a) * r * .95), h * .2, "G_Gold", "x", .03, (-math.degrees(a), 0, 0)) for a in np.linspace(0, TAU, 7)[:-1]]
def palmtrunk(m, w, h, d):
    r = w / 2; pr = []
    for i in range(20): y = i / 20 * h; k = 1.15 - .35 * i / 20; pr += [(r * k * .88, y), (r * k * 1.14, y + h / 20 * .82)]
    m.lathe((0, -h / 2, 0), pr + [(r * .7, h)], "G_Bark", 18, lambda a, y: 1 + .05 * sin(a * 6 + y * 5), smooth=40); m.lathe((0, -h / 2, 0), [(r * 1.7, -.05), (r * 1.3, .2), (r * 1.05, .5)], "G_Bark", 18, lambda a, y: 1 + .12 * sin(a * 7), cap=(False, False))
def frond(m, w, h, d): m.sheet((0, 0, -d * .55), (0, .35, 1), (0, 1, 0), d * 1.15, w * 1.7, "G_Palm", -.95, -.35, lambda t: 1, 5, 9, (0, .9)); m.tube([(0, 0, -d * .55), (0, d * .13, -d * .1), (0, d * .06, d * .4)], [.05, .035, .012], "G_Stalk", 6, 4, wind=.5)
def rowboat(m, w, h, d):
    """Clinker-built: overlapping strakes, thwarts and oars."""
    n = 18; prof = lambda t: (1 - abs(t) ** 2.6) ** .7
    def rib(k, out): return [[(s * (w * .56 + out) * prof(t) * (.62 + .38 * k), -h / 2 + (h * 1.25) * k + .22 * abs(t) ** 3, t * d * .60) for t in np.linspace(-.985, .985, n)] for s in (-1, 1)]
    for e in (-1, 1): P = np.array([(0, -h / 2 + h * 1.25 * k + .22 * .955, e * d * (.60 + .012 * k)) for k in np.linspace(-.03, 1.03, 6)]); m.tube(P, [w * .56 * prof(.985) * (.62 + .38 * k) + .035 for k in np.linspace(0, 1, 6)], "G_TimberDark", 10, 1)
    for i in range(5):
        lo, hi = rib(i / 5, .03), rib((i + 1.12) / 5, 0)
        for a, b in zip(lo, hi):
            P = np.array(a + b); F = [[j, j + 1, n + j + 1, n + j] for j in range(n - 1)]; T = np.array([(p[2] / 2, (.1 + .8 * (q >= n)) / 11 + i / 11) for q, p in enumerate(P)]); [m.add(P + V3(e * (1 if a[n // 2][0] > 0 else -1) * -.02, 0, 0), [f if e else f[::-1] for f in F], [T[f if e else f[::-1]] for f in F], "B_Paint" if i > 2 else "G_Timber", 60, False) for e in (0, 1)]
    top = rib(1.0, .02); m.loop(top[0] + top[1][::-1], .05, "G_TimberDark", 6); m.plate([(p[0] * .82, p[2] * .97) for p in rib(.25, 0)[0] + rib(.25, 0)[1][::-1]], "G_Timber", .05, (0, h / 2 - .02, 0), "y"); [m.box((0, h / 2 + .16, z * d), (w * k, .06, .30), "G_Timber", .015) for z, k in ((-.34, .74), (.05, 1.0), (.38, .66))]
    for s in (-1, 1): m.rod((s * w * .1, h / 2 + .38, -.1), (s * w * 1.05, -h * .3, -.7), .035, "G_Timber", 8); m.soft((s * w * 1.17, -h * .47, -.78), (.42, .20, .05), "G_Timber", .02, 2, (s * 30, 0, -s * 24)); m.torus((s * w * .56, h * .82, -.32), .07, .02, "G_Iron", "z", 12, 5)
def sandblock(m, w, h, d):
    m.soft((0, 0, 0), (w, h, d), "B_Sand", .10, 3, n=4); m.soft((0, h * .30, 0), (w * 1.02, .09, d * 1.02), "B_Sand", .03, 2, tint=.9); n = max(3, round(w / .6))
    for i in range(n): u = -w / 2 + w / n * (i + .5); [(m.box((u, h * .05, s * d / 2), (.2, .3, .04), "G_Soil", .01, tint=.8), m.box((s * w / 2, h * .05, u), (.04, .3, .2), "G_Soil", .01, tint=.8)) for s in (-1, 1)] if i % 2 else None
    for i in range(10): a = i * 2.1; s = -1 if i % 2 else 1; x = R(-.42, .42); p = (x * w, -h * R(.2, .38), s * d * .51) if i % 3 else (s * w * .51, -h * R(.2, .38), x * d); m.egg(p, (.18, .15, .09) if i % 3 else (.09, .15, .18), ("G_CloudWhite", "G_Pink", "G_ClCream")[i % 3], 8)
def sandtower(m, w, h, d): r = w / 2; m.lathe((0, -h / 2, 0), [(r, 0), (r * .97, h * .1), (r * .88, h * .72), (r * .95, h * .76), (r * .95, h * .97), (r * .92, h), (.01, h)], "B_Sand", 28, lambda a, y: 1 + .012 * sin(a * 9 + y * 8), cap=(True, False), smooth=50); [m.box((cos(a) * r * .92, -h * .05, sin(a) * r * .92), (.05, h * .3, r * .26), "G_Soil", .01, (-math.degrees(a), 0, 0), tint=.8) for a in np.linspace(.4, TAU + .4, 5)[:-1]]
def island(m, w, h, d):
    r = w / 2; m.lathe((0, -h / 2, 0), [(r * 1.26, 0), (r * 1.15, h * .45), (r * 1.03, h * .85), (r * .95, h * .985), (r * .5, h), (.01, h)], "B_Sand", 64, lambda a, y: 1 + (.035 * sin(a * 3 + 1) + .02 * sin(a * 7)) * (1 if y < h * .9 else 0), cap=(True, False), smooth=80)
    for i in range(26): a = i * 2.4; q = r * R(.72, 1.02); m.egg((cos(a) * q, h / 2 - max(0, q / r - .93) * 1.6, sin(a) * q), (R(.12, .3), .09, R(.1, .24)), ("G_Stone", "G_CloudWhite", "G_Pink")[i % 3], 7, (a * 57, 0, 0))
    for i in range(3): a = i * 2 + .7; m.star((cos(a) * r * .8, h / 2 + .02, sin(a) * r * .8), .2, "G_Orange", "y", .05, inner=.42)
def skull(m, w, h, d):
    """A great carved skull facing -z with a flat crown; the game's own eyes, nose and teeth sit in the hollows."""
    f = -d / 2; m.soft((0, h * .11, .05), (w, h * .78, d * .97), "B_Crag", .85, 5, n=5); m.soft((0, -h * .33, .1), (w * .74, h * .34, d * .88), "B_Crag", .35, 4, n=2); q = random.Random(2)
    for p in m.pieces: p["v"] = np.array([V3(*v) + V3(*(noise.noise_vector(Vector(v) * .9))) * .07 * (0 if v[1] > h * .485 else 1) for v in p["v"]])
    for e in (-1, 1): m.torus((e * 1.15, h * .14, f + .12), .84, .20, "B_Crag", "z", 26, 9); m.rock((e * w * .35, -h * .10, f + .42), (1.35, .75, 1.0), "B_Crag", .15, 3); m.rock((e * 1.2, h * .33, f + .22), (1.9, .55, .7), "B_Crag", .12, 3, turn=(0, 0, -e * 10))
    [m.tube(P, [.035, .03, .01], "G_Matt", 5, 2) for P in ([(.9, h * .485, f + .75), (.7, h * .38, f + .12), (.95, h * .28, f + .02)], [(1.9, h * .30, f + .22), (1.5, h * .40, f + .25), (1.45, h * .47, f + .6)])]
    for i in range(34): a = R(0, TAU); y = R(-.5, -.34); m.card((cos(a) * w * .43, h * y, sin(a) * d * .46), R(.5, .8), (cos(a), .5, sin(a)), "G_HedgeSpray", (cos(a), .6, sin(a)), wind=.1)
def whale(m, w, h, d):
    """A happy whale facing +x; its back is exactly the shape you stand on."""
    m.egg((0, 0, 0), (w, h, d), "B_Hide", 48)
    m.moulded([((-w * .42, h * .06, 0), (w * .30, h * .55, d * .42)), ((-w * .53, h * .22, 0), (w * .22, h * .34, d * .26), (0, 0, 0)), ((-w * .60, h * .40, 0), (w * .13, h * .30, d * .18)), ((-w * .635, h * .52, 0), (w * .10, h * .14, d * .22))] + [((-w * (.640 + .055 * t * t + .03 * t), h * (.53 + .05 * t), e * d * (.03 + .42 * t)), (w * (.145 - .085 * t * t), h * (.10 - .045 * t), d * .20)) for e in (-1, 1) for t in np.linspace(0, 1, 14)], "B_Hide", .04, 3000, 14)
    b = lambda x, y, z: V3(x * w / 2, y * h / 2, z * d / 2); N = 24; rows = []
    for t in np.linspace(-.80, .97, 18): c = math.sqrt(1 - t * t); rows.append([b(t, -c * cos(a) * 1.012, c * sin(a) * 1.012) for a in np.linspace(-1.15, 1.15, N)])
    P = np.vstack(rows); F = [[j * N + i, j * N + i + 1, (j + 1) * N + i + 1, (j + 1) * N + i] for j in range(17) for i in range(N - 1)]; U = P[:, [0, 2]] / 1.0; m.add(P, F, [U[f] for f in F], "G_Bone", 180, False, normals=P / (V3(w, h, d) / 2) ** 2 / np.linalg.norm(P / (V3(w, h, d) / 2) ** 2, axis=1, keepdims=True))
    for k in range(9): a = -.95 + k * .2375; m.tube([b(t, -math.sqrt(1 - t * t) * cos(a) * 1.018, math.sqrt(1 - t * t) * sin(a) * 1.018) for t in (-.5, 0, .4, .75, .92)], [.012, .022, .022, .022, .01], "G_FurGrey", 4, 3)
    for e in (-1, 1):
        m.tube([b(t, -.10 - .16 * sin((.98 - t) / .55 * pi), e * math.sqrt(max(0, 1 - t * t - (.10 + .16 * sin((.98 - t) / .55 * pi)) ** 2)) * 1.01) for t in np.linspace(.97, .45, 7)], .045, "G_Matt", 6, 3); m.egg((-.1, -h * .14, e * d * .60), (1.1, .20, 1.7), "B_Hide", 18, (0, e * 26, 0))
def chestbody(m, w, h, d):
    n = 4; [m.box((0, -h / 2 + h / n * (i + .5), 0), (w - .03, h / n - .012, d - .03), "B_Timber", .015, tint=R(.86, 1)) for i in range(n)]; [m.box((x * w * .42, 0, 0), (.13, h * 1.005, d + .02), "G_Brass", .015) for x in (-1, 0, 1)]; m.box((0, -h / 2 + .05, 0), (w + .03, .10, d + .03), "G_Brass", .015); [m.torus((e * (w / 2 + .03), .05, 0), .15, .03, "G_Iron", "x", 18, 6) for e in (-1, 1)]; [m.egg((x * w * .42, y * h, s * (d / 2 + .01)), (.05,) * 3, "G_Brass", 6) for x in (-1, 0, 1) for y in (-.25, .0, .25, .42) for s in (-1, 1)]
def chestlid(m, w, h, d):
    n = 7
    def arc(k, e=1.0): return [(sin(a) * h * k * e, -cos(a) * d / 2 * k) for a in np.linspace(0, pi, n + 1)]
    for i in range(n):
        A = arc(1.0); y0, z0 = A[i]; y1, z1 = A[i + 1]; L = math.hypot(y1 - y0, z1 - z0); m.box((0, -h / 2 + (y0 + y1) / 2 * .96, (z0 + z1) / 2 * .96), (w - .02, .06, L * 1.02), "B_Timber", .012, (0, -math.degrees(math.atan2(y1 - y0, z1 - z0)), 0), tint=R(.86, 1))
    for x in (-1, 0, 1): P = [(-h / 2 + a * 1.02, b * 1.02) for a, b in arc(1.02)]; [m.box((x * w * .42, (p[0] + q[0]) / 2, (p[1] + q[1]) / 2), (.13, .04, math.hypot(q[0] - p[0], q[1] - p[1]) * 1.06), "G_Brass", .01, (0, -math.degrees(math.atan2(q[0] - p[0], q[1] - p[1])), 0)) for p, q in zip(P, P[1:])]
    for s in (-1, 1): m.plate([(-b, -h / 2 + a) for a, b in arc(.95)], "B_Timber", .06, (s * (w / 2 - .04), 0, 0), "x")
    m.box((0, -h / 2 + .04, 0), (w + .03, .08, d + .03), "G_Brass", .015)
def goldheap(m, w, h, d):
    m.egg((0, -h * .1, 0), (w * .96, h * .8, d * .96), "G_Gold", 20); q = random.Random(3)
    for i in range(90): a = i * 2.4; r = math.sqrt((i + .5) / 90) * .47; m.cyl((cos(a) * r * w, h * (.30 - r * r * 1.6), sin(a) * r * d), .075, .075, .022, "G_Gold", 10, .004); n = len(m.pieces); p = m.pieces[-1]; T = rot(q.uniform(0, 360), q.uniform(-35, 35), q.uniform(-35, 35)); [k.__setitem__("v", (k["v"] - V3(cos(a) * r * w, h * (.30 - r * r * 1.6), sin(a) * r * d)) @ T.T + V3(cos(a) * r * w, h * (.32 - r * r * 1.6), sin(a) * r * d)) for k in m.pieces[-1:]]
    [m.lathe((x * w, h * .30, z * d), [(.01, -.08), (.08, 0), (.05, .035), (.01, .04)], c, 7, cap=(False, False), smooth=5) for x, z, c in ((.1, .1, "G_GlowRed"), (-.2, -.05, "G_GlowGreen"), (.25, -.2, "G_GlowBlue"))]
def lock(m, w, h, d): m.soft((0, 0, 0), (w, h, d), "G_Brass", .03, 3); m.cyl((0, -.01, d / 2), .035, .035, .01, "G_Matt", 10, 0); m.pieces[-1]; m.egg((0, .02, d / 2), (.07, .07, .02), "G_Matt", 10); m.box((0, -.04, d / 2), (.03, .08, .02), "G_Matt", .004)
def jettypost(m, w, h, d): r = w / 2; m.lathe((0, -h / 2, 0), [(r * 1.05, 0), (r, h * .4), (r * .95, h * .97), (r * .8, h)], "G_TimberDark", 14, lambda a, y: 1 + .03 * sin(a * 5)); [m.torus((0, h * .26 + k * .075, 0), r * 1.03, .042, "G_Rope", "y", 16, 6) for k in range(3)]
def cabinwindow(m, w, h, d): m.box((0, 0, .0), (w * .92, h * .92, .03), "G_GlowWarm", .003); [m.box((s * w * .5, 0, -.02), (.10, h + .1, .14), "G_OakDark", .02) for s in (-1, 1)]; [m.box((0, s * h * .5, -.02), (w + .1, .10, .14), "G_OakDark", .02) for s in (-1, 1)]; [m.box((0, 0, -.02), q, "G_OakDark", .008) for q in ((.04, h, .05), (w, .04, .05))]
def coconut(m, w, h, d): m.egg((0, 0, 0), (w, h, d), "G_FurDark", 14)
def gullbody(m, w, h, d): m.moulded([((0, 0, 0), (w, h, d)), ((0, h * .3, d * .42), (w * .7, h * .75, d * .26)), ((0, 0, -d * .5), (w * .6, h * .2, d * .3))], "G_FurWhite", .035, 500, 3); m.rod((0, h * .28, d * .50), (0, h * .22, d * .72), .035, "G_Carrot", 8, .008); m.eyes((0, h * .42, d * .48), w * .5, .025)
def gullwing(m, w, h, d): S = [(-w / 2, -d * .5), (0, -d * .62), (w / 2, -d * .30), (w * .56, -d * .05), (w * .1, d * .5), (-w / 2, d * .4)]; m.plate(S, "G_FurWhite", h * .8, axis="y", bevel=.05); m.plate([(w * .30, -d * .44), (w / 2, -d * .32), (w * .57, -d * .05), (w * .36, d * .22)], "G_Matt", h * .95, axis="y")

# ---------------------------------------------------------------- circus
def tentwall(m, w, h, d):
    n = 60; P, T = [], []
    for y in (-h / 2, -h * .1, h * .3, h / 2): [(P.append(((i / n - .5) * w, y, .10 * cos(i / n * TAU * 6) * (1 if y < h * .4 else .5))), T.append((i / n * w / 1.4, y / 1.4))) for i in range(n + 1)]
    P, T = np.array(P), np.array(T); k = n + 1; F = [[j * k + i, j * k + i + 1, (j + 1) * k + i + 1, (j + 1) * k + i] for j in range(3) for i in range(n)]
    for e in (-1, 1): G = F if e > 0 else [f[::-1] for f in F]; m.add(P + V3(0, 0, e * d * .28), G, [T[f] for f in G], "B_Weave", 180, False)
    for i in range(8):
        x = -w / 2 + (i + .5) * w / 8; q = w / 8 - .02; S = [(-q / 2, .5), (-q / 2, -.05)] + [(-cos(a) * q / 2, -.05 - sin(a) * .42) for a in np.linspace(.15, pi - .15, 8)] + [(q / 2, -.05), (q / 2, .5)]
        for e in (-1, 1): m.plate(S, "G_ClBlue" if i % 2 else "G_ClYellow", .05, (x, h / 2 - .55, e * (d * .5 + .03))); m.egg((x, h / 2 - 1.1, e * (d * .5 + .03)), (.12, .16, .12), "G_Gold", 7)
    [(m.rod((-w / 2, y, e * (d * .5 + .06)), (w / 2, y, e * (d * .5 + .06)), .05, "G_Gold", 6), m.soft((0, -h / 2 + .24, e * d * .42), (w, .48, .12), "G_OakDark", .04, 2)) for e in (-1, 1) for y in (h / 2 - .10,)]
def bigcurtain(m, w, h, d):
    for s in (-1, 1): n = len(m.pieces); curtain(m, w * .53, h, d, mat="B_Weave"); m.move(n, c=(s * w * .245, 0, 0))
    k = 7
    for i in range(k): x = -w / 2 + (i + .5) * w / k; m.sheet((x, h / 2 + .1, -d * .8), (0, -1, 0), (0, 0, -1), 1.0, w / k * 1.08, "G_ClRed", 0, .25, lambda t: 1 if t < .6 else max(.15, 1 - (t - .6) * 2), 7, 6); m.egg((x, h / 2 - .92, -d * .85), (.11, .16, .11), "G_Gold", 8)
    m.soft((0, h / 2 + .06, -d * .6), (w * 1.04, .22, d * 1.0), "G_ClRed", .08, 3); m.bar("x", -w * .52, w * .52, .035, "G_Gold", (0, h / 2 - .05, -d * 1.15), 8)
def curb(m, w, h, d): m.box((0, -.04, 0), (w, h - .08, d * .88), "B_Paint", .02); m.soft((0, h / 2 - .06, 0), (w, .12, d), "G_LeatherRed", .05, 3); m.soft((0, -h / 2 + .04, 0), (w, .08, d * .96), "G_Gold", .02, 2); [m.star((0, -.03, e * d * .445), h * .34, "G_Gold", "z", .05) for e in (-1, 1)]; [m.star((x * w * .33, -.03, e * d * .445), h * .17, "G_PlWhite", "z", .04) for x in (-1, 1) for e in (-1, 1)]
def tub(m, w, h, d, n=8):
    """A circus tub: painted staves with gold bands, a padded top and stars. You stand exactly on its top."""
    r = w / 2; m.lathe((0, -h / 2, 0), [(r * .98, 0), (r * .935, h - .1)], "B_Paint", 48, lambda a, y: 1 - .012 * (abs(((a / TAU * 24) % 1) - .5) > .42), cap=(True, False), smooth=30); m.lathe((0, h / 2 - .17, 0), [(r * .95, 0), (r * 1.0, .04), (r * 1.0, .11), (r * .96, .155), (r * .88, .17), (.01, .17)], "G_LeatherRed" if h < 3 else "G_LeatherBrown", 40, cap=(False, False), smooth=70)
    [m.lathe((0, y, 0), [(r * k, -.06), (r * k * 1.02, -.045), (r * k * 1.02, .045), (r * k, .06)], "G_Gold", 40, cap=(False, False)) for y, k in ((-h / 2 + .10, .98), (h / 2 - .24, .945))]; rows = max(1, int(h / 1.6)); N = max(n, 6)
    for k in range(rows):
        y = -h / 2 + (k + .5) * (h - .3) / rows + .02; q = min(.36, h / rows * .27, r * .34)
        for i in range(N): a = (i + .5 * (k % 2)) / N * TAU; m.star((cos(a) * r * .965, y, sin(a) * r * .965), q, "G_Gold", "x", .06, (-math.degrees(a), 0, 0)); a += .5 / N * TAU; m.egg((cos(a) * r * .96, y, sin(a) * r * .96), (.09,) * 3, "G_GlowWarm", 8)
def stripedmast(m, w, h, d):
    r = w / 2; N = 24; k = 60; rows = [[(cos(a) * r, -h / 2 + j / k * h, sin(a) * r) for a in np.linspace(0, TAU, N, endpoint=False)] for j in range(k + 1)]; P = np.vstack(rows); NN = P * V3(1, 0, 1) / r
    for mt, odd in (("B_Paint", 0), ("G_White", 1)): F = [[j * N + i, j * N + (i + 1) % N, (j + 1) * N + (i + 1) % N, (j + 1) * N + i] for j in range(k) for i in range(N) if ((i + j * 2) // 6) % 2 == odd]; m.add(P, F, [np.array([(P[q][1], P[q][0] + P[q][2]) for q in f]) for f in F], mt, 180, False, normals=NN)
    m.lathe((0, -h / 2, 0), [(r * 1.9, 0), (r * 1.8, .12), (r * 1.2, .2), (r * 1.1, .4)], "G_Gold", 28); m.egg((0, h / 2 + r * .6, 0), (r * 2.4,) * 3, "G_Gold", 20); m.lathe((0, h / 2 - .3, 0), [(r, 0), (r * 1.2, .1), (r * 1.2, .25), (r, .3)], "G_Gold", 24)
def wireplatform(m, w, h, d): planks(m, w, h, d); [m.soft((0, -h * .05, s * d / 2), (w + .08, h * .75, .09), "G_Gold", .03, 2) for s in (-1, 1)]; [m.soft((s * w / 2, -h * .05, 0), (.09, h * .75, d + .08), "G_Gold", .03, 2) for s in (-1, 1)]; [m.rod((x * w * .42, -h / 2, z * d * .42), (x * w * .1, -h / 2 - 1.3, z * d * .1), .06, "G_Iron", 10) for x in (-1, 1) for z in (-1, 1)]
def tightrope(m, w, h, d):
    [m.bar("x", -w / 2, w / 2, .055, "G_Rope", (0, h / 2 - .07, e * d * .42), 8, 0) for e in (-1, 0, 1)]; n = int(w / .34)
    for i in range(n): m.soft((-w / 2 + (i + .5) * w / n, h / 2 - .035, 0), (.22, .07, d), "B_Paint" if i % 2 else "G_LeatherRed", .025, 2)
def safetynet(m, w, h, d):
    for i in range(29): x = -w / 2 + i * w / 28; m.tube([(x, h * .3, -d / 2), (x, h * .3 - .10, 0), (x, h * .3, d / 2)], .018, "B_Weave", 4, 3)
    for i in range(13): z = -d / 2 + i * d / 12; s = .10 * (1 - (2 * z / d) ** 2); m.bar("x", -w / 2, w / 2, .018, "B_Weave", (0, h * .3 - s, z), 4, 0)
    [m.bar("x", -w / 2 - .08, w / 2 + .08, .08, "G_LeatherRed", (0, 0, s * d / 2), 12, .02) for s in (-1, 1)]; [m.bar("z", -d / 2 - .08, d / 2 + .08, .08, "G_LeatherRed", (s * w / 2, 0, 0), 12, .02) for s in (-1, 1)]
def trapeze(m, w, h, d): planks(m, w * .98, h, d * .98); [m.soft((0, 0, s * d / 2), (w, h * .8, .09), "G_Gold", .03, 2) for s in (-1, 1)]; [(m.torus((x * w * .43, h / 2 + .02, 0), .12, .04, "G_Gold", "z", 18, 7), m.cyl((x * w * .43, -h / 2 - .05, 0), .1, .1, .06, "G_Gold", 14)) for x in (-1, 1)]
def elephantbody(m, w, h, d):
    m.egg((0, 0, 0), (w, h, d), "B_Hide", 40); N = 20
    for ring, (x0, x1, mt, k) in enumerate(((-.23, .23, "G_ClPurple", 1.018), (-.235, -.205, "G_Gold", 1.028), (.205, .235, "G_Gold", 1.028))):
        rows = [[V3(x * w, math.sqrt(1 - (2 * x) ** 2) * sin(a) * h / 2 * k, math.sqrt(1 - (2 * x) ** 2) * cos(a) * d / 2 * k) for a in np.linspace(pi * .06, pi * .94, N)] for x in np.linspace(x0, x1, 7 if ring == 0 else 2)]; P = np.vstack(rows); F = [[j * N + i, j * N + i + 1, (j + 1) * N + i + 1, (j + 1) * N + i] for j in range(len(rows) - 1) for i in range(N - 1)]; NN = P / (V3(w, h, d) / 2) ** 2; m.add(P, F, [np.array([(P[q][0], q % N * .22) for q in f]) for f in F], mt, 180, False, normals=NN / np.linalg.norm(NN, axis=1, keepdims=True))
    for e in (-1, 1):
        for i in range(9): x = (-.22 + .055 * i) * w; y = math.sqrt(1 - (2 * x / w) ** 2); m.lathe((x, y * sin(pi * .06) * h / 2 - .26, e * y * cos(pi * .06) * d / 2 * 1.03), [(.055, 0), (.06, .10), (.025, .2), (.05, .24), (.01, .28)], "G_Gold", 8)
        m.star((0, h * .22, e * d * .465), .36, "G_Gold", "z", .06, (0, e * 24, 0))
def elephanthead(m, w, h, d):
    """Faces +x: domed head, curled trunk, tusks and a jewelled headdress."""
    m.moulded([((0, 0, 0), (w, h, d)), ((.15, .55, .42), (1.0, .9, .9)), ((.15, .55, -.42), (1.0, .9, .9)), ((.75, -.25, 0), (1.0, 1.0, 1.1)), ((.45, -.75, 0), (1.0, .6, .8))], "B_Hide", .075, 2600, 5)
    path = [(.85, -.2, 0), (1.35, -.32, 0), (1.70, -.10, 0), (1.88, .30, 0), (1.86, .72, 0), (1.62, 1.12, 0), (1.25, 1.33, 0), (.92, 1.36, 0), (.68, 1.24, 0)]; m.tube(path, [.46, .38, .33, .30, .27, .24, .21, .19, .18], "B_Hide", 18, 5); P = curve(path, 5); D = np.gradient(P, axis=0)
    for i in range(6, len(P) - 2, 2): a, b = frame(D[i]); r = np.interp(i / len(P), [0, .5, 1], [.44, .28, .18]); m.loop([P[i] + (a * cos(g) + b * sin(g)) * r * 1.0 for g in np.linspace(0, TAU, 14)[:-1]], .018, "B_Hide", 4)
    m.egg((.64, 1.20, 0), (.16, .22, .26), "G_HidePink", 12, (0, 0, 25))
    for e in (-1, 1): m.tube([(.95, -.62, e * .46), (1.35, -.86, e * .56), (1.75, -.80, e * .60), (1.95, -.58, e * .56)], [.13, .11, .08, .02], "G_Tooth", 12, 5); m.eyes((.98, .32, e * .62), .001, .12, (1, .05, e * .9)); m.tube([(.98, .52, e * .48), (1.02, .56, e * .66), (.90, .52, e * .82)], [.03, .05, .02], "B_Hide", 7, 3)
    m.plate([(-.5, .95), (.5, .95), (.42, .55), (0, .28), (-.42, .55)], "G_ClPurple", .06, (.99, 0, 0), "x", bevel=.0); m.star((1.06, .68, 0), .24, "G_Gold", "x", .06); [m.egg((1.02, y, z), (.1,) * 3, "G_Gold", 8) for y, z in ((.28, 0), (.42, .21), (.42, -.21), (.55, .42), (.55, -.42))]; m.lathe((.1, 1.02, 0), [(.32, 0), (.34, .06), (.12, .16), (.16, .26), (.02, .42)], "G_Gold", 16)
def elear(m, w, h, d): S = [(-.42, .30), (-.15, .52), (.25, .48), (.50, .22), (.48, -.12), (.28, -.42), (.02, -.55), (-.18, -.36), (-.38, -.08)]; q = curve(S + [S[0]], 4)[:-1]; m.plate([(-a * d, b * h) for a, b in q], "B_Hide", w * .5, axis="x", bevel=.05); m.plate([(-a * d * .78, b * h * .78) for a, b in q], "G_HidePink", w * .3, (w * .2, 0, 0), "x", bevel=.06)
def elleg(m, w, h, d): r = w / 2; m.lathe((0, -h / 2, 0), [(r * 1.02, 0), (r * 1.06, h * .06), (r * .94, h * .25), (r * .90, h * .6), (r * 1.02, h)], "B_Hide", 26, lambda a, y: 1 + .012 * sin(y * 40)); [m.egg((cos(a) * r * .94, -h / 2 + .11, sin(a) * r * .94), (.16, .22, .24), "G_Tooth", 10, (-math.degrees(a), 0, 0)) for a in (-.7, -.25, .25, .7)]; m.lathe((0, -h / 2 + .46, 0), [(r * .92, -.07), (r * .99, -.05), (r * .99, .05), (r * .92, .07)], "G_Gold", 28, cap=(False, False))
def carbase(m, w, h, d):
    r = w / 2; m.cyl((0, -h / 2, 0), r * .985, r * .985, h * .9, "B_Paint", 64, .02); m.cyl((0, h / 2 - .07, 0), r, r, .07, "G_Gold", 64, .02, cap=(True, False)); n = 24; q = r * .965
    for i in range(n):
        a, b = i / n * TAU, (i + .97) / n * TAU; k = [.22, .60, .97]
        for u, v in zip(k, k[1:]): P = [(cos(t) * s * q, h / 2, sin(t) * s * q) for s, t in ((u, a), (v, a), (v, b), (u, b))]; board_ = (i * 3 + int(u * 9)) % 11; m.add(np.array(P), [[0, 1, 2, 3]], [np.array([(u * 2, (board_ + .1) / 11), (v * 2, (board_ + .1) / 11), (v * 2, (board_ + .9) / 11), (u * 2, (board_ + .9) / 11)])], "G_Timber", 30, False, tint=R(.85, 1), normals=np.tile((0., 1., 0.), (4, 1)))
        m.egg((cos(a) * r * .99, -.03, sin(a) * r * .99), (.13,) * 3, "G_GlowWarm", 8); m.star((cos((a + b) / 2) * r * .985, -.03, sin((a + b) / 2) * r * .985), .12, "G_Gold", "x", .04, (-math.degrees((a + b) / 2), 0, 0))
    m.cyl((0, h / 2 - .02, 0), r * .23, r * .23, .02, "G_Gold", 32, 0)
def carcolumn(m, w, h, d):
    r = w / 2; m.cyl((0, -h / 2, 0), r * .92, r * .92, h, "B_Paint", 8, .02, smooth=10); [m.lathe((0, y, 0), [(r * .92, -.12), (r * 1.08, -.06), (r * 1.08, .06), (r * .92, .12)], "G_Gold", 32) for y in (-h / 2 + .13, h / 2 - .13, -h * .20)]
    for i in range(8):
        a = (i + .5) / 8 * TAU; c = r * .92 * cos(pi / 8); T = (-math.degrees(a), 0, 0); n = len(m.pieces); m.soft((0, h * .12, 0), (.07, h * .56, r * .54), "G_Gold", .03, 3); m.box((.04, h * .12, 0), (.02, h * .50, r * .40), "G_Pane", .003); m.soft((0, -h * .35, 0), (.06, h * .20, r * .52), "G_Gold", .02, 2); m.box((.03, -h * .35, 0), (.02, h * .15, r * .42), "G_ClCream", .003); m.star((.05, -h * .35, 0), .16, "G_PlRed", "x", .03); m.egg((.05, h * .43, 0), (.12,) * 3, "G_GlowWarm", 8); m.move(n, T, (cos(a) * c, 0, sin(a) * c))
def carroofs(m, w, h, d):
    """Flat stripy top to stand on, with scallops, bulbs and gold round the edge."""
    r = w / 2; n = 24; m.disc((0, -h / 2, 0), r * .97, "G_ClCream", 48, -1)
    for i in range(n):
        a, b = i / n * TAU, (i + 1) / n * TAU; c = (a + b) / 2; mt = "G_ClRed" if i % 2 else "G_ClCream"; P = np.array([(0, h / 2, 0), (cos(a) * r, h / 2, sin(a) * r), (cos(c) * r, h / 2, sin(c) * r), (cos(b) * r, h / 2, sin(b) * r)]); m.add(P, [[0, 1, 2, 3]], [P[:, [0, 2]]], mt, 30, False, normals=np.tile((0., 1., 0.), (4, 1)))
        L = r * (b - a); S = [(-L / 2, .24), (-L / 2, -.22)] + [(-cos(t) * L / 2, -.22 - sin(t) * .28) for t in np.linspace(.2, pi - .2, 7)] + [(L / 2, -.22), (L / 2, .24)]; k = len(m.pieces); m.plate([(x, y) for x, y in S], "G_ClYellow" if i % 2 else "G_ClBlue", .06, axis="x"); m.egg((0, -.55, 0), (.10, .14, .10), "G_Gold", 7); m.move(k, (-math.degrees(c), 0, 0), (cos(c) * r * .995, -h * .15, sin(c) * r * .995))
    m.torus((0, h / 2 - .05, 0), r, .05, "G_Gold", "y", 64, 7); m.torus((0, -h * .5, 0), r * 1.01, .035, "G_Gold", "y", 64, 6)
def carhorse(m, w, h, d):
    """A galloping carousel horse facing +z; the saddle's top is the shape's top."""
    L = d; f = "B_Glaze"; m.moulded([((0, -.02, 0), (w * .74, h * 1.0, L * 1.0)), ((0, .02, L * .30), (w * .72, h * 1.02, L * .45)), ((0, .02, -L * .32), (w * .76, h * 1.02, L * .42)), ((0, .42, L * .46), (.36, .95, .50), (0, 30, 0)), ((0, .78, L * .58), (.32, .55, .42), (0, 30, 0)), ((0, .98, L * .66), (.34, .38, .50)), ((0, .86, L * .82), (.27, .28, .46), (0, 28, 0)), ((0, .77, L * .92), (.26, .24, .24))], f, .035, 3200, 5)
    for e in (-1, 1):
        for z, K, Fo in ((L * .33, (.30, -.46), (.06, -.80)), (-L * .33, (-.10, -.50), (-.40, -.78))): a, b, c = V3(e * w * .24, -h * .15, z), V3(e * w * .27, K[1], z + K[0]), V3(e * w * .27, Fo[1], z + Fo[0]); m.tube([a, a * .5 + b * .5 + V3(e * .02, 0, 0), b, b * .5 + c * .5, c], [.20, .15, .10, .07, .075], f, 12, 4); m.lathe(c - V3(0, .10, 0), [(.115, 0), (.085, .12)], "G_Gold", 12)
        m.eyes((0, 1.04, L * .69), .31, .045, (0, .1, 1)) if e > 0 else None; m.lathe((e * .11, 1.12, L * .56), [(.06, 0), (.07, .06), (.01, .20)], f, 8); m.tube([(e * .14, .82, L * .90), (e * .19, .92, L * .70), (e * .20, .55, L * .30), (e * .18, .42, L * .06)], .022, "G_LeatherRed", 6, 4); m.egg((e * .10, .80, L * .985), (.05, .05, .03), "G_Matt", 6)
    m.soft((0, h / 2 - .06, -.05), (w * .90, .12, L * .44), "G_LeatherRed", .05, 3); m.soft((0, h * .30, -.05), (w * .92, h * .40, L * .52), "G_ClBlue", .12, 4); m.soft((0, h * .13, -.05), (w * .94, .05, L * .54), "G_Gold", .02, 2); m.torus((0, .0, L * .38), .335, .03, "G_LeatherRed", "z", 24, 6); [m.egg((cos(a) * .35, sin(a) * .36, L * .39), (.08,) * 3, "G_Gold", 7) for a in np.linspace(-.6, -pi + .6, 5)]
    for k in range(9): t = k / 8; m.sheet((0, .26 + .92 * t, L * (.26 + .28 * t) - .06), (R(-.25, .25), -.2, -1), (0, 1, 0), .42 - .1 * abs(t - .5), .24, "G_Gold", -1.2, .3, None, 4, 5)
    for k in range(7): m.sheet((R(-.05, .05), .14, -L * .50), (R(-.25, .25), .25, -1), (0, 1, 0), .95, .20, "G_Gold", -2.0, .3, None, 4, 7)
def popcart(m, w, h, d):
    m.soft((0, h * .10, 0), (w, h * .74, d), "B_Enamel", .06, 3); n = 8
    for i in range(1, n, 2): [m.box((-w / 2 + (i + .5) * w / n, h * .12, e * d * .5), (w / n, h * .62, .02), "G_PlWhite", .004) for e in (-1, 1)]
    [m.pic("popcorn", (0, h * .14, e * (d / 2 + .02)), w * .52, w * .30, "+z" if e > 0 else "-z") for e in (-1, 1)]; m.soft((0, h / 2 - .05, 0), (w + .10, .10, d + .10), "G_Gold", .03, 2); [m.wheel((x * w * .27, -h / 2 + .42, e * (d / 2 + .10)), .42, .08, "z", "G_Matt", "G_Gold", 10, "G_PlRed", 28, .14) for x in (-1, 1) for e in (-1, 1)]; [m.tube([(-w / 2, h * .3, e * d * .35), (-w / 2 - .3, h * .36, e * d * .35), (-w / 2 - .5, h * .46, e * d * .35)], .035, "G_Brass", 8, 3) for e in (-1, 1)]; m.rod((-w / 2 - .5, h * .46, -d * .35), (-w / 2 - .5, h * .46, d * .35), .04, "G_OakDark", 10)
def popcorn(m, c, k=.1): c = V3(*c); [m.egg(c + V3(R(-.5, .5), R(-.4, .5), R(-.5, .5)) * k, (k * R(.8, 1.1),) * 3, "G_CloudWhite" if i else "G_ClYellow", 6) for i in range(3)]
def popcase(m, w, h, d):
    m.box((0, -h * .20, 0), (w * .92, h * .6, d * .92), "G_ClCream", .03); [popcorn(m, (R(-.43, .43) * w, h * (.10 + R(0, .13)), R(-.43, .43) * d), .11) for i in range(75)]; [m.box((x * w * .48, 0, z * d * .48), (.08, h, .08), "G_Brass", .012) for x in (-1, 1) for z in (-1, 1)]; [m.box((0, y * h * .48, z * d * .48), (w, .06, .07), "G_Brass", .01) for y in (-1, 1) for z in (-1, 1)]; [m.box((x * w * .48, y * h * .48, 0), (.07, .06, d), "G_Brass", .01) for y in (-1, 1) for x in (-1, 1)]; [popcorn(m, (R(-.44, .44) * w, -h * R(.05, .4), e * d * .465), .10) for i in range(24) for e in (-1, 1)]; m.lathe((0, h * .22, 0), [(.22, 0), (.3, .1), (.3, .2), (.1, .26)], "G_Chrome", 20)
def awning(m, w, h, d):
    n = 9
    for i in range(n):
        x = -w / 2 + (i + .5) * w / n; mt = "G_ClRed" if i % 2 else "G_ClCream"; q = w / n; m.box((x, 0, 0), (q, h, d), mt, .008); S = [(-q / 2, .12), (-q / 2, -.10)] + [(-cos(a) * q / 2, -.10 - sin(a) * .16) for a in np.linspace(.2, pi - .2, 7)] + [(q / 2, -.10), (q / 2, .12)]; [m.plate(S, mt, .04, (x, -h * .2, e * d / 2)) for e in (-1, 1)]
    [m.rod((-w / 2, h * .3, e * d / 2), (w / 2, h * .3, e * d / 2), .035, "G_Gold") for e in (-1, 1)]
def striker(m, w, h, d):
    m.soft((0, 0, 0), (w, h, d), "B_Paint", .05, 2); [m.soft((x * w / 2, 0, 0), (.13, h, d + .10), "G_Gold", .04, 2) for x in (-1, 1)]; m.box((0, 0, d / 2 + .005), (.12, h * .92, .05), "G_Matt", .01); [m.box((s * .09, 0, d / 2 + .02), (.03, h * .92, .06), "G_Chrome", .008) for s in (-1, 1)]; m.soft((0, -h / 2 + .2, 0), (w * 1.7, .4, d * 2.2), "G_LeatherRed", .08, 3); m.soft((0, h / 2 - .06, 0), (w * 1.25, .16, d * 1.4), "G_Gold", .05, 2)
    for e in (-1, 1): m.star((0, h / 2 - .42 if e > 0 else h * .3, e * (d / 2 + .05)), .30, "G_Gold", "z", .07); [m.egg((x * w * .5, -h / 2 + .7 + k * .55, e * (d / 2 + .06)), (.12, .12, .1), "G_GlowWarm", 8) for k in range(13) for x in (-1, 1)]
def strikepad(m, w, h, d): r = w / 2; m.lathe((0, -h / 2, 0), [(r, 0), (r, h * .55), (r * .95, h * .85), (r * .85, h), (.01, h)], "B_Rubber", 32, cap=(True, False), smooth=70); m.torus((0, -h * .3, 0), r, .05, "G_Gold", "y", 36, 7); m.star((0, h / 2 + .004, 0), r * .66, "G_PlYellow", "y", .012); m.torus((0, h / 2, 0), r * .74, .02, "G_PlYellow", "y", 36, 5)
def standrow(m, w, h, d):
    m.box((0, -.05, 0), (w * .995, h - .1, d * .95), "B_Paint", .02); [m.box((0, h / 2 - .045, -d / 2 + d / 4 * (i + .5)), (w, .09, d / 4 - .015), "G_Oak", .015, tint=R(.88, 1)) for i in range(4)]; n = 10; m.soft((0, h / 2 - .14, -d * .48), (w, .07, .06), "G_Gold", .02, 2)
    for i in range(n): x = -w / 2 + (i + .5) * w / n; m.star((x, h / 2 - .44, -d * .48), .20, "G_Gold", "z", .05); m.box((x + w / n / 2, -.05, -d * .48), (.06, h - .2, .05), "G_Gold", .01) if i < n - 1 else None
def peanut(m, w, h, d): m.moulded([((0, 0, d * .22), (w, h, d * .56)), ((0, 0, -d * .22), (w * .92, h * .95, d * .54))], "G_Crust", .03, 160, 2)
def puff(m, w, h, d):
    q = random.Random(8); m.rock((0, 0, 0), (w * .9, h * .8, d * .9), "G_CloudWhite", .10, 3, seed=3, smooth=180); [m.egg((q.uniform(-.34, .34) * w, q.uniform(-.1, .28) * h, q.uniform(-.34, .34) * d), (w * .42, h * .5, d * .44), "G_CloudWhite", 14) for _ in range(7)]

def bench(m, w, h, d):
    """A slatted display bench along its longest side, with a shelf underneath."""
    n = len(m.pieces); wide = w >= d; L, K = (w, d) if wide else (d, w); k = max(3, round(K / .2)); [m.box((0, h / 2 - .04, -K / 2 + K / k * (i + .5)), (L, .08, K / k - .02), "B_Timber", .015, tint=R(.88, 1)) for i in range(k)]; [m.box((0, -h * .22, -K / 2 + K / k * (i + .5)), (L * .97, .05, K / k - .03), "B_Timber", .01, tint=R(.7, .8)) for i in range(k)]; q = max(2, round(L / 2.4) + 1)
    for i in range(q): x = -L / 2 + .12 + (L - .24) * i / (q - 1); [m.box((x, -.04, s * (K / 2 - .07)), (.12, h - .08, .12), "B_Timber", .02, tint=.9) for s in (-1, 1)]
    [m.box((0, h / 2 - .15, s * (K / 2 - .03)), (L, .14, .05), "B_Timber", .015, tint=.92) for s in (-1, 1)]; [m.move(n, (90, 0, 0))] if not wide else None
def kettlespout(m, w, h, d):
    s = min(h, d); m.tube([(-w * .55, -h * .35, 0), (-w * .1, -h * .1, 0), (w * .2, h * .5, 0), (w * .5, h * 1.0, 0)], [s * .62, s * .48, s * .32, s * .26], "B_Glaze", 16, 5, (True, True)); m.torus((w * .5, h * 1.0, 0), s * .25, s * .05, "G_Chrome", "y", 16, 6)
