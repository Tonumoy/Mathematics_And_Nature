"""SC#19 frame-0 candidates: 3D space-colonisation black mould on a lit concrete wall, reaching for a glowing hot speck.
usage: python3 f0.py <variant> <out.png> [font_dir]"""
import sys, numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy.ndimage import gaussian_filter
rng = np.random.default_rng(19)
V = sys.argv[1]; OUT = sys.argv[2]; FD = sys.argv[3] if len(sys.argv) > 3 else '/usr/share/fonts/truetype/google-fonts/'
W, H = 2160, 3840   # 2x of 1080x1920

# ---------- scene params per variant ----------
if V == 'A':   # close wall, mould from bottom-left climbing to speck upper-right
    src = np.array([0.62, 0.36]); root = np.array([0.18, 0.95]); spread = 0.9; cam_tilt = 0.0
elif V == 'B': # speck centre, mould closing in from all edges (ring)
    src = np.array([0.5, 0.45]); root = None; spread = 1.0; cam_tilt = 0.0
elif V == 'S': # Chernobyl stack behind, wall in front
    src = np.array([0.58, 0.60]); root = np.array([0.12, 1.02]); spread = 0.75; cam_tilt = 0.0
else:          # C: macro, few thick hyphae, speck big, shallow depth of field
    src = np.array([0.55, 0.40]); root = np.array([0.40, 1.02]); spread = 0.6; cam_tilt = 0.0

# ---------- wall: concrete noise + cracks, lit by the speck ----------
def fbm(h, w, oct=6, seed=0):
    r = np.random.default_rng(seed); out = np.zeros((h, w)); amp = 1.0
    for o in range(oct):
        s = 2 ** o; n = r.standard_normal((h // (64 // min(s, 32)) + 2, w // (64 // min(s, 32)) + 2))
        n = np.array(Image.fromarray(n.astype(np.float32)).resize((w, h), Image.BICUBIC))
        out += amp * n; amp *= 0.55
    return (out - out.min()) / (out.max() - out.min())
h2, w2 = H // 2, W // 2
tex = fbm(h2, w2, 6, 3)
tex = np.array(Image.fromarray((tex * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC)) / 255.0
grain = rng.random((H, W)) * 0.06
yy, xx = np.mgrid[0:H, 0:W]
sx, sy = src[0] * W, src[1] * H
d = np.hypot(xx - sx, yy - sy) / W
light = 0.05 + 1.15 * np.exp(-d * 2.6) + 0.5 * np.exp(-d * 9)
base = (0.20 + 0.55 * tex + grain)
# bump shading from texture gradient (light from the speck)
gy, gx = np.gradient(gaussian_filter(tex, 3))
lx, ly = (sx - xx) / (d * W + 1), (sy - yy) / (d * W + 1)
shade = 1 + 18 * (gx * lx + gy * ly)
wall = base * light * np.clip(shade, 0.5, 1.6)
# warm-green radiation tint near the source, cold blue far away
col = np.stack([wall * (0.55 + 0.25 * np.exp(-d * 4)), wall * (0.62 + 0.38 * np.exp(-d * 3)), wall * (0.70 - 0.25 * np.exp(-d * 4))], -1)
img = np.clip(col, 0, None)

if V == 'S':
    hz = 0.40 * H
    sky = Image.new('RGB', (W, H), 0); sd = ImageDraw.Draw(sky)
    for y in range(int(hz)):
        f = y / hz; sd.line([(0, y), (W, y)], fill=(int(8 + 30 * f), int(14 + 40 * f), int(30 + 40 * f)))
    # reactor block silhouette
    sd.polygon([(0, hz), (0, hz - 380), (W * 0.30, hz - 420), (W * 0.30, hz - 560), (W * 0.70, hz - 560), (W * 0.72, hz - 430), (W, hz - 400), (W, hz)], fill=(10, 12, 16))
    # the striped ventilation stack with lattice
    cx0, top, bot, rw = W * 0.50, hz - 1350, hz - 540, 70
    for i, y in enumerate(np.linspace(top, bot, 9)[:-1]):
        sd.rectangle([cx0 - rw, y, cx0 + rw, y + (bot - top) / 8], fill=(150, 40, 36) if i % 2 == 0 else (190, 190, 185))
    for k in range(-1, 2, 2):
        xo = cx0 + k * 150
        sd.line([(xo, bot), (cx0 + k * 85, top + 60)], fill=(60, 64, 70), width=8)
        for y in np.linspace(top + 80, bot, 12):
            f = (y - top) / (bot - top); xx2 = cx0 + k * (85 + 65 * f)
            sd.line([(cx0 - k * 0, y), (xx2, y - 60)], fill=(55, 58, 64), width=5)
    sky = np.array(sky.filter(ImageFilter.GaussianBlur(2))) / 255.0
    # warm-green glow on the low clouds
    skyglow = np.exp(-((yy - hz) / (H * 0.12)) ** 2) * 0.12
    sky = sky + skyglow[..., None] * np.array([0.4, 0.9, 0.5])
    m = (yy < hz)[..., None].astype(float)
    m = gaussian_filter(m[..., 0], 4)[..., None]
    img = img * (1 - m) + sky * m * 1.0
# cracks (dark lines)
crack = Image.new('L', (W, H), 0); cd = ImageDraw.Draw(crack)
for k in range(7):
    p = rng.random(2) * [W, H]; ang = rng.random() * 6.28
    for s in range(140):
        ang += rng.normal(0, 0.35); q = p + 22 * np.array([np.cos(ang), np.sin(ang)])
        cd.line([tuple(p), tuple(q)], fill=200, width=int(3 + 3 * rng.random())); p = q
crack = np.array(crack.filter(ImageFilter.GaussianBlur(2))) / 255.0
img *= (1 - 0.75 * crack)[..., None]

# ---------- mould: 3D space colonisation ----------
N_ATTR = {'A': 2600, 'B': 3200, 'C': 900, 'S': 1800}[V]
if V == 'B':
    ang = rng.random(N_ATTR) * 6.283; rad = 0.08 + 0.42 * np.sqrt(rng.random(N_ATTR))
    A = np.c_[0.5 + rad * np.cos(ang) * 0.95, 0.45 + rad * np.sin(ang) * 1.6, rng.normal(0, 0.03, N_ATTR)]
    roots = [np.array([0.5 + 0.62 * np.cos(a), 0.45 + 0.95 * np.sin(a), 0]) for a in np.linspace(0, 6.28, 7)[:-1]]
else:
    # attractors in a cone from root to source, denser near the source
    t = rng.random(N_ATTR) ** 0.8
    c = root[None] * (1 - t[:, None]) + src[None] * t[:, None]
    wdt = spread * (0.06 + 0.30 * np.sin(np.pi * np.clip(t, 0, 1)) ** 0.8)
    A = np.c_[c + rng.normal(0, 1, (N_ATTR, 2)) * wdt[:, None] * [1, 1.2], rng.normal(0, 0.05, N_ATTR)]
    keep = (np.hypot(A[:, 0] - src[0], (A[:, 1] - src[1]) / 1.6) > 0.04) & (A[:, 1] > src[1] - 0.06)
    A = A[keep]
    roots = [np.array([root[0], root[1], 0])]
nodes = [r for r in roots]; parent = [-1] * len(roots); depth = [0] * len(roots)
step = {'A': 0.0065, 'B': 0.0060, 'C': 0.011, 'S': 0.0075}[V]; kill = step * 2.2; infl = 0.09
alive = np.ones(len(A), bool)
for it in range(520):
    P = np.array(nodes)
    if not alive.any(): break
    idx = np.where(alive)[0]
    from scipy.spatial import cKDTree
    dmin, near = cKDTree(P).query(A[idx])
    alive[idx[dmin < kill]] = False
    m = dmin < infl
    grow = {}
    for a, n in zip(idx[m], near[m]):
        v = A[a] - P[n]; v /= np.linalg.norm(v) + 1e-9
        grow.setdefault(n, []).append(v)
    if not grow:   # push roots toward the source when nothing in range
        for i in range(len(nodes)):
            if depth[i] == max(depth):
                v = np.r_[src, 0] - nodes[i]; grow[i] = [v / np.linalg.norm(v)]
    for n, vs in grow.items():
        v = np.mean(vs, 0); tow = np.r_[src - P[n][:2], 0]; tow /= np.linalg.norm(tow) + 1e-9
        v = v + 0.35 * tow + rng.normal(0, 0.12, 3); v /= np.linalg.norm(v)
        q = P[n] + step * v
        if np.hypot(q[0] - src[0], (q[1] - src[1]) / 1.0) < 0.03: continue
        nodes.append(q); parent.append(n); depth.append(depth[n] + 1)
nodes = np.array(nodes); parent = np.array(parent)
# thickness = pipe model (count of descendants)
cnt = np.ones(len(nodes))
for i in range(len(nodes) - 1, 0, -1):
    if parent[i] >= 0: cnt[parent[i]] += cnt[i]
tips = int((np.bincount(parent[parent >= 0], minlength=len(nodes)) == 0).sum())
print('nodes', len(nodes), 'tips', tips)

# render mould: dark body + green rim light (side facing the source) + glow on tips
body = Image.new('L', (W, H), 0); rim = Image.new('L', (W, H), 0); tipg = Image.new('L', (W, H), 0)
bd, rd, td = ImageDraw.Draw(body), ImageDraw.Draw(rim), ImageDraw.Draw(tipg)
scale = {'A': 3.2, 'B': 2.6, 'C': 7.5, 'S': 3.6}[V]
order = np.argsort(nodes[:, 2])
for i in order:
    p = parent[i]
    if p < 0: continue
    a = nodes[p]; b = nodes[i]
    wpx = max(2.0, scale * cnt[i] ** 0.42) * (1 + 1.5 * b[2])
    A2 = (a[0] * W, a[1] * H); B2 = (b[0] * W, b[1] * H)
    bd.line([A2, B2], fill=255, width=int(wpx))
    # rim offset toward the source
    to = np.array([sx - B2[0], sy - B2[1]]); to /= np.linalg.norm(to) + 1e-9
    off = to * wpx * 0.28
    dist = np.hypot(B2[0] - sx, B2[1] - sy) / W
    rd.line([(A2[0] + off[0], A2[1] + off[1]), (B2[0] + off[0], B2[1] + off[1])], fill=int(255 * np.exp(-dist * 5.0)), width=max(1, int(wpx * 0.22)))
for i in range(1, len(nodes)):
    if parent[i] < 0 or rng.random() > 0.5: continue
    b = nodes[i]; ang = rng.random() * 6.283; L = (6 + 18 * rng.random())
    bd.line([(b[0] * W, b[1] * H), (b[0] * W + L * np.cos(ang), b[1] * H + L * np.sin(ang))], fill=200, width=2)
kids = np.bincount(parent[parent >= 0], minlength=len(nodes))
for i in np.where(kids == 0)[0]:
    b = nodes[i]; dist = np.hypot(b[0] * W - sx, b[1] * H - sy) / W
    r = 5 + 4 * np.exp(-dist * 4)
    td.ellipse([b[0] * W - r, b[1] * H - r, b[0] * W + r, b[1] * H + r], fill=int(120 + 135 * np.exp(-dist * 3)))
body = np.array(body.filter(ImageFilter.GaussianBlur(1.6))) / 255.0
rim = np.array(rim.filter(ImageFilter.GaussianBlur(1.2))) / 255.0
tipg = np.array(tipg.filter(ImageFilter.GaussianBlur(3))) / 255.0
# contact shadow on wall
shadow = gaussian_filter(body, 14)
img *= (1 - 0.55 * shadow)[..., None]
mould = np.array([0.012, 0.014, 0.012])
img = img * (1 - body[..., None]) + mould * body[..., None]
img += rim[..., None] * np.array([0.30, 0.85, 0.45]) * 0.45
img += tipg[..., None] * np.array([0.45, 1.0, 0.6]) * 0.55

# ---------- the hot speck ----------
core = np.exp(-(d * W / (W * 0.012)) ** 2)
halo = np.exp(-d * 14) * 0.9 + np.exp(-d * 40) * 1.5
img += core[..., None] * np.array([1.0, 1.0, 0.85]) * 2.5 + halo[..., None] * np.array([0.55, 1.0, 0.45]) * 0.55
# sparks (ionising tracks)
sp = Image.new('L', (W, H), 0); spd = ImageDraw.Draw(sp)
for k in range(46):
    ang = rng.random() * 6.283; L = W * (0.05 + 0.25 * rng.random())
    spd.line([(sx, sy), (sx + L * np.cos(ang), sy + L * np.sin(ang))], fill=int(60 + 120 * rng.random()), width=2)
sp = np.array(sp.filter(ImageFilter.GaussianBlur(1.5))) / 255.0 * np.exp(-d * 6)
img += sp[..., None] * np.array([0.5, 1.0, 0.6]) * 0.6
# bloom + vignette + tonemap
lum = img.max(-1); hi = np.clip(img - 0.9, 0, None)
img += gaussian_filter(hi, (40, 40, 0)) * 0.9 + gaussian_filter(hi, (10, 10, 0)) * 0.5
vig = 1 - 0.55 * (np.hypot((xx - W / 2) / W, (yy - H / 2) / H) * 1.4) ** 2
img *= vig[..., None]
img = 1 - np.exp(-img * 1.75)
if V == 'C':  # depth of field: blur the far edges
    blur = np.stack([gaussian_filter(img[..., c], 10) for c in range(3)], -1)
    m = np.clip((d - 0.25) / 0.3, 0, 1)[..., None]
    img = img * (1 - m) + blur * m
im = Image.fromarray((np.clip(img, 0, 1) ** 0.95 * 255).astype(np.uint8)).resize((1080, 1920), Image.LANCZOS)

# ---------- text: one line, one green keyword + counter (A5, A3) ----------
dr = ImageDraw.Draw(im, 'RGBA')
def font(sz):
    for f in ['Poppins-ExtraBold.ttf', 'Poppins-Bold.ttf']:
        try: return ImageFont.truetype(FD + f, sz)
        except Exception: pass
    return ImageFont.load_default()
F = font(86); Fs = font(34)
lines = [[('THIS MOULD GROWS', (255, 255, 255))], [('TOWARD ', (255, 255, 255)), ('RADIATION', (150, 255, 120))]]
y = 250
for ln in lines:
    tw = sum(dr.textlength(w, font=F) for w, _ in ln); x = (1080 - tw) / 2
    for w, c in ln:
        dr.text((x + 3, y + 4), w, font=F, fill=(0, 0, 0, 160)); dr.text((x, y), w, font=F, fill=c); x += dr.textlength(w, font=F)
    y += 104
sub = 'C H E R N O B Y L   ·   R E A C T O R   4'; Fx = font(28)
dr.text((540 - dr.textlength(sub, font=Fx) / 2, y + 20), sub, font=Fx, fill=(225, 230, 225))
tag = 'SOURCE CODE #19'; dr.text((1080 - 40 - dr.textlength(tag, font=Fs), 170), tag, font=Fs, fill=(120, 230, 255))
Fc = font(64); cnt_txt = f'{tips:,}'; dr.text((540 - dr.textlength(cnt_txt, font=Fc) / 2, 1440), cnt_txt, font=Fc, fill=(170, 255, 140))
lab = 'GROWING TIPS, ALL REACHING'; dr.text((540 - dr.textlength(lab, font=Fs) / 2, 1520), lab, font=Fs, fill=(235, 240, 235))
# cyan ring on the speck (R4)
cx, cy = src[0] * 1080, src[1] * 1920
dr.ellipse([cx - 62, cy - 62, cx + 62, cy + 62], outline=(90, 230, 255, 230), width=5)
im.save(OUT)
print('saved', OUT)
