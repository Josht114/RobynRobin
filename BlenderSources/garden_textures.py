"""
Makes The Garden's textures and its list of materials.

Photo textures come from ambientCG (CC0), unpacked in Downloads/ambientcg-garden/<id>/. The rest (leaf sprays, grass,
petals, terracotta, gills, lily pads, fur) are made here: the leaf sprays by scattering real leaves cut out of
ambientCG's leaf sets, the others from tileable noise.

Run:  blender -b --factory-startup -P garden_textures.py -- <ambientcg_dir> <Resources/FreeAssets>
"""
import bpy, numpy as np, math, os, sys
SRC, ROOT = sys.argv[sys.argv.index("--") + 1:][:2]
TEX = os.path.join(ROOT, "Textures", "Garden"); MATS = os.path.join(ROOT, "Materials", "Garden")
os.makedirs(TEX, exist_ok=True); os.makedirs(MATS, exist_ok=True)
rng = np.random.default_rng(11)

# Images are (rows from the bottom, columns, channels), 0..1.
def load(path):
    i = bpy.data.images.load(path)
    a = np.empty(i.size[0] * i.size[1] * 4, np.float32); i.pixels.foreach_get(a)
    a = a.reshape(i.size[1], i.size[0], 4); bpy.data.images.remove(i)
    return a

def save(name, rgb, alpha=None):
    h, w = rgb.shape[:2]
    out = np.ones((h, w, 4), np.float32); out[:, :, :3] = np.clip(rgb, 0, 1)
    if alpha is not None: out[:, :, 3] = np.clip(alpha, 0, 1)
    i = bpy.data.images.new(name, w, h, alpha=alpha is not None)
    if alpha is not None: i.alpha_mode = "CHANNEL_PACKED"
    i.pixels.foreach_set(out.ravel()); i.update()
    bpy.context.scene.render.image_settings.quality = 90
    i.file_format = "PNG" if alpha is not None else "JPEG"
    i.filepath_raw = os.path.join(TEX, name + (".png" if alpha is not None else ".jpg"))
    i.save(quality=90) if alpha is None else i.save()
    bpy.data.images.remove(i)

def photo(ident, name, sat=1.0, mean=None, contrast=1.0):
    """Copy a photo texture, optionally less colourful and at a set brightness, so a tint gives the colour you'd expect."""
    c = load(f"{SRC}/{ident}/{ident}_1K-JPG_Color.jpg")[:, :, :3]
    g = c.mean(2, keepdims=True); c = g + (c - g) * sat
    if mean is not None: c = mean + (c / c.mean() * mean - mean) * contrast
    save(name + "_Color", c)
    save(name + "_Normal", load(f"{SRC}/{ident}/{ident}_1K-JPG_NormalGL.jpg")[:, :, :3])

def noise(size, power=1.6, sx=1.0, sy=1.0, seed=0):
    """Tileable cloudy noise, 0..1, stretched by sx, sy."""
    r = np.random.default_rng(seed)
    f = np.fft.fft2(r.standard_normal((size, size)))
    ky, kx = np.meshgrid(np.fft.fftfreq(size) * size * sy, np.fft.fftfreq(size) * size * sx, indexing="ij")
    k = np.sqrt(kx ** 2 + ky ** 2); k[0, 0] = 1
    a = np.real(np.fft.ifft2(f / k ** power)); a -= a.mean(); a /= a.std() * 5
    return np.clip(a + 0.5, 0, 1).astype(np.float32)

def normal(name, h, strength):
    dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * strength; dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * strength
    n = np.dstack([-dx, -dy, np.ones_like(h)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
    save(name + "_Normal", n * 0.5 + 0.5)

# ---------- photo textures ----------
photo("Bark012", "Bark", 0.8, 0.52, 1.15); photo("Bark014", "BarkSmooth", 0.8, 0.52, 1.1)
photo("Rock030", "Rock", 0.45, 0.60, 0.75); photo("Moss002", "Moss"); photo("Ground048", "Soil")
photo("PaintedWood008A", "Paint", 0.12, 0.80, 0.9); photo("Planks021", "Timber", 0.75, 0.66, 1.1); photo("Planks023A", "OldBoards", 0.8, 0.55)
photo("RoofingTiles003", "Shingles", 0.5, 0.60, 0.45); photo("RoofingTiles014A", "RoofTiles"); photo("Bricks097", "Bricks")

# ---------- leaves, cut out of the leaf sets ----------
def leaves(ident, sideways=False):
    c = load(f"{SRC}/{ident}/{ident}_1K-JPG_Color.jpg")[:, :, :3]; o = load(f"{SRC}/{ident}/{ident}_1K-JPG_Opacity.jpg")[:, :, 0]
    if sideways: c, o = c.transpose(1, 0, 2), o.T              # these point right; make them point up
    small = o.reshape(128, 8, 128, 8).mean((1, 3)) > 0.3
    seen = np.zeros_like(small); found = []
    for y0, x0 in zip(*np.nonzero(small)):
        if seen[y0, x0]: continue
        todo, cells = [(y0, x0)], []; seen[y0, x0] = True
        while todo:
            y, x = todo.pop(); cells.append((y, x))
            for yy, xx in ((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)):
                if 0 <= yy < 128 and 0 <= xx < 128 and small[yy, xx] and not seen[yy, xx]: seen[yy, xx] = True; todo.append((yy, xx))
        if len(cells) < 150: continue
        ys, xs = [a for a, _ in cells], [b for _, b in cells]
        y1, y2, x1, x2 = max(min(ys) * 8 - 6, 0), min(max(ys) * 8 + 14, 1024), max(min(xs) * 8 - 6, 0), min(max(xs) * 8 + 14, 1024)
        found.append(np.dstack([c[y1:y2, x1:x2], o[y1:y2, x1:x2]]))
    print("LEAVES", ident, len(found))
    return found

class Canvas:
    def __init__(self, size, back=None, wrap=False):
        self.n, self.wrap = size, wrap
        self.rgb = np.zeros((size, size, 3), np.float32); self.a = np.zeros((size, size), np.float32)
        if back is not None: self.rgb[:] = back; self.a[:] = 1

    def leaf(self, img, x, y, angle, length, shade=1.0, tint=(1, 1, 1)):
        """Stamp a leaf: stalk at (x, y), pointing along `angle` (0 = up), sizes as fractions of the canvas."""
        n = self.n; L = length * n; H, W = img.shape[:2]; px, py = x * n, y * n
        d = np.array([math.sin(angle), math.cos(angle)]); s = np.array([d[1], -d[0]]); half = L * W / H / 2
        pts = np.array([[px, py] + s * u * half + d * v * L for u in (-1, 1) for v in (0, 1)])
        lo, hi = np.floor(pts.min(0)).astype(int) - 1, np.ceil(pts.max(0)).astype(int) + 2
        if not self.wrap: lo, hi = np.maximum(lo, 0), np.minimum(hi, n)
        if (hi <= lo).any(): return
        gx, gy = np.meshgrid(np.arange(lo[0], hi[0]) + 0.5, np.arange(lo[1], hi[1]) + 0.5)
        u = ((gx - px) * s[0] + (gy - py) * s[1]) / half * 0.5 + 0.5; v = ((gx - px) * d[0] + (gy - py) * d[1]) / L
        ok = (u >= 0) & (u < 1) & (v >= 0) & (v < 1)
        px4 = img[np.clip((v * H).astype(int), 0, H - 1), np.clip((u * W).astype(int), 0, W - 1)]
        a = np.where(ok, px4[:, :, 3], 0); a = np.clip((a - 0.35) * 3, 0, 1)[:, :, None]
        yi, xi = np.ix_(np.arange(lo[1], hi[1]) % n, np.arange(lo[0], hi[0]) % n)
        fold = 0.90 + 0.2 * (u[:, :, None] > 0.5) * 0.7            # one half of the leaf catches a bit more light
        self.rgb[yi, xi] = self.rgb[yi, xi] * (1 - a) + px4[:, :, :3] * shade * fold * np.array(tint) * a
        self.a[yi, xi] = np.maximum(self.a[yi, xi], a[:, :, 0])

    def twig(self, p, q, width, rgb):
        n = self.n; gx, gy = np.meshgrid((np.arange(n) + 0.5) / n, (np.arange(n) + 0.5) / n)
        d = np.array(q) - np.array(p); t = np.clip(((gx - p[0]) * d[0] + (gy - p[1]) * d[1]) / (d @ d), 0, 1)
        m = np.hypot(gx - p[0] - t * d[0], gy - p[1] - t * d[1]) < width * (1 - 0.6 * t)
        self.rgb[m] = rgb; self.a[m] = 1

def spray(name, leafset, count, length, tint=(1, 1, 1), size=1024):
    """A round tuft: leaves pointing outwards from the middle, darker ones underneath."""
    c = Canvas(size)
    for k in range(9):
        a = k / 9 * math.tau + rng.uniform(-0.2, 0.2)
        c.twig((0.5, 0.5), (0.5 + math.sin(a) * 0.33, 0.5 + math.cos(a) * 0.33), 0.006, (0.26, 0.19, 0.11))
    for i in range(count):
        t = i / (count - 1); r = 0.30 * (1 - t) ** 0.8 + 0.015; a = i * 2.39996 + rng.uniform(-0.25, 0.25)
        g = rng.uniform(0.9, 1.1)
        c.leaf(leafset[i % len(leafset)], 0.5 + math.sin(a) * r, 0.5 + math.cos(a) * r, a + rng.uniform(-0.45, 0.45), length * rng.uniform(0.8, 1.05),
               0.62 + 0.42 * t + rng.uniform(-0.06, 0.06), (tint[0] * g, tint[1], tint[2] * g))
    mean = c.rgb[c.a > 0.5].mean(0); c.rgb[c.a < 0.02] = mean
    save(name + "_Color", c.rgb, c.a)

oak, beech, horn, ivy, heart = leaves("LeafSet016"), leaves("LeafSet024"), leaves("LeafSet014"), leaves("LeafSet017"), leaves("LeafSet023", True)
spray("OakSpray", oak, 46, 0.20, (0.62, 0.72, 0.55)); spray("TreeSpray", beech, 60, 0.17, (0.80, 0.92, 0.70))
spray("HedgeSpray", horn, 64, 0.17, (0.42, 0.62, 0.42)); spray("BushSpray", heart, 40, 0.20, (0.62, 0.78, 0.55)); spray("IvySpray", ivy, 34, 0.20, (0.85, 1.0, 0.75))

def leafy_tile(name, leafset, tint, count, length):
    """Solid tileable foliage, for the inside of hedges and trees."""
    c = Canvas(1024, (0.03, 0.05, 0.02), True)
    for i in range(count):
        t = i / count
        c.leaf(leafset[i % len(leafset)], rng.random(), rng.random(), rng.uniform(0, math.tau), length * rng.uniform(0.8, 1.1), 0.35 + 0.6 * t, tint)
    save(name + "_Color", c.rgb); normal(name, c.rgb.mean(2), 3.0)
leafy_tile("HedgeLeaves", horn, (0.42, 0.62, 0.42), 900, 0.11); leafy_tile("TreeLeaves", beech, (0.60, 0.72, 0.52), 700, 0.12)

# ---------- grass blades ----------
def grass():
    n = 512; rgb = np.zeros((n, n, 3), np.float32); a = np.zeros((n, n), np.float32)
    y = (np.arange(n) + 0.5) / n
    for i in range(70):
        x0, h, bend, w = 0.5 + rng.normal(0, 0.13), rng.uniform(0.45, 0.97), rng.normal(0, 0.26), rng.uniform(0.012, 0.02)
        col = np.array([0.33, 0.52, 0.17]) * rng.uniform(0.7, 1.15) * np.array([rng.uniform(0.9, 1.15), 1, 0.95])
        for j in range(int(h * n)):
            t = y[j] / h; xc = x0 + bend * t * t; ww = w * (1 - t) ** 0.7
            l, r = int((xc - ww) * n), int((xc + ww) * n) + 1
            if r <= 0 or l >= n: continue
            l, r = max(l, 0), min(r, n); s = 0.78 + 0.34 * t
            rgb[j, l:r] = col * s; rgb[j, l:(l + r) // 2] *= 0.88; a[j, l:r] = 1
    rgb[a < 0.5] = (0.30, 0.47, 0.16)
    save("Grass_Color", rgb, a)
grass()

# ---------- made surfaces ----------
n1, n2, fine = noise(512, 1.7, seed=1), noise(512, 1.2, seed=2), noise(512, 0.4, seed=3)
def mix(a, b, t): return np.array(a) * (1 - t[:, :, None]) + np.array(b) * t[:, :, None]
clay = mix((0.60, 0.29, 0.17), (0.80, 0.47, 0.32), n1) * (0.90 + 0.2 * fine[:, :, None])
stain = np.clip((n2 - 0.62) * 4, 0, 1)[:, :, None]; clay = clay * (1 - stain * 0.35) + np.array((0.82, 0.74, 0.66)) * stain * 0.35
save("Terracotta_Color", clay); normal("Terracotta", fine * 0.5 + n2, 2.0)

v = np.linspace(0, 1, 256)[:, None]; u = np.linspace(0, 1, 256)[None, :]                    # petals: u across, v base to tip
streak = noise(256, 1.0, 1.0, 9.0, seed=5)
petal = (0.62 + 0.40 * v ** 0.7) * (0.90 + 0.2 * streak) * (0.93 + 0.07 * np.cos((u - 0.5) * 6))
save("Petal_Color", np.dstack([petal] * 3))

U = np.linspace(0, 1, 512, endpoint=False)[None, :]; V = np.linspace(0, 1, 512)[:, None]    # round things: u round, v centre to rim
g = 0.5 + 0.5 * np.cos(U * math.tau * 48); g = np.repeat(g, 512, 0)
save("Gills_Color", mix((0.62, 0.50, 0.36), (0.97, 0.91, 0.78), g)); normal("Gills", g.astype(np.float32), 2.5)
vein = np.clip(1 - np.abs(((U * 18) % 1) - 0.5) * 16 * (0.25 + V), 0, 1) * np.clip(1.15 - V, 0, 1)
lily = mix((0.14, 0.36, 0.13), (0.30, 0.54, 0.20), noise(512, 1.5, seed=7)); lily = lily * (1 - vein[:, :, None] * 0.55) + np.array((0.50, 0.68, 0.34)) * vein[:, :, None] * 0.55
lily *= (1 - 0.35 * np.clip((V - 0.93) / 0.07, 0, 1))[:, :, None]
save("Lily_Color", lily); normal("Lily", vein.astype(np.float32) + 0.15 * n2, 2.5)
leaf = mix((0.16, 0.38, 0.12), (0.34, 0.58, 0.20), noise(256, 1.2, 1.0, 5.0, seed=8)); rib = np.clip(1 - np.abs(u - 0.5) * 26, 0, 1)
side = np.clip(1 - np.abs((((v * 9 - np.abs(u - 0.5) * 5) % 1) - 0.5)) * 9, 0, 1) * 0.5
ribs = np.maximum(np.repeat(rib, 256, 0), side); leaf = leaf * (1 - ribs[:, :, None] * 0.5) + np.array((0.55, 0.72, 0.36)) * ribs[:, :, None] * 0.5
save("Leaf_Color", leaf); normal("Leaf", ribs.astype(np.float32), 3.0)
cap = 0.90 + 0.07 * noise(512, 1.6, seed=9) + 0.02 * fine; save("Cap_Color", np.dstack([cap] * 3)); normal("Cap", n1 + fine * 0.15, 1.2)
strands = noise(512, 0.9, 7.0, 1.0, seed=10) * 0.7 + noise(512, 0.6, 5.0, 0.8, seed=12) * 0.3
fur = 0.70 + 0.28 * strands + 0.12 * (n1 - 0.5); save("Fur_Color", np.dstack([fur] * 3)); normal("Fur", strands, 1.4)
ring = np.hypot(U - 0.5, V - 0.5); rings = 0.5 + 0.5 * np.sin((ring + 0.02 * (n1 - 0.5) * 2) * 170)
save("Rings_Color", mix((0.50, 0.34, 0.20), (0.80, 0.62, 0.40), rings * 0.7 + 0.3 * n2) * (1 - 0.5 * np.clip((ring - 0.45) / 0.03, 0, 1))[:, :, None]); normal("Rings", rings.astype(np.float32) * 0.5, 2.0)

# ---------- materials ----------
# name | solid or foliage | texture (with a _Normal beside it, or - for plain) | tint | smoothness | metallic | bump | wind | cutoff
M = """
G_Bark|solid|Bark|0.86 0.78 0.70|0.08|0|1.3|0|0
G_BarkSmooth|solid|BarkSmooth|0.90 0.84 0.78|0.08|0|1.2|0|0
G_Moss|solid|Moss|0.85 0.95 0.70|0.05|0|1|0|0
G_Rock|solid|Rock|1 0.99 0.95|0.18|0|1.1|0|0
G_RockDark|solid|Rock|0.72 0.72 0.70|0.18|0|1.1|0|0
G_Stone|solid|/Concrete034|0.95 0.92 0.85|0.12|0|1|0|0
G_Soil|solid|Soil|0.95 0.90 0.88|0.05|0|1.3|0|0
G_ShedPaint|solid|Paint|0.55 0.80 0.75|0.25|0|1|0|0
G_White|solid|Paint|1.12 1.10 1.04|0.25|0|0.8|0|0
G_DoorPaint|solid|Paint|0.30 0.45 0.48|0.30|0|1|0|0
G_Timber|solid|Timber|0.92 0.74 0.55|0.15|0|1|0|0
G_TimberDark|solid|Timber|0.62 0.46 0.33|0.15|0|1|0|0
G_OldBoards|solid|OldBoards|1.1 0.98 0.85|0.12|0|1|0|0
G_Rings|solid|Rings|1 1 1|0.1|0|1|0|0
G_Shingles|solid|Shingles|0.86 0.46 0.38|0.12|0|1.2|0|0
G_RoofTiles|solid|RoofTiles|0.95 0.90 0.88|0.2|0|1|0|0
G_Slate|solid|Shingles|0.62 0.66 0.74|0.25|0|1|0|0
G_Bricks|solid|Bricks|1 1 1|0.1|0|1|0|0
G_Render|solid|/Plaster001|0.96 0.90 0.78|0.1|0|1|0|0
G_Terracotta|solid|Terracotta|1 1 1|0.14|0|1|0|0
G_Lily|solid|Lily|1 1 1|0.55|0|1|0|0
G_Leaf|foliage|Leaf|1 1 1|0.2|0|0|0.5|0
G_LeafBig|solid|Leaf|1.05 1.1 0.95|0.45|0|1|0|0
G_Stalk|foliage|Leaf|0.80 0.95 0.75|0.15|0|0|0.5|0
G_Cap|solid|Cap|0.92 0.10 0.07|0.62|0|0.6|0|0
G_CapSpot|solid|Cap|1.05 1.00 0.90|0.2|0|1|0|0
G_Gills|solid|Gills|1 1 1|0.1|0|1|0|0
G_Stem|solid|Cap|1.08 1.00 0.86|0.12|0|1.0|0|0
G_Metal|solid|Cap|0.72 0.74 0.76|0.62|0.85|0.4|0|0
G_Iron|solid|Cap|0.20 0.21 0.23|0.45|0.6|0.6|0|0
G_Brass|solid|Cap|0.98 0.74 0.32|0.72|0.9|0.3|0|0
G_Hose|solid|Cap|0.16 0.52 0.20|0.55|0|0.2|0|0
G_ReelPaint|solid|Cap|0.16 0.28 0.62|0.6|0|0.2|0|0
G_BarrowPaint|solid|Cap|0.82 0.16 0.12|0.68|0.1|0.3|0|0
G_Rubber|solid|Cap|0.10 0.10 0.11|0.25|0|1|0|0
G_Glass|solid|-|0.18 0.26 0.32|0.95|0.35|0|0|0
G_Water|solid|-|0.16 0.38 0.46|0.95|0.1|0|0|0
G_Reed|foliage|Cap|0.42 0.24 0.12|0.05|0|0|0.4|0
G_Pink|foliage|Petal|1.10 0.34 0.48|0.25|0|0|0.5|0
G_Yellow|foliage|Petal|1.15 0.86 0.20|0.25|0|0|0.5|0
G_Lilac|foliage|Petal|0.76 0.50 1.10|0.25|0|0|0.5|0
G_PetalWhite|foliage|Petal|1.10 1.10 1.06|0.25|0|0|0.5|0
G_Orange|foliage|Petal|1.15 0.52 0.16|0.25|0|0|0.5|0
G_Blue|foliage|Petal|0.42 0.60 1.12|0.25|0|0|0.5|0
G_Rose|foliage|Petal|0.95 0.10 0.18|0.3|0|0|0.3|0
G_LilyPetal|foliage|Petal|1.10 0.72 0.88|0.35|0|0|0|0
G_OakSpray|foliage|OakSpray|1 1 1|0.12|0|0|1|0.4
G_TreeSpray|foliage|TreeSpray|1 1 1|0.12|0|0|1|0.4
G_HedgeSpray|foliage|HedgeSpray|1 1 1|0.12|0|0|0.35|0.4
G_BushSpray|foliage|BushSpray|1 1 1|0.15|0|0|0.6|0.4
G_IvySpray|foliage|IvySpray|0.75 0.90 0.62|0.18|0|0|0.4|0.4
G_Grass|foliage|Grass|1 1 1|0.1|0|0|1|0.4
G_HedgeLeaves|solid|HedgeLeaves|0.8 0.8 0.8|0.05|0|1|0|0
G_TreeLeaves|solid|TreeLeaves|0.5 0.5 0.5|0.05|0|1|0|0
G_FurBrown|solid|Fur|0.62 0.46 0.32|0.08|0|1|0|0
G_FurGinger|solid|Fur|0.98 0.56 0.24|0.08|0|1|0|0
G_FurGolden|solid|Fur|0.95 0.72 0.42|0.08|0|1|0|0
G_FurCream|solid|Fur|1.15 1.08 0.95|0.08|0|1|0|0
G_FurPink|solid|Fur|1.05 0.68 0.64|0.08|0|0.5|0|0
G_Eye|solid|-|0.03 0.02 0.02|0.95|0|0|0|0
G_GlazeRed|solid|Cap|0.86 0.12 0.10|0.72|0|0.3|0|0
G_GlazeBlue|solid|Cap|0.16 0.34 0.78|0.72|0|0.3|0|0
G_GlazeWhite|solid|Cap|1.12 1.10 1.05|0.65|0|0.5|0|0
G_GlazeSkin|solid|Cap|1.10 0.76 0.60|0.65|0|0.2|0|0
G_GlazeBrown|solid|Cap|0.40 0.24 0.14|0.65|0|0.3|0|0
"""
LIST = os.path.join(MATS, "materials.txt"); mine = {l.split("|")[0] for l in M.strip().splitlines()}      # keep the other levels' lines (level_textures.py)
others = [l for l in (open(LIST).read().splitlines() if os.path.exists(LIST) else []) if l.strip() and l.split("|")[0] not in mine]
with open(LIST, "w", newline="\n") as f: f.write("\n".join(M.strip().splitlines() + others) + "\n")
print("TEXTURES", len(os.listdir(TEX)))
