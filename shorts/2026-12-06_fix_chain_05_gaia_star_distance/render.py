"""FC#5 render: python3 render.py frame <t> <out.png> | vid <t0> <t1> <out.mp4> | sheet"""
import sys, json, math, numpy as np, cv2, subprocess
from PIL import Image, ImageDraw
from lib import *
import galaxy as GX

FPS = 30
TL = json.load(open('timeline.json'))
S = {l['id']: l['start'] for l in TL['lines']}; D = {l['id']: l['dur'] for l in TL['lines']}
TOT = round(TL['total'] + 0.3, 2)
E = lambda k: S[k] + D[k]

_G = None; _REF = None
def G():
    global _G
    if _G is None: _G = GX.make_galaxy(1_600_000)
    return _G
SUN = np.array([-8.2 * math.cos(0.3), -8.2 * math.sin(0.3), 0.02])
CAM0 = np.array([24.0, 0, 16.0])

def gal(cam, look, fov=60, star_w=None, exposure=1.3):
    global _REF
    if _REF is None:
        _, _REF = GX.render_fast(G(), CAM0, (0, 0, 0), up=(0, 1, 0), fov=60, exposure=1.3)
    img, _ = GX.render_fast(G(), cam, look, up=(0, 1, 0), fov=fov, exposure=exposure, star_w=star_w, ref=_REF)
    bg = to8(starfield(bright=0.55) * 0.9)
    return np.maximum(img, bg)

def sun_px(cam, look, fov=60):
    px, py, z = GX.project(SUN[None], np.asarray(cam, float), look, (0, 1, 0), W, H, fov)
    return float(px[0]), float(py[0]), float(z[0])

def orbit_cam(t, t0, t1, a0, a1):
    a = lerp(a0, a1, (t - t0) / (t1 - t0))
    c = np.array([24 * math.cos(a), 24 * math.sin(a), 16.0])
    return c

def counter_text(n):
    return f"{int(n):,}"

# ---------------- scenes -----------------
def scene_galaxy_open(t):
    # 0 .. L04 start: orbit, then dolly toward Sun on L03
    tA = S['L04']
    cam = orbit_cam(t, 0, tA, 0.0, 0.16)
    look = np.array([0, 0, 0.0])
    k = seg(t, S['L03'] + 0.3, tA + 0.2)
    target = SUN + np.array([2.2, 0.6, 1.4])
    cam = cam * (1 - k) + target * k
    look = look * (1 - k) + SUN * k
    fov = lerp(60, 70, k)
    img = gal(cam, look, fov=fov)
    sx, sy, _ = sun_px(cam, look, fov)
    im = Image.fromarray(img).convert('RGBA')
    L = layer(); d = ImageDraw.Draw(L)
    # 'you are here'
    rr = lerp(34, 60, k)
    ring(d, (sx, sy), rr); d.ellipse((sx - 6, sy - 6, sx + 6, sy + 6), fill=(255, 236, 170, 255))
    if k < 0.3:
        f = F('Poppins-Bold.ttf', 30); a = int(255 * (1 - k / 0.3))
        d.line((sx + rr, sy - rr * 0.3, sx + rr + 60, sy - 60), fill=CY + (a,), width=3); d.text((sx + rr + 66, sy - 82), 'YOU ARE HERE', font=f, fill=CY + (a,), stroke_width=3, stroke_fill=(0, 0, 0, int(a * 0.8)))
    a0 = 1 - seg(t, S['L02'] - 0.2, S['L02'] + 0.3)
    if a0 > 0: spaced(d, 540, 240, 'GAIA JUST MEASURED', F('Poppins-Medium.ttf', 36), WH + (int(235 * a0),), sp=6)
    d.text((540, 1585), 'our 3D model of the galaxy', font=F('Poppins-Medium.ttf', 32), fill=(215, 225, 240, 210), anchor='mm')
    im.alpha_composite(L)
    shadow_text(im, (540, 1390), '2,000,000,000', F('Poppins-Bold.ttf', 112), YEL, alpha=a0)
    shadow_text(im, (540, 1490), 'STARS', F('Poppins-Bold.ttf', 60), WH, alpha=a0)
    a1 = seg(t, S['L02'], S['L02'] + 0.3) * (1 - seg(t, S['L03'] - 0.2, S['L03']))
    caption(im, ['HOW', 'FAR', 'IS', 'EACH', 'STAR?'], {'FAR'}, alpha=a1)
    a2 = seg(t, S['L03'], S['L03'] + 0.3) * (1 - seg(t, S['L04'] - 0.3, S['L04']))
    if a2 > 0:
        # glowing triangle hint around the Sun
        L2 = layer(); d2 = ImageDraw.Draw(L2)
        p1 = (sx - 50, sy + 40); p2 = (sx + 50, sy + 40); p3 = (sx + 10, sy - 300)
        for wdt, al in [(12, 60), (5, 150), (2, 255)]:
            d2.line([p1, p3, p2, p1], fill=CY + (int(al * a2),), width=wdt, joint='curve')
        im.alpha_composite(L2)
        caption(im, ['ONE', 'TRIANGLE'], {'TRIANGLE'}, alpha=a2, size=76)
    tag(im)
    return im

def sky_base(t, flat=0.0, horizon=True, par=0.0):
    a = starfield(shift=(par * 0.0, 0), bright=1.0)
    a += nebula(seed=4, tint=(0.18, 0.22, 0.45), amt=0.5)
    # Milky Way band diagonal
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    band = np.exp(-((yy - (0.9 * xx + 300)) / 260) ** 2)
    n = cv2.GaussianBlur(cv2.resize(np.random.default_rng(8).random((240, 135)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC), (0, 0), 18); n = (n - n.min()) / (n.max() - n.min())
    rr = np.random.default_rng(9); bx = rr.uniform(0, W, 9000); by = 0.9 * bx + 300 + rr.normal(0, 150, 9000); ok = (by > 0) & (by < H)
    np.add.at(a, (by[ok].astype(int), bx[ok].astype(int)), (rr.pareto(3, ok.sum()) * 0.15 + 0.05)[:, None] * np.array([1, 0.95, 0.9]))
    a += (band * (0.25 + 0.35 * n))[..., None] * np.array([0.55, 0.6, 0.8], np.float32)
    return a

_SKY = None
def sky():
    global _SKY
    if _SKY is None: _SKY = sky_base(0)
    return _SKY.copy()

_SKYB = None
def sky_blur():
    global _SKYB
    if _SKYB is None: _SKYB = cv2.GaussianBlur(sky_base(0), (0, 0), 1.4)
    return _SKYB.copy()

_MG = None
def MG():
    global _MG
    if _MG is None: _MG = np.mgrid[0:H, 0:W].astype(np.float32)
    return _MG

def hills(a, t=0, col=(0.012, 0.016, 0.03)):
    x = np.arange(W)
    ys = 1640 + 40 * np.sin(x / 130.0) + 25 * np.sin(x / 47.0 + 1) + 12 * np.sin(x / 19.0)
    yy = np.arange(H)[:, None]
    m = (yy > ys[None, :]).astype(np.float32)
    a[:] = a * (1 - m[..., None]) + m[..., None] * np.array(col, np.float32)
    return a

def scene_ceiling(t):
    a = sky()
    k = seg(t, S['L04'] + 0.6, S['L04'] + 2.0)
    # ceiling grid in perspective
    L = layer(); d = ImageDraw.Draw(L)
    al = int(110 * k)
    for i in range(-12, 13):
        d.line((540 + i * 40, 300, 540 + i * 260, 1500), fill=(120, 160, 255, al), width=2)
    for j in range(12):
        y = 300 + (j / 11) ** 1.6 * 1200; s = 0.15 + 0.85 * (j / 11) ** 1.6
        d.line((540 - 3200 * s, y, 540 + 3200 * s, y), fill=(120, 160, 255, al), width=2)
    a = hills(a)
    im = Image.fromarray(to8(tonemap(glow(a, (0.3, 0.2, 0.1)), 1.2))).convert('RGBA')
    im.alpha_composite(L)
    # all stars same size dots once flat
    if k > 0:
        L2 = layer(); d2 = ImageDraw.Draw(L2)
        r = np.random.default_rng(31)
        for _ in range(70):
            x, y = r.uniform(80, 1000), r.uniform(320, 1450)
            d2.ellipse((x - 5, y - 5, x + 5, y + 5), fill=(255, 255, 255, int(220 * k)))
        im.alpha_composite(L2)
    pill(im, 540, 260, 'PROBLEM: NO DEPTH', RED, alpha=seg(t, S['L04'], S['L04'] + 0.4))
    caption(im, ['EVERY', 'STAR', 'LOOKS', 'EQUALLY', 'FAR'], {'EQUALLY'}, alpha=seg(t, S['L04'] + 0.2, S['L04'] + 0.5))
    tag(im); return im

def draw_thumb(a, cx, base_y, tip_y, w=190):
    """shaded thumb (capsule + nail) into float canvas."""
    hh, ww = a.shape[:2]
    yy, xx = MG()
    r = w / 2
    cy = np.clip(yy, tip_y + r, base_y)
    dx = (xx - cx) / r; dy = (yy - cy) / r
    d2 = dx ** 2 + dy ** 2
    m = np.clip((1 - d2) * 30, 0, 1) * (yy < base_y + 400)
    nz = np.sqrt(np.clip(1 - d2, 0, 1))
    light = np.clip(-0.5 * dx - 0.3 * dy + 0.8 * nz, 0, 1)
    skin = np.array([0.62, 0.40, 0.30], np.float32)
    col = skin[None, None] * (0.18 + 0.9 * light[..., None]) + 0.05 * (light[..., None] ** 8)
    # nail
    nd = ((xx - cx) / (r * 0.62)) ** 2 + ((yy - (tip_y + r * 1.15)) / (r * 0.85)) ** 2
    nm = np.clip((1 - nd) * 12, 0, 1)[..., None]
    col = col * (1 - nm * 0.6) + nm * 0.6 * np.array([0.95, 0.75, 0.7]) * (0.4 + 0.8 * light[..., None])
    crease = np.exp(-((yy - (tip_y + r * 3.2)) / 6) ** 2) * (np.abs(dx) < 0.7)
    col = col * (1 - 0.35 * crease[..., None])
    rimL = np.clip((d2 - 0.75) * 4, 0, 1) * (dx > 0)
    col = col + rimL[..., None] * np.array([0.10, 0.12, 0.2])
    a[:] = a * (1 - m[..., None]) + col * m[..., None]
    # soft focus edge
    return a

def scene_thumb(t):
    t0 = S['L05']
    eye = 0 if t < S['L06'] - 0.1 else int(((t - S['L06'] + 0.1) / 0.75)) % 2
    if t < S['L06'] - 0.1:
        eye = int(max(0, t - t0 - 1.6) / 0.75) % 2 if t - t0 > 1.6 else 0
    sh = (-1 if eye == 0 else 1)
    a = sky_blur()
    # far stars move 4 px, a mid star 26 px, thumb 150 px
    M = np.float32([[1, 0, sh * 4], [0, 1, 0]]); a = cv2.warpAffine(a, M, (W, H))
    add_glow_point(a, 690 + sh * 26, 600, 10, (0.9, 0.95, 1.2), 1.4)
    a = hills(a)
    import hand as HND; HND.draw_hand(a, sh * 150 + 40)
    im = Image.fromarray(to8(tonemap(glow(a, (0.3, 0.2, 0.1)), 1.2))).convert('RGBA')
    L = layer(); d = ImageDraw.Draw(L)
    f = F('Poppins-Bold.ttf', 36)
    lbl = 'LEFT EYE' if eye == 0 else 'RIGHT EYE'
    if t - t0 > 1.4: d.text((490 + sh * 150, 745), lbl, font=f, fill=WH + (230,), anchor='mm', stroke_width=3, stroke_fill=(0, 0, 0, 180))
    ring(d, (690 + sh * 26, 600), 30, col=CY, w=3, a=200)
    im.alpha_composite(L)
    pill(im, 540, 260, 'FIX: PARALLAX', GRN, alpha=seg(t, t0, t0 + 0.4))
    if t < S['L06']:
        caption(im, ['HOLD', 'UP', 'YOUR', 'THUMB'], {'THUMB'}, alpha=seg(t, t0 + 0.2, t0 + 0.5), y=470)
    else:
        caption(im, ['CLOSER', 'THINGS', 'JUMP', 'MORE'], {'JUMP'}, alpha=1, y=470)
    tag(im); return im

def scene_orbit(t):
    t0 = S['L07']
    a = starfield(bright=0.8) + nebula(seed=6, tint=(0.2, 0.2, 0.45), amt=0.35)
    cx, cy = 540, 1250
    # orbit ellipse (tilted) + Sun
    Rx, Ry = 330, 120
    ang = lerp(math.pi, 0.0, seg(t, t0 + 0.6, t0 + 2.8))  # Jan (left) -> front -> Jul (right)
    sphere(a, cx, cy, 70, 'sun', emissive=True, rot=t * 0.1)
    add_glow_point(a, cx, cy, 70, (1.0, 0.6, 0.25), 0.9)
    ex, ey = cx + Rx * math.cos(ang), cy + Ry * math.sin(ang)
    sphere(a, ex, ey, 34, 'earth', light=((cx - ex) / 400, (cy - ey) / 400, 0.5), rot=t * 0.8, atmo=(0.2, 0.45, 1.0))
    # near star high up
    star = (540, 420)
    add_glow_point(a, star[0], star[1], 16, (1.0, 0.95, 0.85), 1.6)
    im = Image.fromarray(to8(tonemap(glow(a, (0.35, 0.25, 0.15)), 1.2))).convert('RGBA')
    L = layer(); d = ImageDraw.Draw(L)
    pts = [(cx + Rx * math.cos(q), cy + Ry * math.sin(q)) for q in np.linspace(0, 2 * math.pi, 120)]
    d.line(pts + [pts[0]], fill=(150, 180, 255, 120), width=2)
    jan = (cx + Rx * math.cos(math.pi * 1.5), cy + Ry * math.sin(math.pi * 1.5))
    jul = (cx + Rx * math.cos(math.pi * 0.5), cy + Ry * math.sin(math.pi * 0.5))
    jan, jul = (cx - Rx, cy), (cx + Rx, cy)
    f = F('Poppins-Bold.ttf', 34)
    d.text((jan[0] + 20, jan[1] + 150), 'JANUARY', font=f, fill=WH + (230,), anchor='mm')
    k2 = seg(t, t0 + 2.3, t0 + 2.8)
    d.text((jul[0] - 20, jul[1] + 150), 'JULY', font=f, fill=WH + (int(230 * k2),), anchor='mm')
    kt = seg(t, S['L08b'], S['L08b'] + 1.2)
    if kt > 0:
        for wdt, al in [(14, 50), (6, 140), (3, 255)]:
            d.line([jan, star], fill=CY + (int(al * kt),), width=wdt)
            d.line([jul, star], fill=CY + (int(al * kt),), width=wdt)
            d.line([jan, jul], fill=CY + (int(al * kt),), width=wdt)
        d.text((540, 1460), 'not to scale', font=F('Poppins-Regular.ttf', 28), fill=(200, 210, 230, int(180 * kt)), anchor='mm')
        d.arc((star[0] - 70, star[1] - 70, star[0] + 70, star[1] + 70), 62, 118, fill=YEL + (int(255 * kt),), width=5)
    ring(d, star, 34, col=YEL, w=4)
    # sky strip: where the near star appears against far stars
    sx = lerp(-60, 60, seg(t, t0 + 0.6, t0 + 2.8))
    d.text((540, 190 + 60), '', font=f)
    im.alpha_composite(L)
    caption(im, ['EARTH', 'BLINKS', 'TOO'] if t < S['L08b'] else ['A', 'TRIANGLE'], {'BLINKS', 'TRIANGLE'}, y=1680)
    pill(im, 540, 260, 'FIX: TWO VIEWS, 6 MONTHS APART', GRN, alpha=seg(t, t0, t0 + 0.4), size=30)
    tag(im); return im

def scene_coin(t):
    t0 = S['L09']
    k = seg(t, t0 + 0.3, t0 + 3.0)
    dist = 0.3 * (6000 / 0.3) ** k  # metres
    a = starfield(bright=0.35) + nebula(seed=11, tint=(0.25, 0.2, 0.4), amt=0.25)
    # ground plane grid receding
    im0 = Image.fromarray(to8(tonemap(glow(a), 1.2))).convert('RGBA')
    L = layer(); d = ImageDraw.Draw(L)
    hy = 900
    for i in range(-20, 21):
        d.line((540 + i * 8, hy, 540 + i * 140, 1920), fill=(110, 140, 220, 90), width=2)
    off = (k * 40) % 1
    for j in range(16):
        z = (j + off) / 16; y = hy + (z ** 2.2) * 1020
        d.line((0, y, 1080, y), fill=(110, 140, 220, int(40 + 70 * z)), width=2)
    im0.alpha_composite(L)
    # coin size ~ 2cm at dist: pixel size = f * 0.02 / dist ; f chosen so at 0.3 m -> 420 px
    px = max(1.2, 420 * 0.3 / dist)
    c = np.zeros((H, W, 3), np.float32)
    cx, cy = 540, lerp(1150, hy + 4, k)
    R = int(max(1, px / 2))
    if R > 3:
        Lc = layer(); dc = ImageDraw.Draw(Lc)
        dc.ellipse((cx - R, cy - R * 0.92, cx + R, cy + R * 0.92), fill=(214, 168, 64, 255))
        dc.ellipse((cx - R * 0.82, cy - R * 0.75, cx + R * 0.82, cy + R * 0.75), outline=(255, 226, 140, 255), width=max(1, R // 18))
        dc.ellipse((cx - R * 0.5, cy - R * 0.6, cx - R * 0.1, cy - R * 0.2), fill=(255, 240, 190, 120))
        im0.alpha_composite(Lc)
    else:
        add_glow_point(c, cx, cy, 3, (1.0, 0.8, 0.35), 1.2)
        im0 = Image.fromarray(np.maximum(np.asarray(im0)[..., :3], to8(c))).convert('RGBA')
    L2 = layer(); d2 = ImageDraw.Draw(L2)
    f = F('Poppins-Bold.ttf', 64)
    dtxt = f"{dist:,.0f} m" if dist < 1000 else f"{dist / 1000:.1f} km"
    d2.text((540, 640), dtxt, font=f, fill=WH + (255,), anchor='mm')
    d2.text((540, 720), 'a 2 cm coin', font=F('Poppins-Medium.ttf', 34), fill=(200, 210, 230, 220), anchor='mm')
    if k > 0.05: ring(d2, (cx, cy), max(26, R + 14), col=CY, w=3, a=220)
    im0.alpha_composite(L2)
    pill(im0, 540, 260, 'PROBLEM: THE JUMP IS TINY', RED, alpha=seg(t, t0, t0 + 0.4), size=32)
    caption(im0, ['A', 'COIN', '6', 'KM', 'AWAY'], {'6', 'KM'}, alpha=seg(t, t0 + 2.9, t0 + 3.2))
    tag(im0); return im0

def scene_bessel(t):
    t0 = S['L10']
    zoom = lerp(1.0, 1.35, seg(t, t0, E('L10') + 0.3))
    a = starfield(bright=0.9) + nebula(seed=13, tint=(0.3, 0.25, 0.5), amt=0.4)
    a = cv2.resize(a, None, fx=zoom, fy=zoom)
    hh, ww = a.shape[:2]; y0 = (hh - H) // 2; x0 = (ww - W) // 2; a = a[y0:y0 + H, x0:x0 + W].copy()
    k = seg(t, t0 + 1.0, t0 + 2.6)
    blink = int((t - t0) / 0.6) % 2 if t > t0 + 1.0 else 0
    s = (540 + (-22 if blink == 0 else 22) * k, 900)
    add_glow_point(a, s[0], s[1], 14, (1.0, 0.85, 0.6), 1.8)
    im = Image.fromarray(to8(tonemap(glow(a), 1.2))).convert('RGBA')
    L = layer(); d = ImageDraw.Draw(L)
    ring(d, s, 40, col=YEL, w=4)
    d.text((s[0], s[1] + 80), '61 CYGNI', font=F('Poppins-Bold.ttf', 36), fill=WH + (235,), anchor='mm')
    d.text((540, 1050), 'shift exaggerated', font=F('Poppins-Regular.ttf', 26), fill=(200, 210, 230, int(170 * k)), anchor='mm')
    # data card
    ca = seg(t, t0 + 1.8, t0 + 2.3)
    if ca > 0:
        d.rounded_rectangle((150, 1150, 930, 1330), 26, fill=(8, 10, 20, int(200 * ca)), outline=YEL + (int(255 * ca),), width=3)
        d.text((190, 1195), '1838  Bessel', font=F('Poppins-Bold.ttf', 40), fill=WH + (int(255 * ca),), anchor='lm')
        d.text((890, 1195), '0.314 arcsec', font=F('Poppins-Bold.ttf', 40), fill=YEL + (int(255 * ca),), anchor='rm')
        d.text((190, 1280), 'Gaia', font=F('Poppins-Bold.ttf', 40), fill=WH + (int(255 * ca),), anchor='lm')
        d.text((890, 1280), '0.286 arcsec', font=F('Poppins-Bold.ttf', 40), fill=CY + (int(255 * ca),), anchor='rm')
    im.alpha_composite(L)
    shadow_text(im, (540, 470), '1838', F('Poppins-Bold.ttf', 120), YEL, alpha=seg(t, t0, t0 + 0.4))
    caption(im, ['THE', 'FIRST', "STAR'S", 'JUMP'], {'FIRST'}, alpha=seg(t, t0 + 0.3, t0 + 0.6), y=1500)
    tag(im); return im

_CRK = None
def CRK():
    global _CRK
    if _CRK is None: _CRK = cv2.GaussianBlur(np.random.default_rng(4).random((H, W)).astype(np.float32), (0, 0), 2.2)
    return _CRK

def gaia_craft(a, cx, cy, s=1.0, t=0):
    """Gaia: wide sunshield skirt (12 panels, blue solar cells underneath) + gold-foil service module + silver payload drum. Shaded in numpy."""
    a = a.copy()
    yy, xx = MG()
    rw, rh = 260 * s, 78 * s; sy = cy + 40 * s
    e = ((xx - cx) / rw) ** 2 + ((yy - sy) / rh) ** 2
    m = np.clip((1 - e) * 40, 0, 1)
    ang = np.arctan2((yy - sy) / rh, (xx - cx) / rw) + t * 0.25
    panel = 0.5 + 0.5 * np.cos(ang * 12)
    under = (yy > sy).astype(np.float32)
    cells = (np.sin((xx - cx) / 9) * np.sin((yy - sy) / 5) > 0.2).astype(np.float32)
    top = np.stack([0.10 + 0.06 * panel, 0.12 + 0.06 * panel, 0.18 + 0.08 * panel], -1) * (0.6 + 0.6 * np.clip(1 - e, 0, 1))[..., None]
    bot = np.stack([0.05 + 0.03 * cells, 0.10 + 0.08 * cells, 0.28 + 0.2 * cells], -1) * (0.5 + 0.7 * panel)[..., None]
    col = top * (1 - under[..., None]) + bot * under[..., None]
    rim = np.exp(-((np.sqrt(e) - 1) / 0.02) ** 2)[..., None] * np.array([0.5, 0.6, 0.9])
    a = a * (1 - m[..., None]) + col * m[..., None] + rim * 0.6
    # service module (gold foil cylinder) above the shield
    hw = 72 * s; y0c, y1c = cy - 130 * s, sy - 10 * s
    mx = np.clip(1 - np.abs(xx - cx) / hw, 0, 1); mc = ((np.abs(xx - cx) < hw) & (yy > y0c) & (yy < y1c)).astype(np.float32)
    shade = np.clip(0.25 + 0.95 * np.sqrt(mx) * (1 - 0.5 * (xx - cx) / hw), 0, 1.3)
    crinkle = CRK()
    seams = 1 - 0.45 * (np.abs(((xx - cx) / hw * 3) % 1 - 0.5) > 0.47)
    gold = np.stack([0.82 * shade, 0.62 * shade, 0.30 * shade], -1) * (0.75 + 0.6 * crinkle[..., None]) * seams[..., None]
    a = a * (1 - mc[..., None]) + gold * mc[..., None]
    # payload drum (silver)
    dy0, dy1 = cy - 210 * s, cy - 130 * s; dw = 58 * s
    md = ((np.abs(xx - cx) < dw) & (yy > dy0) & (yy < dy1)).astype(np.float32)
    sh2 = np.clip(0.3 + 0.9 * np.sqrt(np.clip(1 - np.abs(xx - cx) / dw, 0, 1)) * (1 - 0.4 * (xx - cx) / dw), 0, 1.3)
    a = a * (1 - md[..., None]) + (np.stack([sh2, sh2, sh2 * 1.05], -1) * 0.8) * md[..., None]
    add_glow_point(a, cx - 40 * s, cy - 60 * s, 6, (1, 0.9, 0.7), 0.8)
    return Image.fromarray(to8(np.clip(a, 0, 1))).convert('RGBA')

def scene_air(t):
    t0 = S['L11']; t1 = S['L12b']
    up = seg(t, t1 + 0.3, t1 + 2.6)
    a = starfield(bright=0.9, twinkle=0.9 * (1 - up), t=t)
    a += nebula(seed=15, tint=(0.18, 0.2, 0.42), amt=0.35)
    # earth limb at the bottom, moves down as we rise
    ly = lerp(1500, 2050, up)
    yy, xx = MG(); Rp = 2600.0
    rr = np.sqrt((xx - 540) ** 2 + (yy - (ly + Rp)) ** 2) - Rp
    body = (rr < 0).astype(np.float32)
    shade = np.clip(1 - (-rr) / 500, 0, 1) ** 2
    planet = np.stack([0.02 + 0.05 * shade, 0.05 + 0.10 * shade, 0.12 + 0.25 * shade], -1)
    a = a * (1 - body[..., None]) + planet * body[..., None]
    air = np.exp(-(rr / 26) ** 2) * 1.2 + np.exp(-(np.clip(rr, 0, None) / 90)) * 0.35 * (rr > 0)
    a = a + air[..., None] * np.array([0.25, 0.55, 1.1], np.float32)
    # air shimmer: distort the upper sky with sin waves (only before rising)
    if up < 1:
        yy, xx = MG()
        amp = 6 * (1 - up)
        mx = xx + amp * np.sin(yy / 23 + t * 9) * np.sin(xx / 61 + t * 5)
        my = yy + amp * np.sin(xx / 29 + t * 7)
        a = cv2.remap(a.astype(np.float32), mx, my, cv2.INTER_LINEAR)
    s = (540, 700)
    add_glow_point(a, s[0] + (1 - up) * 6 * math.sin(t * 31), s[1], 12 * (1 + 0.5 * (1 - up) * math.sin(t * 27)), (1, 0.95, 0.85), 1.5)
    a = tonemap(glow(a), 1.2)
    if t > t1:
        gy = lerp(2100, 1250, seg(t, t1, t1 + 2.6))
        im = gaia_craft(a, 540, gy, 1.0, t)
    else:
        im = Image.fromarray(to8(a)).convert('RGBA')
    if t < t1:
        pill(im, 540, 260, 'PROBLEM: AIR SHAKES STARLIGHT', RED, alpha=seg(t, t0, t0 + 0.4), size=30)
        caption(im, ["THAT'S", 'THE', 'TWINKLE'], {'TWINKLE'}, alpha=seg(t, t0 + 1.8, t0 + 2.1), y=1400)
    else:
        pill(im, 540, 260, 'FIX: GO ABOVE THE AIR', GRN, alpha=seg(t, t1, t1 + 0.4))
        L = layer(); d = ImageDraw.Draw(L)
        ka = seg(t, t1 + 2.4, t1 + 2.9)
        if ka > 0: d.text((540, 1500), 'GAIA  ·  ESA  ·  2013', font=F('Poppins-Bold.ttf', 40), fill=CY + (int(255 * ka),), anchor='mm')
        im.alpha_composite(L)
    tag(im); return im

def scene_moon(t):
    t0 = S['L15c']
    a = starfield(bright=0.7) + nebula(seed=17, tint=(0.2, 0.2, 0.4), amt=0.3)
    z = lerp(1.0, 1.25, seg(t, t0, S['L17']))
    sphere(a, 300, 1500, 90 * z, 'earth', light=(0.8, -0.3, 0.5), rot=1.0, atmo=(0.25, 0.5, 1.1))
    sphere(a, 760, 760, 230 * z, 'moon', light=(-0.7, -0.2, 0.6), rot=0.3)
    cx, cy = 760 - 60 * z, 760 - 40 * z
    add_glow_point(a, cx, cy, 2.5, (1.0, 0.8, 0.3), 2.0)
    im = Image.fromarray(to8(tonemap(glow(a), 1.15))).convert('RGBA')
    L = layer(); d = ImageDraw.Draw(L)
    ring(d, (cx, cy), 26, col=YEL, w=3)
    d.line((cx - 20, cy + 20, 420, 1080), fill=YEL + (230,), width=3)
    d.text((420, 1120), 'a 2 cm coin', font=F('Poppins-Bold.ttf', 40), fill=YEL + (255,), anchor='mm')
    for q in range(20):
        x0 = lerp(300, 760, q / 20); y0 = lerp(1500, 760, q / 20)
        x1 = lerp(300, 760, (q + 0.5) / 20); y1 = lerp(1500, 760, (q + 0.5) / 20)
        if 0.25 < q / 20 < 0.75: d.line((x0, y0, x1, y1), fill=(200, 210, 240, 140), width=2)
    d.text((640, 1250), '384,400 km', font=F('Poppins-Bold.ttf', 40), fill=WH + (230,), anchor='mm')
    im.alpha_composite(L)
    caption(im, ['A', 'JUMP', 'AS', 'SMALL', 'AS', 'A', 'COIN', 'ON', 'THE', 'MOON'], {'COIN', 'MOON'}, y=1700, size=46)
    pill(im, 540, 260, 'FIX: GAIA', GRN, alpha=1)
    tag(im); return im

def scene_bubble(t):
    t0 = S['L17']
    # camera: from near the Sun pull back to frame-0 pose
    k = seg(t, t0 - 0.2, S['L18'] + 1.0)
    near = SUN + np.array([3.0, 1.0, 2.6])
    cam = near * (1 - k) + CAM0 * k
    look = SUN * (1 - k) + np.zeros(3) * k
    fov = lerp(70, 60, k)
    P = G()[0]
    inb = np.random.default_rng(77).random(len(P)) < 0.01
    fill = seg(t, S['L15c'] - 0.5, t0 + 1.0)
    dim = seg(t, t0 + 0.3, t0 + 1.2) * (1 - seg(t, TOT - 1.6, TOT - 0.6))
    sw = np.where(inb, 1.0 + 7.0 * dim, 1.0 - 0.55 * dim)
    img = gal(cam, look, fov=fov, star_w=sw)
    sx, sy, sz = sun_px(cam, look, fov)
    im = Image.fromarray(img).convert('RGBA')
    L = layer(); d = ImageDraw.Draw(L)
    a99 = seg(t, S['L18'], S['L18'] + 0.6)
    lab = seg(t, t0 + 0.4, t0 + 1.0) * (1 - seg(t, TOT - 1.6, TOT - 0.9))
    if lab > 0:
        d.text((540, 470), '1 IN 100 STARS', font=F('Poppins-Bold.ttf', 70), fill=YEL + (int(255 * lab),), anchor='mm', stroke_width=5, stroke_fill=(0, 0, 0, int(200 * lab)))
        d.text((540, 545), 'measured by Gaia (bright dots)', font=F('Poppins-Medium.ttf', 34), fill=WH + (int(230 * lab),), anchor='mm', stroke_width=3, stroke_fill=(0, 0, 0, int(200 * lab)))
    d.text((540, 1585), 'our 3D model of the galaxy', font=F('Poppins-Medium.ttf', 32), fill=(215, 225, 240, 210), anchor='mm')
    im.alpha_composite(L)
    # counter back to frame-0 state at the very end (loop)
    cnt = 2_000_000_000 * seg(t, S['L15c'] - 0.3, t0 + 0.8) ** 3
    end = seg(t, TOT - 1.3, TOT - 0.5)
    if end < 1:
        shadow_text(im, (540, 230), f'STARS MEASURED  {counter_text(cnt)}', F('Poppins-Bold.ttf', 40), WH, alpha=1 - end)
        if t < S['L18']:
            caption(im, ['ONLY', 'ONE', 'PERCENT'], {'ONE', 'PERCENT'}, alpha=seg(t, t0 + 0.2, t0 + 0.5))
        else:
            caption(im, ['99%', 'STILL', 'WAITING'], {'99%'}, alpha=1 - end)
    if end > 0:
        L2 = layer(); d3 = ImageDraw.Draw(L2); spaced(d3, 540, 240, 'GAIA JUST MEASURED', F('Poppins-Medium.ttf', 36), WH + (int(235 * end),), sp=6)
        rr = 34; d3.ellipse((sx - rr, sy - rr, sx + rr, sy + rr), outline=CY + (int(255 * end),), width=5); d3.ellipse((sx - 6, sy - 6, sx + 6, sy + 6), fill=(255, 236, 170, int(255 * end)))
        d3.line((sx + rr, sy - rr * 0.3, sx + rr + 60, sy - 60), fill=CY + (int(255 * end),), width=3); d3.text((sx + rr + 66, sy - 82), 'YOU ARE HERE', font=F('Poppins-Bold.ttf', 30), fill=CY + (int(255 * end),), stroke_width=3, stroke_fill=(0, 0, 0, int(200 * end)))
        im.alpha_composite(L2)
        shadow_text(im, (540, 1390), '2,000,000,000', F('Poppins-Bold.ttf', 112), YEL, alpha=end)
        shadow_text(im, (540, 1490), 'STARS', F('Poppins-Bold.ttf', 60), WH, alpha=end)
    tag(im); return im

def small_counter(im, t):
    """top counter during the chain (L04..L15c)."""
    if t < S['L04'] or t > S['L17'] - 0.3: return
    if t < S['L10'] + 1.0: n = 0
    elif t < S['L15c']: n = 1
    else: n = 1
    shadow_text(im, (540, 340), f'STARS MEASURED  {n:,}', F('Poppins-Bold.ttf', 34), WH, alpha=0.9)

SCENES = [
    (0, S['L04'], scene_galaxy_open),
    (S['L04'], S['L05'], scene_ceiling),
    (S['L05'], S['L07'], scene_thumb),
    (S['L07'], S['L09'], scene_orbit),
    (S['L09'], S['L10'], scene_coin),
    (S['L10'], S['L11'], scene_bessel),
    (S['L11'], S['L15c'], scene_air),
    (S['L15c'], S['L17'], scene_moon),
    (S['L17'], TOT, scene_bubble),
]

def frame(t):
    for i, (a, b, fn) in enumerate(SCENES):
        if a <= t < b or (i == len(SCENES) - 1 and t >= a):
            im = fn(t)
            small_counter(im, t)
            # crossfade 0.25 s from previous scene
            if i > 0 and t - a < 0.25:
                prev = SCENES[i - 1][2](a - 0.001)
                small_counter(prev, a - 0.001)
                im = Image.blend(prev.convert('RGB'), im.convert('RGB'), (t - a) / 0.25).convert('RGBA')
            return np.asarray(im.convert('RGB'))
    return np.zeros((H, W, 3), np.uint8)

if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'frame':
        Image.fromarray(frame(float(sys.argv[2]))).save(sys.argv[3])
    elif cmd == 'sheet':
        ts = [float(x) for x in sys.argv[2].split(',')]
        ims = [Image.fromarray(frame(x)).resize((270, 480), Image.LANCZOS) for x in ts]
        cols = 6; rows = (len(ims) + cols - 1) // cols
        sh = Image.new('RGB', (cols * 280, rows * 490), (25, 25, 25))
        for i, im in enumerate(ims):
            sh.paste(im, ((i % cols) * 280, (i // cols) * 490))
            ImageDraw.Draw(sh).text(((i % cols) * 280 + 6, (i // cols) * 490 + 4), f'{ts[i]:.1f}', fill=(255, 255, 0))
        sh.save(sys.argv[3])
    elif cmd == 'vid':
        t0, t1, out = float(sys.argv[2]), float(sys.argv[3]), sys.argv[4]
        p = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                              '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '16', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
        n0, n1 = int(round(t0 * FPS)), int(round(t1 * FPS))
        for n in range(n0, n1):
            p.stdin.write(frame(n / FPS).tobytes())
        p.stdin.close(); p.wait()
