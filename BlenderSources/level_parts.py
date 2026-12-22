"""
Furniture, rooms, toys and soft play: what the indoor levels are made of. Every builder draws a model of the given
size round the origin, its front towards -z; tops that are walked on stay flat and exactly at h/2.
"""
from level_kit import *

# ---------------------------------------------------------------- wood and upholstery
def board(m, w, h, d, mat="B_Wood", n=0, lip=True):
    """A shelf or table top: boards side by side, with a moulded edge under it."""
    e = min(.05, h * .35); L = max(w, d); n = n or max(1, min(6, round(min(w, d) / .7))); wide = w >= d
    for i in range(n):
        k = (d if wide else w) / n; p = -(d if wide else w) / 2 + k * (i + .5)
        m.box((0, h * .12, p) if wide else (p, h * .12, 0), (w, h * .76, k - .008) if wide else (k - .008, h * .76, d), mat, e * .5, tint=R(.93, 1.0))
    if lip: m.soft((0, -h * .32, 0), (w - e * 2.4, h * .36, d - e * 2.4), mat, h * .12, 2, tint=.9)
def carpetstep(m, w, h, d): board(m, w, h, d, "B_Wood", 2); m.bar("x", -w / 2, w / 2, h * .16, "B_Wood", (0, h * .34, -d / 2), 12)
def planks(m, w, h, d, mat="B_Timber", rope=True, frame_=True):
    """Boards laid across the short way on two bearers, with nails."""
    wide = w >= d; L, K = (w, d) if wide else (d, w); n = max(2, round(L / .38)); k = L / n
    for i in range(n):
        p = -L / 2 + k * (i + .5); t = min(h * .5, .16); s = (k - .02, t, K * R(.985, 1.0)); c = (p, h / 2 - t / 2, R(-.01, .01))
        m.box(c if wide else (c[2], c[1], c[0]), s if wide else s[::-1], mat, .015, tint=R(.86, 1.0))
        for q in (-.38, .38): m.egg((p, h / 2 + .002, q * K) if wide else (q * K, h / 2 + .002, p), (.045, .012, .045), "G_Iron", 6)
    if frame_:
        t = min(h * .5, .16)
        for q in (-.36, .36): m.box((0, -t / 2 , q * K) if wide else (q * K, -t / 2, 0), (L * .98, h - t, K * .10) if wide else (K * .10, h - t, L * .98), mat, .015, tint=.75)
def leg(m, w, h, d, mat="B_Wood", turned=True):
    r = min(w, d) / 2
    if not turned: m.box((0, 0, 0), (w, h, d), mat, r * .15); return
    y = -h / 2; m.box((0, h / 2 - h * .11, 0), (w, h * .22, d), mat, r * .1)
    m.lathe((0, y, 0), [(r * .55, 0), (r * .72, h * .02), (r * .62, h * .07), (r * .9, h * .10), (r * .62, h * .13), (r * .74, h * .35), (r * .98, h * .60), (r * .74, h * .68), (r * 1.0, h * .71), (r * .8, h * .74), (r * .95, h * .78)], mat, 16, smooth=60)
def cabinet(m, w, h, d, kind="doors", n=2, both=False, mat="B_Wood", knob="G_Brass", worktop=None, plinth=True, rows=1):
    """Cupboards, drawers and lockers with framed fronts, proud handles, a worktop and a plinth."""
    p = min(.22, h * .07) if plinth else 0; t = min(.14, h * .06) if worktop else .05; b = d - .12; y0 = -h / 2 + p; H = h - p - t
    m.box((0, y0 + H / 2, .05), (w - .06, H, b), mat, .02, tint=.85)
    if p: m.box((0, -h / 2 + p / 2, .10), (w - .12, p, d - .26), mat, .01, tint=.55)
    if worktop: m.soft((0, h / 2 - t / 2, 0), (w, t, d), worktop, t * .3, 2)
    else: m.soft((0, h / 2 - t, 0), (w, t * 2, d), mat, t * .6, 2)
    for sg in ((-1, 1) if both else (-1,)):
        z = sg * (d / 2 - .045)
        for i in range(n):
            if kind == "drawers": cw, ch, cx, cy = w - .12, H / n, 0, y0 + H / n * (i + .5)
            else: cw, ch, cx, cy = (w - .08) / n, H, -w / 2 + .04 + (w - .08) / n * (i + .5), y0 + H / 2
            door(m, (cx, cy, z), cw - .035, ch - .05, sg, mat, kind, i, knob)
def door(m, c, w, h, sg, mat, kind="doors", i=0, knob="G_Brass"):
    x, y, z = c; f = min(.18, w * .16, h * .22)
    if kind == "lockers":
        m.soft((x, y, z), (w, h, .06), mat, .025, 2)
        for q in (.36, -.36):
            for k in range(5): m.box((x, y + h * q + (k - 2) * .09, z + sg * .035), (w * .5, .03, .03), "G_Matt", .005, (0, sg * 25, 0))
        m.soft((x + w * .32, y, z + sg * .05), (.10, .32, .06), "G_Steel", .02, 2); m.torus((x + w * .32, y - .10, z + sg * .09), .05, .012, "G_Brass", "z", 12, 5); m.soft((x, y + h * .22, z + sg * .035), (w * .4, .16, .02), "G_PlWhite", .008, 1); return
    m.box((x, y, z - sg * .012), (w - f, h - f, .03), mat, .005, tint=.93)
    for s in (-1, 1): m.box((x + s * (w - f) / 2, y, z), (f, h, .06), mat, .012); m.box((x, y + s * (h - f) / 2, z), (w - f * 2, f, .058), mat, .012)
    if min(w, h) > f * 4: m.soft((x, y, z), (w - f * 3.1, h - f * 3.1, .05), mat, .022, 2)
    k = z + sg * .03
    if kind == "drawers":
        if w > 2.2: [m.handle((x + s * w * .27, y, k), .34, knob, (0, 0, sg)) for s in (-1, 1)]
        else: m.handle((x, y, k), min(.5, w * .35), knob, (0, 0, sg))
    else: s = (1 if i % 2 == 0 else -1); m.handle((x + s * (w / 2 - f / 2), y + min(h * .1, .4), k), min(.34, h * .2), knob, (0, 0, sg), (0, 1, 0), .022, .09)
def shelves(m, w, h, d, rows=4, mat="B_Wood", books=True, seedv=1):
    """A bookcase crammed with books, some leaning, and one or two ornaments."""
    t = .14; m.box((0, 0, d / 2 - .04), (w - .1, h - .1, .08), mat, .01, tint=.7)
    for s in (-1, 1): m.box((s * (w / 2 - t / 2), 0, 0), (t, h, d), mat, .02)
    m.soft((0, h / 2 - t / 2, 0), (w, t, d), mat, .04, 2); m.box((0, -h / 2 + .14, .02), (w - t * 2, .28, d - .08), mat, .02); m.box((0, h / 2 - t - .10, -d / 2 + .05), (w - t * 2, .20, .06), mat, .02)
    H = (h - .28 - t) / rows
    for r in range(rows):
        y = -h / 2 + .28 + H * r; m.box((0, y + .03, 0), (w - t * 2, .09, d - .12), mat, .015); x = -w / 2 + t + .08; end = w / 2 - t - .08
        while x < end - .12 and books:
            if R(0, 1) < .10 and x < end - .7: ornament(m, (x + .3, y + .075, -d * .08), .34); x += .66; continue
            bw = R(.10, .24); bh = min(H - .22, R(.62, .92) * (H - .16)); bd = min(d * .62, bh * .72); lean = R(8, 13) if R(0, 1) < .07 else 0
            book(m, (x + bw / 2 + (bh * .1 if lean else 0), y + .075 + bh / 2, -d / 2 + .22 + bd / 2), bw, bh, bd, random.choice(BOOKS), -lean); x += bw + .006 + (bh * .2 if lean else 0)
def book(m, c, w, h, d, col, lean=0):
    """Standing book, spine to the front (-z)."""
    n = len(m.pieces); m.box((0, 0, .01), (w * .78, h * .96, d * .97), "G_Pages", .004); m.box((0, 0, -d / 2 + w * .06), (w, h, w * .14), col, w * .05)
    for s in (-1, 1): m.box((s * (w / 2 - w * .05), 0, 0), (w * .1, h, d), col, .004)
    for y in (.32, -.32): m.box((0, h * y, -d / 2 - .003), (w * .96, h * .03, .012), "G_Gold", .002)
    m.move(n, (0, 0, lean), c)
def flatbook(m, w, h, d, n=1, turn=8):
    """A pile of books lying down; the top one is flat all over."""
    k = h / n
    for i in range(n):
        q = len(m.pieces); s = 1 if i == n - 1 else R(.9, .98); col = "B_Cloth" if n == 1 or i == n - 1 else random.choice(BOOKS); y = -h / 2 + k * (i + .5); m.box((0, y, 0), (w * s * .95, k * .76, d * s * .95), "G_Pages", .01)
        for e in (-1, 1): m.box((0, y + e * (k / 2 - k * .06), 0), (w * s, k * .12, d * s), col, min(.02, k * .05))
        m.soft((-w * s / 2 + k * .08, y, 0), (k * .16, k, d * s), col, k * .07, 2); m.box((-w * s / 2 - .002, y, 0), (.01, k * .5, d * s * .6), "G_Gold", .002)
        if i < n - 1: m.move(q, (R(-turn, turn), 0, 0))
def ornament(m, c, k):
    i = random.randrange(4); x, y, z = c
    if i == 0: m.lathe(c, [(k * .22, 0), (k * .42, k * .35), (k * .36, k * .62), (k * .16, k * .85), (k * .24, k)], random.choice(["G_GlazeBlue", "G_GlazeRed"]) if "G_GlazeBlue" in SPEC else "G_PlBlue", 18, cap=(True, False))
    elif i == 1: m.cyl(c, k * .26, k * .2, k * .1, "G_OakDark", 14); m.egg((x, y + k * .55, z), (k * .8,) * 3, "G_Earth", 16)
    elif i == 2: m.cyl(c, k * .3, k * .3, k * .08, "G_Gold", 14); m.lathe((x, y + k * .08, z), [(k * .06, 0), (k * .08, k * .3), (k * .3, k * .55), (k * .34, k * .85)], "G_Gold", 16)
    else: m.cyl(c, k * .22, k * .3, k * .45, "G_Terracotta", 16); [m.sheet((x, y + k * .42, z), (cos(a), 1.1, sin(a)), (0, 1, 0), k * .7, k * .22, "G_LeafBig", -.7, .3, None, 3, 4) for a in np.linspace(0, TAU, 8)[:-1]]
def soft(m, w, h, d, mat="B_Cloth", r=.15, seg=3, puff=0.0): m.soft((0, 0, 0), (w, h, d), mat, r, seg, puff=puff)
def cushion(m, w, h, d, mat="B_Cloth", puff=.35, button=False, pipe=True):
    r = min(w, h, d) * .48; m.soft((0, 0, 0), (w, h, d), mat, r, 3, puff=puff, n=5)
    if pipe: thin = int(np.argmin((w, h, d))); q = len(m.pieces); s = [(d, w, h), (w, h, d), (w, d, h)][thin]; m.seam((0, 0, 0), (s[0], s[1], s[2]) if thin != 1 else (w, h, d), mat, min(.022, r * .2), 0, r * .1, corner=min(w, h, d) * .5) if thin == 1 else None
    if button: m.egg((0, h / 2, 0) if h <= d else (0, 0, -d / 2), (.09, .04, .09) if h <= d else (.09, .09, .04), mat, 8)
def seatcushion(m, w, h, d, mat="B_Cloth", frame_="B_Wood"):
    m.soft((0, -h * .30, 0), (w, h * .4, d), frame_, h * .12, 2, tint=.8); m.soft((0, h * .12, 0), (w * .96, h * .76, d * .96), mat, h * .32, 3); m.seam((0, 0, 0), (w * .97, h, d * .97), mat, h * .07, -h * .1, 0, .12)
def sofaseat(m, w, h, d):
    """The sofa's base: frame, feet and three plump seat cushions along its length (z)."""
    m.soft((0, -h * .22, 0), (w, h * .46, d), "B_Cloth", .12, 3); n = 3; k = (d - 2.0) / n
    for x in (-1, 1):
        for z in (-1, 1): m.cyl((x * (w / 2 - .4), -h / 2, z * (d / 2 - .5)), .10, .16, h * .10, "G_OakDark", 12)
    for i in range(n): z = -d / 2 + 1.0 + k * (i + .5); m.soft((w * .06, h * .24, z), (w * .88, h * .52, k - .03), "B_Cloth", .20, 4); m.seam((w * .06, h * .24, z), (w * .885, h, k - .02), "B_Cloth", .025, h * .13, 0, .2); m.seam((w * .06, h * .24, z), (w * .885, h, k - .02), "B_Cloth", .025, -h * .13, 0, .2)
    for i in (0, 1): m.soft((0, h * .1, (-1, 1)[i] * (d / 2 - .5)), (w, h * .8, .98), "B_Cloth", .15, 2)
def sofaback(m, w, h, d):
    m.soft((w * .16, 0, 0), (w * .68, h, d), "B_Cloth", .3, 4); n = 3; k = (d - 2.0) / n
    for i in range(n): z = -d / 2 + 1.0 + k * (i + .5); m.soft((-w * .08, h * .16, z), (w * .84, h * .66, k - .05), "B_Cloth", .26, 4, puff=.12, n=4); m.egg((-w * .49, h * .18, z), (.05, .12, .12), "B_Cloth", 10)
def sofaarm(m, w, h, d):
    m.soft((0, -h * .1, 0), (w, h * .8, d * .82), "B_Cloth", .12, 3); m.soft((0, h / 2 - d * .42, 0), (w, d * .84, d), "B_Cloth", d * .40, 5)
    for s in (-1, 1): m.torus((s * (w / 2 - .02), h / 2 - d * .42, 0), d * .34, .028, "B_Cloth", "x", 24, 6); m.egg((s * w / 2, h / 2 - d * .42, 0), (.05, .14, .14), "B_Cloth", 10)
def armback(m, w, h, d):
    """A buttoned wing-chair back."""
    m.plate([(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h * .30), (w * .40, h * .44), (w * .2, h * .485), (0, h / 2), (-w * .2, h * .485), (-w * .40, h * .44), (-w / 2, h * .30)], "B_Cloth", d * .8, (0, 0, d * .08), bevel=.04); m.soft((0, -.02, -d * .20), (w * .86, h * .84, d * .7), "B_Cloth", d * .3, 3, puff=.25, n=5)
    for r in range(3):
        for i in range(3 + r % 2): m.egg(((i - (2 + r % 2) / 2) * w * .22, h * (.26 - r * .22), -d * .5), (.10, .10, .05), "G_OakDark", 8)
def armseat(m, w, h, d):
    for x in (-1, 1):
        for z in (-1, 1): m.lathe((x * (w / 2 - .2), -h / 2, z * (d / 2 - .2)), [(.05, 0), (.09, .06), (.06, .10), (.13, .22)], "G_OakDark", 12)
        m.soft((x * (w / 2 - .02), h * .52, .05), (.34, h * .75, d * .94), "B_Cloth", .16, 4); m.egg((x * (w / 2 - .02), h * .74, -d * .43), (.28, .28, .06), "G_OakDark", 12)
    m.soft((0, -h * .12, 0), (w, h * .46, d), "B_Cloth", .10, 3); m.soft((0, h * .30, -.02), (w * .86, h * .40, d * .94), "B_Cloth", .16, 4)
def pouffe(m, w, h, d):
    r = w / 2; m.lathe((0, -h / 2, 0), [(r * .8, 0), (r * .96, h * .08), (r, h * .3), (r, h * .7), (r * .96, h * .92), (r * .86, h * .985), (r * .5, h), (.02, h)], "B_Knit", 32, wobble=lambda a, y: 1 + .018 * cos(a * 12), cap=(True, False), smooth=80); m.egg((0, h / 2, 0), (.22, .05, .22), "B_Knit", 12)
    for y in (.2, .8): m.torus((0, -h / 2 + h * y, 0), r * 1.0, .03, "B_Knit", "y", 36, 6)
def ladderback(m, w, h, d, mat="B_Wood"):
    """Chair back: posts and curved slats, whichever way it's thin."""
    thin = d < w; W, T = (w, d) if thin else (d, w); at = (lambda x, y, z: (x, y, z)) if thin else (lambda x, y, z: (z, y, x)); sz = (lambda a, b, c: (a, b, c)) if thin else (lambda a, b, c: (c, b, a)); q = min(.2, W * .11)
    for s in (-1, 1): m.box(at(s * (W / 2 - q / 2), 0, 0), sz(q, h, T), mat, .03); m.egg(at(s * (W / 2 - q / 2), h / 2, 0), (q * .9, q * .6, q * .9), mat, 10)
    n = 4 if h > 2.5 else 3
    for i in range(n): y = h * (.38 - i * .72 / n); m.soft(at(0, y, 0), sz(W - q * 1.6, h * .11, T * .55), mat, T * .2, 2)
def stool(m, w, h, d, mat="B_Wood"):
    r = w / 2; m.lathe((0, h / 2 - h * .07 - .06, 0), [(r * .9, 0), (r, .05), (r, h * .07 + .02), (r * .95, h * .07 + .06)], mat, 28, cap=(True, True)); H = h * .93 - .06
    for i in range(4):
        a = i * pi / 2 + pi / 4; p = lambda k, y: (cos(a) * r * k, y, sin(a) * r * k); m.tube([p(.95, -h / 2), p(.8, -h / 2 + H * .5), p(.62, -h / 2 + H)], [.06 * w / 1.6, .085 * w / 1.6, .06 * w / 1.6], mat, 10, 3)
        b = a + pi / 2
        for yy, k in ((.30, .87), (.5, .8)):
            if (i % 2) == (yy == .5): y = -h / 2 + H * yy; m.rod((cos(a) * r * k, y, sin(a) * r * k), (cos(b) * r * k, y, sin(b) * r * k), .035, mat, 8)
def legframe(m, w, h, d, mat="B_Wood"):
    for x in (-1, 1):
        for z in (-1, 1): n = len(m.pieces); leg(m, .2, h, .2, mat); m.move(n, c=(x * (w / 2 - .1), 0, z * (d / 2 - .1)))
        m.box((x * (w / 2 - .1), -h * .15, 0), (.08, .12, d - .3), mat, .02); m.box((0, -h * .28, x * (d / 2 - .1)), (w - .3, .12, .08), mat, .02)
def bed(m, w, h, d):
    """Bed, made up: frame, mattress, a quilted duvet hanging over the sides and a turned-down sheet. Head at +z."""
    m.box((0, -h * .30, 0), (w, h * .32, d), "G_Oak", .06)
    for x in (-1, 1):
        for z in (-1, 1): m.lathe((x * (w / 2 - .3), -h / 2, z * (d / 2 - .3)), [(.12, 0), (.2, .1), (.14, .18), (.22, .28)], "G_Oak", 14)
    m.soft((0, h * .12, 0), (w - .2, h * .62, d - .2), "G_ClWhite", .25, 3); m.seam((0, 0, 0), (w - .19, h, d - .19), "G_ClWhite", .03, h * .28, 0, .3); D = d * .8; z = -d / 2 + D / 2
    m.soft((0, h * .20, z), (w + .12, h * .6 + .06, D + .1), "B_Quilted__Duvet", .28, 4); m.soft((0, h * .22, z + D / 2 + .1), (w + .14, h * .56 + .08, .8), "G_ClCream", .27, 4)
def headboard(m, w, h, d, mat="B_Wood"):
    for s in (-1, 1): m.box((s * (w / 2 - .22), -.1, 0), (.42, h - .2, d), mat, .06); m.egg((s * (w / 2 - .22), h / 2 - .14, 0), (.42, .36, .42), mat, 16)
    m.plate([(-w / 2 + .4, -h / 2), (w / 2 - .4, -h / 2), (w / 2 - .4, h * .30)] + [(cos(a) * (w / 2 - .4), h * .30 + sin(a) * h * .18) for a in np.linspace(.15, pi - .15, 12)] + [(-w / 2 + .4, h * .30)], mat, d * .5)
    for i in (-1, 0, 1): m.soft((i * (w - .8) * .31, -h * .02, -d * .26), ((w - .8) * .28, h * .52, .10), mat, .045, 2)
def pillow(m, w, h, d): m.soft((0, 0, 0), (w, h, d), "G_ClWhite", h * .48, 3, puff=.55, n=7)
def duvet(m, w, h, d): m.soft((0, 0, 0), (w + .1, h, d), "B_Quilted", h * .45, 4, puff=.12, n=6); m.soft((0, h * .02, d / 2 - .8), (w + .16, h * 1.02, .8), "G_ClCream", h * .45, 3)
def bunk(m, w, h, d):
    m.box((0, -h * .1, 0), (w, h * .8, d), "B_Wood", .05); m.soft((0, h / 2 - min(.25, h * .3), 0), (w - .3, min(.5, h * .6), d - .3), "G_ClWhite", .12, 3)
    for s in (-1, 1): m.box((s * (w / 2 - .06), 0, 0), (.14, h * .72, d + .02), "B_Wood", .04)
def rug(m, w, h, d): r = w / 2; m.cyl((0, -h / 2, 0), r, r, h, "B_Weave", 56, .004); [m.torus((0, h / 2, 0), r * k, .03, c, "y", 56, 5) for k, c in ((.97, "G_ClCream"), (.8, "G_ClCream"), (.45, "G_Gold"))]
def lampshade(m, w, h, d):
    r = w / 2; n = 28; pr = [(r, 0), (r * .97, h * .06), (r * .70, h * .94), (r * .69, h)]; m.lathe((0, -h / 2, 0), pr, "B_Linen", n * 2, wobble=lambda a, y: 1 + .012 * cos(a * n), cap=(False, False)); m.lathe((0, -h / 2, 0), [(a * .985, b) for a, b in pr], "G_GlowWarm", 28, cap=(False, False))
    m.torus((0, -h / 2 + .02, 0), r, .03, "G_ClCream", "y", 40, 6); m.torus((0, h / 2 - .02, 0), r * .695, .025, "G_ClCream", "y", 40, 6); m.egg((0, 0, 0), (r * .3, r * .4, r * .3), "G_GlowWhite", 12); m.rod((0, h * .2, 0), (0, h * .62, 0), .02, "G_Brass"); m.egg((0, h * .64, 0), (.1, .12, .1), "G_Brass", 10)
def lampbase(m, w, h, d): r = w / 2; m.lathe((0, -h / 2, 0), [(r * .9, 0), (r, h * .1), (r * .96, h * .35), (r * .6, h * .5), (r * .4, h * .75), (r * .3, h)], "G_Brass", 28)
def lamppole(m, w, h, d): r = w / 2; m.lathe((0, -h / 2, 0), [(r * 1.4, 0), (r * .8, h * .06), (r * 2.4, h * .22), (r * 2.8, h * .35), (r * 1.2, h * .58), (r * .7, h * .7), (r * .7, h)], "B_Glaze", 20)

# ---------------------------------------------------------------- on the walls
def window(m, w, h, d, cols=2, rows=2, frame_="G_White", sky=True, sill=True):
    """A window with depth: bright panes, glazing bars and a sill. Front -z."""
    f = min(.24, w * .07); m.box((0, 0, d * .2), (w - f, h - f, .02), "G_Pane", .004)
    for s in (-1, 1): m.box((s * (w - f) / 2, 0, -.05), (f, h, .2), frame_, .03); m.box((0, s * (h - f) / 2, -.05), (w - f * 2, f, .2), frame_, .03)
    for i in range(1, cols): m.box((-w / 2 + w / cols * i, 0, -.03), (f * .5, h - f, .12), frame_, .02)
    for i in range(1, rows): m.box((0, -h / 2 + h / rows * i, -.03), (w - f, f * .5, .12), frame_, .02)
    if sill: m.box((0, -h / 2 - .05, -.16), (w + .3, .12, .44), frame_, .03)
def curtain(m, w, h, d, side=1, mat="B_Weave"):
    """Pleated cloth, gathered by a tie."""
    n = 40; rows = 14; g = lambda x, y: (1 - .32 * math.exp(-((y - .36) / .16) ** 2))
    P, U = [], []
    for j in range(rows + 1):
        t = j / rows
        for i in range(n + 1): u = i / n; k = g(u, t); P.append((((u - .5) * w * k), -h / 2 + h * t, sin(u * TAU * 6 + sin(t * 5) * .3) * d * .42 * k)); U.append((u * w * 1.6 / TILE.get(mat, 1), t * h / TILE.get(mat, 1)))
    U = np.array(U); F = [[j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i] for j in range(rows) for i in range(n)]; P = np.array(P)
    for q in (0, 1): m.add(P + V3(0, 0, .02 * q), F if q else [f[::-1] for f in F], [U[f] if q else U[f[::-1]] for f in F], mat, 180, False, normals=None)
    m.soft((0, -h / 2 + h * .36, 0), (w * .72, .16, d * 1.05), "G_Gold", .05, 2); m.bar("x", -w * .56, w * .56, .06, "G_Brass", (0, h / 2 + .02, 0), 10); [m.torus((x * w * .5, h / 2 + .02, 0), .09, .015, "G_Brass", "x", 12, 5) for x in np.linspace(-.95, .95, 7)]
def picture(m, w, h, d, pic="landscape", frame_="G_Gold", glass=False):
    """A picture in a moulded frame, facing -z."""
    f = min(w, h) * .11; m.pic(pic, (0, 0, -d * .1), w - f * 1.6, h - f * 1.6)
    for s in (-1, 1):
        m.soft((s * (w - f) / 2, 0, 0), (f, h, d), frame_, min(d, f) * .35, 2); m.soft((0, s * (h - f) / 2, 0), (w, f, d), frame_, min(d, f) * .35, 2)
        for t in (-1, 1): m.egg((s * (w - f) / 2, t * (h - f) / 2, -d * .4), (f * 1.2, f * 1.2, d * .5), frame_, 10)
def poster(m, w, h, d, pic="rocketposter"):
    m.box((0, 0, d * .3), (w, h, d * .2), "G_Paper", .004); m.pic(pic, (0, 0, d * .15), w * .96, h * .96); [m.egg((a * w * .46, b * h * .46, 0), (.10, .10, .06), c, 8) for a, b, c in ((-1, 1, "G_PlRed"), (1, 1, "G_PlBlue"), (-1, -1, "G_PlYellow"), (1, -1, "G_PlGreen"))]
def clockface(m, w, h, d, hands=True, flat=False):
    """A round wall clock facing -z."""
    if flat: n = len(m.pieces); clockface(m, w, d, h); m.move(n, (0, 90, 0)); return              # a cylinder tipped on its side in the game: its -z... is its own underside or top
    r = min(w, h) / 2; n = len(m.pieces); m.lathe((0, 0, 0), [(r * .94, -d / 2), (r, -d * .3), (r, d * .3), (r * .9, d / 2), (r * .86, d * .2)], "B_Plastic", 40, cap=(True, False)); m.lay(n, "z"); [p["v"].__setitem__((slice(None), 2), -p["v"][:, 2]) for p in m.pieces[n:]]
    m.round_pic("clock", (0, 0, -d * .22), r * .90)
    if hands: m.box((0, r * .22, -d * .36), (r * .07, r * .56, .02), "G_Matt", .004); m.box((r * .28, -r * .06, -d * .42), (r * .05, r * .74, .02), "G_Matt", .004, (0, 0, -102)); m.egg((0, 0, -d * .45), (r * .14, r * .14, .04), "G_PlRed", 10)
def plankdoor(m, w, h, d, mat="B_Timber"):
    n = 5
    for i in range(n): m.box((-w / 2 + w / n * (i + .5), 0, 0), (w / n - .012, h, d * .7), mat, .02, tint=R(.88, 1))
    for y in (-.32, .32):
        m.box((0, h * y, -d * .38), (w * .96, .26, d * .24), mat, .02, tint=.8)
        for s in (-1, 1): m.soft((s * w * .27, h * y, -d * .52), (w * .42, .09, .03), "G_Iron", .012, 1); [m.egg((s * w * (.12 + k * .14), h * y, -d * .55), (.05, .05, .03), "G_Iron", 6) for k in range(3)]
    m.torus((w * .34, 0, -d * .56), .11, .022, "G_Iron", "z", 16, 6)
def paneldoor(m, w, h, d, glass=True, mat="B_Paint"):
    m.box((0, 0, d * .1), (w - .3, h, d * .6), mat, .01, tint=.95); z = -d * .3; f = w * .13
    for s in (-1, 1): m.box((s * (w / 2 + .06), .05, -.03), (.2, h + .2, d + .12), "G_White", .02); m.box((s * (w - .3 - f) / 2, 0, z), (f, h, .06), mat, .012)
    m.box((0, h / 2 + .1, -.03), (w + .32, .22, d + .12), "G_White", .02)
    for y, t in ((-.47, .06), (-.10, .05), (.47, .06)): m.box((0, h * y, z), (w - .3 - f * 2, h * t, .06), mat, .012)
    m.soft((0, -h * .285, z + .02), (w * .5, h * .26, .05), mat, .02, 2)
    if glass: m.box((0, h * .185, z + .01), (w - .3 - f * 2, h * .5, .02), "G_Pane", .002); m.box((0, h * .185, z), (.06, h * .5, .05), mat, .01); m.box((0, h * .185, z), (w - .3 - f * 2, .06, .05), mat, .01)
    m.box((w * .36, -h * .04, z - .04), (.14, .5, .03), "G_Brass", .01); m.handle((w * .36, -h * .02, z - .04), .26, "G_Brass", (0, 0, -1), (1, 0, 0), .025, .09)

# ---------------------------------------------------------------- pots, bowls and kitchen things
def pot(m, w, h, d, mat="B_Glaze", soil=True):
    r = w / 2; pr = [(r * .66, 0), (r * .72, h * .02), (r * .90, h * .74), (r * .90, h * .78), (r, h * .80), (r, h * .97), (r * .97, h), (r * .86, h), (r * .84, h * .88)]; m.lathe((0, -h / 2, 0), pr, mat, 36, cap=(True, False))
    if soil: m.lathe((0, h / 2 - h * .12, 0), [(r * .85, 0), (r * .5, h * .04), (.01, h * .06)], "G_Soil", 18, cap=(False, False), wobble=lambda a, y: 1 + .03 * sin(a * 7))
def bowl(m, w, h, d, mat="B_Glaze"): r = w / 2; m.lathe((0, -h / 2, 0), [(r * .4, 0), (r * .42, h * .06), (r * .36, h * .1), (r * .72, h * .35), (r * .95, h * .8), (r, h), (r * .95, h), (r * .9, h * .8), (r * .66, h * .42), (.01, h * .25)], mat, 36, cap=(True, False))
def fruitbowl(m, w, h, d): bowl(m, w, h, d); [m.egg((cos(a) * w * .22, h * .30, sin(a) * w * .22), (w * .26,) * 3, c, 14) for a, c in zip(np.linspace(0, TAU, 6), ("G_Apple", "G_Carrot", "G_LeafBig", "G_Apple", "G_Banana"))]; m.egg((0, h * .55, 0), (w * .26,) * 3, "G_Apple", 14)
def mug(m, w, h, d, tea=False):
    r = w / 2 * .84; m.lathe((0, -h / 2, 0), [(r * .86, 0), (r * .96, h * .04), (r, h * .15), (r, h * .95), (r * .97, h), (r * .9, h), (r * .88, h * .9), (r * .86, h * .5)], "B_Glaze", 28, cap=(True, False)); m.disc((0, h * .36, 0), r * .88, "G_Choc", 24)
    m.tube([(r * .95, h * .28, 0), (r * 1.4, h * .26, 0), (r * 1.5, -h * .02, 0), (r * 1.32, -h * .26, 0), (r * .95, -h * .28, 0)], h * .06, "B_Glaze", 8, 4)
def kettle(m, w, h, d):
    r = w / 2; m.lathe((0, -h / 2, 0), [(r * .9, 0), (r, h * .06), (r * .98, h * .3), (r * .80, h * .72), (r * .55, h * .90), (r * .5, h * .92)], "B_Enamel", 36, cap=(True, True)); m.torus((0, -h / 2 + h * .06, 0), r * .98, .03, "G_Chrome", "y", 36, 6)
    m.tube([(-r * .55, h * .36, 0), (-r * .7, h * .72, 0), (0, h * .95, 0), (r * .7, h * .72, 0), (r * .55, h * .36, 0)], [.05, .06, .09, .06, .05], "G_Matt", 10, 5)
def pan(m, w, h, d): r = w / 2; m.lathe((0, -h / 2, 0), [(r * .9, 0), (r * .96, h * .06), (r * .96, h * .92), (r, h * .95), (r, h), (r * .92, h), (r * .91, h * .5), (.01, h * .48)], "B_Metal", 40, cap=(True, False)); [m.handle((0, h * .3, s * r * .96), .36, "G_Steel", (0, 0, s), r=.035) for s in (1,)]
def soup(m, w, h, d): m.cyl((0, -h / 2, 0), w / 2, w / 2, h, "B_Glaze", 28, .01); [m.egg((cos(a) * w * q, h * .5, sin(a) * w * q), (.16, .06, .13), c, 8, (a * 50, 0, 0)) for a, q, c in ((.3, .2, "G_Carrot"), (1.6, .34, "G_LeafBig"), (2.5, .15, "G_Cheese"), (3.8, .32, "G_Carrot"), (5.1, .27, "G_LeafBig"))]
def jelly(m, w, h, d):
    r = w / 2; m.lathe((0, -h / 2, 0), [(r, 0), (r * .98, h * .1), (r * .84, h * .55), (r * .80, h * .60), (r * .66, h * .92), (r * .54, h), (.01, h * .98)], "B_Glaze", 48, wobble=lambda a, y: 1 + .07 * abs(cos(a * 5)) ** .7 - .04, cap=(True, False), smooth=70); m.lathe((0, -h / 2 - .01, 0), [(r * 1.1, .03), (r * 1.12, .05), (r * .9, .0)], "G_GlazeWhite", 36, cap=(True, True))
def cake(m, w, h, d):
    """A layer cake with cream, dripping icing and a ring of cream swirls. The top is flat."""
    r = w / 2; y = -h / 2
    for i in range(2): m.lathe((0, y + h * (.02 + i * .44), 0), [(r * .93, 0), (r * .97, .04), (r * .97, h * .38), (r * .93, h * .42)], "G_Crumb", 40, repeat=6); m.lathe((0, y + h * (.41 + i * .44), 0), [(r * .95, 0), (r * 1.0, h * .03), (r * .95, h * .07)], "G_Cream", 40, wobble=lambda a, yy: 1 + .012 * sin(a * 13))
    drip = lambda a: .5 + .5 * sin(a * 9) * cos(a * 4 + 1); m.loft([[(cos(a) * r * k, h / 2 - (0 if q == 0 else h * (.06 if q == 1 else (.14 + .26 * drip(a)))), sin(a) * r * k) for a in np.linspace(0, TAU, 72, endpoint=False)] for q, k in ((0, .97), (1, 1.012), (2, 1.0))][::-1], "G_IcingPink", cap=(False, False), smooth=70); m.disc((0, h / 2, 0), r * .975, "G_Icing", 48)
    for i in range(12): a = i / 12 * TAU; m.lathe((cos(a) * r * .84, h / 2 - .01, sin(a) * r * .84), [(.11, 0), (.13, .04), (.09, .09), (.05, .13), (.005, .19)], "G_IcingWhite", 10, wobble=lambda b, yy: 1 + .12 * cos(b * 5 + yy * 30), cap=(False, False))
def cardbox(m, w, h, d, front="cereal", side="cerealside", mat="G_Card"):
    m.box((0, 0, 0), (w, h, d), mat, .012); m.pic(front, (0, 0, -d / 2 - .002), w * .99, h * .99, cut=(0, 0, 1, 1)); m.pic(front, (0, 0, d / 2 + .002), w * .99, h * .99, "+z"); [m.pic(side, (s * (w / 2 + .002), 0, 0), d * .98, h * .99, "+x" if s > 0 else "-x") for s in (-1, 1)]; m.box((0, h / 2 + .005, 0), (w * .4, .02, d * .9), mat, .004)
def toaster(m, w, h, d):
    """Chrome-ended toaster, slots along x, lever at -x."""
    m.soft((0, .04, 0), (w * .94, h - .10, d * .98), "B_Enamel", .22, 4); [m.soft((s * w * .47, .02, 0), (w * .08, h - .06, d), "G_Chrome", .05, 3) for s in (-1, 1)]; m.box((0, -h / 2 + .05, 0), (w * .92, .10, d * .86), "G_Matt", .03)
    for z in (-1, 1): m.soft((0, h / 2 - .012, z * d * .165), (w * .66, .03, d * .15), "G_Chrome", .012, 1); m.box((0, h / 2 - .0, z * d * .165), (w * .62, .012, d * .095), "G_Coal", .002)
    m.box((-w / 2 - .02, .05, 0), (.02, h * .5, .05), "G_Matt", .004); m.soft((-w / 2 - .06, h * .16, 0), (.10, .10, .24), "G_Matt", .04, 2); m.knob((-w / 2 - .02, -h * .22, d * .25), .06, "G_Matt", (-1, 0, 0))
def sack(m, w, h, d, pic="flour", mat="G_Paper"):
    m.soft((0, -h * .04, 0), (w, h * .92, d), mat, .16, 3, puff=.10, n=6); m.box((0, h * .45, 0), (w * .9, h * .1, d * .22), mat, .03); m.box((0, h * .485, 0), (w * .92, .05, d * .3), "G_ClRed", .02); m.pic(pic, (0, -h * .02, -d / 2 - .012), w * .8, w * .8)
def tin(m, w, h, d): m.soft((0, -h * .1, 0), (w * .97, h * .8, d * .97), "B_Enamel", .22, 4); m.soft((0, h * .36, 0), (w, h * .28, d), "B_Enamel", .13, 4); m.seam((0, 0, 0), (w, h, d), "G_Gold", .02, h * .24, 0, .24); m.egg((0, -h * .10, -d * .475), (w * .66, h * .46, .06), "G_ClCream", 28); m.star((0, -h * .10, -d * .497), h * .17, "G_Gold", "z", .03); [m.egg((x * w * .22, -h * .10, -d * .497), (.13, .13, .04), "G_Ginger", 12) for x in (-1, 1)]; m.torus((0, h / 2, 0), .16, .03, "G_Gold", "z", 20, 6)
def tapwater(m, w, h, d): r = w / 2; m.lathe((0, -h / 2, 0), [(r * 1.5, 0), (r * 1.4, .05), (r, .1), (r * .85, h * .8), (r, h)], "G_Chrome", 18)
def sink(m, w, h, d, deep=True):
    f = min(w, d) * .07; m.soft((0, h * .1, 0), (w * .84, .03, d * .84), "G_Steel", .01, 1, tint=.7)
    for s in (-1, 1): m.soft((s * (w - f) / 2, h / 2 + .01, 0), (f, .08, d), "G_Chrome", .035, 2); m.soft((0, h / 2 + .01, s * (d - f) / 2), (w, .08, f), "G_Chrome", .035, 2)
    m.torus((0, h * .1 + .02, 0), .13, .02, "G_Chrome", "y", 18, 6); m.disc((0, h * .1 + .021, 0), .12, "G_Matt", 14)
def hob(m, w, h, d, rings=4):
    m.soft((0, 0, 0), (w, h, d), "G_PlBlack", h * .4, 2)
    for x in (-1, 1):
        for z in ((-1, 1) if rings > 1 else (0,)): c = (x * w * .24, h / 2, z * d * .22) if rings > 2 else (0, h / 2, 0); [m.torus((c[0], c[1] + .01, c[2]), r, .025, "G_Iron", "y", 28, 6) for r in (.2, .34, .48)]
    for i in range(4): m.knob((-w * .3 + i * w * .2, 0, -d / 2 - .01), .09, "G_Steel", (0, 0, -1))
def hobring(m, w, h, d): r = w / 2; m.cyl((0, -h / 2, 0), r, r, h * .6, "G_PlBlack", 28, .01); [m.torus((0, h * .3, 0), r * k, r * .07, "G_Iron", "y", 28, 6) for k in (.3, .58, .86)]
def teapot(m, w, h, d):
    r = w / 2 * .86; m.lathe((0, -h / 2, 0), [(r * .6, 0), (r * .62, h * .05), (r * .95, h * .28), (r, h * .48), (r * .84, h * .76), (r * .52, h * .92), (r * .50, h)], "B_Glaze", 32); m.tube([(-r * .8, -h * .12, 0), (-r * 1.25, 0, 0), (-r * 1.35, h * .28, 0), (-r * 1.62, h * .42, 0)], [.16, .12, .085, .075], "B_Glaze", 12, 5); m.tube([(r * .85, h * .24, 0), (r * 1.35, h * .30, 0), (r * 1.5, 0, 0), (r * 1.25, -h * .22, 0), (r * .88, -h * .20, 0)], .055, "B_Glaze", 10, 5); [m.egg((cos(a) * r * 1.0, -h * .02, sin(a) * r), (.16, .16, .16), "G_PlWhite", 8) for a in np.linspace(.6, TAU + .6, 9)[:-1]]
def plate_(m, w, h, d): r = w / 2; m.lathe((0, -h / 2, 0), [(r * .55, 0), (r * .6, h * .3), (r * .97, h * .9), (r, h), (r * .95, h), (r * .62, h * .5), (.01, h * .45)], "B_Glaze", 36, cap=(True, False)); m.torus((0, h * .38, 0), r * .86, .018, "G_PlBlue", "y", 36, 4)
def bin_(m, w, h, d): r = w / 2; m.lathe((0, -h / 2, 0), [(r * .92, 0), (r * .96, .08), (r * .94, .12), (r * .97, h * .5), (r * .95, h * .96), (r * .98, h)], "B_Metal", 36); m.torus((0, -h / 2 + .1, 0), r * .96, .05, "G_Matt", "y", 36, 6); m.soft((0, -h / 2 + .12, -r * 1.08), (.5, .07, .5), "G_Matt", .03, 2)
def binlid(m, w, h, d): r = w / 2; m.lathe((0, -h / 2, 0), [(r, 0), (r, h * .5), (r * .9, h * 1.0), (r * .5, h * 1.5), (.01, h * 1.6)], "G_Chrome", 36, cap=(True, False)); m.torus((0, -h * .3, 0), r, .03, "G_Matt", "y", 36, 6)
def mixerbase(m, w, h, d): m.soft((0, -h * .32, -.1), (w, h * .36, d + .1), "B_Enamel", .16, 4); m.soft((0, h * .12, d * .32), (w * .56, h * .95, d * .36), "B_Enamel", .2, 4); m.torus((0, -h * .1, -d * .34), .34, .035, "G_Chrome", "y", 24, 6)
def mixerarm(m, w, h, d): m.soft((0, 0, 0), (w, h, d), "B_Enamel", .36, 5); m.torus((0, 0, -d * .30), h * .5, .03, "G_Chrome", "z", 28, 6); m.cyl((0, -h * .62, -d * .32), .16, .22, .2, "G_Chrome", 16); m.rod((0, -h * .6, -d * .32), (0, -h * 1.0, -d * .32), .05, "G_Chrome"); [m.torus((0, -h * 1.35, -d * .32), .26 * k, .025, "G_Chrome", ax, 20, 5) for ax, k in (("x", 1), ("z", 1))]; m.knob((w / 2, 0, d * .1), .1, "G_Chrome", (1, 0, 0)); m.star((-w / 2 - .01, 0, .2), .18, "G_Chrome", "x", .03)
def mixbowl(m, w, h, d): r = w / 2; m.lathe((0, -h / 2, 0), [(r * .4, 0), (r * .45, h * .06), (r * .80, h * .35), (r * .96, h * .85), (r, h * .97), (r * .97, h), (r * .9, h * .85), (r * .7, h * .5), (.01, h * .45)], "G_Chrome", 36, cap=(True, False)); m.lathe((0, h * .05, 0), [(r * .8, 0), (r * .4, .05), (.01, .09)], "G_Cream", 20, cap=(False, False))
def bottle(m, w, h, d):
    r = w / 2; m.lathe((0, -h / 2, 0), [(r * .94, 0), (r, h * .04), (r, h * .55), (r * .85, h * .66), (r * .36, h * .78), (r * .34, h * .92), (r * .4, h * .93), (r * .4, h)], "B_Glaze", 22); m.cyl((0, h * .42, 0), r * .44, r * .44, h * .09, "G_PlRed", 16, .01); m.cyl((0, -h * .34, 0), r * 1.02, r * 1.02, h * .32, "G_Paper", 22, .002)
def carton(m, w, h, d): m.box((0, -h * .1, 0), (w, h * .8, d), "G_PlWhite", .02); m.plate([(-d / 2, h * .3), (d / 2, h * .3), (0, h * .47)], "G_PlWhite", w, axis="x"); m.box((0, h * .47, 0), (w, h * .12, .05), "G_PlWhite", .01); [m.pic("milk", (s * (w / 2 + .003), -h * .1, 0), d * .96, h * .78, "+x" if s > 0 else "-x") for s in (-1, 1)]; [m.pic("milk", (0, -h * .1, s * (d / 2 + .003)), w * .96, h * .78, "+z" if s > 0 else "-z") for s in (-1, 1)]
def cheese(m, w, h, d): m.plate([(-w / 2, -d / 2), (w / 2, -d * .1), (w / 2, d * .1), (-w / 2, d / 2)], "G_Cheese", h, axis="y", bevel=.05); [m.egg((x * w, y * h, -d * (.30 - x * .38)), (q, q, q * .5), "G_Crumb", 8, (-20, 0, 0)) for x, y, q in ((-.2, .1, .14), (.05, -.2, .1), (.2, .2, .09))]; [m.egg((x * w, h / 2, z * d), (q, .03, q), "G_Crumb", 8) for x, z, q in ((-.25, .1, .13), (0, -.08, .1), (.2, .05, .08))]
def fridgedoor(m, w, h, d):
    """Fridge door seen from -x: enamel, chrome trim, a long handle, a note and magnets."""
    m.soft((0, 0, 0), (w, h, d), "B_Enamel", .08, 3); m.box((-w / 2 - .004, h * .16, 0), (.012, .05, d * .98), "G_Matt", .002); m.box((-w / 2 - .01, h * .40, -d * .28), (.02, .22, 1.0), "G_Chrome", .006)
def shelf_glass(m, w, h, d): m.box((0, 0, 0), (w, h * .5, d), "G_Pane", .01); m.soft((-w / 2 + .05, 0, 0), (.1, h, d), "G_PlWhite", .04, 2)

# ---------------------------------------------------------------- desks, offices, classrooms
def laptop(m, w, h, d): m.soft((0, 0, 0), (w, h, d), "G_Steel", h * .4, 2); m.pic("keyboard", (0, h / 2 + .002, d * .12), w * .88, d * .52, "+y"); m.soft((0, h / 2, -d * .32), (w * .3, .01, d * .2), "G_PlGrey", .004, 1)
def laptopscreen(m, w, h, d): m.soft((0, 0, 0), (w, h, d), "G_Steel", d * .4, 2); m.screen("desktop", (0, .0, d / 2 + .003), w * .93, h * .9, "+z")
def monitor(m, w, h, d): m.soft((0, 0, .01), (w, h, d * .7), "G_PlBlack", .035, 3); m.soft((0, 0, d * .35), (w * .6, h * .6, d * .5), "G_PlBlack", .04, 2); m.screen("desktop", (0, .02, -d / 2 + .02), w * .94, h * .88)
def monitorstand(m, w, h, d): m.box((0, .15, 0), (w * .5, h + .3, d * .3), "G_PlBlack", .02); m.soft((0, -h / 2 + .03, -.05), (w * 3, .05, d * 2.4), "G_PlBlack", .02, 2)
def keyboard(m, w, h, d): m.soft((0, 0, 0), (w, h, d), "G_PlBlack", h * .4, 2); m.pic("keyboard", (0, h / 2 + .002, 0), w * .97, d * .94, "+y")
def pencilpot(m, w, h, d):
    r = w / 2; m.lathe((0, -h / 2, 0), [(r * .9, 0), (r, .03), (r, h), (r * .9, h), (r * .9, h * .4)], "B_Glaze", 22, cap=(True, False))
    for i, c in enumerate(("G_PlRed", "G_PlYellow", "G_PlBlue", "G_PlGreen", "G_PlPurple")): a = i / 5 * TAU; p, q = V3(cos(a) * r * .4, -h * .3, sin(a) * r * .4), V3(cos(a) * r * .95, h * (.95 + .12 * (i % 3)), sin(a) * r * .95); m.rod(p, q, .035, c, 6); m.rod(q, q + (q - p) * .1, .035, "G_Pine", 6, .006)
def exercisebook(m, w, h, d): m.box((0, -h * .1, 0), (w * .97, h * .7, d * .97), "G_Pages", .004); m.box((0, h * .4, 0), (w, h * .2, d), "G_BookBlue", .003); m.pic("exercise", (0, h / 2 + .002, 0), w * .98, d * .98, "+y")
def rubber(m, w, h, d): m.soft((-w * .2, 0, 0), (w * .6, h, d), "G_PlPink", h * .3, 3); m.box((w * .2, 0, 0), (w * .6, h * 1.03, d * 1.03), "G_PlBlue", .01)
def pencil(m, w, h, d):
    """A giant pencil lying along x; its top is one flat side."""
    a = h / 2; s = h / 2 / cos(pi / 6) ; ring = lambda x, k=1: [(x, sin(q) * h / 2 * k / sin(pi / 3), cos(q) * d / 2 * k) for q in [pi / 3 * i for i in range(6)]]
    m.loft([ring(-w / 2), ring(w / 2)], "B_Plastic", smooth=20); [m.box((0, h * .5 - .003, z * d * .25), (w, .012, .02), "G_Gold", .001) for z in (-1, 1)]; m.pic("exercise", (w * .2, h / 2 + .002, 0), .02, .02, "+y")
def ruler(m, w, h, d):
    m.soft((0, 0, 0), (w, h, d), "B_Wood", h * .3, 2)
    for i in range(1, 60): x = -w / 2 + w * i / 60; L = .3 if i % 10 == 0 else .2 if i % 5 == 0 else .12; m.box((x, h / 2 + .001, -d / 2 + d * L / 2 + .02), (.012 if i % 10 else .02, .003, d * L), "G_Matt", .0005)
    m.torus((w * .47, h / 2, d * .2), .05, .012, "G_Brass", "y", 12, 5)
def plane(m, w, h, d):
    """A folded paper dart pointing to +z."""
    a, b, c = V3(0, h * .3, d / 2), V3(-w / 2, h / 2, -d / 2), V3(w / 2, h / 2, -d / 2); k = V3(0, -h * 2.2, -d / 2 + .1); g = .06; bl, br = V3(-g, h * .5, -d / 2), V3(g, h * .5, -d / 2)
    for tri in ((a, b, bl), (a, br, c), (a, bl, k), (a, k, br)): P = np.array(tri); n = np.cross(P[1] - P[0], P[2] - P[0]); n /= np.linalg.norm(n); [m.add(P + n * e * .006, [[0, 1, 2] if e > 0 else [2, 1, 0]], [np.array([(p[0], p[2]) for p in (P if e > 0 else P[::-1])])], "G_Paper", 20, False, ao=False, normals=np.tile(n * e, (3, 1))) for e in (-1, 1)]
    for s in (-1, 1): m.box((s * w * .2, h * .5 + .008, -d * .12), (.02, .006, d * .7), "G_PlBlue", .001, (-s * 16, 0, 0))
def chairplastic(m, w, h, d): m.soft((0, 0, 0), (w, h, d), "B_Plastic", h * .45, 3); m.soft((0, h * .46, .05), (w * .7, .03, d * .7), "B_Plastic", .012, 1, tint=.86)
def chairplasticback(m, w, h, d): m.soft((0, h * .1, 0), (w, h * .72, d), "B_Plastic", d * .48, 3); [m.box((0, h * y, -d * .5), (w * .5, .06, .02), "G_Matt", .008) for y in (.28, .16)]; [m.rod((s * w * .36, -h / 2, d * .2), (s * w * .36, h * .2, d * .2), .045, "G_Steel") for s in (-1, 1)]
def tube_leg(m, w, h, d): m.cyl((0, -h / 2, 0), w * .42, w * .42, h, "G_Steel", 12, .01); m.cyl((0, -h / 2, 0), w * .6, w * .55, min(.12, h * .1), "G_Matt", 12, .02)
def cardpicture(m, w, h, d, pic="drawing"): m.box((0, 0, 0), (w, h, d * .6), "B_Paper", .006); m.pic(pic, (0, 0, -d * .32), w * .86, h * .86)
def bell(m, w, h, d, mat="G_Gold", clapper=True):
    r = w / 2; m.lathe((0, -h / 2, 0), [(r, 0), (r * 1.0, h * .05), (r * .86, h * .16), (r * .68, h * .45), (r * .60, h * .72), (r * .40, h * .90), (r * .1, h * .97)], mat, 36, cap=(False, False)); m.lathe((0, -h / 2, 0), [(r * .97, .005), (r * .6, h * .4), (r * .35, h * .85)], mat, 28, cap=(False, True)); [m.torus((0, -h / 2 + h * y, 0), r * k, r * .035, mat, "y", 36, 6) for y, k in ((.17, .86), (.5, .67))]
    m.torus((0, h / 2 + r * .10, 0), r * .14, r * .045, mat, "z", 16, 6)
    if clapper: m.rod((0, h * .2, 0), (0, -h * .45, 0), r * .05, "G_Iron"); m.egg((0, -h * .5, 0), (r * .36,) * 3, "G_Iron", 12)
def deskbell(m, w, h, d): r = w / 2; m.dome((0, -h * .2, 0), r, h * .6, "G_Chrome", 32, 7); m.cyl((0, h * .38, 0), r * .12, r * .12, h * .12, "G_Chrome", 12)
def globe(m, w, h, d, ring=True):
    m.globe((0, 0, 0), (w, h, d), "G_Earth")
    if ring: m.torus((0, 0, 0), w * .54, .03, "G_Brass", "z", 36, 6); [m.egg((0, s * h * .53, 0), (.1, .1, .1), "G_Brass", 8) for s in (-1, 1)]
def globestand(m, w, h, d): r = w / 2; m.lathe((0, -h / 2, 0), [(r, 0), (r, h * .12), (r * .7, h * .22), (r * .25, h * .4), (r * .2, h * .8), (r * .4, h)], "G_OakDark", 26)
def swivelbase(m, w, h, d):
    r = w / 2
    for i in range(5): a = i / 5 * TAU; p = V3(cos(a) * r * .86, 0, sin(a) * r * .86); m.tube([(0, h * .6, 0), p * .5 + V3(0, h * .5, 0), p + V3(0, h * .1, 0)], [.09, .07, .05], "G_PlBlack", 8, 3); m.wheel(p + V3(0, -h * .15, 0), h * .5, .07, "x", "G_Matt", "G_PlGrey", seg=12)
    m.cyl((0, 0, 0), .14, .12, h * .9, "G_PlBlack", 16)
def post_chrome(m, w, h, d): r = w / 2; m.lathe((0, -h / 2, 0), [(r * 1.1, 0), (r * 1.1, h * .4), (r * .7, h * .42), (r * .7, h * .9), (r * 1.3, h)], "G_Chrome", 18)
def swivelseat(m, w, h, d, mat="B_Weave"): r = w / 2; m.lathe((0, -h / 2, 0), [(r * .7, 0), (r * .92, h * .25), (r, h * .55), (r * .97, h * .85), (r * .85, h), (.01, h)], mat, 32, cap=(True, False), smooth=70); m.torus((0, -h * .1, 0), r * .985, .02, "G_Matt", "y", 32, 6); [m.tube([(s * r * .7, -h * .3, .1), (s * r * 1.02, -h * .2, .1), (s * r * 1.04, .5, .1), (s * r * 1.02, .62, .1)], .035, "G_PlBlack", 8, 3) for s in (-1, 1)]; [m.soft((s * r * 1.02, .64, .0), (.14, .07, r * .85), "G_PlBlack", .03, 3) for s in (-1, 1)]
def swivelback(m, w, h, d, mat="B_Weave"): m.soft((0, h * .06, 0), (w, h * .88, d), mat, d * .46, 4, puff=.2, n=5); m.soft((0, h * .06, -d * .3), (w * .9, h * .78, d * .4), "G_PlBlack", d * .15, 3); m.box((0, -h * .5, -d * .3), (.18, h * .5, .06), "G_PlBlack", .02)
def printer(m, w, h, d): m.soft((0, -h * .08, 0), (w, h * .84, d), "G_PlWhite", .12, 4); m.soft((0, h * .36, .1), (w * .94, h * .26, d * .8), "G_PlGrey", .08, 3); m.box((0, -h * .08, -d / 2 - .002), (w * .72, h * .2, .02), "G_Matt", .004); m.box((0, -h * .1, -d / 2 - .16), (w * .56, .02, .36), "G_Paper", .003, (0, 8, 0)); m.box((w * .3, h * .24, -d / 2 + .02), (.5, .18, .03), "G_PlBlack", .01, (0, 20, 0)); [m.egg((w * .3 + (i - 1) * .12, h * .24, -d / 2 - .01), (.06, .06, .04), c, 8) for i, c in enumerate(("G_GlowGreen", "G_GlowBlue", "G_GlowRed"))]
def binder(m, w, h, d):
    """A ring binder lying down, spine to -z."""
    m.box((0, 0, .03), (w * .96, h * .74, d * .93), "G_Pages", .01); [m.box((0, s * (h / 2 - .03), 0), (w, .06, d), "B_Leather", .012) for s in (-1, 1)]; m.box((0, 0, -d / 2 + .03), (w, h, .06), "B_Leather", .012); m.box((0, 0, -d / 2 - .003), (w * .5, h * .5, .008), "G_Paper", .002); m.torus((w * .38, 0, -d / 2 - .004), .08, .015, "G_Steel", "z", 14, 5)
def boxfile(m, w, h, d): m.box((0, 0, 0), (w, h, d), "B_Card", .015); m.box((0, h * .5 - .06, 0), (w * 1.015, .12, d * 1.015), "B_Card", .012, tint=.85); m.box((0, 0, -d / 2 - .003), (w * .5, h * .4, .008), "G_Paper", .002); m.box((0, -h * .30, -d / 2 - .02), (w * .22, h * .08, .04), "G_Steel", .01)
def watercooler(m, w, h, d): m.soft((0, 0, 0), (w, h, d), "G_PlWhite", .16, 4); m.soft((0, h * .20, -d / 2 + .02), (w * .74, h * .36, .1), "G_PlGrey", .04, 3); [m.knob((s * .2, h * .28, -d / 2 - .03), .07, c, (0, 0, -1)) for s, c in ((-1, "G_PlRed"), (1, "G_PlBlue"))]; m.box((0, h * .05, -d / 2 - .08), (w * .6, .04, .24), "G_Steel", .01); m.cyl((0, h / 2 - .02, 0), w * .33, w * .36, .06, "G_PlGrey", 24)
def waterbottle(m, w, h, d): r = w / 2; m.lathe((0, -h / 2, 0), [(r * .4, 0), (r * .5, h * .08), (r * .95, h * .2), (r, h * .3), (r * .96, h * .42), (r, h * .5), (r * .96, h * .62), (r, h * .72), (r * .96, h * .92), (r * .8, h)], "G_Pane", 32); m.cyl((0, -h * .6, 0), r * .42, r * .42, h * .14, "G_PlBlue", 18, .02)
def copier(m, w, h, d):
    m.soft((0, -h * .05, 0), (w, h * .9, d), "G_PlWhite", .1, 4)
    for i in range(3): m.soft((-w * .04, -h * (.34 - i * .17), -d / 2 - .004), (w * .78, h * .14, .05), "G_PlGrey", .02, 2); m.box((-w * .04, -h * (.29 - i * .17), -d / 2 - .04), (.6, .04, .04), "G_Matt", .01)
    m.box((0, h * .43, 0), (w * .99, h * .06, d * .99), "G_PlGrey", .03); m.box((w * .3, h * .42, -d * .52), (w * .34, .06, .3), "G_PlBlack", .02, (0, 14, 0)); [m.egg((w * (.2 + .055 * i), h * .45, -d * .52), (.08, .04, .08), c, 8) for i, c in enumerate(("G_GlowGreen", "G_PlWhite", "G_PlWhite", "G_GlowRed"))]; m.box((-w / 2 - .18, 0, 0), (.4, .04, d * .6), "G_PlGrey", .01, (0, 0, -14)); m.box((-w / 2 - .16, .045, 0), (.32, .03, d * .5), "G_Paper", .004, (0, 0, -14))
def copierlid(m, w, h, d): m.soft((0, 0, 0), (w, h, d), "G_PlWhite", h * .4, 3); m.handle((0, 0, -d / 2), .5, "G_PlGrey", (0, 0, -1), r=.03, out=.06)
def drawersteel(m, w, h, d, n=3):
    m.soft((0, 0, .03), (w, h, d - .06), "B_Enamel", .04, 2)
    for i in range(n): y = -h / 2 + h / n * (i + .5); m.soft((0, y, -d / 2 + .03), (w * .92, h / n * .9, .07), "B_Enamel", .025, 2); m.handle((0, y - .05, -d / 2), .4, "G_Chrome", (0, 0, -1), r=.025, out=.07); m.box((0, y + h / n * .22, -d / 2 - .01), (.5, .16, .02), "G_Steel", .005); m.box((0, y + h / n * .22, -d / 2 - .023), (.42, .1, .006), "G_Paper", .001)
def whiteboard(m, w, h, d):
    """Facing -z."""
    m.box((0, 0, .02), (w, h, d * .5), "G_PlWhite", .01); m.pic("whiteboard", (0, 0, -d * .1), w * .97, h * .96); [m.soft((s * w / 2, 0, 0), (.1, h + .1, d), "G_Steel", .03, 2) for s in (-1, 1)]; [m.soft((0, s * h / 2, 0), (w, .1, d), "G_Steel", .03, 2) for s in (-1, 1)]; m.box((0, -h / 2 - .02, -.12), (w * .5, .05, .22), "G_Steel", .015); [m.rod((-w * .15 + i * .3, -h / 2 + .04, -.14), (-w * .15 + i * .3 + .22, -h / 2 + .04, -.14), .025, c) for i, c in enumerate(("G_PlRed", "G_PlBlue", "G_PlGreen"))]
def grille(m, w, h, d): [m.box((-w / 2 + w / 12 * (i + .5), 0, 0), (w / 28, h, d), "G_Steel", .005) for i in range(12)]; [m.box((0, 0, s * (d / 2 - .04)), (w, h * 1.1, .08), "G_Steel", .01) for s in (-1, 1)]; [m.box((s * (w / 2 - .04), 0, 0), (.08, h * 1.1, d), "G_Steel", .01) for s in (-1, 1)]

# ---------------------------------------------------------------- soft play and toys
def padded(m, w, h, d, mat="B_Soft"):
    """Vinyl over foam: rounded, piped along the edges, with seams across."""
    r = min(.12, min(w, h, d) * .45); m.soft((0, 0, 0), (w, h, d), mat, r, 3); s = [w, h, d]; long = int(np.argmax(s))
    if h < min(w, d): m.seam((0, 0, 0), (w, h, d), "G_PlWhite", min(.022, h * .08), h / 2 - r * .28, r * .06, r * 1.4)
    n = max(1, round(s[long] / 1.4))
    for i in range(1, n):
        p = -s[long] / 2 + s[long] / n * i; c = [0, 0, 0]; c[long] = p; o = [a for a in range(3) if a != long]; P = []
        for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)): v = [0, 0, 0]; v[long] = p; v[o[0]] = a * (s[o[0]] / 2 - r * .3); v[o[1]] = b * (s[o[1]] / 2 - r * .3); P.append(v)
        Q = []
        for k in range(4): A, B = np.array(P[k], float), np.array(P[(k + 1) % 4], float); Q += [A + (B - A) * t for t in (0, .5)]
        m.loop(Q, .012, mat, 5)
def foam(m, w, h, d): padded(m, w, h, d); [m.seam((0, 0, 0), (w, h, d), "G_PlWhite", .02, -h / 2 + .05, .02, .16)] if h > .8 else None
def drum(m, w, h, d, stripes=0, mat="B_Soft"):
    r = w / 2; b = min(.09, h * .2); m.lathe((0, -h / 2, 0), [(r - b, 0), (r - b * .3, b * .3), (r, b), (r, h - b), (r - b * .3, h - b * .3), (r - b, h), (.01, h)], mat, 36, cap=(True, False), smooth=60)
    for y in (b, h - b): m.torus((0, -h / 2 + y, 0), r, .022, "G_PlWhite", "y", 40, 6)
    for i in range(stripes): m.cyl((0, -h / 2 + h * (i + 1) / (stripes + 1) - h * .05, 0), r * 1.008, r * 1.008, h * .1, "G_PlWhite", 36, .01, cap=(False, False))
def softpost(m, w, h, d): r = w / 2; m.lathe((0, -h / 2, 0), [(r * .92, 0), (r, .05), (r, h - .05), (r * .92, h)], "B_Soft", 20); [m.torus((0, h * y, 0), r, .02, "G_PlWhite", "y", 20, 5) for y in (-.3, 0, .3)]
def trampoline(m, w, h, d):
    r = w / 2; m.torus((0, h / 2 - .10, 0), r - .16, .15, "B_Soft", "y", 40, 10); m.torus((0, h / 2 - .2, 0), r - .08, .04, "G_Steel", "y", 40, 8)
    for i in range(28): a = i / 28 * TAU; m.rod((cos(a) * (r - .34), h / 2 - .06, sin(a) * (r - .34)), (cos(a) * (r - .18), h / 2 - .06, sin(a) * (r - .18)), .018, "G_Chrome", 5)
    for i in range(6): a = i / 6 * TAU; p = V3(cos(a), 0, sin(a)) * (r - .1); m.rod(p + V3(0, -h / 2, 0), p + V3(0, h / 2 - .15, 0), .05, "G_Steel", 8); m.egg(p + V3(0, -h / 2 + .03, 0), (.16, .07, .16), "G_Matt", 8)
def trampmat(m, w, h, d): m.cyl((0, -h / 2, 0), w / 2, w / 2, h, "G_ClBlack", 36, .01); m.torus((0, h / 2, 0), w * .42, .015, "G_PlYellow", "y", 36, 5); m.star((0, h / 2 + .004, 0), w * .16, "G_PlYellow", "y", .006)
def slide(m, w, h, d): m.soft((0, 0, 0), (w, h, d), "B_Plastic", h * .4, 3); [m.soft((s * w * .5, h * .6, 0), (.12, h * 1.6, d), "B_Plastic", .055, 3) for s in (-1, 1)]
def flag(m, w, h, d, pic=None, mat="B_Cloth", star=False):
    n = 14; w2 = w; P, U, F = [], [], []
    for j in range(5):
        for i in range(n + 1): u, t = i / n, j / 4; P.append(((u - .5) * w, (t - .5) * h - .10 * h * u, sin(u * 7 + t * .8) * .12 * w * u)); U.append((u, t))
    P, U = np.array(P), np.array(U); F = [[j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i] for j in range(4) for i in range(n)]
    if pic: x, y, cw, ch = PICS[pic]; T = np.column_stack([(x + .02 + (cw - .04) * U[:, 0]) / 8, 1 - (y + ch * (1 - U[:, 1])) / 8])
    else: T = U * V3(w, h)[:2] / TILE.get(mat, 1)
    for e in (-1, 1): G = F if e < 0 else [f[::-1] for f in F]; m.add(P + V3(0, 0, e * .008), G, [T[f] for f in G], "G_Pictures" if pic else mat, 180, False, normals=np.tile((0., 0., e), (len(P), 1)), ao=False)
    if star: m.star((0, -.05 * h, -.06 * w), h * .3, "G_PlYellow", "z", .02); m.star((0, -.05 * h, .06 * w), h * .3, "G_PlYellow", "z", .02)
def flagpole(m, w, h, d): r = w / 2; m.cyl((0, -h / 2, 0), r, r * .8, h, "B_Paint", 12, .01); m.egg((0, h / 2, 0), (r * 3.4,) * 3, "G_Gold", 12)
def pitball(m, w, h, d): m.ball((0, 0, 0), (w, h, d), "B_Plastic", 10)
def bigball(m, w, h, d, n=6):
    r = w / 2; seg = 48; cols = ["B_Plastic", "G_PlWhite"]
    for g in range(n):
        rows = []
        for j in range(17): a = j / 16 * pi; rows.append([(r * sin(a) * cos(b), -r * cos(a), r * sin(a) * sin(b)) for b in np.linspace(g / n * TAU, (g + 1) / n * TAU, 9)])
        P = np.array(rows).reshape(-1, 3); F = [[j * 9 + i, j * 9 + i + 1, (j + 1) * 9 + i + 1, (j + 1) * 9 + i] for j in range(16) for i in range(8)]; N = P / r
        m.add(P * V3(1, h / w, d / w), F, [np.array([(P[k][0], P[k][1]) for k in f]) for f in F], cols[g % 2], 180, False, normals=N)
    [m.egg((0, s * h / 2, 0), (w * .16, w * .03, w * .16), "G_PlWhite", 14) for s in (-1, 1)]
def block(m, w, h, d, letter=True):
    """A painted wooden block: coloured frame round paler faces with a raised shape on each side."""
    m.soft((0, 0, 0), (w, h, d), "B_Paint", w * .06, 3); t = w * .11
    for i, f in enumerate(("-z", "+x", "+z", "-x")):
        n = V3(*FACE[f]); s = (w * .74, h * .74, .02) if n[2] else (.02, h * .74, d * .74); c = n * V3(w, h, d) / 2; m.box(c, s, "G_Pine", .008); q = c + n * .02; ax = "z" if n[2] else "x"
        k = ("star", "heart", "ball", "tri")[i]
        if k == "star": m.star(q, w * .26, "B_Paint", ax, .03)
        elif k == "ball": m.egg(q, (w * .42, h * .42, .05) if n[2] else (.05, h * .42, d * .42), "B_Paint", 18)
        elif k == "tri": m.plate([(-w * .24, -h * .2), (w * .24, -h * .2), (0, h * .24)], "B_Paint", .03, q, ax)
        else: P = [(w * .0145 * 16 * sin(a) ** 3, h * .0145 * (13 * cos(a) - 5 * cos(2 * a) - 2 * cos(3 * a) - cos(4 * a))) for a in np.linspace(0, TAU, 24, endpoint=False)]; m.plate(P, "B_Paint", .03, q, ax)
def chest(m, w, h, d, lid=False, stars=True):
    """A toy box: framed panels, corner blocks and stars."""
    t = min(.12, w * .06); m.box((0, 0, 0), (w - .06, h, d - .06), "B_Paint", .02)
    for x in (-1, 1):
        for z in (-1, 1): m.soft((x * (w / 2 - t / 2), 0, z * (d / 2 - t / 2)), (t, h, t), "B_Paint", .03, 2, tint=.8)
    for z in (-1, 1): [m.box((0, s * (h / 2 - t / 2), z * (d / 2 - .02)), (w - t * 2, t, .05), "B_Paint", .012, tint=.85) for s in (-1, 1)]; m.star((0, 0, z * (d / 2 - .02)), h * .26, "G_PlYellow", "z", .05); [m.star((s * w * .3, 0, z * (d / 2 - .02)), h * .13, "G_PlWhite", "z", .04) for s in (-1, 1)]
    for x in (-1, 1): [m.box((x * (w / 2 - .02), s * (h / 2 - t / 2), 0), (.05, t, d - t * 2), "B_Paint", .012, tint=.85) for s in (-1, 1)]; m.handle((x * w / 2, h * .1, 0), .5, "G_Brass", (x, 0, 0), (0, 0, 1))
def castlewall(m, w, h, d):
    """A wooden toy castle's wall with battlements below its flat top."""
    m.box((0, 0, 0), (w, h, d), "B_Block", .04); m.soft((0, h / 2 - .1, 0), (w + .06, .2, d + .16), "B_Block", .05, 2, tint=.9); m.soft((0, -h / 2 + .14, 0), (w + .05, .28, d + .14), "B_Block", .05, 2, tint=.8)
    for s in (-1, 1): [m.box((x * w * .30, h * .1, s * d / 2), (.24, .8, .06), "G_Matt", .02) for x in (-1, 1)]; [m.box((x * w * .30, h * .1 - .46, s * d / 2), (.5, .1, .14), "B_Block", .03) for x in (-1, 1)]
def tower(m, w, h, d):
    r = w / 2; m.lathe((0, -h / 2, 0), [(r * 1.0, 0), (r * .98, .3), (r * .9, .4), (r * .9, h - .75), (r * .99, h - .55), (r, h - .5), (r, h - .04), (r * .98, h), (.01, h)], "B_Block", 32, cap=(True, False), smooth=40)
    for i in range(10): a = i / 10 * TAU; m.soft((cos(a) * r * .97, h / 2 - .75, sin(a) * r * .97), (.2, .3, .2), "B_Block", .05, 2, (-math.degrees(a), 0, 0), tint=.85)
def traincar(m, w, h, d, engine=False):
    """A wooden toy wagon along x."""
    m.soft((0, 0, 0), (w, h, d), "B_Paint", .12, 3); m.box((0, -h * .30, 0), (w * 1.02, .14, d * 1.03), "G_PlYellow", .03); [m.soft((x * w * .28, h * .1, s * d / 2), (w * .34, h * .42, .05), "G_Pine", .02, 2) for x in ((-1, 1)) for s in (-1, 1)]; [m.rod((s * w * .48, -h * .3, 0), (s * w * .57, -h * .3, 0), .07, "G_Steel", 10) for s in (-1, 1)]
def engine(m, w, h, d):
    """Steam engine body along x, chimney end +x."""
    r = min(h, d) * .46; m.box((0, -h * .34, 0), (w, h * .3, d * .94), "B_Paint", .05); n = len(m.pieces); m.lathe((0, 0, 0), [(r * .9, -w * .5), (r, -w * .48), (r, w * .40), (r * .96, w * .44), (r * .7, w * .5), (.01, w * .53)], "B_Paint", 28, cap=(True, False)); m.lay(n, "x", (0, h * .5 - r, 0)); [m.torus((x * w, h * .5 - r, 0), r * 1.0, .035, "G_Brass", "x", 28, 6) for x in (-.05, .2, .40)]
    m.egg((w * .52, h * .5 - r, 0), (.12, .3, .3), "G_GlowWarm", 14); m.torus((w * .505, h * .5 - r, 0), .17, .035, "G_Brass", "x", 18, 6); m.dome((w * .02, h * .46, 0), .17, .22, "G_Brass", 16, 4); m.plate([(-d * .45, -h * .5), (d * .45, -h * .5), (d * .2, -h * .22), (-d * .2, -h * .22)], "G_PlRed", .14, (w * .53, 0, 0), "x")
def cab(m, w, h, d): [m.box((x * (w / 2 - .06), 0, z * (d / 2 - .06)), (.12, h, .12), "B_Paint", .02) for x in (-1, 1) for z in (-1, 1)]; m.box((0, -h * .28, 0), (w, h * .44, d), "B_Paint", .03); m.soft((0, h / 2 + .02, 0), (w * 1.25, .12, d * 1.14), "G_PlRed", .05, 2); [m.box((0, h * .22, z * (d / 2 - .06)), (w * .7, h * .46, .02), "G_Pane", .003) for z in (-1, 1)]
def chimney(m, w, h, d): r = w / 2; m.lathe((0, -h / 2, 0), [(r * .7, 0), (r * .66, h * .5), (r * .74, h * .62), (r * 1.0, h * .9), (r * .98, h), (r * .7, h), (r * .6, h * .7)], "B_Paint", 22, cap=(True, False)); m.torus((0, h * .38, 0), r * .98, .03, "G_Brass", "y", 22, 6)
def wheely(m, w, h, d, hub="G_PlYellow"): m.wheel((0, 0, 0), w / 2, h, "y", "B_Plastic", hub, 0, seg=20, fat=.24)
def spoked(m, w, h, d): m.wheel((0, 0, 0), w / 2, h, "y", "B_Plastic", "G_PlYellow", 6, "G_PlYellow", 22, .2)
def toycar(m, w, h, d, wheels=False):
    """A tin car along z (nose +z): sills, bumpers, lamps and grille; the bonnet stays flat."""
    m.soft((0, .02, 0), (w, h * .9, d), "B_Enamel", .2, 4)
    for s in (-1, 1): m.soft((0, -h * .28, s * d / 2), (w * .96, h * .18, .12), "G_Chrome", .05, 3); [m.egg((x * w * .33, h * .10, s * d * .5), (w * .2, w * .2, .10), "G_GlowWarm" if s > 0 else "G_GlowRed", 14) for x in (-1, 1)]; m.soft((s * w / 2, -h * .06, 0), (.04, .05, d * .8), "G_Chrome", .015, 2)
    [m.box((0, h * (.02 + i * .07), d * .5 + .0), (w * .34, .03, .05), "G_Chrome", .008) for i in range(3)]; [m.wheel((s * w * .47, -h * .36, z * d * .30), h * .38, w * .22, "x", "B_Rubber" if False else "G_Matt", "G_PlYellow", seg=22, fat=.3) if wheels else m.torus((s * w * .5, -h * .4, z * d * .32), h * .46, .025, "G_Chrome", "x", 24, 6) for s in (-1, 1) for z in (-1, 1)]
def carroof(m, w, h, d): m.soft((0, 0, 0), (w, h, d), "B_Enamel", .2, 4); [m.soft((s * w / 2, -.02, 0), (.03, h * .5, d * .72), "G_Pane", .012, 2) for s in (-1, 1)]; m.soft((0, -.02, -d / 2), (w * .74, h * .5, .03), "G_Pane", .012, 2)
def jackbox(m, w, h, d):
    m.soft((0, 0, 0), (w, h, d), "B_Paint", .05, 2)
    for i, f in enumerate(("-z", "+x", "+z", "-x")): n = V3(*FACE[f]); c = n * V3(w, h, d) / 2; m.star(c, h * .32, "G_PlYellow", "z" if n[2] else "x", .05)
    [m.box((x * (w / 2 - .06), y * (h / 2 - .06), 0), (.14, .14, d * 1.01), "G_PlRed", .02) for x in (-1, 1) for y in (-1, 1)]; [m.box((0, y * (h / 2 - .06), z * (d / 2 - .06)), (w * 1.01, .14, .14), "G_PlRed", .02) for z in (-1, 1) for y in (-1, 1)]; m.rod((w / 2, 0, 0), (w / 2 + .25, 0, 0), .035, "G_Brass"); m.rod((w / 2 + .23, 0, 0), (w / 2 + .23, -.32, 0), .03, "G_Brass"); m.egg((w / 2 + .30, -.32, 0), (.2, .13, .13), "G_PlRed", 12)
def button(m, w, h, d, mat="B_Plastic"): r = w / 2; m.lathe((0, -h / 2, 0), [(r, 0), (r, h * .5), (r * .94, h * .8), (r * .7, h * .97), (.01, h)], mat, 32, cap=(True, False), smooth=70); m.torus((0, -h * .36, 0), r * 1.06, .05, "G_Chrome", "y", 32, 7)
def buttonbase(m, w, h, d): r = w / 2; m.lathe((0, -h / 2, 0), [(r, 0), (r * .98, h * .5), (r * .9, h), (.01, h)], "B_Metal", 32, cap=(True, False)); [m.egg((cos(a) * r * .9, h * .42, sin(a) * r * .9), (.08, .05, .08), "G_Steel", 6) for a in np.linspace(0, TAU, 9)[:-1]]
def generic(m, w, h, d, mat="B_Paint", r=.04): m.soft((0, 0, 0), (w, h, d), mat, r, 2)
