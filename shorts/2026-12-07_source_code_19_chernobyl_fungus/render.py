"""SC#19 Chernobyl black mould — full render. Own code, every pixel.
usage: python3 render.py frames <i0> <i1> <out.mp4>   (render frame range into an mp4 segment)
       python3 render.py still <t> <out.png>
Scenes timed to timeline.json (VO take 1)."""
import sys, json, math, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy.ndimage import gaussian_filter
from scipy.spatial import cKDTree

W, H, FPS = 1080, 1920, 30
FD = '/mnt/user-data/uploads/Mathematics_And_Nature/_assets/fonts/'
TL = json.load(open('timeline.json')); L = {l['id']: l for l in TL['lines']}
TOT = TL['total']
def font(sz, f='Poppins-ExtraBold.ttf'): return ImageFont.truetype(FD + f, sz)
FONTS = {}
def F(sz, f='Poppins-ExtraBold.ttf'):
    k = (sz, f)
    if k not in FONTS: FONTS[k] = font(sz, f)
    return FONTS[k]
def ease(x): x = min(1, max(0, x)); return x * x * (3 - 2 * x)
GREEN = (150, 255, 120); CYAN = (90, 230, 255); WHITE = (255, 255, 255); AMBER = (255, 190, 90); RED = (255, 95, 85)

# ---------------- procedural pieces ----------------
def fbm(h, w, seed, oct=6):
    r = np.random.default_rng(seed); out = np.zeros((h, w), np.float32); amp = 1.0
    for o in range(oct):
        g = max(2, int(4 * 2 ** o)); n = r.standard_normal((g * 2, g)).astype(np.float32)
        out += amp * np.array(Image.fromarray(n).resize((w, h), Image.BICUBIC)); amp *= 0.55
    return (out - out.min()) / (out.max() - out.min())

def colony(seed, src, roots, n_attr, step, region, bias=0.35, sym=False, infl=0.09):
    """2D space colonisation (unit coords, y scaled by H/W aspect). Returns nodes (N,2), parent, cnt."""
    rng = np.random.default_rng(seed)
    A = region(rng, n_attr)
    nodes = [np.array(r, float) for r in roots]; parent = [-1] * len(roots)
    alive = np.ones(len(A), bool); kill = step * 2.2
    for it in range(700):
        if not alive.any(): break
        P = np.array(nodes); idx = np.where(alive)[0]
        dmin, near = cKDTree(P).query(A[idx])
        alive[idx[dmin < kill]] = False
        m = dmin < infl; grow = {}
        for a, n in zip(idx[m], near[m]):
            v = A[a] - P[n]; v /= np.linalg.norm(v) + 1e-9; grow.setdefault(n, []).append(v)
        if not grow: break
        added = 0
        for n, vs in grow.items():
            v = np.mean(vs, 0)
            if src is not None and not sym:
                tow = np.array(src) - P[n]; tow /= np.linalg.norm(tow) + 1e-9; v = v + bias * tow
            v = v + rng.normal(0, 0.12, 2); v /= np.linalg.norm(v) + 1e-9
            q = P[n] + step * v
            if src is not None and np.hypot(*(q - np.array(src))) < 0.028: continue
            nodes.append(q); parent.append(n); added += 1
        if added == 0: break
    nodes = np.array(nodes); parent = np.array(parent)
    cnt = np.ones(len(nodes))
    for i in range(len(nodes) - 1, 0, -1):
        if parent[i] >= 0: cnt[parent[i]] += cnt[i]
    # hairs (fine side threads) for a fuzzy, mould-like look
    hairs = []
    for i in range(len(nodes)):
        if parent[i] >= 0 and rng.random() < 0.45:
            a = rng.random() * 6.283; l = step * (0.6 + 1.6 * rng.random())
            hairs.append((i, np.cos(a) * l, np.sin(a) * l))
    return dict(nodes=nodes, parent=parent, cnt=cnt, hairs=hairs)

def draw_colony(col, frac, box, scale_w, src_px, SS=2, rim_k=5.0, pale=False):
    """Render a colony grown to fraction frac into box=(x0,y0,w,h) px. Returns (body, rim, tips) float arrays HxW in [0,1] (1x)."""
    x0, y0, bw, bh = box
    n = len(col['nodes']); k = max(len(col['nodes']) - len(col['parent'][col['parent'] < 0]), 1)
    nmax = int(np.clip(frac, 0, 1) * n)
    body = Image.new('L', (W * SS, H * SS), 0); rim = Image.new('L', (W * SS, H * SS), 0); tip = Image.new('L', (W * SS, H * SS), 0)
    bd, rd, td = ImageDraw.Draw(body), ImageDraw.Draw(rim), ImageDraw.Draw(tip)
    N = col['nodes']; P = col['parent']; C = col['cnt']
    def px(p): return ((x0 + p[0] * bw) * SS, (y0 + p[1] * bw) * SS)   # same scale x and y (bw)
    sx, sy = src_px if src_px else (W / 2, -9999)
    haschild = np.zeros(n, bool)
    for i in range(1, nmax):
        p = P[i]
        if p < 0: continue
        haschild[p] = True
        a, b = px(N[p]), px(N[i]); wpx = max(1.2, scale_w * C[i] ** 0.42) * SS
        bd.line([a, b], fill=255, width=int(wpx))
        if wpx > 3: hr = wpx / 2; bd.ellipse([b[0] - hr, b[1] - hr, b[0] + hr, b[1] + hr], fill=255)
        dist = math.hypot(b[0] / SS - sx, b[1] / SS - sy) / W
        to = np.array([sx * SS - b[0], sy * SS - b[1]]); to /= np.linalg.norm(to) + 1e-9; off = to * wpx * 0.3
        rd.line([(a[0] + off[0], a[1] + off[1]), (b[0] + off[0], b[1] + off[1])], fill=int(255 * math.exp(-dist * rim_k)), width=max(1, int(wpx * 0.25)))
    for (i, dx, dy) in col['hairs']:
        if i < nmax:
            a = px(N[i]); bd.line([a, (a[0] + dx * bw * SS * 0.6, a[1] + dy * bw * SS * 0.6)], fill=110, width=max(1, SS // 2))
    for i in range(1, nmax):
        if P[i] >= 0 and not haschild[i]:
            b = px(N[i]); dist = math.hypot(b[0] / SS - sx, b[1] / SS - sy) / W; r = (2.5 + 2.5 * math.exp(-dist * 4)) * SS
            td.ellipse([b[0] - r, b[1] - r, b[0] + r, b[1] + r], fill=int(110 + 145 * math.exp(-dist * 3)))
    ntips = int(((~haschild[:nmax]) & (P[:nmax] >= 0)).sum())
    out = [np.asarray(im.reduce(SS), np.float32) / 255.0 for im in (body, rim, tip)]
    return out[0], out[1], out[2], ntips

# ---------------- backgrounds (built once) ----------------
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
_cache = {}
def wall_bg(src, seed=3, warm=1.0):
    key = ('wall', tuple(src), seed)
    if key in _cache: return _cache[key]
    tex = fbm(H, W, seed); grain = np.random.default_rng(seed).random((H, W)).astype(np.float32) * 0.05
    sx, sy = src; d = np.hypot(xx - sx, yy - sy) / W
    light = 0.06 + 1.2 * np.exp(-d * 2.6) + 0.55 * np.exp(-d * 9)
    gy, gx = np.gradient(gaussian_filter(tex, 2))
    lx, ly = (sx - xx) / (d * W + 1), (sy - yy) / (d * W + 1)
    shade = np.clip(1 + 9 * (gx * lx + gy * ly), 0.5, 1.6)
    wall = (0.2 + 0.55 * tex + grain) * light * shade
    img = np.stack([wall * (0.55 + 0.25 * np.exp(-d * 4)), wall * (0.62 + 0.38 * np.exp(-d * 3)), wall * (0.70 - 0.25 * np.exp(-d * 4))], -1)
    crack = Image.new('L', (W, H), 0); cd = ImageDraw.Draw(crack); r = np.random.default_rng(seed + 7)
    for k in range(6):
        p = r.random(2) * [W, H]; ang = r.random() * 6.28
        for s in range(90):
            ang += r.normal(0, 0.35); q = p + 14 * np.array([np.cos(ang), np.sin(ang)])
            cd.line([tuple(p), tuple(q)], fill=200, width=int(2 + 2 * r.random())); p = q
    crack = np.asarray(crack.filter(ImageFilter.GaussianBlur(1.2)), np.float32) / 255.0
    img *= (1 - 0.7 * crack)[..., None]
    _cache[key] = (img.astype(np.float32), d.astype(np.float32)); return _cache[key]

def speck(img, d, strength=1.0, t=0.0):
    flick = 1 + 0.08 * math.sin(t * 13) + 0.05 * math.sin(t * 29)
    core = np.exp(-(d / 0.012) ** 2)
    halo = np.exp(-d * 14) * 0.9 + np.exp(-d * 40) * 1.5
    img += strength * flick * (core[..., None] * np.array([1.0, 1.0, 0.85], np.float32) * 2.5 + halo[..., None] * np.array([0.55, 1.0, 0.45], np.float32) * 0.55)
    return img

def composite_mould(img, body, rim, tip, pale=False):
    shadow = gaussian_filter(body, 8)
    img *= (1 - 0.5 * shadow)[..., None]
    col = np.array([0.72, 0.66, 0.55], np.float32) if pale else np.array([0.012, 0.014, 0.012], np.float32)
    img[:] = img * (1 - body[..., None]) + col * body[..., None]
    img += rim[..., None] * np.array([0.30, 0.85, 0.45], np.float32) * 0.5
    img += tip[..., None] * np.array([0.45, 1.0, 0.6], np.float32) * (0.25 if pale else 0.55)
    return img

def finish(img, bloom=0.9):
    hi = np.clip(img - 0.85, 0, None)
    small = hi[::4, ::4]
    b1 = np.stack([gaussian_filter(small[..., c], 10) for c in range(3)], -1)
    b2 = np.stack([gaussian_filter(small[..., c], 3) for c in range(3)], -1)
    b = np.asarray(Image.fromarray(np.clip((b1 * 0.9 + b2 * 0.5) * 255 / 4, 0, 255).astype(np.uint8)).resize((W, H), Image.BILINEAR), np.float32) / 255 * 4
    img = img + b * bloom
    vig = 1 - 0.5 * (np.hypot((xx - W / 2) / W, (yy - H / 2) / H) * 1.4) ** 2
    img = img * vig[..., None]
    img = 1 - np.exp(-img * 1.75)
    return Image.fromarray((np.clip(img, 0, 1) ** 0.95 * 255).astype(np.uint8))

# ---------------- colonies (built once, deterministic) ----------------
SRC1 = (0.55, 0.40 * H / W)   # in units of W
def reg_cone(root, src, spread):
    def f(rng, n):
        t = rng.random(n) ** 0.8
        c = np.array(root)[None] * (1 - t[:, None]) + np.array(src)[None] * t[:, None]
        wd = spread * (0.06 + 0.30 * np.sin(np.pi * np.clip(t, 0, 1)) ** 0.8)
        A = c + rng.normal(0, 1, (n, 2)) * wd[:, None] * [1, 1.2]
        keep = (np.hypot(A[:, 0] - src[0], A[:, 1] - src[1]) > 0.04) & (A[:, 1] > src[1] - 0.06)
        return A[keep]
    return f
COL = {}
def get_col(name):
    if name in COL: return COL[name]
    if name == 'hero':
        c = colony(19, SRC1, [(0.40, 1.02 * H / W)], 900, 0.011, reg_cone((0.40, 1.02 * H / W), SRC1, 0.6))
    elif name.startswith('wall'):
        k = int(name[4:]); r = np.random.default_rng(100 + k)
        s = (0.5, 0.25); root = (0.5 + r.normal(0, 0.15), 0.95)
        c = colony(200 + k, s, [root], 260, 0.03, reg_cone(root, s, 0.8))
    elif name.startswith('dish'):
        k = int(name[4:])
        def disc(rng, n):
            a = rng.random(n) * 6.283; rr = 0.46 * np.sqrt(rng.random(n)); return np.c_[0.5 + rr * np.cos(a), 0.5 + rr * np.sin(a)]
        if k < 2:   # leans toward a source on the right
            def disc_b(rng, n):
                A = disc(rng, n * 3); w = np.exp((A[:, 0] - 0.5) * 7.0); keep = rng.random(len(A)) < w / w.max(); return A[keep][:n]
            c = colony(300 + k, (1.0, 0.5), [(0.42, 0.5)], 420, 0.018, disc_b, bias=0.7, infl=0.2)
        else:
            c = colony(302, None, [(0.5, 0.5)], 420, 0.018, disc, sym=True, infl=0.12)
    elif name in ('black', 'pale', 'iss'):
        def disc(rng, n):
            a = rng.random(n) * 6.283; rr = 0.46 * np.sqrt(rng.random(n)); return np.c_[0.5 + rr * np.cos(a), 0.5 + rr * np.sin(a)]
        c = colony({'black': 401, 'pale': 402, 'iss': 403}[name], None, [(0.5, 0.5)], 500, 0.017, disc, sym=True, infl=0.12)
    if name == 'dome':
        def half(rng, n):
            a = rng.random(n) * 3.1416; rr = 0.5 * np.sqrt(rng.random(n)); return np.c_[0.5 + rr * np.cos(a), 0.5 - rr * np.sin(a) * 0.85]
        c = colony(501, None, [(0.08, 0.5), (0.3, 0.5), (0.7, 0.5), (0.92, 0.5)], 900, 0.014, half, sym=True, infl=0.1)
    COL[name] = c; return c

# ---------------- text helpers ----------------
def caption(dr, parts, y=1450, size=50, band=True):
    """parts = [(text, colour)]; one centered line with a dark band."""
    f = F(size); tw = sum(dr.textlength(t, font=f) for t, _ in parts)
    while tw > 800 and size > 30:
        size -= 2; f = F(size); tw = sum(dr.textlength(t, font=f) for t, _ in parts)
    x = (W - tw) / 2
    if band: dr.rounded_rectangle([x - 26, y - 14, x + tw + 26, y + size * 1.32], 20, fill=(0, 0, 0, 150))
    for t, c in parts:
        dr.text((x, y), t, font=f, fill=c); x += dr.textlength(t, font=f)
def small_center(dr, text, y, size=28, fill=(225, 230, 225), f='Poppins-SemiBold.ttf'):
    fo = F(size, f); dr.text(((W - dr.textlength(text, font=fo)) / 2, y), text, font=fo, fill=fill)
def tag(dr):
    t = 'SOURCE CODE #19'; f = F(32); dr.text((W - 60 - dr.textlength(t, font=f), 170), t, font=f, fill=CYAN)
def pill(dr, text, x, y, col, size=30, bg=(0, 0, 0, 170)):
    f = F(size); tw = dr.textlength(text, font=f)
    dr.rounded_rectangle([x, y, x + tw + 36, y + size * 1.6], 16, fill=bg, outline=col, width=3)
    dr.text((x + 18, y + size * 0.22), text, font=f, fill=col); return x + tw + 36
def alpha_layer(): return Image.new('RGBA', (W, H), (0, 0, 0, 0))

def caption_for(t):
    C = [
        ('L04', [('LATE 1990s: ', WHITE), ('ON THE REACTOR WALLS', GREEN)]),
        ('L05', [('2 OF 3 TESTS ', GREEN), ('GREW TOWARD IT', WHITE)]),
        ('L06', [('LIKE A PLANT ', WHITE), ('LEANING TO THE SUN', AMBER)]),
        ('L07', [('MELANIN: ', GREEN), ('THE DARK COLOUR IN YOUR SKIN', WHITE)]),
        ('L08', [('LIKE A ', WHITE), ('SOLAR PANEL', AMBER), ('?', WHITE)]),
        ('L09', [('BLACK ', WHITE), ('GREW FASTER', GREEN)]),
        ('L09b', [('PALE: ', WHITE), ('NO BOOST', RED)]),
        ('L10', [('2018: SAME MOULD ', WHITE), ('IN SPACE', CYAN)]),
        ('L11', [('GREW ', WHITE), ('1.21×', GREEN), (' AS FAST', WHITE)]),
        ('L12', [('A LITTLE ', WHITE), ('LESS RADIATION', GREEN), (' UNDER IT', WHITE)]),
        ('L13', [('A SHIELD THAT ', WHITE), ('GROWS ITSELF', GREEN), ('?', WHITE)]),
        ('L14', [('NOT PROVEN ', RED), ('YET', WHITE)]),
        ('L15', [('STILL ', WHITE), ('REACHING FOR THE GLOW', GREEN)]),
    ]
    cur = None
    for k, parts in C:
        if t >= L[k]['start'] - 0.05: cur = (k, parts)
    if cur and t <= L[cur[0]]['end'] + 0.6: return cur[1]
    return None

# ---------------- scenes ----------------
def scene_wall(t, frac, zoom=1.0, hook=False, counter=True):
    sx, sy = SRC1[0] * W, SRC1[1] * W
    img, d = wall_bg((sx, sy)); img = img.copy()
    col = get_col('hero')
    body, rim, tip, ntips = draw_colony(col, frac, (0, 0, W, H), 3.75, (sx, sy))
    img = composite_mould(img, body, rim, tip)
    img = speck(img, d, 1.0, t)
    im = finish(img)
    if zoom != 1.0:
        zw, zh = int(W / zoom), int(H / zoom); cx, cy = sx, sy
        x0 = int(np.clip(cx - zw * (cx / W), 0, W - zw)); y0 = int(np.clip(cy - zh * (cy / H), 0, H - zh))
        im = im.crop((x0, y0, x0 + zw, y0 + zh)).resize((W, H), Image.BICUBIC)
    lay = alpha_layer(); dr = ImageDraw.Draw(lay)
    cx, cy = sx, sy
    if zoom != 1.0: cx, cy = (sx - x0) * zoom, (sy - y0) * zoom
    dr.ellipse([cx - 62, cy - 62, cx + 62, cy + 62], outline=(90, 230, 255, 230), width=5)
    return im, lay, dr, ntips

def hook_text(dr, a=255):
    f = F(80); y = 250
    for ln in [[('THIS MOULD GROWS', WHITE)], [('TOWARD ', WHITE), ('RADIATION', GREEN)]]:
        tw = sum(dr.textlength(w, font=f) for w, _ in ln); x = (W - tw) / 2
        for w, c in ln:
            dr.text((x + 3, y + 4), w, font=f, fill=(0, 0, 0, int(a * 0.6))); dr.text((x, y), w, font=f, fill=c + (a,)); x += dr.textlength(w, font=f)
        y += 98
    sub = 'C H E R N O B Y L   ·   R E A C T O R   4'; fo = F(28, 'Poppins-SemiBold.ttf')
    dr.text(((W - dr.textlength(sub, font=fo)) / 2, y + 18), sub, font=fo, fill=(225, 230, 225, a))

def counter(dr, n, y=1440, label='GROWING TIPS, ALL REACHING'):
    fc = F(64); s = f'{n:,}'; dr.text(((W - dr.textlength(s, font=fc)) / 2, y), s, font=fc, fill=GREEN)
    small_center(dr, label, y + 80, 32, (235, 240, 235), 'Poppins-ExtraBold.ttf')

F0 = 0.90   # growth fraction at frame 0 (and at the very last frame -> loop)
def S1(t):  # 0 -> L04 start: hook, answer
    frac = F0 + (1 - F0) * ease(t / 7.0)
    im, lay, dr, ntips = scene_wall(t, frac, zoom=1.0 + 0.04 * ease(t / 10))
    if t < L['L03']['start']:
        hook_text(dr)
        counter(dr, ntips)
    else:
        caption(dr, [('DOES IT ', WHITE), ('EAT', GREEN), (' RADIATION?', WHITE)], y=300, size=62, band=False)
        if t > L['L03b']['start'] - 0.05:
            x = pill(dr, 'MAYBE', 220, 430, GREEN, 40); pill(dr, 'NOT PROVEN YET', x + 20, 430, RED, 40)
    return im, lay, dr

def S8(t):  # last scene: back to the wall, ends exactly on frame 0
    t0 = L['L15']['start'] - 0.3; u = (t - t0) / (TOT - t0)
    frac = 0.78 + (F0 - 0.78) * ease(u)
    im, lay, dr, ntips = scene_wall(t, frac)
    if u > 0.82: hook_text(dr, int(255 * ease((u - 0.82) / 0.18))); counter(dr, ntips)
    else: caption(dr, [('STILL ', WHITE), ('REACHING FOR THE GLOW', GREEN)], y=1440)
    return im, lay, dr

def S2(t):  # wide wall, many colonies, late 1990s
    t0 = L['L04']['start'] - 0.3; u = (t - t0) / (L['L05']['start'] - t0)
    sx, sy = W * 0.5, H * 0.33
    img, d = wall_bg((sx, sy), seed=11); img = img.copy()
    B = np.zeros((H, W), np.float32); R = B.copy(); T = B.copy()
    spots = [(60, 760, 420), (560, 820, 440), (300, 1150, 480), (-40, 1300, 420), (680, 1250, 420)]
    for k, (x0, y0, s) in enumerate(spots):
        b, r, tp, _ = draw_colony(get_col(f'wall{k}'), 0.25 + 0.75 * ease(u * 1.3 - k * 0.08), (x0, y0 - s * 0.6, s, s), 2.6, (sx, sy), SS=1, rim_k=3)
        B = np.maximum(B, b); R = np.maximum(R, r); T = np.maximum(T, tp)
    img = composite_mould(img, B, R, T)
    img = speck(img, d, 0.6, t)
    im = finish(img); lay = alpha_layer(); dr = ImageDraw.Draw(lay)
    small_center(dr, 'OUR 3D MODEL · NOT TO SCALE', 1560, 24, (200, 205, 200))
    return im, lay, dr

def dish_img(img, cx, cy, R, kind='dark'):
    d = np.hypot(xx - cx, yy - cy)
    inside = np.clip((R - d) / 3, 0, 1)
    agar = np.array([0.10, 0.12, 0.10], np.float32) if kind == 'dark' else np.array([0.13, 0.14, 0.18], np.float32)
    shade = 0.75 + 0.35 * np.clip(1 - d / R, 0, 1)
    img[:] = img * (1 - inside[..., None]) + (agar * shade[..., None]) * inside[..., None]
    ring = np.exp(-((d - R) / 4) ** 2); spec = np.clip(np.cos(np.arctan2(yy - cy, xx - cx) + 2.2), 0, 1) ** 6
    img += (ring * (0.25 + 0.9 * spec))[..., None] * np.array([0.8, 0.9, 1.0], np.float32)
    shadow = np.exp(-np.clip(d - R, 0, None) / 18) * (d > R)
    img *= (1 - 0.4 * shadow)[..., None]
    return img

def lab_bg(seed=5):
    key = ('lab', seed)
    if key in _cache: return _cache[key]
    tex = fbm(H, W, seed, 5)
    base = 0.05 + 0.06 * tex + 0.10 * np.exp(-((yy - H * 0.45) / (H * 0.5)) ** 2)
    img = np.stack([base * 0.8, base * 0.9, base * 1.05], -1).astype(np.float32)
    _cache[key] = img; return img

def pellet(img, x, y, t, s=1.0):
    d = np.hypot(xx - x, yy - y) / W
    return speck(img, d, 0.55 * s, t)

def S3(t):  # three dishes, radiotropism
    t0 = L['L05']['start'] - 0.3; u = (t - t0) / (L['L07']['start'] - t0)
    img = lab_bg().copy()
    dishes = [(450, 500), (450, 920), (450, 1340)]; R = 185
    for k, (cx, cy) in enumerate(dishes):
        img = dish_img(img, cx, cy, R)
    B = np.zeros((H, W), np.float32); Rm = B.copy(); T = B.copy()
    for k, (cx, cy) in enumerate(dishes):
        b, r, tp, _ = draw_colony(get_col(f'dish{k}'), 0.08 + 0.92 * ease(u * 1.25), (cx - R, cy - R, 2 * R, 2 * R), 1.6, (cx + R + 120, cy), SS=1, rim_k=2)
        B = np.maximum(B, b); Rm = np.maximum(Rm, r); T = np.maximum(T, tp)
    img = composite_mould(img, B, Rm, T)
    for (cx, cy) in dishes: img = pellet(img, cx + R + 120, cy, t)
    im = finish(img); lay = alpha_layer(); dr = ImageDraw.Draw(lay)
    if u > 0.55:
        a = ease((u - 0.55) / 0.15)
        for k, (cx, cy) in enumerate(dishes):
            ok = k < 2; s = 'LEANS TO IT' if ok else 'NO LEAN'
            f = F(26); lines = s.split(' ', 1) if ok else s.split(' ')
            for j, w2 in enumerate(lines):
                dr.text((cx - R - 40 - dr.textlength(w2, font=f), cy - 34 + j * 36), w2, font=f, fill=(GREEN if ok else (200, 200, 200)) + (int(255 * a),))
    f = F(24); [dr.text((cx + R + 70, cy + 40), 'radioactive bit', font=f, fill=AMBER) for (cx, cy) in dishes[:1]]
    small_center(dr, 'Zhdanova et al. 2004 · 18 of 27 tests', 255, 24, (200, 205, 200), 'Poppins-SemiBold.ttf')
    return im, lay, dr

def S4(t):  # melanin x-ray: hypha cross-section, granules light up
    t0 = L['L07']['start'] - 0.3; u = (t - t0) / (L['L09']['start'] - t0)
    img = lab_bg(9).copy() * 0.7
    cy0 = 980; tube_h = 420
    # tube body with cylindrical shading
    dy = (yy - cy0) / (tube_h / 2); inside = np.clip((1 - np.abs(dy)) * 30, 0, 1)
    cyl = np.sqrt(np.clip(1 - dy ** 2, 0, 1))
    tube = np.stack([0.10 + 0.10 * cyl, 0.11 + 0.14 * cyl, 0.10 + 0.10 * cyl], -1).astype(np.float32)
    img = img * (1 - inside[..., None]) + tube * inside[..., None]
    wall_band = np.exp(-((np.abs(dy) - 0.92) / 0.06) ** 2)
    img += wall_band[..., None] * np.array([0.10, 0.18, 0.12], np.float32)
    # melanin granules along the wall
    r = np.random.default_rng(44); G = []
    for i in range(46):
        gx = r.random() * W; side = 1 if r.random() < 0.5 else -1
        gy = cy0 + side * tube_h / 2 * (0.86 + 0.08 * r.random()); G.append((gx, gy, 16 + 10 * r.random()))
    lit_t = ease((u - 0.25) / 0.5)
    Gl = Image.new('L', (W, H), 0); Gd = Image.new('L', (W, H), 0); gl, gd = ImageDraw.Draw(Gl), ImageDraw.Draw(Gd)
    for j, (gx, gy, gr) in enumerate(G):
        gd.ellipse([gx - gr, gy - gr, gx + gr, gy + gr], fill=255)
        on = lit_t * (0.5 + 0.5 * math.sin(t * 6 + j))
        gl.ellipse([gx - gr * 0.6, gy - gr * 0.6, gx + gr * 0.2, gy + gr * 0.2], fill=int(255 * on))
    gdv = np.asarray(Gd.filter(ImageFilter.GaussianBlur(1)), np.float32)[..., None] / 255
    glv = np.asarray(Gl.filter(ImageFilter.GaussianBlur(4)), np.float32)[..., None] / 255
    img = img * (1 - gdv) + np.array([0.02, 0.018, 0.015], np.float32) * gdv
    img += glv * np.array([1.0, 0.75, 0.3], np.float32) * 1.6
    # incoming radiation streaks
    S = Image.new('L', (W, H), 0); sd = ImageDraw.Draw(S)
    for k in range(26):
        ph = (t * 0.9 + k / 26) % 1; x = W * (1.3 - 1.4 * ((k * 0.37) % 1)) - ph * 600; y = -200 + ph * (cy0 + 200)
        sd.line([(x, y), (x - 120, y + 160)], fill=200, width=3)
    img += (np.asarray(S.filter(ImageFilter.GaussianBlur(2)), np.float32) / 255)[..., None] * np.array([0.5, 1.0, 0.55], np.float32) * 0.7
    im = finish(img); lay = alpha_layer(); dr = ImageDraw.Draw(lay)
    pill(dr, 'MELANIN', 80, cy0 + tube_h / 2 + 50, GREEN, 32)
    small_center(dr, 'inside one mould thread (x-ray view)', 610, 28, (220, 225, 220))
    if t > L['L08']['start']:
        small_center(dr, 'an idea, not proven', 1540, 30, AMBER, 'Poppins-ExtraBold.ttf')
    return im, lay, dr

def S5(t):  # black vs pale under strong radiation
    t0 = L['L09']['start'] - 0.3; u = (t - t0) / (L['L10']['start'] - t0)
    img = lab_bg(12).copy(); R = 230; D = [(290, 900, 'black'), (790, 900, 'pale')]
    for cx, cy, k in D: img = dish_img(img, cx, cy, R)
    for cx, cy, k in D:
        fr = 0.1 + 0.9 * ease(u * 1.2) if k == 'black' else 0.1 + 0.32 * ease(u * 1.2)
        b, r, tp, _ = draw_colony(get_col(k), fr, (cx - R, cy - R, 2 * R, 2 * R), 1.7, (cx, 300), SS=1, rim_k=2)
        img = composite_mould(img, b, r, tp, pale=(k == 'pale'))
    # radiation from above
    S = Image.new('L', (W, H), 0); sd = ImageDraw.Draw(S)
    for k in range(30):
        ph = (t * 0.8 + k / 30) % 1; x = 60 + (k * 0.618 % 1) * 960; y = 380 + ph * 300
        sd.line([(x, y), (x, y + 70)], fill=180, width=3)
    img += (np.asarray(S.filter(ImageFilter.GaussianBlur(2)), np.float32) / 255)[..., None] * np.array([0.5, 1.0, 0.55], np.float32) * 0.6
    im = finish(img); lay = alpha_layer(); dr = ImageDraw.Draw(lay)
    small_center(dr, '≈500× normal radiation', 300, 32, GREEN, 'Poppins-ExtraBold.ttf')
    for cx, cy, k in D:
        s = 'BLACK' if k == 'black' else 'PALE'; f = F(36); dr.text((cx - dr.textlength(s, font=f) / 2, cy + R + 20), s, font=f, fill=WHITE)
    small_center(dr, 'Dadachova et al. 2007, PLoS ONE', 350, 24, (200, 205, 200), 'Poppins-SemiBold.ttf')
    return im, lay, dr

STARS = None
def space_bg():
    global STARS
    key = ('space',)
    if key in _cache: return _cache[key]
    r = np.random.default_rng(8); img = np.zeros((H, W, 3), np.float32) + np.array([0.01, 0.015, 0.03], np.float32)
    st = np.zeros((H, W), np.float32); pts = r.integers(0, [H, W], (900, 2)); st[pts[:, 0], pts[:, 1]] = r.random(900) ** 3 * 3
    st = gaussian_filter(st, 0.8); img += st[..., None]
    # Earth limb at the bottom
    ecx, ecy, ER = W * 0.5, H * 1.95, H * 0.62
    d = np.hypot(xx - ecx, yy - ecy); inside = np.clip((ER - d) / 2, 0, 1)
    lat = np.clip((yy - (ecy - ER)) / 400, 0, 1)
    ocean = np.stack([0.03 + 0.05 * lat, 0.12 + 0.12 * lat, 0.30 + 0.2 * lat], -1)
    tex = fbm(H, W, 21, 5); cloud = np.clip((tex - 0.55) * 3, 0, 1)
    earth = ocean * (1 - cloud[..., None]) + cloud[..., None] * 0.85
    lightk = np.clip(1 - (d - (ER - 500)) / 500 * 0.3, 0.4, 1)
    img = img * (1 - inside[..., None]) + earth * lightk[..., None] * inside[..., None]
    atm = np.exp(-np.abs(d - ER) / 26) * 0.9
    img += atm[..., None] * np.array([0.25, 0.55, 1.0], np.float32)
    _cache[key] = img.astype(np.float32); return _cache[key]

def S6(t):  # Space Station experiment
    t0 = L['L10']['start'] - 0.3; u = (t - t0) / (L['L13']['start'] - t0)
    img = space_bg().copy(); cx, cy, R = 540, 700, 230
    # experiment box (lit metal frame)
    box = (np.abs(xx - cx) < R + 60) & (np.abs(yy - cy) < R + 60)
    edge = box & ~((np.abs(xx - cx) < R + 48) & (np.abs(yy - cy) < R + 48))
    img[box] = img[box] * 0.2 + np.array([0.06, 0.07, 0.09], np.float32)
    img[edge] = np.array([0.45, 0.5, 0.58], np.float32)
    img = dish_img(img, cx, cy, R)
    b, r, tp, _ = draw_colony(get_col('iss'), 0.15 + 0.85 * ease(u * 1.6), (cx - R, cy - R, 2 * R, 2 * R), 1.7, (cx, 0), SS=1, rim_k=2)
    img = composite_mould(img, b, r, tp)
    im = finish(img, 0.6); lay = alpha_layer(); dr = ImageDraw.Draw(lay)
    small_center(dr, 'ISS · Dec 2018 - Jan 2019 · ~26 days', 340, 28, CYAN, 'Poppins-ExtraBold.ttf')
    # growth chart
    if t > L['L11']['start'] - 0.2:
        a = ease((t - L['L11']['start'] + 0.2) / 1.2); gx0, gy0, gw, gh = 140, 1030, 800, 240
        dr.rounded_rectangle([gx0 - 30, gy0 - 50, gx0 + gw + 30, gy0 + gh + 60], 18, fill=(0, 0, 0, 160))
        dr.line([(gx0, gy0 + gh), (gx0 + gw, gy0 + gh)], fill=(200, 200, 200, 200), width=2)
        for slope, colr, lab in [(1.0, (200, 200, 200), 'Earth 1.00'), (1.21, GREEN, 'Station 1.21× (one test)')]:
            x1 = gx0 + gw * a; y1 = gy0 + gh - gh * 0.78 * slope * a
            dr.line([(gx0, gy0 + gh), (x1, y1)], fill=colr + (255,), width=6)
            f = F(28); dr.text((x1 - dr.textlength(lab, font=f) - 4, y1 - 52) if slope > 1 else (x1 - dr.textlength(lab, font=f) - 4, y1 + 14), lab, font=f, fill=colr)
        small_center(dr, 'growth rate (Averesch et al. 2022)', gy0 + gh + 14, 22, (200, 205, 200), 'Poppins-SemiBold.ttf')
    if t > L['L12']['start'] - 0.2:
        a = ease((t - L['L12']['start'] + 0.2) / 1.0); n = int(round(151 - 4 * a))
        x = pill(dr, f'bare: 151', 190, 1385, (220, 220, 220), 30)
        pill(dr, f'under mould: {n}', x + 24, 1385, GREEN, 30)
        small_center(dr, 'radiation counts per minute · one test', 1450, 22, (200, 205, 200), 'Poppins-SemiBold.ttf')
    return im, lay, dr

def mars_bg():
    key = ('mars',)
    if key in _cache: return _cache[key]
    hz = 1180
    f = np.clip(yy / hz, 0, 1)
    sky = np.stack([0.02 + 0.30 * f ** 3, 0.02 + 0.15 * f ** 3, 0.05 + 0.06 * f ** 3], -1)
    r = np.random.default_rng(81); st = np.zeros((H, W), np.float32); pts = r.integers(0, [hz - 300, W], (500, 2)); st[pts[:, 0], pts[:, 1]] = r.random(500) ** 3 * 2
    sky = sky + gaussian_filter(st, 0.8)[..., None] * (1 - f[..., None])
    tex = fbm(H, W, 31, 6); tex2 = fbm(H, W, 37, 3)
    depth = np.clip((yy - hz) / (H - hz), 0, 1)
    g = np.stack([0.30 + 0.22 * tex, 0.13 + 0.09 * tex, 0.06 + 0.04 * tex], -1) * (0.45 + 0.75 * depth[..., None]) * (0.8 + 0.4 * tex2[..., None])
    horizon = hz + 25 * np.sin(xx / 260) + 12 * np.sin(xx / 90)
    gm = np.clip((yy - horizon) / 3, 0, 1)[..., None]
    img = sky * (1 - gm) + g * gm
    img += np.exp(-np.abs(yy - horizon) / 40)[..., None] * np.array([0.25, 0.12, 0.05]) * 0.8   # dusty haze at the horizon
    _cache[key] = img.astype(np.float32); return _cache[key]

def S7(t):  # Mars: a shield that grows itself?
    t0 = L['L13']['start'] - 0.3; u = (t - t0) / (L['L15']['start'] - 0.3 - t0)
    img = mars_bg().copy()
    cx, cy, R = 540, 1290, 360
    nx = (xx - cx) / R; ny = (yy - cy) / (R * 0.85); rr = nx ** 2 + ny ** 2
    dome = (rr < 1) & (yy < cy)
    nz = np.sqrt(np.clip(1 - rr, 0, 1))
    lam = np.clip(-0.55 * nx - 0.6 * ny + 0.58 * nz, 0, 1)
    spec = np.clip(-0.4 * nx - 0.5 * ny + 0.77 * nz, 0, 1) ** 30
    dtex = fbm(H, W, 55, 6)
    bounce = np.clip(ny, 0, 1) ** 2 * 0.35
    rimk = np.clip(1 - nz, 0, 1) ** 3 * 0.5
    col = np.array([0.60, 0.62, 0.66], np.float32)[None, None] * (0.15 + 0.9 * lam[..., None]) * (0.82 + 0.3 * dtex[..., None]) + spec[..., None] * 0.9 \
          + bounce[..., None] * np.array([0.55, 0.25, 0.10], np.float32) + rimk[..., None] * np.array([0.9, 0.5, 0.25], np.float32)
    img = np.where(dome[..., None], col, img).astype(np.float32)
    # panel seams
    seam = (np.abs(np.sin(np.arctan2(ny, nx) * 8)) < 0.05) | (np.abs(np.sin(nz * 12)) < 0.07)
    img[dome & seam] *= 0.45
    # contact shadow on the ground
    sh = np.exp(-np.clip(np.hypot(nx * 0.9, (yy - cy) / 60), 0, None) ** 2) * (yy >= cy)
    img *= (1 - 0.5 * sh)[..., None]
    # black mould colony climbing over the dome
    b, rim, tp, _ = draw_colony(get_col('dome'), 0.12 + 0.88 * ease(u * 1.25), (cx - R, cy - R, 2 * R, 2 * R), 3.0, (cx - 700, cy - 900), SS=2, rim_k=0.6)
    img = composite_mould(img, b * dome, rim * dome, tp * dome)
    im = finish(img, 0.5); lay = alpha_layer(); dr = ImageDraw.Draw(lay)
    small_center(dr, 'MARS · an idea for the future', 330, 30, AMBER, 'Poppins-ExtraBold.ttf')
    small_center(dr, 'our 3D model', 1540, 22, (200, 205, 200), 'Poppins-SemiBold.ttf')
    if t > L['L14']['start'] - 0.1:
        a = int(255 * ease((t - L['L14']['start'] + 0.1) / 0.4))
        dr.rounded_rectangle([150, 520, 930, 860], 26, fill=(0, 0, 0, int(a * 0.8)), outline=RED + (a,), width=4)
        f = F(44); s = 'STILL OPEN'; dr.text(((W - dr.textlength(s, font=f)) / 2, 550), s, font=f, fill=RED + (a,))
        f2 = F(32)
        for i, s in enumerate(['Eats radiation?  not proven', 'Space shield?  not proven']):
            dr.text(((W - dr.textlength(s, font=f2)) / 2, 640 + i * 70), s, font=f2, fill=WHITE + (a,))
    return im, lay, dr

SCENES = [  # (start, end, fn)
    (0.0, L['L04']['start'] - 0.3, S1),
    (L['L04']['start'] - 0.3, L['L05']['start'] - 0.3, S2),
    (L['L05']['start'] - 0.3, L['L07']['start'] - 0.3, S3),
    (L['L07']['start'] - 0.3, L['L09']['start'] - 0.3, S4),
    (L['L09']['start'] - 0.3, L['L10']['start'] - 0.3, S5),
    (L['L10']['start'] - 0.3, L['L13']['start'] - 0.3, S6),
    (L['L13']['start'] - 0.3, L['L15']['start'] - 0.3, S7),
    (L['L15']['start'] - 0.3, TOT + 1, S8),
]
XF = 0.35   # crossfade seconds

def render_scene(fn, t):
    im, lay, dr = fn(t)
    tag(dr)
    if fn not in (S1, S8):
        cap = caption_for(t)
        if cap: caption(dr, cap, y={S3: 1530, S6: 1500}.get(fn, 1440))
    im = im.convert('RGBA'); im.alpha_composite(lay); return im.convert('RGB')

def frame(t):
    for i, (a, b, fn) in enumerate(SCENES):
        if a <= t < b:
            cur = render_scene(fn, t)
            if i > 0 and t < a + XF:
                prev = render_scene(SCENES[i - 1][2], t)
                cur = Image.blend(prev, cur, ease((t - a) / XF))
            return cur
    return render_scene(S8, t)

if __name__ == '__main__':
    mode = sys.argv[1]
    if mode == 'still':
        frame(float(sys.argv[2])).save(sys.argv[3])
    elif mode == 'frames':
        i0, i1, out = int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
        p = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                              '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '16', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
        for i in range(i0, i1):
            p.stdin.write(np.asarray(frame(i / FPS)).tobytes())
            if i % 60 == 0: print(i, flush=True)
        p.stdin.close(); p.wait()
