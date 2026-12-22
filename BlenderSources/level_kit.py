"""
Building blocks for the other fifteen levels and the hub, on top of garden_kit.py: padded and upholstered things,
turned and panelled furniture, wheels, printed labels, stars, flames, and soft animals. Same rules as the garden:
Unity coordinates, metres, textures the right size, soft shadows in the creases.

"B_" materials take the colour of the shape they're put on in the game; "G_" ones have their own.
"""
from garden_kit import *
HERE = os.path.dirname(os.path.abspath(__file__))
PICS = {l.split("|")[0]: [int(x) for x in l.split("|")[1:]] for l in open(os.path.join(HERE, "pictures.txt")).read().split()}
BOOKS = ["G_BookRed", "G_BookBlue", "G_BookGreen", "G_BookMustard", "G_BookPlum", "G_BookCream", "G_BookTeal"]
TAU = math.tau; cos, sin, pi = math.cos, math.sin, math.pi
R = random.uniform
AX = {"x": 0, "y": 1, "z": 2}
FACE = {"-z": (0, 0, -1), "+z": (0, 0, 1), "-x": (-1, 0, 0), "+x": (1, 0, 0), "+y": (0, 1, 0), "-y": (0, -1, 0)}

class K(Model):
    # ---------- solids ----------
    def soft(self, c, s, m, r=.1, seg=3, turn=(0, 0, 0), puff=0.0, tint=1.0, n=1):
        """A box with properly rounded edges; `puff` plumps it up like a cushion (its size stays the same)."""
        h = V3(*s) / 2; r = min(r, h.min() * .98); T = np.tan(np.linspace(0, pi / 4, seg + 1)); n = max(n, 4 if puff else 1); ax0 = [np.unique(np.round(np.concatenate([-(k - r) - r * T[::-1], np.linspace(-(k - r), k - r, n + 1), k - r + r * T]), 6)) for k in h]
        P, index, F = [], {}, []; thin = int(np.argmin(h))
        def vert(p):
            q = np.clip(p, -(h - r), h - r); d = p - q; d = q + d / max(np.linalg.norm(d), 1e-9) * r
            if puff:
                o = [a for a in range(3) if a != thin]; d[thin] *= (1 - puff) + puff * (max(0, 1 - (d[o[0]] / h[o[0]]) ** 2) * max(0, 1 - (d[o[1]] / h[o[1]]) ** 2)) ** .35
            k = tuple(np.round(d, 5))
            if k not in index: index[k] = len(P); P.append(d)
            return index[k]
        for ax in range(3):
            o = [a for a in range(3) if a != ax]; A, B = ax0[o[0]], ax0[o[1]]
            for sg in (-1, 1):
                g = []
                for a in A:
                    row = []
                    for b in B: p = np.zeros(3); p[ax] = sg * h[ax]; p[o[0]] = a; p[o[1]] = b; row.append(vert(p))
                    g.append(row)
                for i in range(len(A) - 1):
                    for j in range(len(B) - 1):
                        f = [g[i][j], g[i + 1][j], g[i + 1][j + 1], g[i][j + 1]]; f = [v for q, v in enumerate(f) if v != f[q - 1]]
                        if len(set(f)) < 3: continue
                        a, b, d = P[f[0]], P[f[1]], P[f[2]]; F.append(f if np.cross(b - a, d - a) @ (a + b + d) < 0 else f[::-1])
        P = np.array(P); return self.add(P @ rot(*turn).T + V3(*c), F, self.box_uv(P, F, m, s), m, 70, tint=tint)

    def cyl(self, c, r1, r2, h, m, seg=20, bevel=.02, top=None, tint=1.0, cap=(True, True), smooth=40, repeat=None):
        """Upright round thing standing on `c`: bottom radius, top radius, height."""
        b = min(bevel, h * .3, max(r1, r2) * .4); q = b * .55
        pr = [(max(r1 - b, 1e-4), 0), (max(r1 - b * .3, 1e-4), b * .3), (r1, b), (r2, h - b), (max(r2 - b * .3, 1e-4), h - b * .3), (max(r2 - b, 1e-4), h)] if b > .003 else [(r1, 0), (r2, h)]
        p = self.lathe(c, pr, m, seg, cap=(cap[0], cap[1] and top is None), smooth=smooth, tint=tint, repeat=repeat)
        if top: self.disc((c[0], c[1] + h, c[2]), max(r2 - b, .001), top, seg)
        return p
    def disc(self, c, r, m, seg=24, up=1, radial=False):
        """A flat round top (or underside). `radial`: the picture runs from the middle outwards."""
        if radial:
            return self.lathe(c, [(r, 0), (r * .5, 0), (r * .01, 0)], m, seg, cap=(False, False), radial=True, repeat=1)
        P = [V3(c[0] + cos(i / seg * TAU) * r, c[1], c[2] + sin(i / seg * TAU) * r) for i in range(seg)]; t = TILE.get(m, 1); s = 2.1 * r if m == "G_Rings" else t
        return self.add(P, [list(range(seg))], [np.array([((p[0] - c[0]) / s + .5, (p[2] - c[2]) / s + .5) for p in P])], m, 30, False, normals=np.tile((0., up, 0.), (seg, 1)))
    def rod(self, a, b, r, m, seg=8, r2=None): return self.tube([a, b], [r, r2 if r2 is not None else r], m, seg, 1)
    def bar(self, ax, a, b, r, m, c=(0, 0, 0), seg=16, bevel=.02, r2=None, sy=1.0):
        """A round bar along axis x/y/z from a to b through c."""
        n = len(self.pieces); self.cyl((0, 0, 0), r, r2 if r2 is not None else r, abs(b - a), m, seg, bevel); i = AX[ax]
        for p in self.pieces[n:]:
            v = p["v"].copy(); w = np.zeros_like(v); o = [k for k in range(3) if k != i]; w[:, i] = a + v[:, 1] * (1 if b > a else -1); w[:, o[0]] = v[:, 0]; w[:, o[1]] = v[:, 2]; p["v"] = w + V3(*c)
            if p["n"] is not None: q = p["n"]; z = np.zeros_like(q); z[:, i] = q[:, 1] * (1 if b > a else -1); p["n"] = z
    def torus(self, c, R_, r, m, axis="y", seg=28, sides=8): return self.ring(c, R_, r, m, axis, seg, sides)
    def lathe(self, c, profile, m, seg=32, *a, **k):
        r = max(p[0] for p in profile); sharp = k.get("smooth", 50) < 10
        return Model.lathe(self, c, profile, m, seg if sharp else max(seg, 28 if r > .3 else 22 if r > .12 else 0), *a, **k)
    def egg(self, c, s, m, seg=20, turn=(0, 0, 0), uv=None): return self.ball(c, s, m, max(seg, 30 if max(s) > .9 else 24 if max(s) > .5 else 14 if max(s) > .15 else 0), turn, uvtile=uv)
    def globe(self, c, s, m, seg=48):
        """A ball wearing one picture all the way round."""
        n, k = seg, seg // 2; P, T = [], []
        for j in range(k + 1):
            for i in range(n + 1): a, b = j / k * pi, i / n * TAU; P.append((sin(a) * cos(b), -cos(a), sin(a) * sin(b))); T.append((i / n, j / k))
        P, T = np.array(P), np.array(T); F = [[j * (n + 1) + i, (j + 1) * (n + 1) + i, (j + 1) * (n + 1) + i + 1, j * (n + 1) + i + 1] for j in range(k) for i in range(n)]
        return self.add(P * V3(*s) / 2 + V3(*c), F, [T[f] for f in F], m, 180, False, normals=P)
    def ringcap(self, c, r, wob=None, m="G_Rings", n=34, up=1):
        """The cut end of a log: the year rings, centred."""
        A = [i / n * TAU for i in range(n)]; P = np.array([(0, 0, 0)] + [(cos(a) * r * (wob(a, 0) if wob else 1), 0, sin(a) * r * (wob(a, 0) if wob else 1)) for a in A]); T = np.array([(.5, .5)] + [(.5 + .44 * cos(a), .5 + .44 * sin(a)) for a in A])
        F = [[0, 1 + (i + 1) % n, 1 + i][::up] for i in range(n)]; return self.add(P + V3(*c), F, [T[f] for f in F], m, 30, False, normals=np.tile((0., float(up), 0.), (n + 1, 1)))
    def dome(self, c, r, h, m, seg=24, rows=6, tint=1.0): return self.lathe(c, [(max(r * cos(k / rows * pi / 2), .001), h * sin(k / rows * pi / 2)) for k in range(rows + 1)], m, seg, cap=(False, False), smooth=180, tint=tint)

    def plate(self, pts, m, thick=.05, c=(0, 0, 0), axis="z", turn=(0, 0, 0), bevel=0.0):
        """A flat shape cut out of a sheet. Points are (across, up) for z, (z, y) for x, (x, z) for y."""
        n = len(pts); Q = np.array(pts, float); mid = Q.mean(0); inn = mid + (Q - mid) * (1 - bevel) if bevel else Q
        layers = [(-.5, inn), (-.5 + (.25 if bevel else 0), Q), (.5 - (.25 if bevel else 0), Q), (.5, inn)] if bevel else [(-.5, Q), (.5, Q)]
        def at(p, t): return {"z": (p[0], p[1], t), "x": (t, p[1], p[0]), "y": (p[0], t, p[1])}[axis]
        V = [at(p, t * thick) for t, q in layers for p in q]; L = len(layers); F = [list(range(n)), [(L - 1) * n + i for i in range(n)]] + [[l * n + i, l * n + (i + 1) % n, (l + 1) * n + (i + 1) % n, (l + 1) * n + i] for l in range(L - 1) for i in range(n)]
        area = sum(Q[i][0] * Q[(i + 1) % n][1] - Q[(i + 1) % n][0] * Q[i][1] for i in range(n)); flip = (area > 0) != (axis != "z")
        F = [F[0][::-1] if flip else F[0], F[1] if flip else F[1][::-1]] + [f if flip else f[::-1] for f in F[2:]]
        V = np.array(V); return self.add(V @ rot(*turn).T + V3(*c), F, self.box_uv(V, F, m), m, 30)
    def star(self, c, r, m, axis="z", thick=.05, turn=(0, 0, 0), points=5, inner=.45):
        return self.plate([(cos(pi / 2 + k * pi / points) * (r if k % 2 == 0 else r * inner), sin(pi / 2 + k * pi / points) * (r if k % 2 == 0 else r * inner)) for k in range(points * 2)], m, thick, c, axis, turn, .18)

    def pic(self, name, c, w, h, face="-z", m="G_Pictures", up=None, turn=None, cut=(0, 0, 1, 1)):
        """A printed picture, seen the right way round from the side it faces."""
        n = V3(*FACE[face]) if isinstance(face, str) else V3(*face) / np.linalg.norm(face); u = V3(*(up or ((0, 0, 1) if abs(n[1]) > .9 else (0, 1, 0)))); r = np.cross(n, u); r /= np.linalg.norm(r); u = np.cross(r, n)
        x, y, cw, ch = PICS[name]; e = .004; U0, U1 = (x + cw * cut[0]) / 8 + e, (x + cw * cut[2]) / 8 - e; V1, V0 = 1 - (y + ch * cut[1]) / 8 - e, 1 - (y + ch * cut[3]) / 8 + e; c = V3(*c)
        P = [c + r * a * w / 2 + u * b * h / 2 for b in (-1, 1) for a in (-1, 1)]; T = [(U0, V0), (U1, V0), (U0, V1), (U1, V1)]
        return self.add(P, [[0, 1, 3, 2]], [np.array([T[i] for i in (0, 1, 3, 2)])], m, 30, False, normals=np.tile(n, (4, 1)), ao=False)
    def screen(self, name, c, w, h, face="-z"): return self.pic(name, c, w, h, face, "G_Screen")
    def round_pic(self, name, c, r, axis="z", sg=-1, seg=28, m="G_Pictures"):
        n = np.zeros(3); n[AX[axis]] = sg; u = V3(0, 1, 0) if axis != "y" else V3(0, 0, 1); rt = np.cross(n, u); x, y, w, h = PICS[name]; P, T = [], []
        for i in range(seg): a = i / seg * TAU; P.append(V3(*c) + rt * cos(a) * r + u * sin(a) * r); T.append(((x + w * (.5 + cos(a) * .48)) / 8, 1 - (y + h * (.5 - sin(a) * .48)) / 8))
        return self.add(P, [list(range(seg))], [np.array(T)], m, 30, False, normals=np.tile(n, (seg, 1)), ao=False)

    # ---------- details ----------
    def seam(self, c, s, m, r=.02, y=None, inset=.0, corner=None):
        """Piping: a thin cord round the outside of a box shape at one height."""
        x, z = s[0] / 2 - inset, s[2] / 2 - inset; q = min(corner if corner is not None else min(s) * .3, x * .95, z * .95); P = []
        for (sx, sz, a0) in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
            for k in range(4): a = math.radians(a0 + k * 30); P.append((c[0] + sx * (x - q) + cos(a) * q, c[1] + (y or 0), c[2] + sz * (z - q) + sin(a) * q))
        self.loop(P, r, m)
    def loop(self, P, r, m, sides=6):
        """A closed cord through the points."""
        P = np.array(P, float); n = len(P); rings = []
        for i in range(n + 1):
            p = P[i % n]; d = P[(i + 1) % n] - P[(i - 1) % n]; a, b = frame(d); rings.append([p + (a * cos(g) + b * sin(g)) * r for g in np.linspace(0, TAU, sides, endpoint=False)])
        return self.loft(rings, m, cap=(False, False), repeat=1)
    def screws(self, pts, m="G_Steel", r=.035, axis="y"):
        for p in pts: self.egg(p, tuple(r * (1.0 if AX[axis] == i else 2.0) for i in range(3)), m, 8)
    def knob(self, c, r, m="G_Brass", d=(0, 0, -1)):
        d = V3(*d); c = V3(*c); self.rod(c, c + d * r * .8, r * .4, m, 8); self.egg(c + d * r * 1.3, (r * 2, r * 2, r * 2), m, 12)
    def handle(self, c, w, m="G_Brass", d=(0, 0, -1), along=(1, 0, 0), r=.03, out=.12):
        c, d, a = V3(*c), V3(*d), V3(*along); self.tube([c - a * w / 2, c - a * w / 2 + d * out, c - a * w * .38 + d * out * 1.1, c + a * w * .38 + d * out * 1.1, c + a * w / 2 + d * out, c + a * w / 2], [r] * 6, m, 7, 2)
    def wheel(self, c, r, w, axis="x", tyre="G_Tyre", hub="G_Chrome", spokes=0, spoke="G_PlRed", seg=28, fat=.34):
        """A tyre with tread, a rim and a hub (or spokes)."""
        n = len(self.pieces); h = w / 2; q = r * (1 - fat)
        self.lathe((0, 0, 0), [(q, -h * .8), (r * .86, -h), (r * .97, -h * .78), (r, -h * .35), (r, h * .35), (r * .97, h * .78), (r * .86, h), (q, h * .8)], tyre, seg, cap=(False, False), smooth=50, repeat=3)
        self.lathe((0, 0, 0), [(q * 1.02, -h * .86), (q * .94, -h * .86), (q * .88, -h * .45), (q * .88, h * .45), (q * .94, h * .86), (q * 1.02, h * .86)], hub, seg, cap=(False, False))
        if spokes:
            for i in range(spokes): a = i / spokes * TAU; self.rod((0, 0, 0), (cos(a) * q * .92, 0, sin(a) * q * .92), max(r * .035, .012), spoke, 6)
            self.cyl((0, -h * .9, 0), r * .16, r * .16, w * .9, hub, 14, .01)
        else:
            for e in (-1, 1): self.lathe((0, 0, 0), [(q * .9, e * h * .35), (q * .55, e * h * .55), (q * .30, e * h * .9), (q * .06, e * h * .95)], hub, seg, cap=(False, False), smooth=60)
        self.lay(n, axis, c)
    def lay(self, n, axis, c=(0, 0, 0)):
        """Turn everything made since piece n from upright onto another axis, then move it."""
        for p in self.pieces[n:]:
            v = p["v"]; p["v"] = (v[:, [1, 0, 2]] if axis == "x" else v[:, [0, 2, 1]] if axis == "z" else v) + V3(*c)
            if p["n"] is not None: q = p["n"]; p["n"] = q[:, [1, 0, 2]] if axis == "x" else q[:, [0, 2, 1]] if axis == "z" else q
    def move(self, n, turn=(0, 0, 0), c=(0, 0, 0), k=(1, 1, 1)):
        M = rot(*turn); k = V3(*(k if np.ndim(k) else (k, k, k)))
        for p in self.pieces[n:]:
            p["v"] = (p["v"] * k) @ M.T + V3(*c)
            if p["n"] is not None: q = (p["n"] / k) @ M.T; p["n"] = q / np.linalg.norm(q, axis=1, keepdims=True)
    def mirror(self, n):
        """The same pieces again on the other side (x -> -x)."""
        for p in list(self.pieces[n:]):
            q = dict(p); q["v"] = p["v"] * V3(-1, 1, 1); q["f"] = [f[::-1] for f in p["f"]]; q["uv"] = [u[::-1] for u in p["uv"]]; q["w"], q["t"] = p["w"].copy(), p["t"].copy(); q["n"] = None if p["n"] is None else p["n"] * V3(-1, 1, 1); self.pieces.append(q)
    def flame(self, c, h, m="G_GlowFlame"): self.lathe(c, [(.001, 0), (h * .16, h * .10), (h * .22, h * .28), (h * .15, h * .55), (h * .06, h * .82), (.001, h)], m, 10, cap=(False, False), smooth=180); self.lathe((c[0], c[1] + .01, c[2]), [(.001, 0), (h * .10, h * .1), (h * .12, h * .25), (h * .04, h * .5), (.001, h * .6)], "G_GlowWarm", 8, cap=(False, False), smooth=180)
    def candle(self, c, r, h, flame=True):
        x, y, z = c; self.lathe(c, [(r * 1.02, 0), (r, h * .3), (r * 1.03, h * .6), (r, h * .94), (r * .86, h), (r * .5, h - r * .25), (.001, h - r * .3)], "G_GlazeWhite", 14, cap=(True, False), smooth=60)
        for i in range(4): a = i * 1.9; q = R(.25, .55) * h; self.egg((x + cos(a) * r, y + h - q / 2, z + sin(a) * r), (r * .5, q, r * .5), "G_GlazeWhite", 8)
        self.rod((x, y + h - r * .3, z), (x, y + h + r * .5, z), r * .1, "G_Matt", 5)
        if flame: self.flame((x, y + h + r * .3, z), max(r * 3.2, .12))
    def eyes(self, c, gap, r, look=(0, 0, 1), white=False, m="G_Eye"):
        """A pair of shiny eyes facing `look`; c is the point between them."""
        d = V3(*look); d /= np.linalg.norm(d); s = np.cross((0, 1, 0), d); s /= np.linalg.norm(s)
        for e in (-1, 1):
            p = V3(*c) + s * e * gap / 2
            if white: self.egg(p, (r * 2, r * 2.2, r * 2), "G_EyeWhite", 14); q = p + d * r * .62; self.egg(q, (r * 1.1, r * 1.2, r * 1.1), m, 12); self.egg(q + d * r * .45 + V3(0, r * .25, 0) + s * r * .15, (r * .3,) * 3, "G_EyeWhite", 6)
            else: self.egg(p, (r * 2, r * 2.15, r * 2), m, 14); self.egg(p + d * r * .82 + V3(0, r * .42, 0) + s * r * .25, (r * .42,) * 3, "G_EyeWhite", 6)
    def bow(self, c, k, m, face=(0, 0, -1), tails=True):
        """A ribbon bow, k across."""
        n = len(self.pieces)
        for e in (-1, 1):
            pts = [(0, 0, 0), (e * .20 * k, .16 * k, -.05 * k), (e * .46 * k, .18 * k, -.02 * k), (e * .50 * k, 0, 0), (e * .44 * k, -.14 * k, .02 * k), (e * .18 * k, -.08 * k, .03 * k), (0, 0, 0)]
            P = curve(pts, 3); rings = []
            for p in P: w = .10 * k * (.55 + .8 * min(1, abs(p[0]) / (.4 * k))); rings.append([p + V3(0, 0, w), p + V3(0, .012 * k, 0), p - V3(0, 0, w), p - V3(0, .012 * k, 0)])
            self.loft(rings, m, cap=(True, True))
            if tails: self.plate([(e * .02 * k, 0), (e * .22 * k, -.44 * k), (e * .30 * k, -.36 * k), (e * .40 * k, -.40 * k), (e * .10 * k, .02 * k)], m, .02 * k, (0, -.02 * k, .02 * k))
        self.soft((0, 0, -.02 * k), (.17 * k, .17 * k, .16 * k), m, .06 * k, 2); f = V3(*face); f = f / np.linalg.norm(f); yaw = math.degrees(math.atan2(-f[0], -f[2])); pitch = math.degrees(math.asin(np.clip(f[1], -1, 1)))
        self.move(n, (yaw, pitch, 0), c)
    def tuft(self, c, d, n, L, w, m, spread=.5, curl=.4):
        """A bunch of fur or hair locks."""
        d = V3(*d); d /= np.linalg.norm(d); a, b = frame(d)
        for i in range(n): g = i * 2.4; q = spread * math.sqrt((i + .5) / n); self.sheet(V3(*c) + (a * cos(g) + b * sin(g)) * w * .4, d + (a * cos(g) + b * sin(g)) * q, d, L * R(.8, 1.15), w, m, curl * R(-.6, 1), .5, lambda t: (1 - t) ** .6 * min(1, .5 + t * 3), 3, 4)
    def fur(self, piece, m, n, L, w, lie=(0, -1, 0), stand=.5, seed=3, keep=None):
        """Locks of fur over the outside of a moulded piece, lying along `lie`."""
        r = random.Random(seed); V = piece["v"]; F = piece["f"]; A = []; c = V.mean(0)
        for f in F: q = V[f]; A.append(np.linalg.norm(np.cross(q[1] - q[0], q[-1] - q[0])))
        pick = r.choices(range(len(F)), A, k=n); l = V3(*lie)
        for i in pick:
            q = V[F[i]]; p = q.mean(0); nn = np.cross(q[1] - q[0], q[-1] - q[0]); nn /= max(np.linalg.norm(nn), 1e-9)
            if nn @ (p - c) < 0: nn = -nn
            if keep and not keep(p, nn): continue
            d = l - nn * (l @ nn) + nn * stand + V3(r.gauss(0, .15), r.gauss(0, .15), r.gauss(0, .15)); self.sheet(p - nn * w * .1, d, nn, L * r.uniform(.8, 1.2), w, m, -.5, -.4, lambda t: (1 - t) ** .5 * min(1, .6 + t * 2), 3, 3)

def leafsheet(m, base, d, L, W, mat="G_LeafBig", curl=-.6, cup=.3, up=(0, 1, 0), nu=3, nv=6): m.sheet(base, d, up, L, W, mat, curl, cup, None, nu, nv, (0, 0))
