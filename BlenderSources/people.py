"""The players, hats, enemies, sweets and shared toys, each in the coordinates of the group it dresses (front +z in the game).
"robin", "bear" and "hat" models are asked for by RobinModel.cs, BearModel.cs and Hats; the rest by Custom/shared/dress.txt."""
from props_things import *
PEOPLE, LINES, SHOW = {}, [], {}
def who(name, key=None, mode="whole", flip=True, show=None, **colours):
    """key = Parent/Group in the game; mode group hides only the group's own shapes, whole hides everything under it."""
    def keep(f):
        PEOPLE[name] = (f, flip); SHOW[name] = {k.replace("_", " "): v for k, v in colours.items()}
        if key: LINES.append("%s|%s|%s" % (mode, key, name))
        return f
    return keep
def fillwith(name, key, size, hide=(), **colours):
    def keep(f): PEOPLE[name] = (lambda m: f(m, *size), False); SHOW[name] = {k.replace("_", " "): v for k, v in colours.items()}; LINES.append("fill|%s|%s|%g|%g|%g" % (key, name, *size)); LINES.extend("hide|" + h for h in hide); return f
    return keep
BROWN, ORANGE, DBROWN, WHITEF, RED, YEL, BLUE = (.45, .32, .21), (.95, .40, .12), (.32, .23, .15), (.97, .97, .96), (.92, .2, .2), (1, .82, .2), (.3, .55, 1)

# ---------------------------------------------------------------- the robin
ROB = dict(Torso=BROWN, Breast=ORANGE, Skull=BROWN, Face=ORANGE, Feathers=DBROWN, Beak=(.33, .23, .15), Leg=(.55, .38, .30))
@who("robin_body", flip=False, **ROB)
def robin_body(m):
    m.moulded([((0, .43, -.03), (.55, .49, .66)), ((0, .60, .08), (.40, .36, .40)), ((0, .44, -.28), (.32, .26, .30))], "B_Feather__Torso", .016, 1500, 5); m.moulded([((0, .44, .13), (.49, .45, .50)), ((0, .60, .16), (.37, .32, .35))], "B_Fur__Breast", .016, 900, 5); m.moulded([((0, .29, .05), (.40, .25, .46)), ((0, .31, -.16), (.32, .20, .34))], "G_FurCream", .016, 500, 4)
    for s in (-1, 1):
        m.egg((s * .09, .19, .02), (.11, .13, .12), "G_FurCream", 14); m.tube([(s * .09, .18, .02), (s * .092, .10, -.005), (s * .09, .025, .02)], [.022, .015, .018], "B_Hide__Leg", 8, 4); [m.tube([(s * .09, .025, .02), (s * .09 + dx * .55, .030, .02 + dz * .55), (s * .09 + dx, .012, .02 + dz)], [.017, .014, .006], "B_Hide__Leg", 7, 3) for dx, dz in ((0, .13), (.055, .11), (-.055, .11), (0, -.075))]
@who("robin_head", flip=False, **ROB)
def robin_head(m):
    m.moulded([((0, .02, -.005), (.385, .37, .385)), ((0, -.10, -.03), (.33, .22, .32))], "B_Feather__Skull", .014, 1200, 5); m.moulded([((0, -.03, .07), (.315, .285, .30)), ((0, -.12, .06), (.31, .20, .28))], "B_Fur__Face", .014, 800, 5); m.eyes((0, .05, .172), .20, .040, (0, 0, 1))
    n = len(m.pieces); m.lathe((0, 0, 0), [(.040, 0), (.034, .05), (.018, .11), (.002, .155)], "B_Enamel__Beak", 14, cap=(False, False), smooth=80); m.move(n, (0, 90, 0)); p = m.pieces[n]
    if p["v"][:, 2].mean() < 0: m.move(n, (180, 0, 0))
    m.move(n, c=(0, .004, .205), k=(1, .8, 1)); m.tube([(0, -.018, .20), (0, -.024, .32)], [.026, .003], "B_Enamel__Beak", 9, 3); [m.sheet((R(-.03, .03), .19, -.02 + R(-.04, .04)), (R(-.4, .4), 1, -.6), (0, .3, 1), .085, .04, "B_Feather__Skull", -.6, .4, None, 3, 4) for _ in range(5)]
@who("robin_tail", flip=False, **ROB)
def robin_tail(m): [m.sheet((x * .30, .012 - abs(x) * .06, .02), (x * .62, -.02, -1), (0, 1, 0), .37 - abs(x) * .35, .088, "B_Feather__Feathers", .10, .35, lambda t: sin(pi * min(1, .28 + t * .60)) ** .6, 5, 7, tint=1 - abs(x) * .8) for x in (-.18, .18, -.11, .11, -.04, .04)]; m.egg((0, -.004, -.02), (.17, .075, .20), "B_Feather__Feathers", 16)
def wing(s):
    def f(m):
        m.moulded([((s * .035, -.07, -.05), (.095, .26, .32)), ((s * .03, -.02, .04), (.09, .16, .18))], "B_Feather__Feathers", .012, 420, 4)
        m.moulded([((s * .030, -.10, -.14), (.085, .22, .26)), ((s * .026, -.17, -.25), (.065, .19, .24)), ((s * .020, -.23, -.34), (.045, .13, .18))], "B_Feather__Feathers", .011, 520, 4)
        for row, (n, L, y0, z0, W, k) in enumerate(((7, .40, -.03, -.08, .105, .86), (6, .25, .01, -.02, .10, 1.0))):
            for i in range(n): t = i / (n - 1); m.sheet((s * (.070 + .008 * row - .003 * i), y0 - t * .13, z0 + t * .05), (s * -.10, -.10 - t * .75, -1 + t * .25), (s, .05, -.10), L * (.93 - .34 * t), W * 1.12, "B_Feather__Feathers", .16, .35, lambda q: sin(pi * min(1, .28 + q * .62)) ** .6, 5, 7, tint=k - .02 * i)
    return f
who("robin_wing_l", flip=False, **ROB)(wing(-1)); who("robin_wing_r", flip=False, **ROB)(wing(1))

# ---------------------------------------------------------------- the polar bear
BEAR = dict(Torso=WHITEF, Skull=WHITEF, Leg=WHITEF, Muzzle=(.94, .91, .85), Paw=(.88, .88, .86), Scarf=RED)
@who("bear_body", flip=False, **BEAR)
def bear_body(m): m.moulded([((0, .48, -.03), (.76, .62, .95)), ((0, .52, -.24), (.70, .62, .58)), ((0, .58, .20), (.60, .56, .52)), ((0, .68, .30), (.44, .40, .36)), ((0, .56, -.50), (.17, .16, .16))], "B_Fur__Torso", .022, 2000, 5)
@who("bear_head", flip=False, **BEAR)
def bear_head(m):
    m.moulded([((0, 0, 0), (.56, .51, .52)), ((0, .04, .12), (.42, .34, .36)), ((-.15, -.09, .08), (.26, .26, .28)), ((.15, -.09, .08), (.26, .26, .28)), ((-.195, .225, -.03), (.175, .18, .10)), ((.195, .225, -.03), (.175, .18, .10))], "B_Fur__Skull", .018, 1900, 5); m.moulded([((0, -.075, .23), (.26, .20, .26)), ((-.055, -.115, .27), (.15, .13, .16)), ((.055, -.115, .27), (.15, .13, .16)), ((0, -.165, .22), (.15, .09, .16))], "B_Fur__Muzzle", .013, 700, 5)
    m.moulded([((0, -.022, .355), (.115, .075, .075)), ((0, -.05, .355), (.06, .06, .06))], "G_Eye", .010, 260, 4); m.eyes((0, .075, .272), .24, .036, (0, 0, 1)); [m.egg((s * .195, .225, .018), (.10, .105, .035), "G_FurPink", 16) for s in (-1, 1)]; m.tube([(0, -.06, .37), (0, -.115, .368)], .006, "G_Matt", 5, 1); m.tube([(-.075, -.145, .335), (-.035, -.132, .352), (0, -.115, .36), (.035, -.132, .352), (.075, -.145, .335)], .007, "G_Matt", 5, 3); [m.egg((s * .185, -.06, .215), (.075, .05, .03), "G_PlPink", 12, (s * 32, 0, 0)) for s in (-1, 1)]
@who("bear_leg", flip=False, **BEAR)
def bear_leg(m): m.moulded([((0, -.10, 0), (.25, .34, .27)), ((0, -.24, .02), (.22, .17, .25)), ((0, -.29, .055), (.215, .10, .25))], "B_Fur__Leg", .014, 620, 5); m.egg((0, -.318, .05), (.15, .02, .17), "G_FurDark", 14); [m.egg((x, -.305, .178 - abs(x) * .25), (.030, .028, .05), "G_Coal", 8) for x in (-.065, -.022, .022, .065)]
@who("bear_scarf", flip=False, **BEAR)
def bear_scarf(m):
    n = len(m.pieces); m.torus((0, 0, 0), .245, .068, "B_Knit__Scarf", "y", 36, 10); m.torus((0, .045, .005), .225, .055, "B_Knit__Scarf", "y", 36, 10); m.move(n, (0, 30, 0), (0, .66, .27), (1.08, 1, .96)); y = [p["v"][:, 1][p["v"][:, 2].argmax()] for p in m.pieces][0]
    if y > .66: m.move(n, c=(0, -.66, -.27)); m.move(n, (0, -60, 0), (0, .66, .27))
    m.egg((.13, .565, .485), (.12, .11, .09), "B_Knit__Scarf", 14); [m.soft((.15 + e * .05, .43 - e * .015, .515), (.105, .25 - e * .03, .035), "B_Knit__Scarf", .015, 2, (0, -6, 10 + e * 12)) for e in (0, 1)]; [m.rod((.108 + i * .021, .312, .525), (.100 + i * .022, .272, .528), .007, "G_ClWhite", 5) for i in range(5)]; m.box((.139, .355, .523), (.108, .028, .040), "G_ClWhite", .006, (0, -6, 10))

# ---------------------------------------------------------------- hats: sitting on (0, 0, 0)
@who("hat_1", flip=False)
def partyhat(m):
    cols = ("G_PlPink", "G_PlBlue", "G_PlYellow"); H = .32; r = .135
    for i in range(7): a, b = i / 7, (i + 1) / 7; m.lathe((0, -.03, 0), [(r * (1 - a) + .004, H * a), (r * (1 - b) + .004, H * b)], cols[i % 3], 28, cap=(False, False), smooth=60)
    m.torus((0, -.028, 0), r + .004, .009, "G_Gold", "y", 28, 6); [m.egg((cos(a) * (r * (1 - t) + .006), -.03 + H * t, sin(a) * (r * (1 - t) + .006)), (.022,) * 3, "G_PlWhite", 8) for t, a in ((.1 + .055 * i, i * 2.4) for i in range(13))]
    m.rock((0, .30, 0), (.095, .095, .095), "G_FurWhite", .16, 3, 3, smooth=180)
@who("hat_2", flip=False)
def tophat(m): m.lathe((0, 0, 0), [(.20, -.020), (.212, -.008), (.208, .006), (.17, .000), (.125, .006), (.118, .03), (.116, .13), (.132, .235), (.128, .245), (.01, .245)], "G_ClBlack" if "G_ClBlack" in SPEC else "G_Matt", 40, cap=(True, False), smooth=60); m.lathe((0, 0, 0), [(.124, .012), (.1225, .062)], "G_ClRed", 40, cap=(False, False)); m.box((.125, .037, 0), (.018, .062, .055), "G_ClRed", .005); m.torus((0, .000, 0), .208, .006, "G_Matt", "y", 40, 6); n = len(m.pieces); m.sheet((.118, .05, .03), (.3, 1, -.35), (1, 0, .2), .20, .06, "G_FeatherBlue", -.5, .4, lambda t: sin(pi * min(1, .2 + t * .72)) ** .7, 5, 7)
@who("hat_3", flip=False)
def goldcrown(m):
    n = 60; T = lambda a: .055 + .085 * abs(cos(a * 2.5)) ** 1.6; ring = lambda r, y: [(cos(a) * r, y(a) if callable(y) else y, sin(a) * r) for a in np.linspace(0, TAU, n, endpoint=False)]
    m.loft([ring(.140, -.035), ring(.150, T)], "G_Gold", cap=(False, False), repeat=2); m.loft([ring(.142, T), ring(.132, -.035)], "G_Gold", cap=(False, False), repeat=2); m.loft([ring(.150, T), ring(.142, T)], "G_Gold", cap=(False, False), repeat=2); m.torus((0, -.028, 0), .142, .012, "G_Gold", "y", 44, 8); m.torus((0, .018, 0), .1455, .006, "G_Gold", "y", 44, 6)
    for i in range(5): a = i / 5 * TAU; m.egg((cos(a) * .150, .150, sin(a) * .150), (.034,) * 3, "G_Gold", 12); m.egg((cos(a) * .147, -.004, sin(a) * .147), (.036,) * 3, "G_GlazeRed", 12); b = a + pi / 5; m.egg((cos(b) * .147, -.004, sin(b) * .147), (.030,) * 3, "G_GlazeBlue", 12)
    m.dome((0, -.03, 0), .130, .13, "G_ClRed", 28, 5)
@who("hat_4", flip=False)
def beanie(m): m.lathe((0, 0, 0), [(.158, -.06), (.156, .0), (.13, .05), (.08, .085), (.01, .10)], "G_KnitBlue", 40, lambda a, y: 1 + .022 * cos(a * 20) * (1 if y < .06 else .4), cap=(False, False), smooth=180); m.torus((0, -.055, 0), .158, .030, "G_KnitWhite", "y", 40, 9); m.rock((0, .125, 0), (.115, .11, .115), "G_FurWhite", .16, 3, 2, smooth=180)
@who("hat_5", flip=False)
def bighatbow(m): m.bow((0, .02, .015), .36, "G_ClPink", (0, 0, 1)); m.egg((0, .02, .02), (.055, .065, .05), "G_ClPink", 14)
@who("hat_6", flip=False)
def daisyhat(m): head(m, (0, .0, 0), (0, 1, 0), .13, "G_PetalWhite", ((11, 1.0, .10), (10, .80, .35))); [m.sheet((0, -.01, 0), (cos(a), .05, sin(a)), (0, 1, 0), .15, .07, "G_LeafBig", -.4, .4, None, 5, 6) for a in (.4, 2.4, 4.6)]
@who("hat_7", flip=False)
def witchhat(m):
    m.lathe((0, 0, 0), [(.245, -.018), (.250, -.006), (.17, .004), (.125, .012), (.118, .05)], "G_ClPurple", 40, lambda a, y: 1 + .03 * sin(a * 5) * (y < .003), cap=(True, False), smooth=80); m.tube([(0, .03, 0), (0, .16, 0), (.03, .27, -.01), (.095, .35, -.02), (.16, .345, -.02)], [.118, .080, .050, .028, .006], "G_ClPurple", 24, 5, repeat=1); m.lathe((0, 0, 0), [(.126, .014), (.112, .062)], "G_PlGreen", 40, cap=(False, False)); m.box((0, .038, .121), (.062, .058, .014), "G_Gold", .006, (0, -14, 0)); m.box((0, .038, .127), (.036, .032, .012), "G_ClPurple", .003, (0, -14, 0)); [m.star((cos(a) * r, y, sin(a) * r), .018, "G_Gold", "z", .008) for a, r, y in ((1.2, .088, .13), (2.1, .070, .19), (.6, .058, .22))]

# ---------------------------------------------------------------- spooky, snowy
@who("ghost", "Ghost/Art", Sheet=(.92, .95, 1))
def ghost(m): ghostprop(m); m.move(0, c=(0, .03, 0), k=(.72, .60, .72)); [p.__setitem__("m", "B_Linen__Sheet") for p in m.pieces if p["m"] == "G_ClWhite"]
@who("snowman_grumpy", "Grumpy Snowman/Art")
def grumpysnowman(m): snowman(m, True, True); [m.box((s * .13, 2.535, -.345), (.17, .045, .04), "G_Coal", .012, (0, 0, s * 24)) for s in (-1, 1)]; m.pieces = [p for p in m.pieces]; m.move(0, k=.70)
def shag(m, spots, L, mat, r=.05, lean=.5):
    """Hanging locks of fur: spots are (point, outward)."""
    for p, o in spots: p, o = V3(*p), V3(*o) / max(np.linalg.norm(o), 1e-6); k = L * R(.8, 1.2); m.tube([p - o * r * .6, p + o * k * .30 + V3(0, -k * .30, 0), p + o * k * lean * .5 + V3(0, -k, 0)], [r, r * .85, .004], mat, 6, 3, (False, False), repeat=1, tile=.5)
def fluffball(c, s, n, lo=-.8, hi=.95):
    for i in range(n): y = lo + (hi - lo) * (i + .5) / n; a = i * 2.39996; q = math.sqrt(1 - y * y); d = V3(cos(a) * q, y, sin(a) * q); yield V3(*c) + d * V3(*s) / 2, d / V3(*s)
@who("yeti", "Green Yeti/Art", Body=(.35, .70, .30), Fur_Tuft=(.25, .55, .22), Belly=(.70, .90, .60))
def yeti(m):
    A, B, S = "B_Fur__Body", "B_Fur__Arm", "B_Hide__Belly"; SHOW["yeti"]["Arm"] = (.25, .55, .22); m.moulded([((0, 1.25, 0), (1.65, 1.85, 1.35)), ((0, 1.85, -.05), (1.2, .8, 1.0)), ((-.42, .40, 0), (.62, .7, .66)), ((.42, .40, 0), (.62, .7, .66)), ((0, 2.27, -.15), (1.10, .98, .98))], A, .055, 2600, 5)
    m.moulded([((0, 1.12, -.55), (.95, 1.12, .42))], S, .04, 500, 4); m.moulded([((0, 2.18, -.50), (.80, .62, .44)), ((0, 2.36, -.52), (.62, .30, .36)), ((0, 2.20, -.72), (.20, .16, .16))], S, .035, 700, 4)
    for s in (-1, 1):
        m.moulded([((s * .82, 1.62, 0), (.46, .6, .5)), ((s * .97, 1.15, -.08), (.42, .95, .44), (0, 0, s * 6))], B, .04, 600, 4); m.moulded([((s * 1.0, .54, -.18), (.42, .34, .42))] + [((s * 1.0 + dx, .40, -.24 + dz), (.13, .28, .14)) for dx, dz in ((-.15, -.05), (0, -.12), (.15, -.05), (-s * .20, .10))], S, .03, 500, 4); m.moulded([((s * .42, .12, -.22), (.56, .24, .72))] + [((s * .42 + dx, .10, -.56), (.18, .19, .20)) for dx in (-.17, 0, .17)], S, .03, 500, 4); [m.egg((s * .42 + dx, .13, -.655), (.09, .07, .05), "G_Bone", 8) for dx in (-.17, 0, .17)]
        m.tube([(s * .40, 2.62, -.15), (s * .60, 2.76, -.18), (s * .66, 2.98, -.22)], [.10, .075, .008], "G_Bone", 12, 5); m.eyes((s * .165, 2.35, -.70), 0, .10, (0, 0, -1), True); m.pieces = m.pieces; m.box((s * .17, 2.50, -.76), (.26, .075, .09), B, .03, (0, 0, s * 18)); m.plate([(s * .12 - .035, 2.045), (s * .12 + .035, 2.045), (s * .12, 1.925)], "G_Tooth", .04, (0, 0, -.725)); [m.egg((s * .03, 2.185, -.80), (.03, .025, .02), "G_Matt", 6)]
    m.tube([(-.22, 2.03, -.70), (0, 2.055, -.745), (.22, 2.03, -.70)], .022, "G_Matt", 7, 4)
    shag(m, [(p, d) for p, d in fluffball((0, 1.25, 0), (1.62, 1.8, 1.30), 120, -.75, .85) if not (p[2] < -.38 and abs(p[0]) < .55 and .5 < p[1] < 1.75)], .34, A, .062); shag(m, [(p, d) for s in (-1, 1) for p, d in fluffball((s * .92, 1.32, -.05), (.44, 1.1, .46), 34, -.7, .9)], .27, B, .050); shag(m, [(p, d) for p, d in fluffball((0, 2.27, -.13), (1.06, .95, .95), 60, -.75, .55) if not (p[2] < -.33 and abs(p[0]) < .46)], .24, A, .050)
    n = len(m.pieces); m.torus((0, 0, 0), .43, .085, "G_FurWhite", "y", 36, 9); m.tube([(0, -.02, 0), (.03, .24, 0), (.13, .48, 0), (.32, .62, .02), (.50, .52, .04)], [.42, .33, .21, .11, .04], "G_ClRed", 26, 5, repeat=2); m.rock((.53, .46, .04), (.24, .24, .24), "G_FurWhite", .09, 3, 4, smooth=180); m.move(n, (0, -4, 8), (0, 2.66, -.12))

# ---------------------------------------------------------------- little creatures
def bands(C, cuts, mats, axis_k=(1, 1), seg=36):
    """A shape turned on the z axis with a new material between each pair of cuts. C = [(radius, z)]."""
    ys, rs = [q[1] for q in C], [q[0] for q in C]; out = []
    for lo, hi, mt in zip(cuts, cuts[1:], mats): out.append(([(float(np.interp(y, ys, rs)), y) for y in np.linspace(lo, hi, max(3, int((hi - lo) / .035)))], mt))
    return out
@who("bee", "Busy Bee/Art", Wing=(.9, .95, 1))
def bee(m):
    C = [tuple(q[:2]) for q in curve([(.02, -.44, 0), (.17, -.38, 0), (.28, -.20, 0), (.31, .0, 0), (.27, .20, 0), (.14, .36, 0), (.02, .43, 0)], 5)]
    for prof, mt in bands(C, (-.44, -.22, -.08, .06, .20, .33, .43), ("G_FurYellow", "G_FurBlack", "G_FurYellow", "G_FurBlack", "G_FurYellow", "G_FurBlack")): n = len(m.pieces); m.lathe((0, 0, 0), prof, mt, 36, cap=(False, False), smooth=180); m.lay(n, "z", (0, .5, 0))
    for p in m.pieces: p["n"] = None
    fix(m, (0, .5, 0)); m.moulded([((0, .57, -.46), (.38, .36, .34)), ((0, .52, -.36), (.34, .32, .26))], "G_FurYellow", .02, 500, 4); m.eyes((0, .62, -.60), .20, .062, (0, .05, -1), True); m.tube([(-.07, .50, -.612), (0, .47, -.63), (.07, .50, -.612)], .010, "G_Matt", 6, 4); [m.egg((s * .135, .515, -.585), (.06, .04, .03), "G_PlPink", 10) for s in (-1, 1)]; n = len(m.pieces); m.lathe((0, 0, 0), [(.045, 0), (.03, .06), (.003, .16)], "G_Matt", 10); m.lay(n, "z", (0, .5, .41)); fix(m, (0, .5, .47), n)
    for s in (-1, 1):
        m.tube([(s * .07, .73, -.48), (s * .10, .86, -.54), (s * .15, .90, -.62)], .012, "G_Matt", 6, 4); m.egg((s * .152, .905, -.63), (.045,) * 3, "G_Matt", 10)
        for L, W, d in ((.54, .34, (s, .55, .10)), (.40, .26, (s, .42, .75))): m.sheet((s * .08, .77, -.02), d, (0, 1, -.1), L, W, "B_Petal__Wing", .1, .2, lambda t: sin(pi * min(1, .12 + t * .80)) ** .6, 6, 8)
        [m.tube([(s * .16, .28, z), (s * .22, .18, z - .02), (s * .20, .10, z - .05)], [.022, .018, .014], "G_FurBlack", 6, 3) for z in (-.20, -.04, .12)]
def fix(m, mid, n=0):
    """Make the faces of pieces that were laid on their side point outwards."""
    for p in m.pieces[n:]:
        v = p["v"]; s = 0
        for f in p["f"][::max(1, len(p["f"]) // 12)]: a, b, c = v[f[0]], v[f[1]], v[f[2]]; s += np.sign(np.dot(np.cross(b - a, c - a), (a + b + c) / 3 - V3(*mid)))
        if s < 0: p["f"] = [f[::-1] for f in p["f"]]; p["uv"] = [u[::-1] for u in p["uv"]]
        p["n"] = None
@who("hedgehog", "Prickly Hedgehog/Art")
def hedgehog(m):
    m.moulded([((0, .36, .06), (.86, .62, 1.0)), ((0, .34, -.22), (.62, .48, .5))], "G_FurDark", .03, 900, 5); m.moulded([((0, .30, -.44), (.46, .40, .40)), ((0, .26, -.62), (.24, .20, .30)), ((0, .14, .02), (.66, .20, .86))] + [((s * .22, .06, z), (.16, .13, .22)) for s in (-1, 1) for z in (-.32, .30)], "G_FurCream", .022, 1300, 5); [m.egg((s * .20, .47, -.42), (.13, .14, .06), "G_FurGolden", 12, (s * 20, 0, 0)) for s in (-1, 1)]; m.egg((0, .285, -.775), (.10, .085, .08), "G_Eye", 14); m.eyes((0, .385, -.60), .20, .036, (0, .1, -1)); m.tube([(-.05, .20, -.73), (0, .185, -.75), (.05, .20, -.73)], .008, "G_Matt", 5, 3)
    for i in range(210):
        y = .02 + .96 * (i + .5) / 210; a = i * 2.39996; q = math.sqrt(1 - y * y); d = V3(cos(a) * q, y * .9 + .1, sin(a) * q); p = V3(0, .30, .10) + d * V3(.44, .38, .52)
        if p[2] < -.34 or p[1] < .24: continue
        o = d + V3(0, .1, .55); o /= np.linalg.norm(o); L = R(.17, .25); m.tube([p - o * .02, p + o * L * .7, p + o * L], [.020, .014, .002], "G_FurDark" if i % 3 else "G_FurCream", 4, 1, (False, False), repeat=1, tile=.5)
def crab_(m, shell, k=1.0):
    m.lathe((0, .16, 0), [(.05, 0), (.40, .02), (.52, .14), (.50, .24), (.38, .36), (.20, .43), (.01, .45)], shell, 40, lambda a, y: 1 + .03 * cos(a * 12) * (.1 < y < .3), cap=(True, False), smooth=180); m.move(0, k=(1, 1, .80)); [m.egg((x, y, z), (.075, .035, .075), "G_ClCream", 8) for x, y, z in ((-.2, .56, .1), (.22, .555, .08), (.02, .595, .14), (-.1, .60, -.05), (.32, .47, -.05), (-.33, .46, -.02))]; m.tube([(-.12, .30, -.405), (0, .27, -.425), (.12, .30, -.405)], .013, "G_Matt", 6, 4)
    for s in (-1, 1):
        [m.tube([(s * .38, .30, z), (s * .66, .36, z * 1.25), (s * .82, .02, z * 1.45)], [.055, .045, .008], shell, 8, 4) for z in (-.12, .06, .22)]; m.tube([(s * .40, .34, -.18), (s * .60, .42, -.34), (s * .56, .50, -.48)], [.06, .06, .07], shell, 9, 4)
        m.moulded([((s * .56, .56, -.55), (.24, .30, .20))], shell, .025, 240, 4); m.tube([(s * .49, .64, -.56), (s * .42, .78, -.60), (s * .50, .90, -.62)], [.075, .06, .008], shell, 9, 4); m.tube([(s * .63, .64, -.56), (s * .72, .76, -.60), (s * .60, .89, -.62)], [.075, .055, .008], shell, 9, 4)
        m.tube([(s * .14, .54, -.20), (s * .16, .78, -.26)], [.035, .028], shell, 8, 2)
@who("crab", "Snappy Crab/Art", Shell=RED)
def crab(m): crab_(m, "B_Enamel__Shell"); m.eyes((0, .86, -.27), .32, .068, (0, 0, -1), True)
def tricorn(m, c, k):
    n = len(m.pieces); rings = []; A = np.linspace(0, TAU, 48, endpoint=False)
    for r, h in ((.26, .02), (.40, .02), (.50, .10), (.54, .22)): rings.append([(cos(a) * r * (1.10 - .16 * abs(cos(1.5 * a + pi / 4)) * (h > .05)), h * (.35 + .65 * abs(sin(1.5 * a + pi / 4))) if h > .05 else h, sin(a) * r * .86) for a in A])
    m.loft(rings, "G_LeatherBlack", cap=(False, False), repeat=3, smooth=180); m.loft([[(x * .985, y + .004, z * .985) for x, y, z in g] for g in rings[::-1]], "G_LeatherBlack", cap=(False, False), repeat=3, smooth=180); m.loop(rings[-1], .018, "G_Gold", 6); m.lathe((0, 0, 0), [(.28, 0), (.29, .10), (.25, .26), (.14, .34), (.01, .36)], "G_LeatherBlack", 30, cap=(True, False), smooth=180); m.move(n, c=c, k=k)
def badge(m, c, k): m.pic("jollyroger", c, k, k, "-z")
@who("captain_crab", "Captain Crab/Art", Shell=(.95, .42, .18))
def captain(m): crab_(m, "B_Enamel__Shell"); m.eyes((.16, .86, -.27), 0, .072, (0, 0, -1), True); m.egg((-.16, .86, -.29), (.16, .16, .11), "G_LeatherBlack", 14); m.tube([(-.16, .92, -.30), (.0, .99, -.24), (.18, .96, -.12)], .010, "G_LeatherBlack", 5, 4); tricorn(m, (0, .60, .06), .62); badge(m, (0, .775, -.13), .13); SHOW["captain_crab"]["Shell"] = (.95, .42, .18)
@who("shark", "Hungry Shark/Art", Shark_Body=(.45, .52, .60))
def shark(m):
    g = "B_Hide__Shark Body"; m.moulded([((0, .42, 0), (.90, .78, 1.7)), ((0, .44, -.72), (.72, .64, .95)), ((0, .47, -1.12), (.46, .36, .50)), ((0, .46, .75), (.50, .46, .95)), ((0, .50, 1.18), (.24, .26, .60))], g, .035, 2000, 5); m.moulded([((0, .30, -.10), (.80, .60, 1.6)), ((0, .29, -.78), (.60, .42, .80))], "G_FurWhite" if False else "G_PlWhite", .035, 900, 5)
    fin = lambda pts, c, turn, th=.09: m.plate(pts, g, th, c, "x", turn, .10); fin([(-.36, 0), (-.05, .52), (.20, .70), (.16, .35), (.30, 0)], (0, .72, .05), (0, 0, 0), .10); fin([(-.05, 0), (.34, .62), (.46, .60), (.26, .04), (.36, -.40), (.26, -.42), (-.02, -.08)], (0, .52, 1.36), (0, 0, 0), .08)
    for s in (-1, 1): n = len(m.pieces); m.plate([(0, -.22), (.62, .10), (.70, .26), (.30, .20), (0, .22)], g, .07, (0, 0, 0), "y", bevel=.1); m.move(n, (0, 0, -24), (.34, .24, -.18)); [p.__setitem__("v", p["v"] * V3(s, 1, 1)) for p in m.pieces[n:]]; [(p.__setitem__("f", [f[::-1] for f in p["f"]]), p.__setitem__("uv", [u[::-1] for u in p["uv"]]), p.__setitem__("n", None)) for p in m.pieces[n:] if s < 0]; m.eyes((s * .30, .62, -.86), 0, .085, (s * .75, .12, -.7), True); m.box((s * .32, .735, -.89), (.20, .045, .06), "G_Matt", .012, (0, 0, s * 20)); [m.box((s * (.425 - .010 * i), .47, -.40 + i * .09), (.02, .22, .022), "G_Matt", .004) for i in range(3)]
    A = np.linspace(-1.15, 1.15, 15); m.tube([(sin(a) * .27, .335 + .05 * abs(sin(a)), -.83 - cos(a) * .42) for a in A], .034, "G_CandyRed" if False else "G_LeatherRed", 8, 2); [m.plate([(-.034, 0), (.034, 0), (0, -.085)], "G_Tooth", .025, (sin(a) * .28, .355 + .05 * abs(sin(a)), -.84 - cos(a) * .425), "z", (math.degrees(a) * -1, 0, 0)) for a in A[1:-1]]
@who("pirate_parrot", "Parrot")
def pparrot(m): parrot(m, "G_FeatherGreen", "G_FeatherBlue", "G_FeatherRed", False); m.move(0, c=(0, -.165, 0))
@who("cheeky_lion", "Cheeky Lion/Art")
def cheekylion(m): lion(m); m.move(0, c=(0, 0, -.12), k=1.10)

# ---------------------------------------------------------------- machines
def windup(m, c, k, d=1):
    """A brass key on the back (+z side)."""
    x, y, z = c; m.rod((x, y, z), (x, y, z + .22 * k * d), .045 * k, "G_Brass", 12); [m.torus((x + s * .17 * k, y, z + .24 * k * d), .115 * k, .045 * k, "G_Brass", "z", 22, 8) for s in (-1, 1)]; m.egg((x, y, z + .24 * k * d), (.16 * k, .12 * k, .10 * k), "G_Brass", 12)
@who("robot_clockwork", "Clockwork Robot/Art", Robot_Body=(.70, .75, .82))
def clockrobot(m): robot(m, "B_Enamel__Robot Body"); windup(m, (0, 1.15, .36), 1.1)
@who("robot_windup", "Wind-up Robot/Art")
def winduprobot(m): robot(m, "G_PlRed"); windup(m, (0, 1.10, .36), 1.1); m.move(0, k=.74)
@who("toaster", "Wind-up Toaster/Art", Toaster_Body=(.78, .80, .84))
def toasterman(m):
    b = "B_Metal__Toaster Body"; m.soft((0, .76, 0), (1.5, 1.16, 1.0), b, .24, 5); m.soft((0, .24, 0), (1.54, .18, 1.04), "G_PlRed", .08, 3); m.seam((0, .345, 0), (1.52, 1, 1.02), "G_Chrome", .02, 0, 0, .24); [m.soft((0, 1.335, z), (1.06, .03, .20), "G_Matt", .012, 2) for z in (-.2, .2)]
    for z, x in ((-.2, 0), (.2, .02)): m.soft((x, 1.50, z), (.80, .46, .11), "G_Crust", .05, 3); m.soft((x, 1.50, z), (.70, .38, .12), "G_Crumb", .03, 2); [m.egg((x + e * .24, 1.71, z), (.36, .18, .11), "G_Crust", 14) for e in (-1, 1)]
    m.eyes((0, .98, -.47), .74, .17, (0, 0, -1), True); [m.box((s * .37, 1.235, -.56), (.34, .06, .07), "G_Matt", .02, (0, 0, s * 16)) for s in (-1, 1)]; m.tube([(-.24, .58, -.505), (0, .665, -.51), (.24, .58, -.505)], .026, "G_Matt", 8, 5); [m.cyl((x, 0, z), .13, .15, .16, "G_Rubber" if "G_Rubber" in SPEC else "G_Matt", 18, .03) for x in (-.5, .5) for z in (-.28, .28)]; m.box((.765, .95, -.1), (.03, .5, .07), "G_Matt", .008); m.soft((.83, 1.08, -.1), (.13, .10, .22), "G_PlBlack", .04, 3); m.torus((.765, .56, .2), .10, .02, "G_Chrome", "x", 20, 6); m.egg((.78, .56, .2), (.07, .16, .16), "G_PlRed", 14); windup(m, (0, .82, .50), 1.7)
@who("stapler", "Snappy Stapler/Art", Stapler_Top=(.86, .16, .18))
def stapler(m):
    r = "B_Enamel__Stapler Top"; m.soft((0, .08, 0), (.60, .15, 1.34), "G_PlBlack", .06, 3); m.soft((0, .165, -.44), (.34, .03, .26), "G_Steel", .01, 2); m.box((0, .30, .05), (.30, .14, 1.16), "G_Steel", .02); m.soft((0, .28, .52), (.44, .42, .28), "G_PlGrey", .08, 3); m.rod((-.25, .34, .52), (.25, .34, .52), .06, "G_Chrome", 14)
    n = len(m.pieces); m.soft((0, 0, 0), (.52, .26, 1.26), r, .12, 4); m.soft((0, .05, -.56), (.44, .28, .26), r, .11, 4); m.box((0, -.13, 0), (.36, .07, 1.18), "G_Steel", .015); m.soft((0, .125, .05), (.26, .03, .72), "G_PlBlack", .012, 2); m.move(n, (0, 9, 0) if False else (0, -9, 0), (0, .56, .02)); f = [p["v"] for p in m.pieces[n:n + 1]][0]
    if f[f[:, 2] < -.5][:, 1].mean() < f[f[:, 2] > .5][:, 1].mean(): m.move(n, c=(0, -.56, -.02)); m.move(n, (0, 18, 0), (0, .56, .02))
    m.eyes((0, .90, -.44), .28, .105, (0, .05, -1), True); [m.box((s * .14, 1.045, -.50), (.21, .045, .06), "G_Matt", .012, (0, 0, s * 20)) for s in (-1, 1)]; [m.plate([(x - .035, .47), (x + .035, .47), (x, .39)], "G_Tooth", .03, (0, 0, -.655)) for x in (-.13, -.04, .04, .13)]
@who("vacuum", "Robot Vacuum/Art", Vacuum_Light=(.3, 1, .5))
def vacuum(m):
    m.lathe((0, .05, 0), [(.70, 0), (.80, .03), (.82, .10), (.81, .19), (.76, .25), (.62, .27), (.01, .275)], "G_PlBlack", 56, cap=(True, False), smooth=50); m.lathe((0, .05, 0), [(.822, .10), (.828, .13), (.822, .16)], "G_Chrome", 56, cap=(False, False)); m.lathe((0, .322, 0), [(.60, 0), (.60, .012), (.57, .02), (.01, .024)], "G_PlGrey", 52, cap=(False, False)); m.cyl((0, .34, .12), .20, .18, .08, "G_PlBlack", 32, .02); m.torus((0, .42, .12), .185, .012, "G_Chrome", "y", 32, 6); m.egg((0, .425, .12), (.10, .03, .10), "G_GlowBlue", 14); [m.egg((x, .352, -.18), (.09, .025, .09), "B_Enamel__Vacuum Light" if x == 0 else "G_PlWhite", 14) for x in (-.16, 0, .16)]
    m.soft((0, .185, -.80), (.52, .15, .08), "G_Matt", .035, 3); [m.egg((s * .13, .19, -.835), (.13, .10, .04), "B_Enamel__Vacuum Light", 14) for s in (-1, 1)]; [m.wheel((s * .60, .10, .08), .10, .10, "x", "G_Tyre", "G_PlGrey", seg=18) for s in (-1, 1)]
    for s in (-1, 1): m.cyl((s * .56, .02, -.56), .05, .05, .05, "G_PlGrey", 12); [m.rod((s * .56, .03, -.56), (s * .56 + cos(a) * .28, .012, -.56 + sin(a) * .28), .012, "G_PlWhite", 5) for a in (.4, 2.5, 4.6)]
@who("moon_buggy", "Moon Buggy/Art")
def buggy(m):
    [m.rod((s * .62, .62, -1.25), (s * .62, .62, 1.2), .05, "G_Steel", 10) for s in (-1, 1)]; [m.rod((-.62, .62, z), (.62, .62, z), .045, "G_Steel") for z in (-1.2, -.4, .4, 1.15)]; m.soft((0, .70, 0), (1.30, .08, 2.3), "G_PlGrey", .03, 2); m.soft((0, .90, -.98), (1.2, .36, .5), "G_PlWhite", .08, 3); m.soft((0, .96, .95), (1.25, .46, .55), "G_Foil", .05, 3); [m.soft((s * .31, .92, .10), (.52, .16, .60), "G_LeatherBlack", .06, 3) for s in (-1, 1)]; [m.soft((s * .31, 1.24, .42), (.50, .60, .14), "G_LeatherBlack", .06, 3, (0, 10, 0)) for s in (-1, 1)]
    m.soft((0, 1.13, -.74), (.70, .26, .12), "G_PlBlack", .03, 2, (0, -20, 0)); [m.egg((x, 1.17, -.665), (.07, .07, .04), c, 10) for x, c in ((-.2, "G_GlowRed"), (0, "G_GlowGreen"), (.2, "G_GlowWarm"))]; m.rod((0, .98, -.35), (0, 1.22, -.42), .025, "G_Steel"); m.box((0, 1.24, -.42), (.26, .04, .04), "G_Matt", .012)
    for s in (-1, 1):
        for z in (-.85, .85): m.rod((s * .58, .62, z), (s * .90, .46, z), .045, "G_Steel"); m.wheel((s * .97, .46, z), .46, .30, "x", "G_Steel", "G_Gold", 8, "G_Steel", 30, .22); [m.box((s * .97, .46 + cos(a) * .455, z + sin(a) * .455), (.27, .035, .07), "G_PlGrey", .01, (0, -math.degrees(a), 0)) for a in np.linspace(0, TAU, 13)[:-1]]; m.soft((s * .97, 1.00, z), (.36, .05, .80), "G_PlOrange", .02, 2)
        m.egg((s * .40, .92, -1.24), (.24, .24, .12), "G_GlowWarm", 16); m.torus((s * .40, .92, -1.26), .13, .025, "G_Chrome", "z", 22, 6)
    m.rod((-.60, 1.1, 1.0), (-.60, 2.45, 1.0), .025, "G_Steel"); m.egg((-.60, 2.52, 1.0), (.20,) * 3, "G_GlowRed", 14); m.rod((.55, 1.1, 1.0), (.55, 1.75, 1.0), .035, "G_Steel"); n = len(m.pieces); m.lathe((0, 0, 0), [(.02, 0), (.20, .04), (.34, .14), (.35, .15), (.20, .06), (.01, .02)], "G_PlWhite", 30, cap=(False, False)); m.rod((0, .02, 0), (0, .22, 0), .015, "G_Steel"); m.move(n, (0, -45, 0), (.55, 1.78, .98))
@who("cannon_barrel", "Cannon/Barrel", flip=False, Barrel_Tube=RED)
def cannonbarrel(m):
    b = "B_Enamel__Barrel Tube"; n = len(m.pieces); m.lathe((0, 0, 0), [(.03, -.95), (.10, -.90), (.11, -.84), (.06, -.78), (.30, -.72), (.50, -.45), (.54, -.20), (.53, .3), (.50, 1.2), (.50, 2.10)], b, 44, cap=(True, False), smooth=60); m.lathe((0, 0, 0), [(.50, 2.08), (.60, 2.14), (.62, 2.24), (.60, 2.33), (.50, 2.36), (.41, 2.33), (.40, 2.1)], "G_Gold", 44, cap=(False, False)); m.lathe((0, 0, 0), [(.40, 2.30), (.39, 1.7), (.01, 1.6)], "G_Matt", 36, cap=(False, False)); [m.lathe((0, 0, 0), [(r, y), (r + .03, y + .03), (r + .03, y + .10), (r, y + .13)], "G_Gold", 44, cap=(False, False)) for y, r in ((-.25, .535), (.55, .52), (1.35, .495))]
    for p in m.pieces[n:]: v = p["v"]; p["v"] = np.column_stack([v[:, 0], -v[:, 2], v[:, 1]]); p["n"] = None
    [m.star((sin(a) * .525, cos(a) * .525, .98), .17, "G_PlYellow", "y", .03, (0, 0, -math.degrees(a))) for a in np.linspace(0, TAU, 7)[:-1]]; m.tube([(0, .44, -.42), (0, .62, -.46), (.05, .74, -.40), (.02, .82, -.34)], [.045, .03, .028, .02], "G_Rope", 8, 5); m.rod((-.66, 0, .15), (.66, 0, .15), .09, "G_Iron", 16)
@fillwith("cannon_carriage", "Cannon/Cannon Carriage", (1.6, .6, 2.4))
def carriage(m, w, h, d):
    for s in (-1, 1): m.box((s * .66, 0, 0), (.18, h, d), "G_Timber", .04); m.box((s * .66, .36, .05), (.18, .22, 1.2), "G_Timber", .04); m.box((s * .66, .52, .18), (.20, .14, .5), "G_Iron", .02); [m.egg((s * .76, y, z), (.05, .11, .11), "G_Iron", 10) for y in (-.15, .15) for z in (-1.0, -.4, .3, .95)]
    [m.box((0, -.12, z), (1.2, .20, .26), "G_TimberDark", .03) for z in (-.85, 0, .85)]; m.box((0, .02, 0), (1.18, .08, 2.2), "G_Timber", .02)
@fillwith("cannon_wheel", "Cannon/Cannon Wheel", (1.1, .16, 1.1))
def cwheel(m, w, h, d): m.wheel((0, 0, 0), .55, .16, "y", "G_Iron", "G_TimberDark", 8, "G_Timber", 34, .14); m.cyl((0, -.13, 0), .13, .13, .26, "G_Iron", 18, .03)
@fillwith("cannon_step", "Cannon/Cannon Step", (1.2, .3, .8))
def cstep(m, w, h, d): planks(m, w, h, d, mat="G_Timber", rope=False)

# ---------------------------------------------------------------- the circus
CL = dict(Shirt=BLUE, Face=(.98, .80, .66), Party_Hat=YEL)
def spectator(hair):
    def f(m):
        sk = "B_Soft__Face"; m.moulded([((0, .36, .02), (.66, .74, .56)), ((0, .62, .02), (.56, .34, .44)), ((-.36, .60, -.04), (.22, .34, .24), (0, 0, -30)), ((.36, .60, -.04), (.22, .34, .24), (0, 0, 30))], "B_Knit__Shirt", .035, 420, 4); m.torus((0, .77, 0), .15, .04, "B_Knit__Shirt", "y", 18, 6); m.egg((0, 1.02, 0), (.54, .56, .52), sk, 22); m.egg((0, .99, -.265), (.07, .07, .07), sk, 10); [m.egg((s * .27, 1.01, .01), (.08, .13, .10), sk, 10) for s in (-1, 1)]; [m.moulded([((s * .46, .79, -.14), (.17, .19, .15)), ((s * .43, .87, -.15), (.05, .13, .06)), ((s * .48, .88, -.15), (.05, .13, .06)), ((s * .53, .86, -.15), (.05, .11, .06))], sk, .02, 160, 3) for s in (-1, 1)]
        m.eyes((0, 1.07, -.235), .20, .034, (0, 0, -1)); m.tube([(-.10, .93, -.235), (0, .885, -.255), (.10, .93, -.235)], .014, "G_LeatherRed", 6, 4); h = "G_Fur" + ("Dark", "Orange", "Golden", "Black")[hair]
        m.moulded([((0, 1.13, .07), (.57, .42, .48)), ((0, 1.24, -.10), (.44, .16, .30))] + ([[((s * .30, .98, .06), (.16, .5, .20)) for s in (-1, 1)], [((s * .36, 1.12, .06), (.24, .26, .24)) for s in (-1, 1)], [((0, .95, .22), (.44, .55, .20))], [((x, 1.28, z), (.2, .2, .2)) for x, z in ((-.15, 0), (.15, 0), (0, .15))]][hair]), h, .03, 460, 4)
        m.lathe((0, 1.25, 0), [(.17, 0), (.002, .38)], "B_Paper__Party Hat", 20, cap=(True, False), smooth=60); m.torus((0, 1.26, 0), .168, .014, "G_PlWhite", "y", 20, 5); m.egg((0, 1.63, 0), (.09,) * 3, "G_ClWhite", 10); [m.egg((cos(a) * (.17 * (1 - t) + .004), 1.25 + .38 * t, sin(a) * (.17 * (1 - t) + .004)), (.035,) * 3, "G_PlWhite", 6) for t, a in ((.2, .4), (.25, 2.6), (.3, 4.6), (.5, 1.5), (.55, 3.6), (.6, 5.6))]
    return f
for i in range(4): who("spectator_%d" % i, None, flip=False, **CL)(spectator(i))
LINES.append("whole|Crowd/Spectator|spectator_0,spectator_1,spectator_2,spectator_3")
@who("clown", "Grumpy Clown/Art", "group", Body=BLUE)
def clown(m):
    m.rod((0, .42, 0), (0, 1.02, 0), .035, "G_Chrome", 10); [m.rod((s * .13, .42, 0), (s * .13, .86, 0), .028, "G_Chrome", 8) for s in (-1, 1)]; m.rod((-.13, .86, 0), (.13, .86, 0), .035, "G_Chrome", 8); m.rod((-.24, .42, 0), (.24, .42, 0), .025, "G_Chrome", 8); m.soft((0, 1.05, .02), (.26, .11, .42), "G_LeatherBlack", .05, 3)
    b = "B_Cloth__Body"; m.moulded([((0, 1.38, 0), (.80, .74, .70)), ((0, 1.62, 0), (.62, .46, .52)), ((-.17, 1.02, -.06), (.36, .40, .42)), ((.17, 1.02, -.06), (.36, .40, .42))], b, .035, 1000, 4)
    for s in (-1, 1):
        m.tube([(s * .18, 1.0, -.10), (s * .24, .86, -.26), (s * .20, .62, -.16)], [.14, .125, .11], b, 14, 4); m.torus((s * .20, .625, -.16), .105, .035, "G_PlYellow", "y", 20, 7); m.moulded([((s * .22, .50, -.18), (.20, .18, .26)), ((s * .24, .47, -.36), (.27, .20, .34))], "G_PlRed", .02, 300, 4); m.soft((s * .23, .385, -.28), (.27, .05, .56), "G_PlYellow", .02, 2); m.box((s * .24, .37, -.12), (.26, .05, .12), "G_Matt", .01)
        m.tube([(s * .30, 1.70, -.02), (s * .52, 1.52, -.16), (s * .52, 1.62, -.44)], [.125, .115, .10], b, 14, 4); m.torus((s * .52, 1.63, -.46), .095, .032, "G_PlYellow", "z", 18, 7); m.moulded([((s * .52, 1.67, -.56), (.19, .19, .20))] + [((s * .52 + dx, 1.77, -.58), (.065, .15, .07)) for dx in (-.06, 0, .06)] + [((s * .52 - s * .11, 1.70, -.56), (.13, .07, .07))], "G_ClWhite", .016, 300, 3)
        for i in range(9): y = R(-.75, .75); a = i * 2.4; m.egg((s * .33 + cos(a) * .10, 2.20 + y * .17, .05 + sin(a) * .11), (.19,) * 3, "G_FurOrange", 12)
        m.box((s * .135, 2.375, -.265), (.17, .045, .05), "G_Matt", .015, (0, 0, s * 20))
    m.torus((0, 1.80, 0), .26, .06, "G_ClWhite", "y", 30, 7); [m.sheet((cos(a) * .18, 1.80 + .03 * (i % 2), sin(a) * .18), (cos(a), .12 * (-1) ** i, sin(a)), (0, 1, 0), .24, .15, "G_ClWhite" if i % 2 else "G_ClYellow", .2, .5, lambda t: .65 + .35 * t, 4, 4) for i, a in enumerate(np.linspace(0, TAU, 19)[:-1])]
    m.moulded([((0, 2.12, 0), (.60, .62, .58)), ((-.13, 2.02, -.17), (.24, .22, .22)), ((.13, 2.02, -.17), (.24, .22, .22))], "G_GlazeSkin", .03, 900, 5); [m.egg((s * .135, 2.25, -.232), (.17, .24, .07), "G_PlWhite", 16) for s in (-1, 1)]; m.eyes((0, 2.24, -.262), .27, .052, (0, 0, -1)); m.egg((0, 2.10, -.345), (.20,) * 3, "G_GlazeRed", 20); m.egg((0, 1.945, -.225), (.36, .17, .12), "G_PlWhite", 18); m.tube([(-.13, 1.905, -.275), (0, 1.955, -.29), (.13, 1.905, -.275)], [.018, .034, .018], "G_GlazeRed", 9, 5); [m.egg((s * .205, 2.09, -.235), (.09, .08, .04), "G_IcingPink", 12, (s * 32, 0, 0)) for s in (-1, 1)]
    for i in range(3): m.egg((0, 1.24 + i * .17, -.375 + .018 * i + (.02 if i == 2 else 0)), (.12, .12, .10), ("G_PlYellow", "G_PlRed", "G_PlYellow")[i], 14)
    n = len(m.pieces); m.lathe((0, 0, 0), [(.27, 0), (.275, .018), (.17, .03), (.16, .06), (.175, .24), (.165, .255), (.01, .26)], "G_ClPurple", 32, cap=(True, False), smooth=60); m.lathe((0, 0, 0), [(.168, .04), (.170, .095)], "G_ClYellow", 32, cap=(False, False)); m.tube([(.1, .1, -.14), (.12, .30, -.17)], .008, "G_Stalk", 5, 1); head(m, (.12, .31, -.17), (.1, .3, -1), .075, "G_PetalWhite", ((8, 1, .2),)); m.move(n, (0, 0, -9), (.05, 2.39, .02))
@who("unicycle_wheel", "Art/Wheel", flip=False)
def uniwheel(m): m.wheel((0, 0, 0), .42, .10, "x", "G_Tyre", "G_Chrome", 14, "G_Chrome", 34, .16); m.cyl; [m.egg((s * .05, 0, 0), (.06, .12, .12), "G_PlYellow", 12) for s in (-1, 1)]; [m.soft((0.0 + s * .03, cos(a) * .24, sin(a) * .24), (.015, .10, .10), "G_PlRed", .006, 1, (0, 45, 0)) for a in np.linspace(0, TAU, 4)[:-1] for s in (-1, 1)]
@fillwith("juggling_ball", "Juggling Balls/Juggling Ball", (.24, .24, .24), Self=RED)
def jball(m, w, h, d):
    for g in range(6): m.lathe; P = np.array([(.12 * sin(a) * cos(b), .12 * cos(a), .12 * sin(a) * sin(b)) for a in np.linspace(0, pi, 11) for b in np.linspace(g / 6 * TAU, (g + 1) / 6 * TAU, 4)]); F_ = [[j * 4 + i, j * 4 + i + 1, (j + 1) * 4 + i + 1, (j + 1) * 4 + i] for j in range(10) for i in range(3)]; m.add(P, F_, [np.array([(P[q][0] * 2, P[q][1] * 2) for q in f]) for f in F_], "B_Leather" if g % 2 else "G_ClWhite", 180, False, normals=P / .12)
    fix(m, (0, 0, 0))
@who("runaway_ball", "Art/Rolling", flip=False, Big_Ball=RED)
def bigrollball(m):
    r = .95
    for g in range(8): P = np.array([(r * sin(a) * cos(b), r * cos(a), r * sin(a) * sin(b)) for a in np.linspace(.0, pi, 21) for b in np.linspace(g / 8 * TAU, (g + 1) / 8 * TAU, 6)]); F_ = [[j * 6 + i, j * 6 + i + 1, (j + 1) * 6 + i + 1, (j + 1) * 6 + i] for j in range(20) for i in range(5)]; m.add(P, F_, [np.array([(P[q][0] + P[q][2], P[q][1]) for q in f]) for f in F_], "B_Enamel__Big Ball" if g % 2 else "G_PlWhite", 180, False, normals=P / r)
    fix(m, (0, 0, 0)); [m.lathe((0, 0, 0), [(.30, e * .902), (.26, e * .93), (.01, e * .965)], "G_PlYellow", 28, cap=(False, False), smooth=180) for e in (-1, 1)]; fix(m, (0, 0, 0), 8); n = len(m.pieces); m.torus((0, 0, 0), .945, .03, "G_PlYellow", "y", 56, 8)
    for i in range(8): a = (i + .5) / 8 * TAU; n = len(m.pieces); m.star((0, 0, -.955), .17, "G_PlYellow" if i % 2 == 0 else "G_PlBlue", "z", .03); m.move(n, (0, 32, 0)); m.move(n, (math.degrees(a), 0, 0))

# ---------------------------------------------------------------- pirates
@who("skeleton_pirate", "Skeleton Pirate/Art")
def skpirate(m):
    skel(m); tricorn(m, (0, 2.10, .02), .66); badge(m, (0, 2.27, -.225), .17); m.lathe((0, .96, 0), [(.19, 0), (.20, .07), (.17, .15)], "G_ClRed", 26, lambda a, y: 1 + .03 * sin(a * 9), cap=(False, False)); m.sheet((.17, 1.03, -.08), (.35, -1, -.15), (0, 0, -1), .42, .13, "G_ClRed", .1, .3); [(m.lathe((s * .15, .0, 0), [(.10, 0), (.10, .06), (.085, .16), (.105, .40), (.12, .46), (.10, .46)], "G_LeatherBrown", 18), m.soft((s * .15, .07, -.13), (.18, .14, .28), "G_LeatherBrown", .06, 3)) for s in (-1, 1)]
    m.lathe((0, 1.52, .0), [(.17, 0), (.20, .05), (.13, .13)], "G_ClBlue", 24, lambda a, y: 1 + .05 * sin(a * 7), cap=(False, False)); n = len(m.pieces); m.rod((0, -.10, 0), (0, .06, 0), .028, "G_LeatherBlack", 10); m.tube([(0, .07, .10), (0, .05, -.10), (0, -.10, -.09)], .015, "G_Gold", 7, 5); m.egg((0, .075, 0), (.10, .035, .24), "G_Gold", 14); m.plate([(-.035, .08), (.045, .08), (.05, .50), (.0, .80), (-.09, .98), (-.045, .72), (-.035, .45)], "G_Steel", .022, axis="x", bevel=.15); m.move(n, (0, -38, 0), (.42, .84, -.19)); m.move(0, k=.735)
    v = m.pieces[-1]["v"]

# ---------------------------------------------------------------- toys, sweets and home
@who("balloon", "Balloon/Balloon Art", flip=False, Balloon=RED)
def balloonart(m):
    b = "B_Rubber__Balloon"; C = curve([(.02, .06, 0), (.16, .16, 0), (.42, .45, 0), (.57, .80, 0), (.52, 1.16, 0), (.30, 1.38, 0), (.01, 1.44, 0)], 5); m.lathe((0, 0, 0), [tuple(q[:2]) for q in C], b, 36, cap=(False, False), smooth=180); m.lathe((0, -.05, 0), [(.10, 0), (.085, .02), (.03, .07), (.05, .12)], b, 16, lambda a, y: 1 + .10 * sin(a * 5) * (y < .04), cap=(True, False)); m.torus((0, .02, 0), .035, .014, b, "y", 14, 6); m.egg((-.30, 1.10, -.36), (.10, .26, .10), "G_EyeWhite", 12, (40, 0, 20)); m.tube([(sin(t * 5) * .05 * t, -.03 - 1.35 * t, cos(t * 4) * .04 * t) for t in np.linspace(0, 1, 9)], .010, "G_ClWhite", 5, 3)
@who("bubble_wand", "Bubble Wand/Wand Ring", flip=False)
def wand(m):
    n = 48
    [m.torus((0, 0, z), .50, .045, "G_IcingPink", "z", 44, 9) for z in (-.045, .045)]; [m.box((cos(a) * .50, sin(a) * .50, 0), (.13, .035, .15), "G_IcingPink", .012, (0, 0, math.degrees(a))) for a in np.linspace(0, TAU, 25)[:-1]]; m.lathe((0, -1.75, 0), [(.05, 0), (.085, .05), (.075, .2), (.085, .35), (.07, .5), (.085, .65), (.065, .8), (.05, 1.22)], "G_PlPurple", 18); m.star((0, -.62, -.06), .13, "G_PlYellow", "z", .05); m.star((0, -.62, .06), .13, "G_PlYellow", "z", .05); m.egg((0, -1.76, 0), (.20, .16, .20), "G_PlYellow", 14)
def bwing(s):
    def f(m):
        for pts, k in (([(0, .02), (.10, .15), (.26, .23), (.35, .20), (.34, .09), (.22, .0), (.05, -.02)], 0), ([(0, -.02), (.14, -.03), (.23, -.10), (.22, -.20), (.14, -.24), (.06, -.16)], 1)):
            C = [tuple(q[:2]) for q in curve([(x, y, 0) for x, y in pts] + [(pts[0][0], pts[0][1], 0)], 3)][:-1]; mid = np.mean(C, 0); m.plate([(x * s, z) for x, z in C], "G_Matt", .008, axis="y"); m.plate([((mid[0] + (x - mid[0]) * .80) * s, mid[1] + (z - mid[1]) * .78) for x, z in C], "B_Petal__Wing", .014, axis="y"); [m.egg((s * (mid[0] + dx), 0, mid[1] + dz), (.035, .020, .035), "G_PlWhite", 8) for dx, dz in ((.07, .05), (.09, 0), (.02, .01))[:3 - k]]
    return f
who("butterfly_l", "Butterfly/Left Wing", flip=False, Wing=BLUE)(bwing(-1)); who("butterfly_r", "Butterfly/Right Wing", flip=False, Wing=BLUE)(bwing(1))
@fillwith("butterfly_body", "Butterfly/Butterfly Body", (.06, .06, .3))
def bbody(m, w, h, d): m.egg((0, 0, -.05), (.045, .045, .20), "G_FurDark", 10); m.egg((0, 0, .05), (.06, .06, .10), "G_FurDark", 10); m.egg((0, .01, .12), (.055, .055, .055), "G_FurBlack", 10); [m.tube([(s * .012, .03, .135), (s * .04, .07, .19), (s * .06, .07, .22)], .004, "G_Matt", 4, 3) for s in (-1, 1)]
def sweet(gold):
    def f(m):
        C = curve([(.03, -.215, 0), (.10, -.19, 0), (.158, -.10, 0), (.172, 0, 0), (.158, .10, 0), (.10, .19, 0), (.03, .215, 0)], 4); sg = 40; ring = [[(q[1], cos(a + j * .075) * q[0], sin(a + j * .075) * q[0]) for a in np.linspace(0, TAU, sg, endpoint=False)] for j, q in enumerate(C)]; V = np.array([p for r in ring for p in r]); n = len(C)
        for mt, pick in (("B_Enamel__Sweet", 0), ("B_Enamel__Wrapper", 1)): F_ = [[i * sg + k, i * sg + (k + 1) % sg, (i + 1) * sg + (k + 1) % sg, (i + 1) * sg + k] for i in range(n - 1) for k in range(sg) if (k // 4) % 2 == pick]; m.add(V, F_, [np.array([(V[q][0] * 2, (q % sg) / sg) for q in f]) for f in F_], mt, 180, False, normals=V / np.linalg.norm(V * V3(.7, 1, 1), axis=1, keepdims=True))
        fix(m, (0, 0, 0))
        for s in (-1, 1):
            rings = [[(s * x, cos(a) * r * (1 + w * cos(a * 9)), sin(a) * r * (1 + w * cos(a * 9))) for a in np.linspace(0, TAU, 36, endpoint=False)] for x, r, w in ((.195, .055, .0), (.225, .040, .12), (.27, .09, .20), (.335, .155, .24))]; m.loft(rings, "B_Enamel__Wrapper", cap=(False, False), repeat=1, smooth=50); m.loft([[(x - s * .006, y * .97, z * .97) for x, y, z in g] for g in rings[::-1]], "B_Enamel__Sweet", cap=(False, False), repeat=1, smooth=50); m.torus((s * .225, 0, 0), .042, .012, "B_Enamel__Sweet" if not gold else "G_GlazeRed", "x", 18, 6)
        if gold: [m.star((0, 0, s * .172), .075, "B_Enamel__Wrapper", "z", .025) for s in (-1, 1)]
    return f
who("sweet_wrapped", "Wrapped Candy/Art", flip=False, Sweet=(1, .42, .70), Wrapper=(1, .68, .83))(sweet(False)); who("sweet_golden", "Golden Candy/Art", flip=False, Sweet=(1, .80, .20), Wrapper=(1, .9, .6))(sweet(True))
@who("sweet_lollipop", "Lollipop Candy/Art", flip=False, Sweet=(.30, .85, 1), Swirl=(.6, .92, 1))
def lolly2(m):
    m.rod((0, -.52, 0), (0, 0, 0), .028, "G_PlWhite", 12); n = len(m.pieces)
    for mt, off in (("B_Enamel__Sweet", 0), ("B_Enamel__Swirl", pi)): m.tube([(cos(t + off) * (.012 + t * .0205), .2 + sin(t + off) * (.012 + t * .0205), 0) for t in np.linspace(.3, 4.2 * pi, 64)], list(np.linspace(.026, .036, 64)), mt, 8, 1)
    q = len(m.pieces); m.lathe((0, 0, 0), [(.26, -.022), (.275, 0), (.26, .022)], "B_Enamel__Sweet", 36); m.lay(q, "z", (0, .2, 0)); fix(m, (0, .2, 0), q); m.bow((0, -.10, .035), .26, "B_Cloth__Swirl", (0, 0, 1))
@fillwith("nest", "Nest/Nest", (2.6, .6, 2.6), ("Nest/Twigs", "Nest/Egg"), Egg=(.55, .82, .88))
def nest(m, w, h, d):
    m.lathe((0, 0, 0), [(.80, -.30), (1.12, -.16), (1.26, .06), (1.28, .22), (1.18, .34), (1.05, .30), (.98, .24)], "G_Wicker", 44, lambda a, y: 1 + .03 * sin(a * 11) + .02 * sin(a * 7 + y * 9), cap=(True, False), smooth=60, tint=.62); m.lathe((0, 0, 0), [(1.02, .27), (.80, .285), (.01, .285)], "G_Wicker", 40, cap=(False, False), smooth=60, tint=.85)
    for i in range(190):
        a, t = i * 2.39996, R(-1.15, 1.35); r = 1.20 + .17 * cos(t); y = .13 + .20 * sin(t) - max(0, -t) * .16; L = R(.35, .75); tw = R(-.28, .28); P = []
        for k in np.linspace(-.5, .5, 4): b = a + k * L; q = r * (1 + R(-.012, .012)) - (max(0, -t) * .12) + (abs(k) ** 2) * R(0, .12); P.append((cos(b) * q, y + k * tw + R(-.01, .01), sin(b) * q))
        m.tube(P, [R(.018, .032)] * 3 + [.010], "G_Bark" if i % 3 else "G_Rope" if i % 2 else "G_TimberDark", 5, 2, (True, True), repeat=1, tile=.6, wind=0)
    [m.sheet((cos(a) * r, .295, sin(a) * r), (cos(b), .22, sin(b)), (0, 1, 0), R(.2, .34), .09, c, -.6, .4, None, 4, 5) for a, r, b, c in [(i * 2.4, R(.3, 1.0), R(0, TAU), random.choice(("G_FeatherWhite", "G_FeatherGrey", "G_LeafBig", "G_Wicker"))) for i in range(16)]]
    for (x, z), t in (((.60, .50), 14), ((.30, .80), -20)): m.egg((x, .41, z), (.24, .31, .24), "B_Glaze__Egg", 24, (0, t, t)); [m.egg((x + cos(b) * .117 * math.sqrt(1 - v * v), .41 + v * .14, z + sin(b) * .117 * math.sqrt(1 - v * v)), (.024, .022, .024), "G_GlazeBrown", 6) for b, v in ((j * 2.4, -.7 + j * .115) for j in range(13))]
@fillwith("sparkle", "Sparkles/Sparkle", (1, 1, 1), Self=(1, .8, .2))
def sparkle(m, w, h, d): n = len(m.pieces); [m.lathe((0, 0, 0), [(.001, -.75), (.12, -.10), (.16, 0), (.12, .10), (.001, .75)], "B_Enamel", 4, cap=(False, False), smooth=5) if a == 0 else None for a in (0,)]; q = len(m.pieces); m.lathe((0, 0, 0), [(.001, -.75), (.12, -.10), (.16, 0), (.12, .10), (.001, .75)], "B_Enamel", 4, cap=(False, False), smooth=5); m.move(q, (0, 90, 0)); q = len(m.pieces); m.lathe((0, 0, 0), [(.001, -.75), (.12, -.10), (.16, 0), (.12, .10), (.001, .75)], "B_Enamel", 4, cap=(False, False), smooth=5); m.move(q, (0, 0, 90))
