"""Textured stand-ins for the borrowed Kenney models: space, furniture, food, animals, toys, boats. Everything stands on y = 0 and faces -z."""
from props_nature import *
from props_nature import _src

# ---------------------------------------------------------------- space
def satdish(k):
    def f(m):
        m.cyl((0, 0, 0), .75, .70, .16, "G_Concrete" if "G_Concrete" in SPEC else "G_Stone", 28, .03); [m.rod((cos(a) * .55, .1, sin(a) * .55), (0, 1.5, 0), .05, "G_Steel", 9) for a in np.linspace(.5, TAU + .5, 4)[:-1]]; m.cyl((0, 1.35, 0), .16, .16, .35, "G_PlGrey", 18, .03); m.box((.34, .42, -.28), (.42, .52, .30), "G_PlWhite", .03, (25, 0, 0)); m.egg((.34 + .06, .56, -.44), (.07, .07, .05), "G_GlowGreen", 8)
        n = len(m.pieces); r = 1.35; prof = [(r * t, .55 * t * t) for t in np.linspace(.03, 1, 12)]; m.lathe((0, 0, 0), prof + [(r * 1.02, .56), (r * 1.0, .60)], "G_PlWhite", 48, cap=(False, False), smooth=60); m.lathe((0, .05, 0), prof[::-1], "G_PlWhite", 48, cap=(False, False), smooth=60, tint=.94); m.torus((0, .57, 0), r, .035, "G_Steel", "y", 48, 7)
        [m.rod((cos(a) * r * .8, .38, sin(a) * r * .8), (0, 1.25, 0), .022, "G_Steel", 6) for a in np.linspace(0, TAU, 4)[:-1]]; m.lathe((0, 1.18, 0), [(.12, 0), (.13, .1), (.06, .24)], "G_PlRed", 16); m.cyl((0, -.22, 0), .18, .25, .24, "G_PlGrey", 18, .02); [m.box((cos(a) * r * .55, .08, sin(a) * r * .55), (r * .8, .05, .04), "G_Steel", .01, (-math.degrees(a), 0, 24)) for a in np.linspace(.3, TAU + .3, 7)[:-1]]; m.move(n, (0, -48, 0), (0, 1.85, -.06))
    return f
add("Space/satelliteDish", satdish(1)); add("Space/satelliteDishLarge", satdish(2))
@item("Space/alien")
def alien(m):
    g = "G_FurGreen" if "G_FurGreen" in SPEC else "G_PlGreen"; m.moulded([((0, .62, 0), (.70, .90, .58)), ((0, 1.28, 0), (1.15, .85, .85)), ((0, 1.05, -.05), (.8, .45, .65)), ((-.20, .18, 0), (.24, .42, .26)), ((.20, .18, 0), (.24, .42, .26)), ((-.22, .06, -.10), (.28, .14, .42)), ((.22, .06, -.10), (.28, .14, .42)), ((-.46, .72, -.06), (.44, .19, .20), (0, 0, 34)), ((.46, .72, -.06), (.44, .19, .20), (0, 0, -34)), ((-.62, .60, -.10), (.22, .24, .20)), ((.62, .60, -.10), (.22, .24, .20))], g, .030, 3000, 5)
    for x, y, r in ((-.27, 1.36, .15), (.27, 1.36, .15), (0, 1.52, .17)): m.egg((x, y, -.36 - (.02 if x == 0 else 0)), (r * 2, r * 2, r * 1.5), "G_EyeWhite", 22); m.egg((x * .9, y - .01, -.36 - r * .62 - (.02 if x == 0 else 0)), (r * .95, r * 1.05, r * .45), "G_Eye", 16); m.egg((x * .9 - .03, y + .04, -.36 - r * .84), (.035,) * 3, "G_EyeWhite", 8)
    m.tube([(-.20, 1.08, -.395), (0, 1.01, -.415), (.20, 1.08, -.395)], .025, "G_Matt", 7, 4); m.box((.06, 1.03, -.425), (.06, .06, .03), "G_Tooth", .01); m.egg((0, .58, -.20), (.44, .56, .24), "G_ClYellow", 20)
    for s in (-1, 1): m.tube([(s * .22, 1.62, 0), (s * .32, 1.86, .02), (s * .42, 1.98, -.02)], [.045, .03, .028], g, 8, 4); m.egg((s * .43, 2.02, -.02), (.16,) * 3, "G_GlowRed" if s < 0 else "G_GlowBlue", 14)
    [m.egg((cos(a) * .42 * q, 1.62 - abs(cos(a)) * .1, .20), (.16, .10, .16), "G_LeafBig", 10) for a, q in ((.4, 1), (1.6, .2), (2.7, 1))]
@item("Space/astronaut")
def astronaut(m, suit="G_ClWhite", trim="G_PlOrange"):
    m.moulded([((0, 1.05, 0), (.78, .86, .54)), ((0, .78, 0), (.70, .36, .50)), ((-.19, .48, 0), (.33, .70, .36)), ((.19, .48, 0), (.33, .70, .36)), ((-.42, 1.18, -.02), (.34, .34, .32)), ((.42, 1.18, -.02), (.34, .34, .32)), ((-.52, .96, -.06), (.25, .48, .27)), ((.52, .96, -.06), (.25, .48, .27)), ((-.53, .78, -.18), (.22, .26, .34)), ((.53, .78, -.18), (.22, .26, .34))], suit, .026, 2600, 4)
    for s in (-1, 1): m.soft((s * .19, .11, -.05), (.32, .24, .46), "G_PlGrey", .09, 3); m.torus((s * .19, .27, 0), .165, .03, trim, "y", 22, 7); m.egg((s * .53, .78, -.40), (.24, .22, .24), trim, 16); m.torus((s * .53, .78, -.28), .115, .025, "G_Steel", "z", 20, 6); m.torus((s * .47, 1.12, -.02), .165, .02, trim, "y", 20, 6)
    m.egg((0, 1.74, 0), (.86, .84, .82), "G_PlWhite", 32); m.egg((0, 1.74, -.085), (.68, .60, .72), "G_Gold", 30); m.torus((0, 1.74, -.24), .315, .035, trim, "z", 32, 8); m.torus((0, 1.40, 0), .29, .05, "G_Steel", "y", 28, 8); [m.cyl((s * .43, 1.74, 0), .001, .001, .001, trim) for s in ()]; [m.soft((s * .42, 1.74, .02), (.09, .24, .24), trim, .04, 2) for s in (-1, 1)]
    m.soft((0, 1.12, .36), (.62, .80, .30), "G_PlWhite", .07, 3); [m.rod((s * .15, .80, .53), (s * .15, 1.42, .53), .085, "G_PlGrey", 14, .03) for s in (-1, 1)]; m.box((0, 1.14, -.275), (.36, .25, .09), "G_PlGrey", .02); [m.egg((x, 1.19, -.33), (.06, .06, .03), c, 10) for x, c in ((-.10, "G_GlowRed"), (0, "G_GlowGreen"), (.10, "G_GlowBlue"))]; m.box((0, 1.07, -.325), (.24, .05, .02), "G_Matt", .005); m.soft((-.25, 1.34, -.25), (.14, .09, .02), "G_PlBlue", .008, 1); m.tube([(.30, 1.36, .28), (.44, 1.22, .05), (.20, 1.10, -.27)], .035, "G_PlGrey", 8, 6)
@item("Space/spaceCraft1")
def saucer(m):
    m.lathe((0, 0, 0), [(.45, .55), (.95, .66), (1.75, .92), (1.90, 1.02), (1.76, 1.14), (1.10, 1.36), (.78, 1.42)], "G_PlRed", 56, cap=(True, False), smooth=40); m.lathe((0, 0, 0), [(1.86, .985), (1.95, 1.02), (1.86, 1.06)], "G_Chrome", 56, cap=(False, False)); m.lathe((0, 1.40, 0), [(.80, 0), (.80, .07), (.72, .09)], "G_Chrome", 40, cap=(False, False)); m.dome((0, 1.46, 0), .70, .66, "G_Pane", 32, 8); m.torus((0, .56, 0), .46, .05, "G_GlowBlue", "y", 30, 7)
    [m.egg((cos(a) * 1.50, 1.235, sin(a) * 1.50), (.20, .11, .20), ("G_GlowWarm", "G_GlowBlue", "G_GlowGreen")[i % 3], 12) for i, a in enumerate(np.linspace(0, TAU, 13)[:-1])]; [(m.rod((cos(a) * .8, .66, sin(a) * .8), (cos(a) * 1.15, .10, sin(a) * 1.15), .045, "G_Steel", 9), m.lathe((cos(a) * 1.17, 0, sin(a) * 1.17), [(.20, 0), (.18, .05), (.06, .10)], "G_Steel", 18)) for a in (.5, 2.6, 4.7)]
    n = len(m.pieces); m.egg((0, 1.62, 0), (.42, .40, .40), "G_PlGreen", 20); m.eyes((0, 1.68, -.17), .19, .055, (0, 0, -1), True); m.tube([(0, 1.80, 0), (.02, 1.93, 0)], .014, "G_PlGreen", 5, 1); m.egg((.02, 1.95, 0), (.06,) * 3, "G_GlowRed", 8)
@item("Space/spaceCraft2")
def ship(m):
    m.lathe((0, 0, 0), [(.42, .62), (.62, .85), (.82, 1.5), (.86, 2.1), (.74, 2.9), (.50, 3.5), (.22, 3.95), (.03, 4.2)], "G_PlWhite", 44, cap=(True, False), smooth=60); m.lathe((0, 0, 0), [(.505, 3.5), (.225, 3.95), (.035, 4.21), (.01, 4.24)], "G_PlRed", 44, cap=(False, False), smooth=70); m.lathe((0, .25, 0), [(.46, 0), (.40, .18), (.30, .42)], "G_Steel", 30, cap=(False, False)); m.lathe((0, .26, 0), [(.28, .30), (.40, .02)], "G_GlowFlame", 30, cap=(False, False)); [m.torus((0, y, 0), r, .03, c, "y", 44, 7) for y, r, c in ((1.15, .74, "G_PlRed"), (2.72, .785, "G_PlRed"), (3.48, .52, "G_Chrome"))]
    for a in (0, 120, 240): n = len(m.pieces); m.plate([(-.60, .95), (-.80, 1.75), (-1.05, 1.35), (-1.55, .55), (-1.55, .02), (-1.35, .02), (-1.15, .45), (-.55, .70)], "G_PlRed", .12, bevel=.05); m.move(n, (a + 30, 0, 0))
    for y, r in ((2.35, .24), (1.70, .18)): z = -.83 if y > 2 else -.845; m.torus((0, y, z), r, .05, "G_Chrome", "z", 28, 8); n = len(m.pieces); m.egg((0, y, z + .02), (r * 1.9, r * 1.9, .12), "G_Glass" if "G_Glass" in SPEC else "G_Pane", 22)
    [m.egg((cos(a) * .845, 1.32, sin(a) * .845) if False else (cos(a) * .79, 1.32, sin(a) * .79), (.05,) * 3, "G_Steel", 6) for a in np.linspace(0, TAU, 19)[:-1]]
@item("Space/barrel")
def fuel(m): put(m, bigdrum if False else barrel, (.8, 1.2, .8), (0, .6, 0), mat="G_PlYellow") if False else m.lathe((0, 0, 0), [(.44, 0), (.46, .03), (.44, .06), (.44, .38), (.465, .41), (.44, .44), (.44, .78), (.465, .81), (.44, .84), (.44, 1.14), (.46, 1.17), (.44, 1.20), (.40, 1.20), (.40, 1.16), (.01, 1.16)], "G_PlYellow", 40, cap=(True, False), smooth=40); m.lathe((0, 0, 0), [(.443, .50), (.445, .51), (.445, .71), (.443, .72)], "G_Matt", 40, cap=(False, False)); m.cyl((.18, 1.15, 0), .07, .07, .07, "G_Steel", 14, .01); m.star((0, .61, -.45), .09, "G_PlYellow", "z", .02)
def robot(m, shell="G_PlBlue"):
    [m.soft((s * .26, .12, -.05), (.36, .24, .56), "G_PlGrey", .08, 3) for s in (-1, 1)]; [m.lathe((s * .26, .22 + j * .09, 0), [(.11, 0), (.14, .045), (.11, .09)], "G_Rubber" if "G_Rubber" in SPEC else "G_Matt", 16, cap=(False, False)) for s in (-1, 1) for j in range(4)]
    m.soft((0, 1.05, 0), (1.02, .96, .72), shell, .14, 4); m.box((0, 1.10, -.355), (.68, .50, .05), "G_PlGrey", .03); [m.egg((x, 1.24, -.39), (.09, .09, .05), c, 12) for x, c in ((-.22, "G_GlowRed"), (0, "G_GlowWarm"), (.22, "G_GlowGreen"))]; m.round_pic("clock", (-.15, 1.02, -.385), .11, "z", -1) if "clock" in PICS else None; m.torus((-.15, 1.02, -.385), .11, .015, "G_Steel", "z", 20, 6); [m.box((.14, .97 + i * .05, -.385), (.24, .022, .02), "G_Matt", .004) for i in range(3)]; m.screws([(x, y, -.37) for x in (-.42, .42) for y in (.68, 1.42)], "G_Steel", .035, "z")
    m.lathe((0, 1.52, 0), [(.16, 0), (.20, .05), (.15, .10), (.19, .15), (.14, .19)], "G_Matt", 18); m.soft((0, 1.98, 0), (.86, .62, .64), shell, .16, 4); m.soft((0, 2.00, -.30), (.66, .40, .08), "G_Matt", .035, 3); m.eyes((0, 2.04, -.345), .30, .08, (0, 0, -1), False, "G_GlowBlue"); m.tube([(-.13, 1.88, -.345), (0, 1.845, -.35), (.13, 1.88, -.345)], .015, "G_GlowBlue", 6, 3)
    for s in (-1, 1):
        m.rod((s * .42, 1.98, 0), (s * .52, 1.98, 0), .13, "G_PlYellow", 20, .02); m.egg((s * .56, 1.36, 0), (.26, .26, .26), "G_PlYellow", 16); C = curve([(s * .60, 1.32, 0), (s * .76, 1.08, 0), (s * .74, .82, -.16)], 5); [m.egg(p, (.20, .20, .20), "G_PlGrey", 12) for p in C[::1]]; n = len(m.pieces); m.torus((0, 0, 0), .11, .045, "G_PlYellow", "y", 18, 8); [m.pieces.pop() for _ in ()]; m.move(n, c=(s * .73, .74, -.26)); [m.soft((s * .73 + e * .07, .72, -.40), (.05, .12, .16), "G_PlYellow", .02, 2) for e in (-1, 1)]
    m.rod((0, 2.28, 0), (0, 2.48, 0), .02, "G_Steel"); m.egg((0, 2.53, 0), (.13,) * 3, "G_GlowRed", 14); m.lathe((0, 2.27, 0), [(.12, 0), (.10, .04), (.03, .06)], "G_PlYellow", 18)
add("Space/robot", robot)
@item("Platformer/crate")
def pcrate(m): put(m, crate, (1.2, 1.2, 1.2), (0, .6, 0), mat="G_Timber"); paint(m, 0, B_="G_Timber")

# ---------------------------------------------------------------- furniture
def floorlamp(square):
    def f(m):
        if square: m.soft((0, .08, 0), (1.6, .16, 1.6), "G_OakDark", .05, 3); [m.box((sx * .10, 3.1, sz * .10), (.07, 6.0, .07), "G_Oak", .015) for sx in (-1, 1) for sz in (-1, 1)]; [m.soft((0, y, 0), (.34, .10, .34), "G_Brass", .03, 2) for y in (.4, 3, 5.9)]
        else: m.lathe((0, 0, 0), [(.85, 0), (.86, .08), (.70, .16), (.20, .24), (.09, .5), (.07, 2.9), (.12, 3.0), (.07, 3.1), (.065, 6.0)], "G_Brass", 36)
        n = put(m, lampshade, (2.4, 1.9, 2.4), (0, 6.95, 0)); paint(m, n, B_="G_ClCream" if square else "G_ClRed"); m.egg((0, 6.6, 0), (.5, .62, .5), "G_GlowWarm", 18); m.rod((0, 5.9, 0), (0, 7.95, 0), .035, "G_Brass"); m.egg((0, 7.98, 0), (.14, .18, .14), "G_Brass", 12); m.rod((.45, 6.0, 0), (.45, 5.55, 0), .012, "G_Brass", 5); m.egg((.45, 5.52, 0), (.08, .1, .08), "G_Brass", 8)
    return f
add("Furniture/lampRoundFloor", floorlamp(False)); add("Furniture/lampSquareFloor", floorlamp(True))
@item("Furniture/bear")
def bear(m): teddy(m, 1, .9, 1, mat="G_FurGolden"); lo = min(p["v"][:, 1].min() for p in m.pieces); m.move(0, c=(0, -lo, 0), k=1.6)
@item("Furniture/books")
def bookstack(m):
    y = 0
    for i, (w, h, d) in enumerate(((1.25, .20, .92), (1.12, .15, .84), (1.18, .24, .88), (.98, .13, .74), (.85, .16, .66))): n = len(m.pieces); m.box((-.01, h / 2, 0), (w * .96, h * .74, d * .94), "G_Pages", .01); [m.box((0, e, 0), (w, h * .13, d), BOOKS[i], .012) for e in (h * .065, h * .935)]; m.box((-w / 2, h / 2, 0) if False else (0, h / 2, -d / 2 + .02), (w, h, .045), BOOKS[i], .018); [m.box((x * w * .32, h / 2, -d / 2 - .004), (.035, h * .92, .012), "G_Gold", .003) for x in (-1, 1)]; m.move(n, (R(-13, 13), 0, 0), (R(-.03, .03), y, 0)); y += h
    m.tube([(.12, y - .02, -.3), (.14, y - .2, -.48), (.13, y - .34, -.50)], .018, "G_ClRed", 5, 3)
@item("Furniture/radio")
def radio(m):
    m.soft((0, .55, 0), (1.75, .98, .55), "G_Walnut", .13, 4); m.soft((0, .55, -.265), (1.60, .84, .05), "G_ClCream", .02, 2); [m.cyl_ for _ in ()]; m.lay_ = None
    n = len(m.pieces); m.lathe((0, 0, 0), [(.33, 0), (.33, .04), (.28, .05), (.27, .02), (.01, .02)], "G_Brass", 32); m.lathe((0, 0, 0), [(.27, .022), (.01, .06)], "G_Weave" if "G_Weave" in SPEC else "G_Matt", 32, cap=(False, False)); m.move(n, (0, 90, 0) if False else (0, -90, 0), (-.42, .56, -.285)); m.box((.38, .74, -.295), (.66, .26, .03), "G_GlowWarm", .02); [m.box((.10 + i * .07, .74, -.314), (.012, .12 if i % 2 else .18, .006), "G_Matt", .001) for i in range(9)]; m.box((.30, .74, -.318), (.018, .24, .008), "G_PlRed", .002); m.box((.38, .74, -.29), (.72, .32, .02), "G_Brass", .01)
    for x in (.16, .60): m.knob((x, .36, -.29), .055, "G_Brass"); m.torus((x, .36, -.30), .09, .015, "G_Brass", "z", 20, 6)
    m.tube([(-.6, 1.02, 0), (-.5, 1.22, 0), (.5, 1.22, 0), (.6, 1.02, 0)], .04, "G_LeatherBrown", 8, 4); m.rod((.72, 1.0, .1), (.95, 1.65, .1), .014, "G_Chrome", 6); m.egg((.95, 1.66, .1), (.05,) * 3, "G_Chrome", 8); [m.soft((x, .04, 0), (.20, .08, .4), "G_Matt", .03, 2) for x in (-.6, .6)]
@item("Furniture/speaker")
def speaker(m):
    m.soft((0, 1.6, 0), (1.35, 3.1, 1.15), "G_Walnut", .06, 3); m.box((0, 1.6, -.575), (1.22, 2.96, .03), "G_Matt", .01)
    for y, r in ((.92, .50), (2.0, .38), (2.72, .17)): n = len(m.pieces); m.lathe((0, 0, 0), [(r * 1.08, 0), (r * 1.08, .05), (r * .96, .07), (r * .92, .03)], "G_Steel", 40, cap=(False, False)); m.lathe((0, 0, 0), [(r * .95, .02), (r * .85, .07), (r * .74, .03), (r * .30, -.06)], "G_PlBlack", 40, cap=(False, False), smooth=70); m.lathe((0, 0, 0), [(r * .34, -.06), (r * .22, .02), (.01, .04)], "G_PlGrey", 28, cap=(False, False), smooth=180); m.lathe((0, 0, 0), [(r * 1.0, .0), (.01, -.02)], "G_Matt", 24, cap=(False, False)); m.move(n, (0, -90, 0), (0, y, -.60)); m.screws([(cos(a) * r * 1.02, y + sin(a) * r * 1.02, -.655) for a in np.linspace(.4, TAU + .4, 7)[:-1]], "G_Steel", .022, "z")
    [m.cyl((sx * .5, 0, sz * .4), .09, .08, .07, "G_Matt", 14, .01) for sx in (-1, 1) for sz in (-1, 1)]; m.box((0, .24, -.60), (.4, .10, .02), "G_Gold", .01)
@item("Furniture/trashcan")
def trash(m):
    n = 26; [m.box((cos(a) * (.68 + .10 * 0), 1.05, sin(a) * .68), (.022, 1.95, .05), "G_Steel", .006, (-math.degrees(a), 0, -3.4)) for a in np.linspace(0, TAU, n + 1)[:-1]]; [m.torus((0, y, 0), r, t, "G_Steel", "y", 44, 7) for y, r, t in ((.08, .62, .04), (.7, .66, .018), (1.35, .70, .018), (2.05, .745, .045))]; m.cyl((0, .03, 0), .62, .62, .05, "G_Steel", 40, .01); m.lathe((0, .08, 0), [(.56, 0), (.63, 1.7), (.68, 1.96), (.60, 1.94), (.50, 1.0)], "G_Matt", 40, cap=(True, False))
    [m.rock((cos(a) * r, 1.72 + .12 * (i % 3), sin(a) * r), (.42, .38, .40), "G_Paper", .22, 3, i, smooth=25) for i, (a, r) in enumerate([(j * 2.4, .14 * j ** .6) for j in range(9)])]; put(m, bananapeel, (1, 1, 1), (.30, 2.02, -.30), (40, 0, 0))
def bananapeel(m, w, h, d): [m.sheet((0, .10, 0), (cos(a), .2, sin(a)), (0, 1, 0), .42, .15, "G_Banana", -1.6, .4, lambda t: 1 - .7 * t, 4, 6) for a in (0, 1.6, 3.2, 4.7)]; m.egg((0, .12, 0), (.10, .16, .10), "G_Banana", 8)
@item("Furniture/pillow")
def pillowprop(m): m.soft((0, .30, 0), (1.9, .60, 1.35), "G_ClBlue", .28, 4, puff=.5); m.seam((0, .30, 0), (1.9, .6, 1.35), "G_ClWhite", .025, 0); m.star((0, .605, 0), .28, "G_ClYellow", "y", .03)
@item("Furniture/coatRackStanding")
def coatrack(m):
    m.lathe((0, 0, 0), [(.12, .5), (.16, .62), (.10, .75), (.085, 3.6), (.13, 3.7), (.085, 3.8), (.075, 7.5), (.14, 7.6), (.14, 7.75), (.04, 7.95)], "G_OakDark", 22); [m.tube([(cos(a) * .08, .75, sin(a) * .08), (cos(a) * .55, .55, sin(a) * .55), (cos(a) * .95, .05, sin(a) * .95)], [.075, .065, .06], "G_OakDark", 10, 4) for a in np.linspace(.4, TAU + .4, 5)[:-1]]
    for a in np.linspace(.2, TAU + .2, 7)[:-1]: m.tube([(cos(a) * .06, 7.0, sin(a) * .06), (cos(a) * .55, 6.9, sin(a) * .55), (cos(a) * .85, 7.35, sin(a) * .85)], [.05, .045, .035], "G_OakDark", 8, 4); m.egg((cos(a) * .86, 7.38, sin(a) * .86), (.14,) * 3, "G_OakDark", 10)
    m.lathe((.0, 4.3, -.62), [(.62, 0), (.55, .4), (.46, 1.4), (.40, 2.0), (.16, 2.55), (.05, 2.65)], "G_ClBlue", 40, lambda a, y: 1 + .09 * sin(a * 8) * (1 - y / 2.8), cap=(False, False), smooth=180); [m.egg((-.02, 4.7 + i * .4, -1.13 + i * .055), (.12, .12, .05), "G_Gold", 10) for i in range(4)]; m.torus((0, 6.8, -.60), .24, .08, "G_ClBlue", "y", 20, 8); m.tube([(.75, 7.2, .25), (.86, 6.4, .28), (.80, 5.2, .30)], [.09, .13, .12], "G_KnitRed", 9, 5); m.tube([(.75, 7.2, .25), (.62, 6.4, .34), (.66, 5.5, .36)], [.09, .13, .12], "G_KnitRed", 9, 5)
    m.lathe((-.10, 7.72, .02), [(.62, 0), (.64, .03), (.36, .07), (.35, .30), (.27, .42), (.10, .45), (.01, .40)], "G_LeatherBrown", 36, cap=(True, False)); m.lathe((-.10, 7.72, .02), [(.362, .08), (.358, .17)], "G_ClRed", 36, cap=(False, False))
@item("Furniture/chairRounded")
def tubchair(m):
    m.soft((0, .92, .0), (2.7, .75, 2.5), "G_ClPurple", .28, 4); m.soft((0, 1.48, -.10), (1.95, .52, 1.95), "G_ClPurple", .22, 4, puff=.4); P = []
    for a in np.linspace(-.35, pi + .35, 26): h = 2.0 + 1.55 * max(0, sin(a)) ** 1.6; P.append((a, h))
    for i, (a, h) in enumerate(P): m.soft((cos(a) * 1.28, (h + .75) / 2, sin(a) * 1.12), (.42, h - .55, .40), "G_ClPurple", .17, 3, (-math.degrees(a), 0, 0))
    m.tube([(cos(a) * 1.34, h + .02, sin(a) * 1.18) for a, h in P], .12, "G_OakDark", 9, 2); [m.lathe((sx * 1.0, 0, sz * .9), [(.08, 0), (.13, .28), (.17, .56)], "G_OakDark", 14) for sx in (-1, 1) for sz in (-1, 1)]; [m.egg((cos(a) * 1.05, y, sin(a) * .90), (.10,) * 3, "G_Gold", 8) for a in np.linspace(.7, pi - .7, 5) for y in (2.3, 2.85)]; m.soft((.1, 2.05, .35), (1.05, .95, .32), "G_ClYellow", .15, 4, (0, 16, 4), puff=.6)
@item("Furniture/bookcaseOpenLow")
def lowcase(m): n = put(m, shelves, (4.2, 4.6, 1.2), (0, 2.3, 0), rows=3, mat="G_Oak"); paint(m, n, B_="G_Oak"); put(m, potted(1.0, "leaves", "G_GlazeBlue"), (), (1.4, 4.6, 0)) if False else None; q = len(m.pieces); potted(1.0, "leaves", "G_GlazeBlue")(m); m.move(q, c=(1.4, 4.6, 0))

# ---------------------------------------------------------------- food
@item("Food/apple")
def apple(m): m.lathe((0, 0, 0), [tuple(q[:2]) for q in curve([(.02, .05, 0), (.14, .0, 0), (.27, .08, 0), (.345, .26, 0), (.345, .42, 0), (.27, .56, 0), (.13, .59, 0), (.05, .53, 0), (.01, .49, 0)], 4)], "G_Apple", 44, lambda a, y: 1 + .035 * cos(a * 5) * (1 - y), smooth=180); m.tube([(0, .50, 0), (.02, .64, 0), (.07, .72, .01)], [.018, .016, .024], "G_Bark", 7, 3); m.sheet((.02, .62, 0), (.8, .35, -.5), (0, 1, 0), .30, .15, "G_LeafBig", -.6, .5, None, 5, 6)
@item("Food/donut-sprinkles")
def donut(m):
    m.torus((0, .24, 0), .46, .24, "G_Crust", "y", 44, 16); rings = []
    n = len(m.pieces); m.torus((0, .27, 0), .46, .245, "G_IcingPink", "y", 60, 16); p = m.pieces[-1]; v = p["v"]; a = np.arctan2(v[:, 2], v[:, 0]); lim = .24 + .035 * np.sin(a * 7) + .02 * np.sin(a * 4 + 1); low = v[:, 1] < lim; v[low, 1] = lim[low]; r = np.hypot(v[:, 0], v[:, 2]); k = np.where(low, 1 + (.46 - r) / r * .15, 1); v[:, 0] *= k; v[:, 2] *= k; p["n"] = None
    for i in range(54): a, b = i * 2.4, R(-1.15, 1.15); q = .46 + sin(b) * .247; c = V3(cos(a) * q, .27 + cos(b) * .247, sin(a) * q); d = V3(-sin(a), 0, cos(a)) * R(-1, 1) + V3(cos(a) * cos(b), -sin(b), sin(a) * cos(b)) * R(-1, 1); d /= np.linalg.norm(d); m.rod(c - d * .042, c + d * .042, .014, ("G_PlRed", "G_PlYellow", "G_PlBlue", "G_PlGreen", "G_PlWhite")[i % 5], 6)
    m.move(0, (0, -14, 0), (0, .11, 0))
@item("Food/lollypop")
def lolly(m):
    m.cyl((0, 0, 0), .42, .36, .14, "G_PlWhite", 28, .03); m.rod((0, .1, 0), (0, 1.5, 0), .05, "G_PlWhite", 12); n = len(m.pieces); P, F, T = [], [], []
    for mt, off in (("G_CandyRed", 0), ("G_GlazeWhite", pi)):
        C = [(cos(t + off) * (.03 + t * .0515), sin(t + off) * (.03 + t * .0515), 0) for t in np.linspace(.2, 4.15 * pi, 90)]; m.tube(C, [.085] * 90 if False else list(np.linspace(.055, .088, 90)), mt, 9, 1)
    m.lathe_ = None; q = len(m.pieces); m.lathe((0, 0, 0), [(.66, -.05), (.70, 0), (.66, .05)], "G_CandyRed", 48, cap=(True, True)); m.lay(q, "z"); m.move(n, c=(0, 2.1, 0)); m.bow((0, 1.42, -.06), .60, "G_ClYellow", (0, 0, -1))
@item("Food/cupcake")
def cupcake(m):
    m.lathe((0, 0, 0), [(.42, 0), (.62, .62), (.60, .63)], "G_PlBlue", 96, lambda a, y: 1 + .035 * (1 if sin(a * 24) > 0 else -1), smooth=25, cap=(True, False)); m.lathe((0, .60, 0), [(.60, 0), (.68, .08), (.62, .2), (.3, .3)], "G_Crust", 40, lambda a, y: 1 + .03 * sin(a * 7), cap=(False, False), smooth=180); C = [(cos(t) * (.46 - t * .0195), .80 + t * .042, sin(t) * (.46 - t * .0195)) for t in np.linspace(0, 7.0 * pi, 110)]; m.tube(C, list(np.linspace(.17, .07, 110)), "G_IcingPink", 12, 1); m.lathe((0, .75, 0), [(.45, 0), (.30, .5), (.06, .9)], "G_IcingPink", 24, cap=(False, False)); m.egg((0, 1.78, 0), (.27, .25, .27), "G_GlazeRed", 20); m.tube([(0, 1.88, 0), (.05, 2.02, 0), (.16, 2.12, .03)], .014, "G_Stalk", 6, 4)
    for i in range(44): t = R(.03, .9); a = i * 2.4; r = .56 * (1 - t) + .10; m.egg((cos(a) * r, .82 + t * .85, sin(a) * r), (.055,) * 3, ("G_PlRed", "G_PlYellow", "G_PlBlue", "G_PlGreen")[i % 4], 7)
@item("Food/ice-cream-cne")
def cone(m):
    m.lathe((0, 0, 0), [(.03, .02), (.40, 1.22), (.44, 1.24), (.44, 1.34), (.36, 1.34)], "G_Wicker", 36, cap=(True, False), repeat=3); m.move(0, (0, 0, 0), (0, .10, 0)); m.lathe((0, 0, 0), [(.40, 0), (.40, .05), (.12, .10), (.10, .40), (.16, .55), (.13, .56)], "G_PlWhite", 28)
    for (x, y, z), r, c in (((-.18, 1.66, 0), .37, "G_IcingPink"), ((.21, 1.68, -.04), .36, "G_Cream"), ((.0, 2.06, .02), .35, "G_Choc")): m.rock((x, y, z), (r * 2, r * 1.9, r * 2), c, .035, 4, int(y * 10), smooth=180); m.torus((x, y - r * .55, z), r * .80, r * .16, c, "y", 28, 8); m.pieces[-1]["v"] += np.array([[0, .03 * math.sin(5 * math.atan2(v[2] - z, v[0] - x)), 0] for v in m.pieces[-1]["v"]])
    m.egg((.02, 2.46, 0), (.22,) * 3, "G_GlazeRed", 16); m.tube([(.02, 2.54, 0), (.08, 2.70, .02)], .012, "G_Stalk", 5, 3); n = len(m.pieces); m.box((0, 0, 0), (.16, .80, .05), "G_Wicker", .015); m.move(n, (0, 0, -24), (.40, 2.18, .20))
@item("Food/watermelon")
def melon(m):
    r = .82; m.lathe((0, 0, 0), [(r * sin(a), r - r * .92 * cos(a)) for a in np.linspace(.02, pi - .02, 20)], "G_Melon", 48, cap=(False, False), smooth=180); m.tube([(0, 1.55, 0), (.05, 1.70, 0), (.17, 1.74, .05)], [.05, .035, .03], "G_Stalk", 8, 4)
    n = len(m.pieces); A = np.linspace(0, pi, 15); arc = [(-cos(a) * .72, .72 - sin(a) * .72) for a in A]; m.plate(arc, "G_Melon", .24); m.plate([(-cos(a) * .665, .725 - sin(a) * .665) for a in A], "G_PlWhite", .25); m.plate([(-cos(a) * .61, .73 - sin(a) * .61) for a in A], "G_MelonFlesh", .262); [m.egg((-cos(a) * q, .70 - sin(a) * q, s * .132), (.045, .07, .02), "G_Matt", 8, (0, 0, math.degrees(a) - 90)) for q, k in ((.45, 6), (.26, 4)) for a in np.linspace(.45, pi - .45, k) for s in (-1, 1)]; m.move(n, (12, 0, 6), (.78, -.02, -.62))
@item("Food/pineapple")
def pineapple(m):
    m.lathe((0, 0, 0), [(.22, 0), (.42, .12), (.53, .50), (.52, .95), (.40, 1.32), (.15, 1.45)], "G_Pineapple", 40, smooth=180, repeat=2)
    [m.lathe_ for _ in ()]
    for j in range(9):
        for i in range(12): a = (i + .5 * (j % 2)) / 12 * TAU; y = .14 + j * .147; r = float(np.interp(y, [0, .12, .5, .95, 1.32, 1.45], [.22, .42, .53, .52, .40, .15])); n = len(m.pieces); m.lathe((0, 0, 0), [(.085, -.01), (.06, .03), (.008, .06)], "G_Pineapple", 4, cap=(False, False), smooth=20); m.move(n, (0, 0, -90), (0, 0, 0)); m.move(n, (-math.degrees(a), 0, 0), (cos(a) * r, y, sin(a) * r))
    for q, (n, L, up) in enumerate(((11, .62, .5), (10, .78, 1.2), (8, .92, 2.4), (5, .98, 6))): [m.sheet((cos(a) * .10, 1.40, sin(a) * .10), (cos(a), up, sin(a)), (0, 1, 0), L, .17, "G_LeafBig", -.7 if q < 2 else -.3, .7, lambda t: (1 - t) ** .6, 3, 7) for a in np.linspace(q * .4, q * .4 + TAU, n + 1)[:-1]]
@item("Food/bread")
def bread(m):
    m.box((0, .06, 0), (2.1, .12, 1.15), "G_Oak", .04); m.moulded([((-.12, .50, 0), (1.5, .62, .82)), ((-.12, .68, 0), (1.42, .58, .90)), ((-.62, .60, 0), (.6, .72, .86)), ((.38, .60, 0), (.6, .72, .86))], "G_Crust", .035, 1500, 4); [m.tube([(x - .10, .95, -.30), (x, 1.00, 0), (x + .10, .95, .30)], [.02, .045, .02], "G_Crumb", 8, 5) for x in (-.62, -.30, .02, .34)]; n = len(m.pieces); S = [(-.40, .0), (.40, 0), (.40, .48), (.45, .62), (.32, .78), (0, .82), (-.32, .78), (-.45, .62), (-.40, .48)]; m.plate([(x * 1.0, y) for x, y in S], "G_Crust", .10, bevel=.04); m.plate([(x * .90, .035 + y * .92) for x, y in S], "G_Crumb", .112); m.move(n, (78, 0, 0), (.86, .13, -.02)); m.move(n, (0, 0, 0), (0, 0, 0))
@item("Food/cake-birthday")
def bdaycake(m):
    m.lathe((0, 0, 0), [(.62, 0), (.60, .06), (.22, .12), (.18, .30), (1.08, .36), (1.10, .40), (1.05, .41), (.01, .40)], "G_GlazeWhite", 44); m.lathe((0, .40, 0), [(.92, 0), (.92, .52), (.86, .58), (.01, .60)], "G_Icing", 48, cap=(False, False)); m.lathe((0, .98, 0), [(.62, 0), (.62, .40), (.57, .45), (.01, .46)], "G_IcingPink", 44, cap=(False, False))
    for y, r, n, c in ((.43, .93, 26, "G_IcingPink"), (.99, .64, 18, "G_IcingWhite"), (1.43, .57, 16, "G_IcingWhite")): [m.lathe((cos(a) * r, y - .05, sin(a) * r), [(.085, 0), (.09, .05), (.05, .11), (.008, .15)], c, 10, lambda b, yy: 1 + .14 * sin(b * 5), cap=(True, False), smooth=60) for a in np.linspace(0, TAU, n + 1)[:-1]]
    [m.tube([(cos(a + t * TAU / 8) * .935, .84 - sin(t * pi) * .15, sin(a + t * TAU / 8) * .935) for t in np.linspace(0, 1, 7)], .028, "G_IcingPink", 7, 2) for a in np.linspace(0, TAU, 9)[:-1]]; [m.egg((cos(a) * .78, 1.03, sin(a) * .78), (.14,) * 3, "G_GlazeRed", 12) for a in np.linspace(.2, TAU + .2, 9)[:-1]]
    for i, a in enumerate(np.linspace(0, TAU, 6)[:-1]): x, z = cos(a) * .32, sin(a) * .32; m.rod((x, 1.42, z), (x, 1.80, z), .035, ("G_PlBlue", "G_PlYellow", "G_PlRed", "G_PlGreen", "G_PlPurple")[i], 10); m.rod((x, 1.80, z), (x, 1.85, z), .008, "G_Matt", 4); m.flame((x, 1.83, z), .20)
@item("Food/pot")
def stewpot(m):
    m.lathe((0, 0, 0), [(.72, 0), (.80, .05), (.82, .85), (.86, .88), (.86, .92), (.78, .92), (.77, .6)], "G_PlRed", 48, cap=(True, False)); m.lathe((0, .93, 0), [(.87, 0), (.86, .04), (.60, .16), (.20, .22), (.01, .23)], "G_PlRed", 48, cap=(True, False)); m.lathe((0, .925, 0), [(.875, 0), (.885, .02), (.875, .04)], "G_Steel", 48, cap=(False, False)); m.lathe((0, 1.14, 0), [(.05, 0), (.05, .08), (.13, .12), (.14, .17), (.09, .21), (.01, .22)], "G_Matt", 20); [m.tube([(s * .80, .72, -.18), (s * 1.02, .74, -.15), (s * 1.02, .74, .15), (s * .80, .72, .18)], .05, "G_Matt", 9, 5) for s in (-1, 1)]; n = len(m.pieces); m.rod((0, 0, 0), (0, 1.3, 0), .035, "G_Timber", 8); m.move(n, (0, 0, 0)); [m.pieces.pop() for _ in range(len(m.pieces) - n)]
@item("Food/carton")
def milk(m): put(m, carton, (.95, 2.2, .95), (0, 1.1, 0)); paint(m, 0, B_="G_PlBlue")
@item("Food/banana")
def banana(m):
    for t, r_ in ((-26, .0), (0, .02), (26, 0)):
        n = len(m.pieces); m.tube([(-.62, .62, 0), (-.52, .38, 0), (-.20, .16, 0), (.18, .13, 0), (.50, .30, 0), (.62, .46, 0)], [.045, .10, .145, .145, .10, .045], "G_Banana", 10, 5, smooth_=None) if False else m.tube([(-.62, .62, 0), (-.52, .38, 0), (-.20, .16, 0), (.18, .13, 0), (.50, .30, 0), (.62, .46, 0)], [.045, .10, .145, .145, .10, .045], "G_Banana", 7, 5); m.egg((.64, .48, 0), (.08,) * 3, "G_Matt", 8); m.move(n, (t, 0, 0)); m.move(n, c=(-.62 * (cos(math.radians(t)) - 1) * -1, 0, -.62 * sin(math.radians(t))))
    m.tube([(-.62, .56, 0), (-.66, .78, 0)], [.10, .06], "G_FurDark", 9, 2)
@item("Food/frying-pan")
def frypan(m):
    m.lathe((0, 0, 0), [(.72, 0), (.80, .03), (.92, .26), (.95, .28), (.90, .28), (.78, .07), (.01, .06)], "G_PlBlack", 48, cap=(True, False)); m.tube([(0, .22, .88), (0, .34, 1.15), (0, .40, 1.9)], [.05, .06, .085], "G_Matt", 10, 4); m.torus((0, .41, 1.98), .06, .02, "G_Steel", "y", 16, 6); m.lathe((-.16, .065, -.10), [(.44, 0), (.42, .035), (.01, .045)], "G_GlazeWhite", 40, lambda a, y: 1 + .13 * sin(a * 3 + 1) + .07 * sin(a * 5), cap=(False, False), smooth=180); m.dome((-.18, .10, -.12), .17, .12, "G_Yolk" if "G_Yolk" in SPEC else "G_PlYellow", 22)
    for i in range(2): n = len(m.pieces); P = curve([(-.35, 0, 0), (-.18, .05, 0), (0, 0, 0), (.18, .05, 0), (.35, 0, 0)], 4); [m.tube([(x, y, z) for x, y, _ in P], .032, c, 7, 1) for z, c in ((-.05, "G_Ginger"), (0, "G_HidePink"), (.05, "G_Ginger"))]; m.move(n, (35 - i * 12, 0, 0), (.34, .11, .20 + i * .24 - .1))
@item("Food/cheese")
def cheeseprop(m):
    put(m, cheese, (1.5, .75, 1.1), (0, .47, 0)); paint(m, 0, B_="G_Cheese"); m.box((0, .05, 0), (2.0, .10, 1.4), "G_Oak", .04); m.egg((0, .16, 0), (.01,) * 3, "G_Cheese", 6)
@item("Food/croissant")
def croissant(m):
    C = curve([(-.72, .14, -.42), (-.50, .24, .04), (0, .32, .20), (.50, .24, .04), (.72, .14, -.42)], 9); n = len(C); rings = []; g = np.linspace(0, TAU, 20, endpoint=False)
    for i in range(n): t = i / (n - 1); e = sin(pi * t); st = (t * 7) % 1; r = .07 + .24 * e ** .8; r *= .86 + .20 * (1 - abs(2 * st - 1)) ** .5; d = C[min(i + 1, n - 1)] - C[max(i - 1, 0)]; a, b = frame(d); rings.append([C[i] + (a * cos(q) + b * sin(q)) * r for q in g])
    m.loft(rings, "G_Crust", repeat=2, tile=.8, cap=(True, True), smooth=60); m.lathe((0, 0, 0), [(.95, 0), (1.0, .05), (.94, .06), (.7, .03), (.01, .03)], "G_GlazeWhite", 44); [p.__setitem__("v", p["v"] + V3(0, .04, 0)) for p in m.pieces[:1]]
@item("Food/mug")
def mugprop(m): put(m, mug, (1.0, 1.2, 1.0), (0, .6, 0), tea=True); paint(m, 0, B_="G_GlazeBlue")
@item("Food/cup-coffee")
def coffee(m): m.lathe((0, 0, 0), [(.78, .02), (.80, .06), (.55, .05), (.30, .02)], "G_GlazeWhite", 44); m.lathe((0, .05, 0), [(.26, 0), (.28, .05), (.42, .30), (.50, .72), (.51, .76), (.46, .76), (.42, .6)], "G_GlazeWhite", 44, cap=(True, False)); m.disc((0, .73, 0), .46, "G_Choc", 36); m.lathe((0, .735, 0), [(.40, 0), (.2, .03), (.01, .03)], "G_Cream", 30, lambda a, y: 1 + .08 * sin(a * 5), cap=(False, False)); m.tube([(.46, .62, 0), (.72, .62, 0), (.70, .32, 0), (.42, .26, 0)], .045, "G_GlazeWhite", 9, 5); m.lathe((0, .05, 0), [(.468, .56), (.476, .62)], "G_PlRed", 44, cap=(False, False)); n = len(m.pieces); m.rod((-.3, .10, -.58), (.35, .10, -.58), .02, "G_Steel", 7); m.egg((.45, .10, -.58), (.26, .05, .17), "G_Steel", 14)
@item("Food/soda-can")
def can(m): m.lathe((0, 0, 0), [(.28, .02), (.30, 0), (.38, .10), (.38, 1.02), (.32, 1.14), (.33, 1.18), (.30, 1.18), (.29, 1.14), (.01, 1.14)], "G_Steel", 40, cap=(True, False)); m.lathe((0, 0, 0), [(.383, .12), (.383, 1.00)], "G_PlRed", 40, cap=(False, False)); m.lathe((0, 0, 0), [(.386, .44), (.386, .64)], "G_PlWhite", 40, lambda a, y: 1, cap=(False, False)); m.star((0, .54, -.39), .14, "G_PlYellow", "z", .02); m.egg((0, 1.16, -.05), (.14, .02, .24), "G_Chrome", 12); m.egg((0, 1.145, -.17), (.13, .01, .10), "G_Matt", 10)

# ---------------------------------------------------------------- animals
add("Pets/animal-bunny", lambda m: take(m, GP["bunny"]())); add("Pets/animal-cat", lambda m: take(m, GP["cat"]())); add("Pets/animal-dog", lambda m: take(m, GP["dog"]()))
def whiskers(m, y, z, x=.05, L=.2, mat="G_FurCream"): [m.tube([(s * x, y, z), (s * (x + L), y + d, z + .03)], [.005, .002], mat, 4, 2) for s in (-1, 1) for d in (-.04, .01, .06)]
@item("Pets/animal-chick")
def chick(m):
    f = "G_FurYellow" if "G_FurYellow" in SPEC else "G_FeatherYellow"; m.moulded([((0, .30, .02), (.50, .46, .56)), ((0, .60, -.10), (.36, .36, .36)), ((0, .42, .28), (.20, .16, .20), (0, 30, 0))], f, .02, 1500, 4); [m.moulded([((s * .245, .34, .02), (.09, .24, .30), (0, 20, 0)), ((s * .25, .29, .16), (.07, .14, .18), (0, 30, 0))], f, .014, 240, 4) for s in (-1, 1)]; [m.sheet((R(-.03, .03), .77, -.10), (R(-.5, .5), 1, R(-.2, .6)), (0, 0, -1), .13, .05, "G_FeatherYellow", -.6, .3) for _ in range(5)]
    m.lathe_ = None; m.plate([(-.07, 0), (.07, 0), (0, .001)], f, .001) if False else None; n = len(m.pieces); m.lathe((0, 0, 0), [(.062, 0), (.045, .05), (.005, .13)], "G_PlOrange", 12, smooth=60); m.move(n, (0, 90, 0), (0, .59, -.26)) if False else m.move(n, (0, -90, 0), (0, .59, -.26)); m.eyes((0, .65, -.235), .20, .036, (0, 0, -1))
    for s in (-1, 1): m.rod((s * .10, .10, 0), (s * .10, .015, -.02), .018, "G_PlOrange"); [m.tube([(s * .10, .02, -.02), (s * .10 + dx, .012, -.02 + dz)], [.018, .010], "G_PlOrange", 6, 2) for dx, dz in ((0, -.13), (.06, -.10), (-.06, -.10), (0, .07))]
@item("Pets/animal-monkey")
def monkey(m):
    f = "G_FurBrown"; m.moulded([((0, .42, .04), (.46, .58, .42)), ((0, .92, -.02), (.50, .46, .44)), ((-.27, .92, .02), (.13, .22, .12)), ((.27, .92, .02), (.13, .22, .12)), ((-.24, .22, -.12), (.18, .22, .42), (-14, 0, 0)), ((.24, .22, -.12), (.18, .22, .42), (14, 0, 0)), ((-.29, .54, -.06), (.15, .36, .16), (0, 24, -28)), ((.29, .54, -.06), (.15, .36, .16), (0, 24, 28)), ((-.37, .36, -.18), (.13, .28, .13), (0, 40, 0)), ((.37, .36, -.18), (.13, .28, .13), (0, 40, 0))], f, .018, 3000, 4)
    m.moulded([((0, .97, -.17), (.36, .26, .16)), ((0, .83, -.21), (.30, .20, .20)), ((0, .42, -.13), (.30, .42, .18))], "G_FurCream", .016, 800, 4); [m.egg((s * .285, .92, -.02), (.08, .15, .07), "G_FurPink", 12) for s in (-1, 1)]; m.eyes((0, .98, -.245), .17, .036, (0, 0, -1)); m.tube([(-.09, .80, -.305), (0, .765, -.318), (.09, .80, -.305)], .011, "G_Matt", 6, 4); [m.egg((s * .022, .875, -.31), (.02, .014, .012), "G_Matt", 6) for s in (-1, 1)]
    [m.egg((s * .28, .16, -.34), (.17, .15, .20), "G_FurCream", 14) for s in (-1, 1)]; [m.egg((s * .38, .24, -.26), (.13, .13, .13), "G_FurCream", 12) for s in (-1, 1)]; m.tube([(0, .20, .22), (.10, .12, .48), (.34, .30, .56), (.38, .58, .48), (.26, .68, .44), (.20, .58, .46)], [.04, .038, .035, .032, .03, .028], f, 9, 6); [m.sheet((R(-.04, .04), 1.13, -.06), (R(-.6, .6), 1, R(-.3, .5)), (0, 0, -1), .15, .05, f, -.6, .3) for _ in range(7)]
@item("Pets/animal-giraffe")
def giraffe(m):
    f = "G_FurGolden"; m.moulded([((0, 1.75, .10), (.66, .74, 1.15)), ((0, 1.92, -.32), (.56, .72, .52)), ((0, 2.45, -.50), (.34, 1.0, .38), (0, 12, 0)), ((0, 3.05, -.62), (.27, .90, .30), (0, 10, 0)), ((0, 3.50, -.74), (.34, .34, .44)), ((0, 3.40, -.98), (.25, .24, .34)), ((-.24, 3.62, -.66), (.26, .12, .12), (0, 0, -20)), ((.24, 3.62, -.66), (.26, .12, .12), (0, 0, 20))] + [((s * .22, y, z), (.20, 1.0, .22)) for s in (-1, 1) for z in (-.32, .50) for y in (1.15, .55)], f, .034, 4200, 5)
    from_ = m.pieces[-1]["v"]; cen = from_.mean(0); rnd = random.Random(5); done = []
    N = from_ - np.array([0, 0, 0])
    for _ in range(900):
        p = from_[rnd.randrange(len(from_))]
        if p[1] < .75 or p[2] < -.88 or any(np.linalg.norm(p - q) < .25 for q in done): continue
        axis_ = V3(0, p[1], -.50 - (p[1] - 2.4) * .2) if p[1] > 2.2 else V3(0, 1.75, min(max(p[2], -.35), .5)) if p[1] > 1.35 else V3(math.copysign(.22, p[0]), p[1], -.32 if p[2] < .1 else .50); d = p - axis_; L = np.linalg.norm(d)
        if L < .05: continue
        d = d / L; done.append(p); k = .25 if p[1] > 1.4 and p[1] < 2.3 else .15 if p[1] > 1.4 else .11; a, b = frame(d); n = len(m.pieces); m.egg((0, 0, 0), (k, k * .92, .034), "G_FurBrown", 12); M = np.column_stack([a, b, d]); [q.__setitem__("v", q["v"] @ M.T + p + d * .002) for q in m.pieces[n:]]; [q.__setitem__("n", None) for q in m.pieces[n:]]
    for s in (-1, 1): m.rod((s * .09, 3.62, -.68), (s * .10, 3.86, -.66), .03, f); m.egg((s * .10, 3.89, -.66), (.10, .10, .10), "G_FurDark", 10); [m.lathe((s * .22, 0, z), [(.13, 0), (.12, .08), (.09, .16)], "G_FurDark", 14) for z in (-.32, .50)]; m.egg((s * .06, 3.42, -1.145), (.04, .05, .03), "G_FurDark", 8)
    m.eyes((0, 3.54, -.85), .30, .045, (0, 0, -1)); m.tube([(-.08, 3.31, -1.12), (0, 3.28, -1.15), (.08, 3.31, -1.12)], .010, "G_FurDark", 5, 3); [m.sheet((0, 2.05 + i * .115, -.10 - i * .042 + .02), (0, .3, 1), (0, 1, 0), .16, .12, "G_FurDark", .3, .3) for i in range(13)]; m.tube([(0, 1.95, .66), (0, 1.6, .80), (0, 1.25, .80)], [.035, .025, .022], f, 8, 4); m.egg((0, 1.15, .80), (.12, .26, .12), "G_FurDark", 10)
def elephantprop(m):
    f = "G_Hide"; m.moulded([((0, 1.25, .25), (1.35, 1.25, 1.75)), ((0, 1.62, -.72), (1.0, 1.0, .95)), ((0, 1.35, -1.18), (.46, .62, .46)), ((0, .98, -1.36), (.34, .62, .34)), ((0, .62, -1.46), (.28, .50, .28)), ((0, .42, -1.62), (.24, .24, .36))] + [((s * .38, .42, z), (.46, .95, .48)) for s in (-1, 1) for z in (-.35, .78)], f, .055, 3600, 5)
    for s in (-1, 1): m.moulded([((s * .72, 1.72, -.52), (.62, .85, .12), (s * 26, 0, 0)), ((s * .84, 1.40, -.42), (.42, .55, .11), (s * 26, 0, 0))], f, .035, 520, 4); m.egg((s * .74, 1.64, -.585), (.46, .62, .04), "G_HidePink", 18, (s * 26, 0, 0)); m.tube([(s * .24, 1.16, -1.16), (s * .30, 1.0, -1.42), (s * .30, 1.10, -1.62)], [.065, .05, .012], "G_Tooth", 10, 5); [m.egg((s * .38 + x, .07, z - .20), (.12, .11, .08), "G_Tooth", 8) for z in (-.35, .78) for x in (-.13, 0, .13)]
    m.eyes((0, 1.72, -1.13), .52, .058, (0, 0, -1)); m.tube([(0, 1.5, 1.10), (.05, 1.2, 1.28), (0, .85, 1.25)], [.05, .035, .025], f, 8, 4); m.egg((0, .78, 1.25), (.12, .2, .12), "G_FurDark", 10)
add("Pets/animal-elephant", elephantprop)
def lion(m, mane=True):
    f = "G_FurGolden"; m.moulded([((0, .62, .22), (.60, .60, .95)), ((0, .78, -.18), (.56, .76, .50)), ((0, 1.22, -.36), (.52, .50, .46)), ((0, 1.10, -.58), (.30, .24, .26)), ((-.15, .28, -.30), (.19, .60, .20)), ((.15, .28, -.30), (.19, .60, .20)), ((-.15, .06, -.38), (.22, .13, .28)), ((.15, .06, -.38), (.22, .13, .28)), ((-.26, .34, .48), (.26, .54, .46)), ((.26, .34, .48), (.26, .54, .46)), ((-.29, .06, .32), (.22, .13, .42)), ((.29, .06, .32), (.22, .13, .42))], f, .026, 3200, 4)
    for q, (n, r, z, L) in enumerate(((17, .20, -.40, .20), (19, .24, -.28, .28), (19, .25, -.14, .32), (15, .22, .02, .30))):
        for i, a in enumerate(np.linspace(0, TAU, n + 1)[:-1] + q * .17): k = L * R(.85, 1.15); d = V3(cos(a), sin(a), 0); m.tube([V3(0, 1.20, z) + d * r * .75, V3(0, 1.20 - .01, z + .02) + d * (r + k * .55), V3(0, 1.20 - k * .22, z + k * .34) + d * (r + k)], [.075, .062, .006], ("G_FurOrange", "G_FurBrown", "G_FurOrange", "G_FurDark")[(i * 2 + q) % 4 if q else 0], 7, 3, (False, False), repeat=1, tile=.5)
    m.torus((0, 1.20, -.20), .27, .15, "G_FurOrange", "z", 30, 9); [m.moulded([((s * .20, 1.47, -.34), (.17, .17, .10))], f, .02, 160, 3) for s in (-1, 1)]; [m.egg((s * .20, 1.47, -.395), (.09, .09, .03), "G_FurPink", 10) for s in (-1, 1)]; m.moulded([((-.06, 1.07, -.68), (.14, .12, .11)), ((.06, 1.07, -.68), (.14, .12, .11)), ((0, 1.00, -.64), (.12, .09, .10)), ((0, .70, -.40), (.34, .46, .16))], "G_FurCream", .016, 700, 4); m.egg((0, 1.145, -.735), (.10, .065, .06), "G_FurDark", 12); m.eyes((0, 1.28, -.575), .22, .042, (0, 0, -1)); whiskers(m, 1.07, -.73, .07, .18)
    m.tube([(0, .60, .66), (.10, .40, .88), (.30, .34, .98), (.42, .55, .98)], [.045, .038, .034, .03], f, 8, 5); m.egg((.44, .64, .98), (.17, .26, .17), "G_FurOrange", 12)
add("Pets/animal-lion", lion)
@item("Pets/animal-parrot")
def parrot(m, col="G_FeatherRed", wing="G_FeatherBlue", head=None, perch=True):
    m.moulded([((0, .62, 0), (.36, .62, .36), (0, -12, 0)), ((0, .98, -.10), (.32, .32, .34))], col, .018, 1300, 4)
    if head: m.moulded([((0, .985, -.10), (.345, .345, .365)), ((0, .84, -.07), (.30, .20, .30))], head, .018, 700, 4)
    for s in (-1, 1): m.eyes; m.egg((s * .10, 1.00, -.215), (.13, .14, .07), "G_FeatherWhite", 14, (-s * 26, 0, 0)); [m.sheet((s * (.17 + .008 * j), .80 - j * .05, .02 + j * .022), (s * .10, -1, .42), (s, .1, 0), .55 - j * .055, .17, ("G_FeatherYellow", "G_FeatherGreen", wing, wing)[min(j, 3)], .18, .4, lambda t: sin(pi * min(1, .3 + t * .66)) ** .6, 5, 7) for j in range(5)]
    m.eyes((0, 1.02, -.245), .21, .030, (0, 0, -1)); n = len(m.pieces); m.tube([(0, 1.04, -.24), (0, 1.02, -.36), (0, .93, -.40), (0, .87, -.365)], [.075, .06, .035, .008], "G_Matt", 12, 5); m.tube([(0, .93, -.24), (0, .90, -.32)], [.05, .02], "G_Coal", 10, 3)
    [m.sheet((x * .3, .42, .12), (x, -1, .55), (0, .3, 1), L, .11, c, .15, .4, lambda t: sin(pi * min(1, .3 + t * .66)) ** .6, 4, 7) for x, L, c in ((0, .62, col), (.10, .56, wing), (-.10, .56, wing), (.17, .46, "G_FeatherYellow"), (-.17, .46, "G_FeatherYellow"))]; [m.sheet((R(-.03, .03), 1.12, -.08), (R(-.3, .3), 1, R(.1, .8)), (0, 0, -1), .17, .06, col, -.5, .4) for _ in range(6)]
    for s in (-1, 1): m.rod((s * .08, .34, -.02), (s * .08, .24, -.05), .024, "G_Coal"); [m.tube([(s * .08 + dx, .26, -.02), (s * .08 + dx * 1.3, .255, -.12), (s * .08 + dx * 1.3, .17, -.15)], [.02, .018, .010], "G_Coal", 6, 3) for dx in (-.035, .035)]
    if not perch: return
    m.rod((-.42, .19, -.06), (.42, .19, -.06), .045, "G_Timber", 10); m.rod((0, 0, -.06), (0, .19, -.06), .05, "G_Timber", 10); m.lathe((0, 0, -.06), [(.26, 0), (.25, .03), (.06, .06)], "G_OakDark", 22)
@item("Pets/animal-caterpillar")
def caterpillar(m):
    P = [(.02, .30, -.75), (0, .25, -.38), (.06, .36, -.05), (.10, .42, .28), (.05, .27, .62), (-.02, .22, .94), (-.06, .17, 1.22)]; S = [.60, .48, .50, .50, .46, .40, .30]
    for i, (p, s) in enumerate(zip(P, S)): m.moulded([(p, (s, s * .98, s * .96))], ("G_LeafBig" if False else "G_PlGreen") if i % 2 else "G_FurYellow" if "G_FurYellow" in SPEC else "G_PlYellow", .03, 260, 3) if False else m.egg(p, (s, s * .98, s * .92), "G_PlGreen" if i % 2 == 0 else "G_PlYellow", 26); [(m.rod((p[0] + e * s * .22, p[1] - s * .4, p[2]), (p[0] + e * s * .30, 0, p[2] - .02), .035, "G_PlOrange", 8), m.egg((p[0] + e * s * .30, .03, p[2] - .04), (.13, .08, .16), "G_PlRed", 10)) for e in (-1, 1)] if i and p[1] - s * .45 < .22 else None; m.egg((p[0], p[1] + s * .46, p[2]), (s * .3, s * .12, s * .3), "G_PlOrange", 10) if i else None
    m.eyes((.02, .38, -.985), .24, .062, (0, 0, -1), True); m.tube([(-.11, .24, -1.0), (.02, .19, -1.02), (.15, .24, -1.0)], .014, "G_Matt", 6, 4); [m.egg((.02 + s * .20, .26, -.98), (.10, .07, .04), "G_IcingPink", 10) for s in (-1, 1)]; [(m.tube([(.02 + s * .12, .56, -.78), (.02 + s * .18, .76, -.84), (.02 + s * .28, .84, -.90)], .016, "G_Matt", 6, 4), m.egg((.02 + s * .29, .85, -.91), (.09,) * 3, "G_PlRed", 10)) for s in (-1, 1)]
@item("Pets/animal-pig")
def pig(m):
    f = "G_FurPink"; m.moulded([((0, .62, .12), (.78, .74, 1.10)), ((0, .78, -.48), (.60, .58, .54)), ((0, .70, -.76), (.30, .26, .20))] + [((s * .24, .22, z), (.22, .46, .24)) for s in (-1, 1) for z in (-.22, .45)] + [((s * .24, 1.06, -.46), (.22, .26, .08), (0, 34, -s * 24)) for s in (-1, 1)], f, .028, 2600, 5); m.egg((0, .70, -.865), (.27, .22, .06), "G_HidePink", 18); [m.egg((s * .06, .70, -.897), (.045, .075, .02), "G_FurDark", 8) for s in (-1, 1)]; m.eyes((0, .88, -.735), .32, .042, (0, 0, -1)); m.tube([(-.10, .575, -.79), (0, .55, -.80), (.10, .575, -.79)], .012, "G_FurDark", 6, 3)
    [m.lathe((s * .24, 0, z), [(.115, 0), (.11, .09)], "G_FurDark", 14) for s in (-1, 1) for z in (-.22, .45)]; m.tube([(.0 + cos(t) * .07 * (t > 0), .74 + sin(t) * .07, .66 + t * .018) for t in np.linspace(0, 9.5, 22)], list(np.linspace(.032, .012, 22)), f, 7, 1)
@item("Pets/animal-fish")
def fish(m):
    C = [q[:2] for q in curve([(.03, 0, 0), (.18, .05, 0), (.31, .22, 0), (.37, .48, 0), (.31, .78, 0), (.17, 1.04, 0), (.09, 1.18, 0)], 5)]; m.lathe((0, 0, 0), [tuple(q) for q in C], "G_PlOrange", 40, smooth=180)
    for lo, hi in ((.34, .44), (.76, .86)): m.lathe((0, 0, 0), [(float(np.interp(y, [q[1] for q in C], [q[0] for q in C])) * 1.012 + .002, y) for y in np.linspace(lo, hi, 5)], "G_PlWhite", 40, cap=(False, False), smooth=180)
    for p in m.pieces: v = p["v"]; p["v"] = np.column_stack([v[:, 0] * .62, .66 - v[:, 2], v[:, 1] - .62]); p["n"] = None
    for d, L in (((0, .75, 1), .52), ((0, -.75, 1), .52), ((0, .1, 1), .40)): m.sheet((0, .66, .48), d, (1, 0, 0), L, .34, "G_PlOrange", 0, .1, lambda t: .35 + .65 * t, 5, 6)
    [m.sheet((0, .98 - abs(z) * .1, z), (0, 1, .7), (1, 0, 0), .34, .22, "G_PlOrange", 0, .1, lambda t: 1 - .5 * t, 4, 5) for z in (-.20, -.05, .10, .25)]; [m.sheet((s * .20, .58, -.12), (s * .8, -.35, .8), (0, 1, 0), .34, .22, "G_PlOrange", 0, .2, lambda t: .4 + .6 * t, 4, 5) for s in (-1, 1)]; [(m.egg((s * .155, .74, -.42), (.08, .16, .16), "G_EyeWhite", 16), m.egg((s * .185, .745, -.44), (.05, .09, .09), "G_Eye", 12)) for s in (-1, 1)]; m.tube([(-.07, .56, -.60), (0, .54, -.63), (.07, .56, -.60)], .016, "G_IcingPink", 6, 3)
    m.lathe((0, 0, 0), [(.30, 0), (.28, .05), (.05, .09), (.04, .40)], "G_Pane", 24); [m.egg((R(-.2, .2), 1.1 + i * .14, -.62 + R(-.05, .05)), (.07 + .02 * i,) * 3, "G_Pane", 10) for i in range(3)]

# ---------------------------------------------------------------- toys, trophies, boats
def car(kind, col, trim="G_PlWhite"):
    def f(m):
        big = kind in ("monster", "truck", "suv"); r = {"monster": .46, "truck": .30, "suv": .28}.get(kind, .25); y = {"monster": .72, "truck": .36, "suv": .34}.get(kind, .24); L = {"truck": 2.7, "suv": 2.2, "racer": 2.4, "speedster": 2.4, "vintage": 2.4, "monster": 2.2}[kind]; W = 1.15; wx = W / 2 + (.12 if kind == "monster" else .02)
        def side(pts, w, mat, b=.06): return m.plate(pts, mat, w, axis="x", bevel=b)
        if kind == "racer":
            side([(-1.2, y), (-1.15, y + .16), (-.35, y + .34), (.10, y + .36), (.9, y + .38), (1.15, y + .30), (1.2, y)], .62, col); [m.soft((s * .42, y + .13, .22), (.30, .28, 1.0), col, .10, 3) for s in (-1, 1)]; m.box((0, .19, -1.18), (1.25, .05, .30), trim, .02); m.box((0, y + .66, 1.05), (1.15, .06, .32), trim, .02); [m.box((s * .38, y + .50, 1.05), (.05, .34, .24), trim, .01) for s in (-1, 1)]; m.egg((0, y + .36, .10), (.42, .30, .60), "G_Matt", 18); m.egg((0, y + .50, .12), (.30, .32, .32), "G_PlYellow", 18); m.soft((0, y + .52, -.02), (.24, .10, .10), "G_Matt", .04, 2)
        elif kind == "speedster": side([(-1.2, y), (-1.22, y + .12), (-.75, y + .28), (-.15, y + .34), (.95, y + .38), (1.2, y + .30), (1.2, y)], W, col); side([(-.45, y + .30), (-.02, y + .62), (.35, y + .64), (.95, y + .34)], W * .74, "G_Pane", .08); side([(-.05, y + .60), (.0, y + .655), (.38, y + .665), (.42, y + .61)], W * .70, col, .05); m.box((0, y + .56, 1.12), (1.05, .05, .22), col, .02); [m.box((s * .4, y + .46, 1.12), (.05, .20, .14), col, .01) for s in (-1, 1)]; [m.box((x, y + .345, -.55), (.12, .012, 1.0), trim, .003, (0, 6, 0)) for x in (-.12, .12)]
        elif kind == "vintage":
            side([(-1.1, y + .02), (-1.1, y + .44), (-.2, y + .50), (.0, y + .42), (.55, y + .44), (.75, y + .52), (1.25, y + .26), (1.25, y + .10), (.8, y)], .66, col, .09); n = len(m.pieces); m.soft((0, y + .25, -1.12), (.54, .52, .07), "G_Brass", .03, 3); [m.box((x, y + .25, -1.165), (.02, .42, .02), "G_Brass", .004, tint=.8) for x in np.linspace(-.2, .2, 7)]; m.soft((0, y + .40, .30), (.52, .20, .55), "G_LeatherBrown", .08, 3); m.box((0, y + .60, -.05), (.56, .24, .02), "G_Pane", .005, (0, -22, 0)); m.torus((0, y + .56, .10), .14, .022, "G_Oak", "z", 20, 7); [m.box((s * .345, y + .30, -.65 + i * .11), (.012, .16, .05), "G_Matt", .002) for s in (-1, 1) for i in range(5)]; m.round_pic("seven", (.335, y + .28, .62), .15, "x", 1) if "seven" in PICS else None; m.tube([(.37, y + .18, -.7), (.44, y + .12, -.2), (.44, y + .10, 1.2)], .045, "G_Chrome", 9, 4)
        elif kind == "truck": m.box((0, y + .04, 0), (W * .82, .14, L), "G_Matt", .02); m.soft((0, y + .52, -.95), (W, .92, .72), col, .10, 3); m.soft((0, y + .72, -1.0), (W * .92, .36, .68), "G_Pane", .06, 2); m.soft((0, y + .95, -.95), (W, .12, .70), col, .05, 2); m.box((0, y + .15, .42), (W, .08, 1.85), "G_Timber", .02); [m.box((s * W * .48, y + .42, .42), (.06, .46, 1.85), "G_PlYellow", .02) for s in (-1, 1)]; [m.box((0, y + .42, z), (W, .46, .06), "G_PlYellow", .02) for z in (-.48, 1.32)]; m.lathe((0, y + .2, .42), [(.52, 0), (.45, .30), (.25, .48), (.01, .55)], "G_Sand", 24, lambda a, q: 1 + .07 * sin(a * 4), cap=(False, False), smooth=180)
        else:
            q = .12 if kind == "monster" else 0; side([(-1.08, y), (-1.10, y + .34), (-.45, y + .42), (1.05, y + .44), (1.08, y)], W, col, .06); side([(-.50, y + .40), (-.25, y + .84), (.95 if kind == "suv" else .45, y + .86), (1.02 if kind == "suv" else .62, y + .40)], W * .84, "G_Pane", .05); side([(-.27, y + .81), (-.25, y + .88), (.96 if kind == "suv" else .47, y + .90), (.97 if kind == "suv" else .49, y + .82)], W * .88, col, .05); [m.box((s * W * .42, y + .62, z), (.05, .44, .07), col, .01) for s in (-1, 1) for z in ((.28, .98) if kind == "suv" else (.52,))]
            if kind == "suv": [m.rod((s * .38, y + .97, -.1), (s * .38, y + .97, .85), .025, "G_Chrome") for s in (-1, 1)]; m.wheel((0, y + .35, 1.14), .24, .12, "z", "G_Tyre", "G_Chrome", seg=24)
            else: [m.rod((s * wx * .9, .46, z), (0, .62, z), .05, "G_Steel", 8) for s in (-1, 1) for z in (-.75, .75)]; m.box((0, .60, 0), (.5, .12, 1.9), "G_Steel", .03); [m.star((s * (W / 2 + .008), y + .22, .1), .16, "G_PlYellow", "x", .02) for s in (-1, 1)]; m.tube([(-.42, y + .4, .62), (-.42, y + .98, .60), (.42, y + .98, .60), (.42, y + .4, .62)], .035, "G_Chrome", 8, 4); [m.egg((x, y + 1.05, .58), (.14, .14, .10), "G_GlowWarm", 12) for x in (-.26, 0, .26)]
        zf = {"racer": .78, "truck": .85, "vintage": .80, "speedster": .76, "suv": .72, "monster": .76}[kind]
        for s in (-1, 1):
            for z in (-zf, zf): m.wheel((s * wx, r, z), r, .36 if kind == "monster" else .13 if kind == "vintage" else .24, "x", "G_Tyre", "G_Brass" if kind == "vintage" else "G_Chrome", 12 if kind == "vintage" else 0, "G_Brass", 30, .22 if kind == "vintage" else .34)
        if kind != "racer": z0 = min(p["v"][:, 2].min() for p in m.pieces if p["m"] == col); zz = -1.10 if kind == "monster" else z0; yy = y + (.30 if kind != "speedster" else .15) - (.08 if kind in ("suv", "monster") else 0); [(m.egg((s * W * .36 if kind != "vintage" else s * .42, yy, zz + .01), (.20, .18, .12) if kind != "speedster" else (.26, .10, .16), "G_GlowWarm", 16), m.torus((s * W * .36 if kind != "vintage" else s * .42, yy, zz - .005), .10, .018, "G_Chrome", "z", 20, 6) if kind != "speedster" else None) for s in (-1, 1)]; m.soft((0, y + .03, zz - .04) if kind != "vintage" else (0, .22, -1.18), (W * .96, .12, .10), "G_Chrome", .04, 2)
        if kind not in ("racer", "vintage"): z1 = max(p["v"][:, 2].max() for p in m.pieces if p["m"] in (col, "G_PlYellow")); [m.egg((s * W * .38, y + .24, min(z1, 1.34)), (.16, .10, .05), "G_GlowRed", 10) for s in (-1, 1)]
    return f
for n_, k_, c_ in (("racer", "racer", "G_PlRed"), ("monster-truck", "monster", "G_PlGreen"), ("truck", "truck", "G_PlOrange"), ("suv", "suv", "G_PlBlue"), ("speedster", "speedster", "G_PlPurple"), ("vintage-racer", "vintage", "G_PlRed")): add("ToyCars/vehicle-" + n_, car(k_, c_))
@item("Arena/trophy")
def trophy(m):
    m.lathe((0, 0, 0), [(.58, 0), (.58, .12), (.50, .16), (.48, .46), (.40, .52)], "G_MarbleDark", 36); m.box((0, .31, -.50), (.42, .17, .03), "G_Gold", .01); m.lathe((0, .52, 0), [(.30, 0), (.26, .06), (.10, .12), (.08, .30), (.15, .36), (.08, .42), (.24, .55), (.50, .85), (.60, 1.25), (.62, 1.55), (.58, 1.55), (.55, 1.25), (.30, .75), (.01, .66)], "G_Gold", 48); [m.tube([(s * .57, 1.98, 0), (s * .92, 1.96, 0), (s * .94, 1.62, 0), (s * .66, 1.36, 0), (s * .44, 1.28, 0)], .045, "G_Gold", 9, 6) for s in (-1, 1)]; m.star((0, 1.62, -.60), .22, "G_Gold", "z", .05); m.torus((0, 2.07, 0), .60, .03, "G_Gold", "y", 48, 7)
@item("Arena/statue")
def statue(m):
    s_ = "G_Marble"; put(m, plinth, (1.8, 1.0, 1.8), (0, .5, 0)); paint(m, 0, B_=s_); m.moulded([((0, 2.55, 0), (.72, .95, .46)), ((0, 2.10, 0), (.62, .40, .44)), ((0, 3.05, 0), (.24, .30, .24)), ((0, 3.38, -.02), (.44, .52, .48)), ((-.20, 1.62, 0), (.30, 1.05, .34)), ((.20, 1.62, -.08), (.30, 1.05, .34)), ((-.20, 1.10, -.08), (.28, .18, .50)), ((.20, 1.10, -.16), (.28, .18, .50)), ((-.44, 2.85, 0), (.28, .28, .28)), ((.44, 2.85, 0), (.28, .28, .28)), ((-.52, 2.52, 0), (.20, .60, .22)), ((-.44, 2.20, -.18), (.18, .22, .46)), ((.60, 3.12, 0), (.20, .62, .22), (0, 0, -26)), ((.74, 3.55, 0), (.18, .50, .20)), ((.74, 3.82, 0), (.20, .20, .20)), ((0, 3.36, -.27), (.07, .14, .10)), ((0, 3.18, -.18), (.26, .16, .16)), ((0, 3.55, .06), (.50, .34, .48))], s_, .034, 5200, 4)
    m.lathe((0, 1.55, 0), [(.40, 0), (.36, .3), (.33, .75)], s_, 48, lambda a, y: 1 + .07 * sin(a * 12) * (1 - y), cap=(False, False), smooth=180); m.flame((.74, 4.0, 0), .5, "G_Gold"); m.lathe((.74, 3.82, 0), [(.05, 0), (.07, .1), (.16, .24), (.12, .25)], "G_Gold", 18); m.box((-.42, 2.24, -.45), (.32, .42, .10), s_, .02, (0, 12, 0)); [m.sheet((cos(a) * .24, 3.52, sin(a) * .26 - .02), (cos(a) * .3, .6, -sin(a) * .3 + .4), (cos(a), 0, sin(a)), .18, .09, "G_Gold", .2, .3) for a in np.linspace(0, TAU, 15)[:-1]]
@item("Platformer/sign")
def sign(m): [m.box((s * .55, .75, .03), (.13, 1.5, .11), "G_TimberDark", .02) for s in (-1, 1)]; [m.box((0, 1.20 + j * .285, -.05), (1.75, .275, .07), "G_Timber", .02, (0, 0, R(-.8, .8)), tint=R(.88, 1)) for j in range(3)]; m.plate([(-.52, 1.40), (.10, 1.40), (.10, 1.24), (.50, 1.48), (.10, 1.72), (.10, 1.56), (-.52, 1.56)], "G_PlRed", .03, (0, 0, -.095)); m.screws([(s * .55, 1.2 + j * .285, -.088) for s in (-1, 1) for j in range(3)], "G_Iron", .022, "z"); blades(m, 16, .7, .3)
@item("Pirate/chest")
def piratechest(m):
    put(m, chestbody, (1.8, .9, 1.2), (0, .45, 0)); n = len(m.pieces); put(m, chestlid, (1.86, .5, 1.26), (0, .25, 0)); m.move(n, c=(0, 0, -.63)); m.move(n, (0, 48, 0), (0, .92, .60)); paint(m, 0, B_="G_Timber"); put(m, goldheap, (1.6, .4, 1.0), (0, .96, -.02)); put(m, lock, (.3, .36, .12), (0, .72, -.65)); m.torus((.35, 1.15, -.30), .14, .03, "G_Gold", "z", 22, 7); m.lathe((-.42, 1.06, -.2), [(.02, 0), (.07, .1), (.17, .26), (.15, .27), (.05, .12)], "G_Gold", 18); [m.lathe((x, 1.08, z), [(.09, 0), (.12, .06), (.01, .16)], c, 6, smooth=5) for x, z, c in ((.05, -.35, "G_CandyRed"), (.55, -.1, "G_GlowGreen"), (-.12, -.05, "G_PlBlue"))]
    lo = min(p["v"][:, 1].min() for p in m.pieces); m.move(0, c=(0, -lo, 0))
@item("Pirate/flag-pirate")
def pflag(m):
    m.lathe((0, 0, 0), [(.42, 0), (.40, .10), (.16, .18), (.10, .30), (.07, 4.0), (.13, 4.05), (.13, 4.14), (.04, 4.24)], "G_TimberDark", 18); n = len(m.pieces); flag(m, 2.1, 1.35, .06, pic="jollyroger", mat="G_ClBlack"); V = np.vstack([p["v"] for p in m.pieces[n:]]); lo, hi = V.min(0), V.max(0)
    if hi[2] - lo[2] > hi[0] - lo[0]: m.move(n, (90, 0, 0)); V = np.vstack([p["v"] for p in m.pieces[n:]]); lo, hi = V.min(0), V.max(0)
    m.move(n, c=(.09 - lo[0], 3.25 - (lo[1] + hi[1]) / 2, -(lo[2] + hi[2]) / 2)); [m.torus((0, y, 0), .10, .03, "G_Rope", "y", 16, 6) for y in (2.7, 3.8)]; [m.rock((cos(a) * .42, .10, sin(a) * .42), (.42, .30, .38), "G_Crag", .16, 3) for a in np.linspace(0, TAU, 7)[:-1]]
@item("Pirate/crate-bottles")
def bottles(m):
    [m.box((0, .14 + j * .22, s * .52), (1.4, .18, .06), "G_Timber", .015) for j in range(4) for s in (-1, 1)]; [m.box((s * .70, .14 + j * .22, 0), (.06, .18, 1.0), "G_Timber", .015) for j in range(4) for s in (-1, 1)]; [m.box((sx * .66, .45, sz * .48), (.09, .90, .09), "G_TimberDark", .015) for sx in (-1, 1) for sz in (-1, 1)]; m.box((0, .05, 0), (1.36, .06, 1.0), "G_Timber", .01); [m.rock((R(-.5, .5), .55, R(-.35, .35)), (.4, .18, .35), "G_Wicker", .2, 2) for _ in range(10)]
    for i in range(6): x, z = (i % 3 - 1) * .42, (i // 3 - .5) * .46; c = ("G_PlGreen", "G_GlazeBrown", "G_PlBlue")[i % 3]; n = len(m.pieces); m.lathe((0, 0, 0), [(.155, 0), (.165, .04), (.165, .58), (.13, .70), (.055, .80), (.05, .98), (.065, .99), (.06, 1.04)], c, 22); m.lathe((0, .20, 0), [(.168, 0), (.168, .26)], "G_Paper", 22, cap=(False, False)); m.cyl((0, 1.03, 0), .045, .05, .09, "G_Cork", 12, .01); m.move(n, (0, R(-7, 7), R(-7, 7)), (x, .28, z))
@item("Pirate/cannon")
def cannonprop(m):
    n = len(m.pieces); m.lathe((0, 0, 0), [(.04, -.18), (.09, -.10), (.05, 0), (.28, .04), (.33, .14), (.33, .30), (.29, .34), (.28, .95), (.31, .98), (.31, 1.06), (.26, 1.10), (.23, 1.80), (.29, 1.86), (.30, 1.98), (.25, 2.04), (.17, 2.04), (.16, 1.5), (.01, 1.45)], "G_Iron", 36); m.move(n, (0, -82, 0), (0, .92, .85)); [m.box((s * .38, .55, .2), (.14, .42, 1.55), "G_Timber", .03) for s in (-1, 1)]; [m.box((s * .38, .82, -.12), (.14, .26, .75), "G_Timber", .03) for s in (-1, 1)]; [m.box((0, .45, z), (.72, .12, .14), "G_TimberDark", .02) for z in (-.35, .7)]; [m.wheel((s * .54, .27 if z > 0 else .31, z), .27 if z > 0 else .31, .13, "x", "G_TimberDark", "G_Iron", 0, seg=26, fat=.55) for s in (-1, 1) for z in (-.32, .72)]; m.rod((-.52, .92, -.05), (.52, .92, -.05), .07, "G_Iron", 14)
    [m.egg((.95 + dx, .17 + dy, .5 + dz), (.34,) * 3, "G_Iron", 18) for dx, dy, dz in ((0, 0, 0), (.34, 0, 0), (.17, 0, .30), (.17, .28, .10))]
def rowprop(m): put(m, rowboat, (1.5, .9, 3.6), (0, .45, 0)); paint(m, 0, B_="G_PlBlue"); lo = min(p["v"][:, 1].min() for p in m.pieces); m.move(0, c=(0, -lo, 0))
add("Pirate/boat-row-small", rowprop); add("Watercraft/boat-row-small", rowprop)
def buoy(m, flagged=False):
    m.lathe((0, 0, 0), [(.50, 0), (.78, .10), (.84, .28), (.78, .46), (.52, .54)], "G_PlRed", 44); m.lathe((0, 0, 0), [(.845, .22), (.855, .28), (.845, .34)], "G_PlWhite", 44, cap=(False, False)); m.torus((0, .30, 0), .87, .04, "G_Rope", "y", 40, 7); m.lathe((0, .5, 0), [(.42, 0), (.26, .55), (.16, .90)], "G_PlRed", 32); m.lathe((0, .5, 0), [(.352, .26), (.292, .46)], "G_PlWhite", 32, cap=(False, False)); m.lathe((0, 1.40, 0), [(.18, 0), (.18, .06), (.12, .07), (.12, .24), (.16, .26), (.02, .34)], "G_Iron", 20); m.egg((0, 1.56, 0), (.24, .24, .24), "G_GlowWarm", 14)
    if flagged: m.rod((0, 1.6, 0), (0, 2.9, 0), .035, "G_Chrome", 10); m.plate([(.03, 2.85), (.95, 2.55), (.03, 2.25)], "G_PlYellow", .03); m.egg((0, 2.92, 0), (.10,) * 3, "G_PlRed", 10)
add("Watercraft/buoy", buoy); add("Watercraft/buoy-flag", lambda m: buoy(m, True))
