"""
Makes the textures and materials for every level except The Garden (garden_textures.py makes that one's, and those are
used here too). Photo textures are ambientCG (CC0), unpacked in Downloads/ambientcg-levels/<id>/; wallpapers, sweets,
feathers, foil, pine sprays and so on are made here from tileable noise. Printed things come from pictures.ps1.

Materials called B_... take the colour of the shape they are put on; G_... keep their own.
Run:  blender -b --factory-startup -P level_textures.py -- <ambientcg_dir> <garden_ambientcg_dir> <Resources/FreeAssets> [table]
      ("table" rewrites the list of materials only)
"""
import bpy, numpy as np, math, os, sys
SRC, SRC2, ROOT = sys.argv[sys.argv.index("--") + 1:][:3]; TABLE_ONLY = sys.argv[-1] == "table"
TEX = os.path.join(ROOT, "Textures", "Garden"); LIST = os.path.join(ROOT, "Materials", "Garden", "materials.txt")
rng = np.random.default_rng(23)

def load(path):
    i = bpy.data.images.load(path); a = np.empty(i.size[0] * i.size[1] * 4, np.float32); i.pixels.foreach_get(a); a = a.reshape(i.size[1], i.size[0], 4); bpy.data.images.remove(i); return a
def save(name, rgb, alpha=None):
    if rgb.ndim == 2: rgb = np.dstack([rgb] * 3)
    h, w = rgb.shape[:2]; out = np.ones((h, w, 4), np.float32); out[:, :, :3] = np.clip(rgb, 0, 1)
    if alpha is not None: out[:, :, 3] = np.clip(alpha, 0, 1)
    i = bpy.data.images.new(name, w, h, alpha=alpha is not None)
    if alpha is not None: i.alpha_mode = "CHANNEL_PACKED"
    i.pixels.foreach_set(out.ravel()); i.update(); i.file_format = "PNG" if alpha is not None else "JPEG"
    i.filepath_raw = os.path.join(TEX, name + (".png" if alpha is not None else ".jpg")); i.save(quality=88) if alpha is None else i.save(); bpy.data.images.remove(i)
def photo(ident, name, sat=1.0, mean=None, contrast=1.0, src=None):
    c = load(f"{src or SRC}/{ident}/{ident}_1K-JPG_Color.jpg")[:, :, :3]; g = c.mean(2, keepdims=True); c = g + (c - g) * sat
    if mean is not None: c = mean + (c / c.mean() * mean - mean) * contrast
    save(name + "_Color", c); save(name + "_Normal", load(f"{src or SRC}/{ident}/{ident}_1K-JPG_NormalGL.jpg")[:, :, :3])
def noise(size, power=1.6, sx=1.0, sy=1.0, seed=0):
    r = np.random.default_rng(seed); f = np.fft.fft2(r.standard_normal((size, size)))
    ky, kx = np.meshgrid(np.fft.fftfreq(size) * size * sy, np.fft.fftfreq(size) * size * sx, indexing="ij"); k = np.sqrt(kx ** 2 + ky ** 2); k[0, 0] = 1
    a = np.real(np.fft.ifft2(f / k ** power)); a -= a.mean(); a /= a.std() * 5; return np.clip(a + 0.5, 0, 1).astype(np.float32)
def normal(name, h, strength):
    dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * strength; dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * strength
    n = np.dstack([-dx, -dy, np.ones_like(h)]); n /= np.linalg.norm(n, axis=2, keepdims=True); save(name + "_Normal", n * 0.5 + 0.5)
def mix(a, b, t): return np.array(a) * (1 - t[:, :, None]) + np.array(b) * t[:, :, None]
def step(x, lo, hi): t = np.clip((x - lo) / (hi - lo), 0, 1); return t * t * (3 - 2 * t)

def everything():
    # ---------- photos. "sat 0, mean .8" ones are neutral, so a colour can be laid over them ----------
    for a in (("Fabric061", "Cloth", 0, .80, 1), ("Fabric062", "Weave", 0, .82, 1), ("Fabric036", "Linen", 0, .84, 1), ("Fabric080", "Plaid"), ("Fabric085", "Knit", 0, .74, 1), ("Fabric087", "TeaTowel"),
              ("Leather037", "Leather", 0, .80, .8), ("Leather034C", "Quilted", 0, .70, .8), ("Marble012", "Marble", .5, .86, 1.2), ("Marble016", "MarbleDark"), ("Metal055A", "Brushed", 0, .76, .5), ("DiamondPlate009", "Tread", 0, .70, .7),
              ("PaintedMetal006", "Flaky"), ("Wood095", "Wood", .30, .80, 1.5), ("Wood066", "Walnut", .9, .42, 1), ("WoodFloor051", "FloorOak"), ("WoodFloor040", "FloorPine"), ("WoodFloor041", "FloorOld"), ("WoodFloor070", "FloorParquet"),
              ("WoodFloor071", "FloorHerring"), ("Carpet013", "Plush", 0, .74, 1), ("Carpet004", "CarpetTile", 0, .60, .7), ("Cardboard004", "Card", .85, .62, 1), ("Paper001", "Paper", 0, .92, 1), ("Paper005", "Crumple", 0, .84, 1),
              ("Ice002", "Ice", .45, .74, .55), ("Snow010A", "Snow", .5, .93, 1), ("Ground080", "Sand", .85, .74, 1), ("Ground097", "SandRipple", .85, .72, 1), ("Ground054", "Moon", 0, .62, 1.1), ("Ground037", "Mossy"),
              ("ScatteredLeaves009", "LeafLitter"), ("Rock062", "Crag", .4, .56, 1), ("Wicker010A", "Wicker"), ("Wicker008A", "Basket"), ("Rope001", "Rope", .8, .55, 1), ("Cork004", "Cork"), ("Terrazzo005", "Terrazzo", .7, .82, .8),
              ("Tiles107", "Tile", .4, .86, 1), ("Tiles132A", "TilePool"), ("Tiles074", "TileCheck"), ("Tiles133A", "TileSmall", .4, .86, 1), ("Bricks108A", "Castle", .35, .66, 1), ("Bricks105", "BrickPale", .6, .66, 1)): photo(*a)

    n = 512; fine = noise(n, .4, seed=3); soft = noise(n, 1.6, seed=1); mid = noise(n, 1.1, seed=2); U, V = np.meshgrid((np.arange(n) + .5) / n, (np.arange(n) + .5) / n); N = 1024; F2 = noise(N, .5, seed=4); U2, V2 = np.meshgrid((np.arange(N) + .5) / N, (np.arange(N) + .5) / N)
    # ---------- wallpapers: pale patterns, one tile is about 2 m ----------
    paper = .93 + .05 * F2
    def lattice(k, half=True): gy = V2 * k; row = np.floor(gy); gx = U2 * k + (row % 2) * .5 * half; return (gx % 1) - .5, (gy % 1) - .5
    s = np.abs((U2 * 8) % 1 - .5) * 2; band = step(s, .46, .52); line = step(s, .60, .62) * (1 - step(s, .65, .67)); x, y = lattice(4, False); x = (U2 * 8 % 2) - .5; y2 = (V2 * 8 + np.floor(U2 * 4) * .5) % 1 - .5
    a = np.arctan2(y2, x); r = np.hypot(x, y2); sprig = (1 - step(r, .16 + .06 * np.cos(5 * a), .19 + .06 * np.cos(5 * a))) * (1 - step(np.abs(x), .3, .35))
    save("WallStripe_Color", paper * (1 - .10 * band - .10 * line - .16 * sprig)); normal("WallStripe", F2 * .3 + band * .15, 1.2)
    x, y = lattice(3); r = np.hypot(x, y * .72); a = np.arctan2(y, x); petal = 1 - step(r, .30 + .10 * np.cos(4 * a) + .04 * np.cos(12 * a), .32 + .10 * np.cos(4 * a) + .04 * np.cos(12 * a)); inner = 1 - step(r, .15 + .06 * np.cos(8 * a), .17 + .06 * np.cos(8 * a)); ringd = np.exp(-((r - .23 - .07 * np.cos(4 * a)) / .012) ** 2)
    dam = np.clip(petal - inner * .8 + (r < .06) - ringd, 0, 1); save("WallDamask_Color", paper * (1 - .12 * dam)); normal("WallDamask", F2 * .25 + dam * .4, 1.4)
    x, y = lattice(5); r = np.hypot(x, y); a = np.arctan2(x, y); star = 1 - step(r / (.16 * (1 + .38 * np.cos(5 * a))), .95, 1.1); dot = 1 - step(np.hypot((np.abs(x) - .5), (np.abs(y) - .0)), .05, .06)
    save("WallStar_Color", paper * (1 - .13 * star - .10 * dot)); normal("WallStar", F2 * .3, 1.0)
    save("WallSpot_Color", paper * (1 - .16 * (1 - step(r, .17, .19)))); normal("WallSpot", F2 * .3, 1.0)
    # ---------- sweets and food ----------
    d = (U + V) % 1; st = lambda k, w: step(np.abs(((d * k) % 1) - .5) * 2, w, w + .06)
    for nm, c in (("CandyRed", (.86, .07, .10)), ("CandyGreen", (.10, .58, .22))): save(nm + "_Color", mix(c, (.98, .97, .95), st(2, .48)) * (1 - .0 * soft[:, :, None]))
    sw = step(np.abs(((U * 4 + V * 1.3) % 1) - .5) * 2, .46, .54); save("Swirl_Color", .56 + .44 * sw)
    icing = np.ones((n, n, 3)) * np.array((.97, .60, .72)) * (.94 + .1 * soft[:, :, None]); hh = soft * .3
    for i in range(170):
        cx, cy, an, col = rng.random(), rng.random(), rng.uniform(0, math.pi), np.array(((.95, .85, .2), (.3, .7, .95), (.98, .98, .95), (.45, .8, .35), (.9, .25, .3), (.6, .4, .85))[i % 6]); dx = (U - cx + .5) % 1 - .5; dy = (V - cy + .5) % 1 - .5
        l = np.clip(dx * math.cos(an) + dy * math.sin(an), -.022, .022); q = np.hypot(dx - l * math.cos(an), dy - l * math.sin(an)); m = q < .0085; icing[m] = col * (1.05 - q[m] * 25)[:, None]; hh = np.where(m, .9 - q * 20, hh)
    save("Icing_Color", icing); normal("Icing", hh.astype(np.float32), 3)
    crumb = np.clip((noise(n, .8, seed=31) - .5) * 3 + .5, 0, 1)
    save("Crust_Color", mix((.62, .34, .13), (.90, .64, .32), soft) * (.90 + .2 * fine[:, :, None])); normal("Crust", soft + fine * .2, 2)
    save("Crumb_Color", mix((.80, .62, .34), (.98, .88, .64), crumb)); normal("Crumb", crumb, 2.5)
    save("Ginger_Color", mix((.52, .28, .12), (.72, .44, .21), mid) * (.88 + .24 * fine[:, :, None])); normal("Ginger", mid * .5 + fine * .5, 2)
    save("Choc_Color", mix((.20, .10, .06), (.32, .17, .10), soft)); normal("Choc", soft, .8)
    wob = (U * 10 + (noise(n, 1.3, seed=33) - .5) * 1.6) % 1; save("Melon_Color", mix((.10, .30, .10), (.42, .62, .24), step(np.abs(wob - .5) * 2, .35, .75)))
    gx, gy = (U * 9 + V * 6) % 1 - .5, (U * 9 - V * 6) % 1 - .5; dia = np.maximum(np.abs(gx), np.abs(gy)) * 2; pip = 1 - step(np.hypot(gx, gy), .07, .12)
    save("Pineapple_Color", mix((.86, .56, .14), (.42, .26, .08), step(dia, .72, .96)) * (1 - .5 * pip[:, :, None])); normal("Pineapple", (1 - dia ** 2).astype(np.float32), 4)
    # ---------- skins ----------
    pts = rng.random((150, 2)); best = np.full((n, n), 9.0); second = best.copy(); lev = rng.random(150); idh = np.zeros((n, n))
    for i, (px, py) in enumerate(pts):
        q = np.hypot((U - px + .5) % 1 - .5, (V - py + .5) % 1 - .5); near = q < best; second = np.where(near, best, np.minimum(second, q)); idh = np.where(near, lev[i], idh); best = np.where(near, q, best)
    edge = np.clip((second - best) * 14, 0, 1); slope = np.zeros((n, n))
    for i, (px, py) in enumerate(pts): ang = lev[i] * 6.28; slope = np.where(idh == lev[i], (((U - px + .5) % 1 - .5) * math.cos(ang) + ((V - py + .5) % 1 - .5) * math.sin(ang)) * 6, slope)
    save("Foil_Color", .84 + .12 * soft + .06 * edge); normal("Foil", slope.astype(np.float32) * 1.2 + soft, 3.0)
    ridge = 1 - np.abs(noise(n, 1.1, 1, 2.2, seed=41) * 2 - 1) ** .45; ridge2 = 1 - np.abs(noise(n, 1.1, 2.2, 1, seed=42) * 2 - 1) ** .45; wr = np.maximum(ridge, ridge2 * .8)
    save("Hide_Color", .86 - .30 * wr + .08 * (soft - .5)); normal("Hide", 1 - wr, 2.2)
    row = np.floor(V * 14); fx = ((U * 9 + (row % 2) * .5) % 1) - .5; fy = (V * 14) % 1; tip = fy + (fx * 2) ** 2 * .55; shade = .72 + .26 * np.clip(1 - fy, 0, 1); shaft = np.exp(-(fx / .03) ** 2); barb = noise(n, .6, 6, 1, seed=43)
    save("Feather_Color", np.where(tip > 1, .98, shade) * (.90 + .2 * barb) * (1 - .10 * shaft)); normal("Feather", (np.where(tip > 1, 1, 1 - fy) + barb * .3).astype(np.float32), 1.6)
    rib = np.abs(((U * 6) % 1) - .5) * 2; save("Pumpkin_Color", (.80 + .20 * rib ** .6) * (.88 + .2 * noise(n, 1.0, 1, .25, seed=44))); normal("Pumpkin", (mid * .5).astype(np.float32), 1.2)
    tr = ((U * 12) % 1 < .72) & (np.abs(V - .5) > .06) | (((U * 12 + .5) % 1 < .6) & (np.abs(V - .5) < .2)); save("Tyre_Color", np.where(tr, .16, .07) * (.9 + .2 * fine)); normal("Tyre", tr.astype(np.float32), 2.5)
    el = noise(N, 1.45, 2, 3, seed=52); sea = mix((.04, .16, .42), (.10, .36, .68), noise(N, 1.2, seed=53)); land = mix((.20, .42, .16), (.66, .58, .34), noise(N, 1.6, seed=54)); e = sea * (1 - step(el, .53, .545)[:, :, None]) + land * step(el, .53, .545)[:, :, None]
    ice = step(np.abs(V2 - .5) * 2 + (F2 - .5) * .1, .82, .88)[:, :, None]; e = e * (1 - ice) + np.array((.95, .97, 1)) * ice; cl = step(noise(N, 1.0, 5, 1.6, seed=55), .60, .86)[:, :, None]; save("Earth_Color", e * (1 - cl * .9) + cl * .9)

    # ---------- needles, palms, autumn leaves ----------
    def strokes(name, lines, back, size=1024):
        rgb = np.zeros((size, size, 3), np.float32); al = np.zeros((size, size), np.float32)
        for (x0, y0, x1, y1, w0, w1, c0, c1) in lines:
            k = int(max(abs(x1 - x0), abs(y1 - y0)) * size) + 2
            for t in np.linspace(0, 1, k):
                x, y, w = (x0 + (x1 - x0) * t) * size, (y0 + (y1 - y0) * t) * size, (w0 + (w1 - w0) * t) * size; a, b, c, d = int(x - w), int(x + w) + 1, int(y - w), int(y + w) + 1
                if a < 0 or c < 0 or b >= size or d >= size: continue
                rgb[c:d, a:b] = c0 + (c1 - c0) * t; al[c:d, a:b] = 1
        rgb[al < .5] = back; save(name + "_Color", rgb, al)
    def pine(name, snow):
        L = []; tw = np.array((.30, .20, .12))
        for k in range(7):
            a = k / 7 * math.tau; ex, ey = .5 + math.sin(a) * .40, .5 + math.cos(a) * .40; L.append((.5, .5, ex, ey, .006, .003, tw, tw))
        needles = []
        for k in range(7):
            a = k / 7 * math.tau
            for j in range(74):
                t = .10 + .9 * j / 73; r = .40 * t; x, y = .5 + math.sin(a) * r, .5 + math.cos(a) * r; sd = 1 if j % 2 else -1; b = a + sd * rng.uniform(.55, 1.0) * (1.15 - .55 * t); ln = rng.uniform(.075, .10); g = rng.uniform(.75, 1.15)
                c0 = np.array((.08, .22, .10)) * g; c1 = np.array((.24, .46, .20)) * g if not snow or rng.random() < .35 else np.array((.93, .96, 1.0)); needles.append((x, y, x + math.sin(b) * ln, y + math.cos(b) * ln, .0032, .0016, c0, c1))
        rng.shuffle(needles); strokes(name, L + [tuple(q) for q in needles], (.10, .24, .11) if not snow else (.5, .62, .56))
    pine("PineSpray", False); pine("SnowSpray", True)
    L = []
    for j in range(46):
        t = j / 45
        for sd in (-1, 1): ln = .40 * math.sin(math.pi * (.16 + .80 * t)) ** .7; a = sd * (1.25 - .85 * t); y = .03 + .85 * t; g = rng.uniform(.8, 1.12); L.append((.5, y, .5 + math.sin(a) * ln, min(.985, y + math.cos(a) * ln * .8), .0095, .0015, np.array((.16, .38, .12)) * g, np.array((.40, .62, .22)) * g))
    L.append((.5, .0, .5, .93, .009, .003, np.array((.45, .52, .22)), np.array((.45, .52, .22)))); strokes("Palm", L, (.26, .46, .16))
    oak = load(os.path.join(TEX, "OakSpray_Color.png")); g = oak[:, :, :3].mean(2, keepdims=True); hot = noise(1024, 1.4, seed=61)[:, :, None]; save("AutumnSpray_Color", g * (np.array((3.3, 1.35, .35)) * (1 - hot) + np.array((3.4, 2.35, .55)) * hot), oak[:, :, 3])
if not TABLE_ONLY: everything()

# name | texture | tint | smoothness | metallic | bump | glow | size of one tile in metres | (foliage: wind, cutoff)
def L(kind, rows):
    out = []
    for r in rows.strip().splitlines():
        p = [x.strip() for x in r.split("|")]
        if kind == "foliage": n, t, tint, sm, wind, cut = p; out.append("|".join((n, kind, t, tint, sm, "0", "0", wind, cut, "1")))
        else: n, t, tint, sm, me, bu, glow, tile = (p + ["0", "1", "0", "1"][len(p) - 4:])[:8]; out.append("|".join((n, kind, t, tint, sm, me, bu, glow, "0", tile)))
    return out
rows = L("solid", """
B_Paint|Paint|1.22 1.22 1.22|.30|0|.8|0|2.2
B_Wood|Wood|1.22 1.22 1.22|.38|0|.8|0|2.0
B_Timber|Timber|1.42 1.42 1.42|.18|0|1|0|2.0
B_Boards|OldBoards|1.75 1.75 1.75|.15|0|1|0|2.4
B_Cloth|Cloth|1.22 1.22 1.22|.06|0|1|0|1.1
B_Weave|Weave|1.2 1.2 1.2|.05|0|1.1|0|1.4
B_Linen|Linen|1.18 1.18 1.18|.08|0|1|0|1.0
B_Knit|Knit|1.32 1.32 1.32|.04|0|1.2|0|.7
B_Plush|Plush|1.32 1.32 1.32|.03|0|1.2|0|1.2
B_Leather|Leather|1.22 1.22 1.22|.45|0|1|0|.9
B_Quilted|Quilted|1.38 1.38 1.38|.42|0|1|0|1.5
B_Plastic|Cap|1.12 1.12 1.12|.72|0|.12|0|2.0
B_Soft|Cap|1.12 1.12 1.12|.38|0|.35|0|1.4
B_Rubber|Cap|1.12 1.12 1.12|.45|0|.5|0|1.0
B_Metal|Brushed|1.25 1.25 1.25|.62|.75|.5|0|1.6
B_Enamel|Cap|1.15 1.15 1.15|.80|.12|.08|0|2.0
B_Glaze|Cap|1.12 1.12 1.12|.82|0|.12|0|1.6
B_Stone|Rock|1.6 1.6 1.6|.16|0|1.1|0|1.8
B_Crag|Crag|1.72 1.72 1.72|.14|0|1.3|0|2.6
B_Block|Castle|1.5 1.5 1.5|.12|0|1.2|0|2.4
B_Brick|BrickPale|1.48 1.48 1.48|.10|0|1.1|0|2.4
B_Concrete|/Concrete034|1.5 1.5 1.5|.14|0|1|0|2.0
B_Plaster|/Plaster001|1.12 1.12 1.12|.08|0|1|0|3.0
B_Marble|Marble|1.12 1.12 1.12|.82|0|.3|0|2.0
B_Foil|Foil|1.12 1.12 1.12|.78|.8|1.3|0|1.4
B_Sand|Sand|1.3 1.3 1.3|.08|0|1.2|0|2.2
B_Snow|Snow|1.06 1.06 1.06|.25|0|1|0|3.0
B_Moon|Moon|1.55 1.55 1.55|.06|0|1.3|0|4.0
B_Feather|Feather|1.18 1.18 1.18|.12|0|1|0|.55
B_Fur|Fur|1.28 1.28 1.28|.06|0|1.1|0|.5
B_Hide|Hide|1.22 1.22 1.22|.22|0|1.1|0|1.0
B_Paper|Paper|1.06 1.06 1.06|.12|0|1|0|1.0
B_Card|Card|1.5 1.5 1.5|.10|0|.7|0|1.0
B_Pumpkin|Pumpkin|1.12 1.12 1.12|.50|0|1|0|1.0
B_Bark|Bark|1.8 1.8 1.8|.08|0|1.3|0|2.4
B_Leaf|HedgeLeaves|3.6 3.6 3.6|.08|0|1|0|1.8
B_Swirl|Swirl|1.08 1.08 1.08|.85|0|0|0|1.0
B_Petal|Petal|1.2 1.2 1.2|.25|0|0|0|1.0
B_Wicker|Wicker|2.0 2.0 2.0|.2|0|1.2|0|.8
B_Tread|Tread|1.38 1.38 1.38|.55|.6|1.2|0|1.0
B_Stripe|WallStripe|1.08 1.08 1.08|.08|0|.8|0|3.2
B_Damask|WallDamask|1.10 1.10 1.10|.12|0|1|0|3.2
B_Stars|WallStar|1.08 1.08 1.08|.08|0|.8|0|3.4
B_Spots|WallSpot|1.08 1.08 1.08|.08|0|.8|0|3.0
B_Tile|Tile|1.12 1.12 1.12|.80|0|1|0|3.0
B_TileSmall|TileSmall|1.12 1.12 1.12|.78|0|1|0|2.0
B_Terrazzo|Terrazzo|1.18 1.18 1.18|.48|0|.4|0|2.4
B_CarpetTile|CarpetTile|1.62 1.62 1.62|.04|0|1.2|0|2.0
G_FloorOak|FloorOak|1 1 1|.45|0|.7|0|4.0
G_FloorPine|FloorPine|1 1 1|.40|0|.8|0|4.0
G_FloorOld|FloorOld|1.1 1.05 1.05|.32|0|1.1|0|3.6
G_FloorParquet|FloorParquet|1.15 1.1 1.05|.55|0|.8|0|3.0
G_FloorHerring|FloorHerring|1 1 1|.45|0|.7|0|3.6
G_TilePool|TilePool|1 1 1|.85|0|1|0|3.0
G_TileCheck|TileCheck|1.05 1.05 1.05|.85|0|.5|0|3.0
G_GrassGround|/Grass004|1 1 1|.06|0|1|0|4.0
G_Mossy|Mossy|.95 1 .9|.06|0|1.2|0|4.0
G_LeafLitter|LeafLitter|1 1 1|.06|0|1.3|0|3.4
G_Beach|Sand|1.18 1.10 .95|.10|0|1.3|0|4.0
G_BeachWet|SandRipple|.92 .84 .70|.45|0|1.3|0|4.0
G_Sand|Sand|1.18 1.08 .90|.08|0|1.2|0|2.0
G_Snow|Snow|1.05 1.06 1.10|.30|0|1.1|0|3.0
G_Ice|Ice|1.02 1.18 1.30|.92|.05|.5|0|3.0
G_Marble|Marble|1.10 1.08 1.04|.85|0|.3|0|2.0
G_MarbleDark|MarbleDark|1 1 1|.88|0|.2|0|2.0
G_Oak|Wood|1.10 .84 .56|.40|0|.8|0|2.0
G_OakDark|Wood|.62 .42 .27|.45|0|.8|0|2.0
G_Pine|Wood|1.22 1.02 .74|.32|0|.8|0|2.0
G_Walnut|Walnut|1.05 1 .95|.60|0|.6|0|1.6
G_Chrome|Cap|.96 .98 1.0|.92|.95|.05|0|2.0
G_Steel|Brushed|1.05 1.08 1.12|.68|.9|.5|0|1.6
G_Gold|Cap|1.10 .82 .30|.86|.92|.12|0|2.0
G_Copper|Cap|1.05 .56 .36|.82|.9|.12|0|2.0
G_Rust|Flaky|.95 .62 .5|.25|.35|1|0|1.4
G_PlRed|Cap|.92 .13 .13|.74|0|.1|0|2.0
G_PlBlue|Cap|.14 .40 .90|.74|0|.1|0|2.0
G_PlYellow|Cap|1.10 .84 .14|.74|0|.1|0|2.0
G_PlGreen|Cap|.22 .68 .28|.74|0|.1|0|2.0
G_PlOrange|Cap|1.08 .48 .10|.74|0|.1|0|2.0
G_PlPink|Cap|1.08 .46 .66|.74|0|.1|0|2.0
G_PlPurple|Cap|.56 .32 .82|.74|0|.1|0|2.0
G_PlWhite|Cap|1.12 1.11 1.08|.70|0|.1|0|2.0
G_PlGrey|Cap|.52 .54 .58|.62|0|.15|0|2.0
G_PlBlack|Cap|.11 .11 .13|.70|0|.15|0|2.0
G_Matt|Cap|.10 .10 .11|.15|0|.5|0|1.0
G_ClWhite|Linen|1.16 1.14 1.08|.06|0|1|0|1.0
G_ClCream|Linen|1.14 1.04 .86|.06|0|1|0|1.0
G_ClRed|Cloth|.92 .15 .16|.08|0|1|0|1.0
G_ClBlue|Cloth|.20 .36 .82|.08|0|1|0|1.0
G_ClYellow|Cloth|1.18 .86 .22|.08|0|1|0|1.0
G_ClGreen|Cloth|.24 .56 .28|.08|0|1|0|1.0
G_ClPurple|Cloth|.46 .24 .62|.08|0|1|0|1.0
G_ClPink|Cloth|1.12 .58 .70|.08|0|1|0|1.0
G_ClBlack|Cloth|.14 .14 .16|.08|0|1|0|1.0
G_KnitRed|Knit|1.10 .18 .18|.04|0|1.2|0|.5
G_KnitWhite|Knit|1.34 1.32 1.26|.04|0|1.2|0|.5
G_KnitBlue|Knit|.34 .72 1.12|.04|0|1.2|0|.5
G_Plaid|Plaid|1 1 1|.05|0|1|0|1.4
G_TeaTowel|TeaTowel|1.08 1.08 1.06|.06|0|1|0|1.4
G_LeatherBrown|Leather|.62 .38 .24|.42|0|1|0|.9
G_LeatherBlack|Leather|.17 .16 .17|.48|0|1|0|.9
G_LeatherRed|Leather|.78 .14 .13|.48|0|1|0|.9
G_Pages|Paper|1.06 1.02 .90|.08|0|.8|0|.3
G_Paper|Paper|1.08 1.08 1.06|.12|0|.8|0|1.0
G_Card|Card|1.08 1.02 .92|.08|0|.8|0|1.0
G_Cork|Cork|1 1 1|.06|0|1|0|1.0
G_Rope|Rope|1.3 1.1 .82|.06|0|1.2|0|.35
G_Wicker|Wicker|1.05 1 .92|.18|0|1.2|0|.8
G_Basket|Basket|1.05 1 .92|.15|0|1.2|0|.8
G_Crag|Crag|1 .98 .94|.16|0|1.3|0|2.6
G_Castle|Castle|1 .98 .94|.12|0|1.2|0|2.4
G_Moon|Moon|1 1 1.02|.06|0|1.3|0|3.0
G_Foil|Foil|1.12 .88 .38|.82|.85|1.4|0|1.2
G_FoilSilver|Foil|1.05 1.08 1.12|.84|.9|1.4|0|1.2
G_CandyRed|CandyRed|1 1 1|.80|0|0|0|.8
G_CandyGreen|CandyGreen|1 1 1|.80|0|0|0|.8
G_Icing|Icing|1 1 1|.55|0|1|0|.9
G_IcingWhite|Cap|1.14 1.12 1.08|.50|0|.5|0|1.0
G_IcingPink|Cap|1.12 .62 .74|.55|0|.5|0|1.0
G_Choc|Choc|1.05 1 1|.62|0|.8|0|1.0
G_Ginger|Ginger|1 1 1|.12|0|1|0|1.0
G_Crust|Crust|1 1 1|.22|0|1|0|1.2
G_Crumb|Crumb|1 1 1|.05|0|1|0|.8
G_Cheese|Cap|1.10 .80 .26|.42|0|.4|0|1.0
G_Melon|Melon|1 1 1|.55|0|0|0|1.0
G_MelonFlesh|Crumb|1.0 .24 .30|.45|0|.6|0|.8
G_Pineapple|Pineapple|1 1 1|.28|0|1|0|1.0
G_Cream|Cap|1.12 1.05 .88|.40|0|.4|0|1.0
G_Pictures|Pictures|1 1 1|.30|0|0|0|1
G_Screen|Pictures|1 1 1|.85|0|0|.75|1
G_GlowWarm|-|1.0 .80 .45|.5|0|0|1.1|1
G_GlowWhite|-|1.0 .98 .92|.5|0|0|1.0|1
G_GlowFlame|-|1.0 .55 .12|.4|0|0|1.6|1
G_GlowGreen|-|.35 1.0 .45|.6|0|0|1.0|1
G_GlowRed|-|1.0 .22 .18|.6|0|0|1.0|1
G_GlowBlue|-|.40 .80 1.0|.6|0|0|.9|1
G_Pane|Cap|.62 .82 .96|.95|.15|.05|.18|2.0
G_Bone|Cap|1.10 1.02 .84|.30|0|.8|0|.8
G_Tooth|Cap|1.14 1.12 1.02|.60|0|.2|0|1
G_EyeWhite|-|.97 .97 .96|.90|0|0|0|1
G_Coal|Rock|.18 .18 .20|.35|0|1.4|0|.4
G_Carrot|Cap|1.08 .50 .12|.35|0|.8|0|.5
G_Tyre|Tyre|1 1 1|.22|0|1|0|1
G_Skin|Cap|1.12 .78 .62|.32|0|.3|0|1
G_SkinDark|Cap|.56 .36 .25|.35|0|.3|0|1
G_FurGrey|Fur|.72 .72 .76|.06|0|1.1|0|.5
G_FurWhite|Fur|1.36 1.36 1.36|.06|0|1|0|.5
G_FurYellow|Fur|1.35 1.02 .22|.06|0|1|0|.5
G_FurBlack|Fur|.22 .21 .23|.10|0|1.1|0|.5
G_FurOrange|Fur|1.2 .52 .14|.06|0|1.1|0|.5
G_FurDark|Fur|.48 .30 .18|.06|0|1.1|0|.5
G_Hide|Hide|.74 .74 .80|.22|0|1.1|0|1
G_HidePink|Hide|1.18 .72 .72|.25|0|.7|0|1
G_BookRed|Cloth|.76 .20 .18|.12|0|.8|0|.8
G_BookBlue|Cloth|.20 .34 .62|.12|0|.8|0|.8
G_BookGreen|Cloth|.22 .46 .32|.12|0|.8|0|.8
G_BookMustard|Cloth|1.0 .72 .26|.12|0|.8|0|.8
G_BookPlum|Cloth|.48 .24 .46|.12|0|.8|0|.8
G_BookCream|Cloth|1.12 1.02 .82|.12|0|.8|0|.8
G_BookTeal|Cloth|.18 .54 .58|.12|0|.8|0|.8
G_Pumpkin|Pumpkin|1.10 .50 .12|.50|0|1|0|1
G_Apple|Pumpkin|.92 .16 .14|.78|0|.2|0|1
G_Banana|Cap|1.12 .88 .24|.45|0|.4|0|1
G_Earth|Earth|1 1 1|.30|0|0|.75|1
G_CastlePink|Castle|1.6 1.1 1.3|.12|0|1|0|2.4
G_PineCore|HedgeLeaves|.55 .75 .62|.05|0|1|0|1.4
G_FeatherRed|Feather|1.05 .20 .16|.15|0|1|0|.4
G_FeatherBlue|Feather|.16 .40 .95|.15|0|1|0|.4
G_FeatherGreen|Feather|.22 .72 .30|.15|0|1|0|.4
G_FeatherYellow|Feather|1.18 .92 .24|.15|0|1|0|.4
G_FeatherWhite|Feather|1.18 1.18 1.18|.12|0|1|0|.4
G_FeatherGrey|Feather|.66 .70 .76|.12|0|1|0|.4
G_CloudWhite|Cap|1.15 1.15 1.18|.05|0|.6|.25|4
""") + L("foliage", """
G_PineSpray|PineSpray|1 1 1|.12|.5|.4
G_SnowSpray|SnowSpray|1.05 1.05 1.08|.2|.4|.4
G_Palm|Palm|1 1 1|.2|.8|.4
G_AutumnSpray|AutumnSpray|1 1 1|.12|1|.4
G_Fern|Palm|.72 .95 .70|.12|.5|.4
""")
mine = {r.split("|")[0] for r in rows}; old = [l for l in open(LIST).read().split("\n") if l.strip() and l.split("|")[0] not in mine and not l.startswith("B_")]
TILES = dict(G_Bark=2.6)
with open(LIST, "w", newline="\n") as f: f.write("\n".join(old + rows) + "\n")
print("MATERIALS", len(old), "+", len(rows), "TEXTURES", len(os.listdir(TEX)))
