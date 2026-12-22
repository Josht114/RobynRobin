"""
Building blocks for The Garden's models: bevelled timber, lathe-turned stone and clay, bent tubes, rocks, leaf cards,
petals and moulded animals. Everything is given in UNITY coordinates (x right, y up, z forward) and metres, with
textures the right size and way round, soft shadows in the creases (vertex colours) and leaves that know how far
they may sway (vertex alpha).
"""
import bpy, bmesh, math, random, os
import numpy as np
from mathutils import Vector, Matrix, noise
from mathutils.bvhtree import BVHTree

TILE = {"G_Bark": 2.6, "G_BarkSmooth": 2.0, "G_Moss": 1.2, "G_Rock": 1.8, "G_RockDark": 1.8, "G_Stone": 1.6, "G_Soil": 1.3, "G_ShedPaint": 2.2, "G_White": 2.2,
        "G_DoorPaint": 1.6, "G_Timber": 2.0, "G_TimberDark": 2.0, "G_OldBoards": 2.4, "G_Shingles": 2.4, "G_RoofTiles": 3.0, "G_Slate": 3.0, "G_Bricks": 3.2, "G_Render": 3.0,
        "G_Terracotta": 1.5, "G_HedgeLeaves": 2.0, "G_TreeLeaves": 2.6, "G_FurBrown": 0.5, "G_FurGinger": 0.5, "G_FurGolden": 0.5, "G_FurCream": 0.5, "G_FurPink": 0.5, "G_Stem": 0.8}
TIMBER = {"G_Timber", "G_TimberDark", "B_Timber"}          # this texture is eleven boards; each piece of wood uses just one of them
GRAIN = {"G_ShedPaint", "G_White", "G_DoorPaint", "G_OldBoards", "B_Paint", "B_Boards"}      # these run along the piece's longest side, and so do the wide wood pictures below
WIDE = {"G_Bricks", "B_Brick", "B_Wood", "G_Oak", "G_OakDark", "G_Pine"}                       # pictures twice as wide as they are tall
V3 = lambda *a: np.array(a, float)

def rot(yaw=0.0, pitch=0.0, roll=0.0):
    """Unity-style turn in degrees: roll about z, then pitch about x, then yaw about y."""
    y, p, r = (math.radians(a) for a in (yaw, pitch, roll)); c, s = math.cos, math.sin
    Y = np.array([[c(y), 0, s(y)], [0, 1, 0], [-s(y), 0, c(y)]]); P = np.array([[1, 0, 0], [0, c(p), -s(p)], [0, s(p), c(p)]]); R = np.array([[c(r), -s(r), 0], [s(r), c(r), 0], [0, 0, 1]])
    return Y @ P @ R

def frame(d, up=(0, 1, 0)):
    """Two directions square to d."""
    d = np.asarray(d, float); d = d / np.linalg.norm(d); up = np.asarray(up, float)
    if abs(d @ up) > 0.95: up = V3(1, 0, 0) if abs(d[0]) < 0.9 else V3(0, 0, 1)
    a = np.cross(up, d); a /= np.linalg.norm(a)
    return a, np.cross(d, a)

class Model:
    def __init__(self, name): self.name, self.pieces = name, []

    def add(self, verts, faces, uvs, m, smooth=50.0, closed=True, wind=0.0, tint=1.0, normals=None, ao=True):
        verts = np.asarray(verts, float); n = len(verts)
        self.pieces.append(dict(v=verts, f=faces, uv=uvs, m=m, s=smooth, closed=closed, w=np.broadcast_to(np.asarray(wind, float), (n,)).copy(),
                                t=np.broadcast_to(np.asarray(tint, float), (n,)).copy(), n=normals, ao=ao))
        return self.pieces[-1]

    # ---------- solid shapes ----------
    def box(self, c, s, m, bevel=0.02, turn=(0, 0, 0), smooth=50.0, tint=1.0):
        """A box with its edges taken off. Timber gets its grain along the longest side."""
        c, h = V3(*c), V3(*s) / 2; b = min(bevel, h.min() * 0.7); R = rot(*turn)
        idx, vs = {}, []
        for sx in (-1, 1):
            for sy in (-1, 1):
                for sz in (-1, 1):
                    for ax in range(3):
                        p = V3(sx, sy, sz) * (h - b); p[ax] = (sx, sy, sz)[ax] * h[ax]
                        idx[(sx, sy, sz, ax)] = len(vs); vs.append(p)
        fs = []
        for ax in range(3):
            o = [a for a in range(3) if a != ax]
            for sg in (-1, 1):
                def k(p, q):
                    t = [0, 0, 0]; t[ax], t[o[0]], t[o[1]] = sg, p, q
                    return idx[(*t, ax)]
                f = [k(-1, -1), k(1, -1), k(1, 1), k(-1, 1)]; fs.append(f)
        for ax in range(3):                                      # chamfered edges run along ax
            o = [a for a in range(3) if a != ax]
            for p in (-1, 1):
                for q in (-1, 1):
                    def k(e, a):
                        t = [0, 0, 0]; t[ax], t[o[0]], t[o[1]] = e, p, q
                        return idx[(*t, a)]
                    fs.append([k(-1, o[0]), k(1, o[0]), k(1, o[1]), k(-1, o[1])])
        for sx in (-1, 1):
            for sy in (-1, 1):
                for sz in (-1, 1): fs.append([idx[(sx, sy, sz, a)] for a in range(3)])
        vs = np.array(vs)
        mid = lambda f: vs[f].mean(0)
        out = []
        for f in fs:                                             # wind them all outwards (Blender's hand)
            a, bb, cc = vs[f[0]], vs[f[1]], vs[f[2]]; nn = np.cross(bb - a, cc - a)
            out.append(f if nn @ mid(f) < 0 else f[::-1])
        return self.add(vs @ R.T + c, out, self.box_uv(vs, out, m, s), m, smooth, tint=tint)

    def box_uv(self, vs, fs, m, size=None):
        """Flat projection from the side each face looks to."""
        tile = TILE.get(m, 1.0); off = (random.random(), random.random()); uvs = []
        size = V3(*(size if size is not None else np.ptp(vs, axis=0))); long = int(np.argmax(size)); board = random.randrange(11)
        lo = vs.min(0)
        for f in fs:
            p = vs[f]; n = np.zeros(3)
            for i in range(len(f)): n += np.cross(p[i] - p[0], p[(i + 1) % len(f)] - p[0])
            ax = int(np.argmax(np.abs(n) / (1e-9 + 1)))
            o = [a for a in range(3) if a != ax]
            if m in TIMBER or m in GRAIN or (m in WIDE and "Brick" not in m) or m == "G_Walnut":
                a = long if long != ax else o[int(np.argmax(size[o]))]; b = [q for q in o if q != a][0]
                if m in TIMBER:
                    w = max(size[b], 1e-6); v = (board + (ax != 1) * 3) % 11 + 0.08 + 0.84 * np.clip((p[:, b] - lo[b]) / w, 0, 1) * min(1.0, w / 0.18 if w < 0.18 else 1.0)
                    uvs.append(np.column_stack([p[:, a] / tile + off[0], v / 11]))
                else: uvs.append(np.column_stack([p[:, a] / tile + off[0], p[:, b] / tile * (2 if m in WIDE else 1) + off[1]]))
                continue
            u, v = (o[0], o[1]) if ax != 0 else (o[1], o[0])
            uvs.append(np.column_stack([p[:, u] / tile + off[0], p[:, v] / tile * (2 if m in WIDE else 1) + off[1]]))    # the brick picture is twice as wide as it is tall
        return uvs

    def loft(self, rings, m, vs=None, repeat=None, tile=None, cap=(True, True), closed_ring=True, smooth=60.0, wind=0.0, tint=1.0, solid=True, capm=None):
        """Skin over a row of rings (each k points). u goes round (`repeat` times), v along (`vs`)."""
        rings = [np.asarray(r, float) for r in rings]; k = len(rings[0]); tile = tile or TILE.get(m, 1.0)
        if repeat is None:
            r = max(rings, key=lambda r: np.linalg.norm(np.diff(r, axis=0), axis=1).sum()); repeat = max(1, round(np.linalg.norm(np.diff(np.vstack([r, r[:1]]), axis=0), axis=1).sum() / tile))
        if vs is None:
            cs = [r.mean(0) for r in rings]; vs = [0.0]
            for a, b, ra, rb in zip(cs, cs[1:], rings, rings[1:]): vs.append(vs[-1] + max(np.linalg.norm(b - a), np.linalg.norm(ra - rb, axis=1).mean()) / tile)
        P = np.vstack(rings); F, U = [], []; kk = k if closed_ring else k - 1; div = k if closed_ring else k - 1
        for j in range(len(rings) - 1):
            for i in range(kk):
                i2 = (i + 1) % k; q = [j * k + i, j * k + i2, (j + 1) * k + i2, (j + 1) * k + i]
                uv = [(i / div * repeat, vs[j]), ((i + 1) / div * repeat, vs[j]), ((i + 1) / div * repeat, vs[j + 1]), (i / div * repeat, vs[j + 1])]
                pts = [tuple(np.round(P[a], 6)) for a in q]                  # drop squashed corners
                keep = [a for a in range(4) if pts[a] != pts[a - 1]]
                if len(set(pts)) >= 3 and len(keep) >= 3: F.append([q[a] for a in keep]); U.append(np.array([uv[a] for a in keep]))
        w = np.repeat(np.asarray(wind, float), k) if np.ndim(wind) else wind
        t = np.repeat(np.asarray(tint, float), k) if np.ndim(tint) else tint
        piece = self.add(P, F, U, m, smooth, solid, w, t)
        for e, on in ((0, cap[0]), (-1, cap[1])):
            if not on or not closed_ring: continue
            r = rings[e]; c = r.mean(0)
            if np.linalg.norm(r - c, axis=1).max() < 1e-4: continue
            a, b = frame(np.cross(r[max(1, k // 4)] - c, r[0] - c)); t2 = TILE.get(capm or m, 1.0)
            if capm == "G_Rings": s = np.linalg.norm(r - c, axis=1).max() * 2.1; uv = np.column_stack([(r - c) @ a / s + 0.5, (r - c) @ b / s + 0.5])
            else: uv = np.column_stack([(r - c) @ a / t2, (r - c) @ b / t2])
            far = rings[1].mean(0) if e == 0 else rings[-2].mean(0); order = list(range(k)); nn = np.cross(r[1] - c, r[0] - c)
            nn = sum((np.cross(r[(i + 1) % k] - c, r[i] - c) for i in range(k)), np.zeros(3))
            if nn @ (c - far) < 0: order.reverse()
            self.add(r, [order], [uv[order]], capm or m, 30, False, w if not np.ndim(w) else 0, 1.0)
        return piece

    def lathe(self, c, profile, m, seg=32, wobble=None, repeat=None, smooth=50.0, cap=(True, True), tint=1.0, radial=False):
        """Turn a profile of (radius, height) round a point. `radial` maps v to the radius (caps, gills, lily pads)."""
        rings = []
        for r, y in profile:
            ring = []
            for i in range(seg):
                a = i / seg * math.tau; rr = r * (wobble(a, y) if wobble else 1.0)
                ring.append((c[0] + math.cos(a) * rr, c[1] + y, c[2] + math.sin(a) * rr))
            rings.append(ring)
        vs = None
        if radial: top = max(r for r, _ in profile); vs = [r / top for r, _ in profile]
        return self.loft(rings, m, vs, repeat, cap=cap, smooth=smooth, tint=tint)

    def tube(self, pts, radii, m, seg=10, steps=4, cap=(True, True), rough=0.0, repeat=None, wind=0.0, capm=None, tile=None):
        """A bendy pipe, branch or root through some points."""
        P = curve(pts, steps); n = len(P); R = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(np.atleast_1d(radii))), np.atleast_1d(radii)) if np.ndim(radii) else np.full(n, radii)
        d = np.gradient(P, axis=0); a, _ = frame(d[0]); rings = []
        for i in range(n):
            t = d[i] / np.linalg.norm(d[i]); a = a - t * (a @ t); a /= np.linalg.norm(a); b = np.cross(t, a); ring = []
            for k in range(seg):
                g = k / seg * math.tau; e = math.cos(g) * a + math.sin(g) * b; rr = R[i]
                if rough: rr *= 1 + rough * noise.noise(Vector(P[i] * 1.7 + e * 1.3))
                ring.append(P[i] + e * rr)
            rings.append(ring)
        w = np.linspace(0, wind, n) if wind else 0.0
        return self.loft(rings, m, None, repeat, tile, cap, wind=w, capm=capm)

    def rock(self, c, s, m, rough=0.22, detail=3, seed=None, flat=0.0, turn=(0, 0, 0), smooth=38.0, tint=1.0):
        """A weathered stone: a ball chipped by a few flat cuts, then roughened."""
        r = random.Random(seed if seed is not None else random.random()); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=detail, radius=1.0)
        V = np.array([v.co[:] for v in bm.verts]); F = [[v.index for v in f.verts] for f in bm.faces]; bm.free()
        off = Vector((r.uniform(0, 50), r.uniform(0, 50), r.uniform(0, 50)))
        for _ in range(9):                                        # cuts
            d = V3(r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1)); d /= np.linalg.norm(d); k = r.uniform(0.70, 0.92); over = V @ d - k; V -= np.outer(np.maximum(over, 0) * 0.85, d)
        V *= np.array([1 + rough * noise.fractal(Vector(p) * 1.6 + off, 1.0, 2.0, 4) for p in V])[:, None]
        if flat: V[:, 1] = np.where(V[:, 1] > flat, flat + (V[:, 1] - flat) * 0.12, V[:, 1])
        lo, hi = V.min(0), V.max(0); V = (V - (lo + hi) / 2) / (hi - lo) * V3(*s)
        F = [f[::-1] for f in F]
        return self.add(V @ rot(*turn).T + V3(*c), F, self.box_uv(V, F, m), m, smooth, tint=tint)

    def ball(self, c, s, m, seg=16, turn=(0, 0, 0), smooth=180, uvtile=None):
        rings, h = [], seg // 2; R = rot(*turn)
        for j in range(h + 1):
            a = j / h * math.pi; rings.append([R @ (V3(math.sin(a) * math.cos(i / seg * math.tau), -math.cos(a), math.sin(a) * math.sin(i / seg * math.tau)) * V3(*s) / 2) + V3(*c) for i in range(seg)])
        return self.loft(rings, m, cap=(False, False), smooth=smooth, tile=uvtile)

    def ring(self, c, R, r, m, axis="y", seg=32, sides=10, arc=1.0):
        ax = {"x": 0, "y": 1, "z": 2}[axis]; o = [a for a in range(3) if a != ax]; pts = []
        rings = []
        for i in range(seg + 1):
            a = i / seg * math.tau * arc; d = np.zeros(3); d[o[0]], d[o[1]] = math.cos(a), math.sin(a); up = np.zeros(3); up[ax] = 1
            rings.append([V3(*c) + d * R + (d * math.cos(g) + up * math.sin(g)) * r for g in np.linspace(0, math.tau, sides, endpoint=False)])
        return self.loft(rings, m, cap=(arc < 1, arc < 1))

    # ---------- leaves and petals ----------
    def sheet(self, base, direction, up, length, width, m, curl=0.0, cup=0.0, shape=None, nu=3, nv=5, wind=(0.0, 0.0), tint=1.0, twist=0.0):
        """A petal or leaf: grows from `base` along `direction`, bending towards `up` by `curl`, cupped by `cup`."""
        d = V3(*direction); d /= np.linalg.norm(d); u = V3(*up); s = np.cross(u, d)
        if np.linalg.norm(s) < 1e-3: s = np.cross(V3(1, 0, 0.3), d)
        s /= np.linalg.norm(s); u = np.cross(d, s); shape = shape or (lambda t: math.sin(math.pi * min(1, t * 0.92 + 0.08)) ** 0.7)
        P, U, p = [], [], V3(*base); step = length / (nv - 1)
        for j in range(nv):
            t = j / (nv - 1); a = curl * t; dd = d * math.cos(a) + u * math.sin(a); uu = u * math.cos(a) - d * math.sin(a); tw = twist * t; ss = s * math.cos(tw) + uu * math.sin(tw)
            w = width * max(shape(t), 0.02) / 2
            for i in range(nu):
                x = i / (nu - 1) * 2 - 1; P.append(p + ss * x * w + uu * cup * w * (x * x)); U.append((i / (nu - 1), t))
            p = p + dd * step
        P, U = np.array(P), np.array(U); F = [[j * nu + i, j * nu + i + 1, (j + 1) * nu + i + 1, (j + 1) * nu + i] for j in range(nv - 1) for i in range(nu - 1)]
        return self.add(P, F, [U[f] for f in F], m, 180, False, np.repeat(np.linspace(wind[0], wind[1], nv), nu), tint, ao=False)

    def card(self, c, size, facing, m, normal=None, roll=None, wind=0.5, tint=1.0, dome=0.18):
        """A spray of leaves on a slightly domed square, lit as if it were part of a round bush."""
        c = V3(*c); a, b = frame(facing); f = V3(*facing); f /= np.linalg.norm(f); g = random.uniform(0, math.tau) if roll is None else roll
        a, b = a * math.cos(g) + b * math.sin(g), b * math.cos(g) - a * math.sin(g); h = size / 2
        P = [c + a * x * h + b * y * h + f * (dome * h * (1 - (x * x + y * y) * 0.9)) for y in (-1, 0, 1) for x in (-1, 0, 1)]
        U = np.array([((x + 1) / 2, (y + 1) / 2) for y in (-1, 0, 1) for x in (-1, 0, 1)]); F = [[j * 3 + i, j * 3 + i + 1, j * 3 + i + 4, j * 3 + i + 3] for j in (0, 1) for i in (0, 1)]
        n = f if normal is None else V3(*normal) / np.linalg.norm(normal)
        N = np.array([n + a * x * 0.25 + b * y * 0.25 for y in (-1, 0, 1) for x in (-1, 0, 1)])
        return self.add(np.array(P), F, [U[q] for q in F], m, 180, False, wind, tint, N / np.linalg.norm(N, axis=1, keepdims=True), ao=False)

    def moulded(self, blobs, m, size=0.03, tris=2400, smooth=6):
        """Soft shapes melted together into one skin (animals, beards). Each blob is centre, size, optional (yaw, pitch, roll)."""
        bm = bmesh.new()
        for b in blobs:
            c, s, t = b[0], b[1], b[2] if len(b) > 2 else (0, 0, 0); k = bmesh.ops.create_icosphere(bm, subdivisions=3, radius=0.5)["verts"]; R = rot(*t)
            for v in k: p = R @ (np.array(v.co[:]) * V3(*s)) + V3(*c); v.co = (p[0], p[2], p[1])
        me = bpy.data.meshes.new("m"); bm.normal_update(); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new("m", me); bpy.context.collection.objects.link(o)
        r = o.modifiers.new("r", "REMESH"); r.mode = "VOXEL"; r.voxel_size = size
        q = o.modifiers.new("s", "SMOOTH"); q.factor = 0.5; q.iterations = smooth
        e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); n = sum(len(p.vertices) - 2 for p in e.polygons)
        d = o.modifiers.new("d", "DECIMATE"); d.ratio = min(1.0, tris / max(n, 1)); e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
        V = np.array([(v.co.x, v.co.z, v.co.y) for v in e.vertices]); F = [list(p.vertices) for p in e.polygons]
        bpy.data.objects.remove(o); return self.add(V, F, self.box_uv(V, F, m), m, 180)

    # ---------- finish ----------
    def build(self, ground=True, crease=0.55, unit=None, origin=(0, 0, 0)):
        """One mesh out of all the pieces. `unit` squeezes a model made at that size into a 1 m cube."""
        VV, FF, UU, MM, NN, CC = [], [], [], [], [], []; base = 0; mats = []; ao_pts, ao_n, ao_idx, solidV, solidF = [], [], [], [], []
        for p in self.pieces:
            B = p["v"][:, [0, 2, 1]]; F = p["f"]
            fn = np.zeros((len(F), 3))
            for i, f in enumerate(F):
                q = B[f]; fn[i] = 0.5 * sum(np.cross(q[j] - q[0], q[j + 1] - q[0]) for j in range(1, len(f) - 1))
            if p["closed"]:
                c = B.mean(0); vol = sum(fn[i] @ (B[f].mean(0) - c) for i, f in enumerate(F))
                if vol < 0: F = [f[::-1] for f in F]; p["uv"] = [u[::-1] for u in p["uv"]]; fn = -fn
            elif p["n"] is not None:                             # leaves: face the way they're lit
                for i, f in enumerate(F):
                    if fn[i] @ p["n"][f[0]][[0, 2, 1]] < 0: F[i] = f[::-1]; p["uv"][i] = p["uv"][i][::-1]; fn[i] = -fn[i]
            ln = np.linalg.norm(fn, axis=1); un = fn / np.maximum(ln, 1e-12)[:, None]; near = [[] for _ in B]
            for i, f in enumerate(F):
                for v in f: near[v].append(i)
            lim = math.cos(math.radians(p["s"])); vn = np.array([un[a].sum(0) if a else (0, 0, 1) for a in near], float); vn /= np.maximum(np.linalg.norm(vn, axis=1), 1e-9)[:, None]
            given = p["n"][:, [0, 2, 1]] if p["n"] is not None else None
            if p["m"] not in mats: mats.append(p["m"])
            for i, f in enumerate(F):
                FF.append([v + base for v in f]); UU.append(np.asarray(p["uv"][i])[:len(f)]); MM.append(mats.index(p["m"]))
                for v in f:
                    if given is not None: NN.append(given[v]); continue
                    a = near[v]; w = [(fn[j]) for j in a if un[j] @ un[i] >= lim]; n = np.sum(w, 0) if w else un[i]; l = np.linalg.norm(n); NN.append(n / l if l > 1e-12 else (0, 0, 1))
            if p["ao"]:
                ao_pts.append(B + vn * 0.012); ao_n.append(vn); ao_idx.append(np.arange(len(B)) + base); solidF += [[v + sum(map(len, solidV)) for v in f] for f in F]; solidV.append(B)
            VV.append(B); CC.append(np.column_stack([p["t"], p["w"]])); base += len(B)
        V, C = np.vstack(VV), np.vstack(CC)
        if crease and ao_pts:                                    # soft shadow in corners and near the ground
            sv = np.vstack(solidV); tree = BVHTree.FromPolygons(sv.tolist(), solidF); P, N, I = np.vstack(ao_pts), np.vstack(ao_n), np.concatenate(ao_idx)
            ext = np.ptp(V, axis=0).max(); reach = min(1.2, ext * 0.25); g = random.Random(5); dirs = []
            while len(dirs) < 20:
                d = Vector((g.gauss(0, 1), g.gauss(0, 1), g.gauss(0, 1))).normalized(); dirs.append(d)
            for p, n, i in zip(P, N, I):
                nn, hit, tot = Vector(n), 0.0, 0.0; o = Vector(p)
                for d in dirs:
                    q = (nn * 1.02 + d).normalized(); k = 1.0; tot += k
                    h = tree.ray_cast(o, q, reach); dist = h[3] if h[0] is not None else None
                    if ground and q.z < -0.05 and p[2] > 0 and p[2] / -q.z < reach: dist = min(dist if dist is not None else 9, p[2] / -q.z)
                    if dist is not None: hit += k * (1 - dist / reach) ** 0.7
                C[i, 0] *= 1 - crease * min(1.0, 1.35 * hit / tot)
        if unit is not None:
            lo, hi = V.min(0), V.max(0); V = (V - (lo + hi) / 2) / (hi - lo); s = (hi - lo); NN = np.array(NN) * s; NN /= np.linalg.norm(NN, axis=1, keepdims=True)
        me = bpy.data.meshes.new(self.name); me.from_pydata(V.tolist(), [], FF); me.update()
        assert len(me.polygons) == len(FF), self.name
        uv = me.uv_layers.new(name="UVMap"); uv.data.foreach_set("uv", np.vstack(UU).astype(np.float32).ravel())
        for n in mats: me.materials.append(material(n))
        me.polygons.foreach_set("material_index", MM); me.polygons.foreach_set("use_smooth", [True] * len(FF))
        col = me.color_attributes.new("Col", "BYTE_COLOR", "POINT"); C = np.clip(C, 0, 1); col.data.foreach_set("color", np.column_stack([C[:, 0]] * 3 + [C[:, 1]]).astype(np.float32).ravel())
        me.normals_split_custom_set([tuple(n) for n in np.array(NN)]); me.update()
        o = bpy.data.objects.new(self.name, me); bpy.context.collection.objects.link(o)
        self.tris = sum(len(f) - 2 for f in FF)
        return o

def curve(pts, steps):
    """A smooth line through the points."""
    P = np.array(pts, float)
    if len(P) < 3 or steps <= 1: return P if len(P) > 2 else np.array([P[0] + (P[-1] - P[0]) * t for t in np.linspace(0, 1, max(2, steps + 1))])
    Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); out = []
    for i in range(1, len(Q) - 2):
        a, b, c, d = Q[i - 1:i + 3]
        for t in np.linspace(0, 1, steps, endpoint=False): out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(out + [P[-1]])

SPEC, ROOT = {}, None
def read_materials(root):
    global ROOT; ROOT = root
    for l in open(os.path.join(root, "Materials", "Garden", "materials.txt")):
        n, kind, tex, tint, sm, metal, bump, wind, cut, *more = l.strip().split("|")
        if more and n not in TILE: TILE[n] = float(more[0])
        SPEC[n] = dict(kind=kind, tex=tex, tint=[float(x) for x in tint.split()], smooth=float(sm), metal=float(metal), bump=float(bump), cut=float(cut), glow=float(wind) if kind == "solid" else 0.0)

def material(name):
    if name in bpy.data.materials: return bpy.data.materials[name]
    spec = SPEC.get(name.split("__")[0]); assert spec, "unknown material " + name       # B_Cloth__Duvet: cloth in the colour of the shape called Duvet
    m = bpy.data.materials.new(name); m.diffuse_color = (*[min(1, x * 0.6) for x in spec["tint"]], 1)
    return m

def dress_materials(colour=None):
    """For the preview pictures: the same textures, tints and shine the game uses. `colour` gives the shape's colour for B_ materials."""
    def find(t, suffix):
        folder = os.path.join(ROOT, "Textures") if t.startswith("/") else os.path.join(ROOT, "Textures", "Garden")
        for e in (".png", ".jpg"):
            p = os.path.join(folder, t.strip("/") + suffix + e)
            if os.path.exists(p): return bpy.data.images.load(p, check_existing=True)
    for m in bpy.data.materials:
        s = SPEC.get(m.name.split(".")[0].split("__")[0])
        if not s or m.get("dressed"): continue
        m["dressed"] = True; s = dict(s)
        if m.name.startswith("B_") and colour: s["tint"] = [a * b for a, b in zip(s["tint"], colour(m))]
        m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; b = N.get("Principled BSDF")
        b.inputs["Roughness"].default_value = 1 - s["smooth"] * 0.85; b.inputs["Metallic"].default_value = s["metal"]
        lin = lambda x: (max(x, 0) ** 2.2); vc = N.new("ShaderNodeVertexColor"); vc.layer_name = "Col"
        mul = N.new("ShaderNodeVectorMath"); mul.operation = "MULTIPLY"; mul.inputs[1].default_value = [lin(x) for x in s["tint"]]
        ao = N.new("ShaderNodeVectorMath"); ao.operation = "MULTIPLY"; L.new(mul.outputs[0], ao.inputs[0]); L.new(vc.outputs[0], ao.inputs[1]); L.new(ao.outputs[0], b.inputs["Base Color"])
        if s["glow"] > 0: L.new(ao.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = s["glow"]
        if s["tex"] == "-": mul.inputs[0].default_value = (1, 1, 1); continue
        t = N.new("ShaderNodeTexImage"); t.image = find(s["tex"], "_Color"); L.new(t.outputs[0], mul.inputs[0])
        if s["cut"] > 0:
            gt = N.new("ShaderNodeMath"); gt.operation = "GREATER_THAN"; gt.inputs[1].default_value = s["cut"]; L.new(t.outputs[1], gt.inputs[0]); L.new(gt.outputs[0], b.inputs["Alpha"])
        im = find(s["tex"], "_Normal")
        if im and s["bump"] > 0:
            im.colorspace_settings.name = "Non-Color"; nt = N.new("ShaderNodeTexImage"); nt.image = im; nm = N.new("ShaderNodeNormalMap"); nm.inputs[0].default_value = s["bump"]; L.new(nt.outputs[0], nm.inputs[1]); L.new(nm.outputs[0], b.inputs["Normal"])
