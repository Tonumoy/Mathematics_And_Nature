# CC-FLAT drawing kit for SC#20 (own code; flat vector shapes, soft gradients, glow, grain)
import skia, math, random, numpy as np
W, H = 1080, 1920          # design units; surface is 2x (2160x3840)
SS = 2
FONT_DIR = '/mnt/user-data/uploads/Mathematics_And_Nature/_assets/fonts/'
TF_XB = skia.Typeface.MakeFromFile(FONT_DIR + 'Poppins-ExtraBold.ttf')
TF_SB = skia.Typeface.MakeFromFile(FONT_DIR + 'Poppins-SemiBold.ttf')
TF_MO = skia.Typeface.MakeFromFile(FONT_DIR + 'JetBrainsMono.ttf')

# palette
NAVY0 = (11, 14, 46); NAVY1 = (28, 22, 82); PLUM = (74, 36, 104); PINK = (255, 122, 162)
ORANGE = (255, 146, 64); GOLD = (255, 211, 92); CYAN = (88, 226, 255); CREAM = (255, 244, 226)
ROCK = (104, 90, 122); ROCK_D = (66, 54, 84); HOT = (255, 104, 52); ICE = (150, 200, 245)
YEL = (255, 220, 60)

def C(rgb, a=1.0):
    return skia.Color(int(rgb[0]), int(rgb[1]), int(rgb[2]), int(max(0, min(1, a)) * 255))

def lerp(a, b, t): return a + (b - a) * t
def lc(c1, c2, t): return tuple(lerp(c1[i], c2[i], t) for i in range(3))
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease(t): t = clamp(t); return t * t * (3 - 2 * t)
def eio(t): t = clamp(t); return 0.5 - 0.5 * math.cos(math.pi * t)
def eout(t): t = clamp(t); return 1 - (1 - t) ** 3
def back(t, s=1.7):
    t = clamp(t); t -= 1; return t * t * ((s + 1) * t + s) + 1
def win(t, a, b): return clamp((t - a) / max(1e-6, b - a))

def paint(rgb, a=1.0, blur=0, stroke=0, cap=True):
    p = skia.Paint(AntiAlias=True, Color=C(rgb, a))
    if blur > 0:
        p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
    if stroke > 0:
        p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(stroke)
        if cap: p.setStrokeCap(skia.Paint.kRound_Cap); p.setStrokeJoin(skia.Paint.kRound_Join)
    return p

def radial(cx, cy, r, cols, stops=None, a=1.0):
    p = skia.Paint(AntiAlias=True)
    p.setShader(skia.GradientShader.MakeRadial((cx, cy), max(r, 0.1), [C(c, a * (al if len(cc) == 2 else 1)) for cc in cols for c, al in [cc if len(cc) == 2 else (cc, 1)]], stops))
    return p

def rgrad(cx, cy, r, colors, stops=None):
    # colors: list of (rgb, alpha)
    p = skia.Paint(AntiAlias=True)
    p.setShader(skia.GradientShader.MakeRadial((cx, cy), max(r, 0.1), [C(c, al) for c, al in colors], stops))
    return p

def lgrad(x0, y0, x1, y1, colors, stops=None):
    p = skia.Paint(AntiAlias=True)
    p.setShader(skia.GradientShader.MakeLinear([(x0, y0), (x1, y1)], [C(c, al) for c, al in colors], stops))
    return p

def glow(c, x, y, r, rgb, a=0.6):
    c.drawCircle(x, y, r, rgrad(x, y, r, [(rgb, a), (rgb, a * 0.35), (rgb, 0)], [0, 0.35, 1]))

def blob_path(cx, cy, r, seed, n=9, rough=0.18, sx=1.0, sy=1.0, rot=0.0):
    rnd = random.Random(seed)
    pts = []
    for i in range(n):
        a = i / n * 2 * math.pi + rot
        rr = r * (1 + rough * (rnd.random() * 2 - 1))
        pts.append((cx + math.cos(a) * rr * sx, cy + math.sin(a) * rr * sy))
    p = skia.Path()
    mids = [((pts[i][0] + pts[(i + 1) % n][0]) / 2, (pts[i][1] + pts[(i + 1) % n][1]) / 2) for i in range(n)]
    p.moveTo(*mids[-1])
    for i in range(n):
        p.quadTo(pts[i][0], pts[i][1], mids[i][0], mids[i][1])
    p.close()
    return p

def text(c, s, x, y, size, rgb=CREAM, a=1.0, tf=None, align='c', shadow=True, spacing=0):
    tf = tf or TF_XB
    f = skia.Font(tf, size)
    w = f.measureText(s)
    if align == 'c': x0 = x - w / 2
    elif align == 'r': x0 = x - w
    else: x0 = x
    if shadow:
        c.drawString(s, x0 + size * 0.04, y + size * 0.06, f, paint(NAVY0, 0.55 * a, blur=size * 0.06))
    c.drawString(s, x0, y, f, paint(rgb, a))
    return w

def rich(c, parts, x, y, size, a=1.0, tf=None, shadow=True):
    """parts: list of (string, rgb). Centered on x."""
    tf = tf or TF_XB
    f = skia.Font(tf, size)
    tot = sum(f.measureText(s) for s, _ in parts)
    xx = x - tot / 2
    for s, col in parts:
        if shadow:
            c.drawString(s, xx + size * 0.04, y + size * 0.06, f, paint(NAVY0, 0.55 * a, blur=size * 0.06))
        c.drawString(s, xx, y, f, paint(col, a))
        xx += f.measureText(s)

def pill(c, cx, cy, w, h, rgb, a):
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(cx - w / 2, cy - h / 2, w, h), h / 2, h / 2), paint(rgb, a))

# ---------- characters ----------
def eyes(c, x, y, s, look=(0, 0), blink=0.0, mood='grumpy', a=1.0):
    """two dot eyes. s = eye radius"""
    for side in (-1, 1):
        ex = x + side * s * 1.45
        hgt = s * (1 - 0.9 * blink)
        c.drawOval(skia.Rect.MakeXYWH(ex - s, y - hgt, 2 * s, 2 * hgt), paint(CREAM, a))
        if blink < 0.8:
            pr = s * 0.55
            c.drawCircle(ex + look[0] * s * 0.35, y + look[1] * s * 0.35 + s * 0.1, pr, paint((24, 18, 40), a))
            c.drawCircle(ex + look[0] * s * 0.35 - pr * 0.35, y + look[1] * s * 0.35 - pr * 0.25, pr * 0.3, paint(CREAM, a))
        if mood == 'grumpy':
            c.save(); c.translate(ex, y - s * 1.25); c.rotate(-side * 18)
            c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-s * 1.05, -s * 0.22, s * 2.1, s * 0.44), s * 0.22, s * 0.22), paint((34, 26, 50), a))
            c.restore()
        elif mood == 'worried':
            c.save(); c.translate(ex, y - s * 1.3); c.rotate(side * 16)
            c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-s * 0.95, -s * 0.2, s * 1.9, s * 0.4), s * 0.2, s * 0.2), paint((34, 26, 50), a))
            c.restore()

def happy_eyes(c, x, y, s, rgb=(30, 40, 70), a=1.0):
    for side in (-1, 1):
        p = skia.Path(); ex = x + side * s * 1.5
        p.addArc(skia.Rect.MakeXYWH(ex - s, y - s * 0.6, 2 * s, 2 * s), 200, 140)
        c.drawPath(p, paint(rgb, a, stroke=s * 0.45))

CRACKS = [[(-0.05, -0.9), (0.08, -0.5), (-0.06, -0.2), (0.1, 0.15)],
          [(0.55, -0.55), (0.3, -0.25), (0.42, 0.05)],
          [(-0.75, 0.2), (-0.45, 0.3), (-0.3, 0.62)],
          [(0.2, 0.5), (0.45, 0.72)]]

def phae(c, x, y, r, t, heat=0.0, cold=0.0, crack=0.0, sq=0.0, mood='grumpy', look=(0, 0), sweat=0.0, shiver=0.0, a=1.0):
    """Phae: grumpy cracked rock. sq>0 squash, <0 stretch."""
    if shiver > 0: x += math.sin(t * 70) * r * 0.03 * shiver
    sx, sy = 1 + 0.25 * sq, 1 - 0.25 * sq
    base = lc(lc(ROCK, HOT, heat * 0.85), ICE, cold * 0.75)
    dark = lc(lc(ROCK_D, (150, 50, 30), heat * 0.8), (70, 100, 150), cold * 0.7)
    if heat > 0: glow(c, x, y, r * 2.4, ORANGE, 0.55 * heat * a)
    if cold > 0: glow(c, x, y, r * 1.8, ICE, 0.25 * cold * a)
    c.save(); c.translate(x, y); c.scale(sx, sy)
    body = blob_path(0, 0, r, 7, n=10, rough=0.16)
    c.drawPath(body, paint(base, a))
    c.save(); c.clipPath(body, doAntiAlias=True)
    c.drawPath(blob_path(r * 0.18, r * 0.25, r * 1.02, 7, n=10, rough=0.16), paint(dark, 0.55 * a))
    c.drawCircle(-r * 0.35, -r * 0.45, r * 0.55, rgrad(-r * 0.35, -r * 0.45, r * 0.55, [(CREAM, 0.22 * a), (CREAM, 0)]))
    for (cx, cy, cr) in [(-0.45, 0.35, 0.16), (0.5, -0.1, 0.12), (0.15, 0.6, 0.1), (-0.6, -0.3, 0.08)]:
        c.drawOval(skia.Rect.MakeXYWH(r * cx - r * cr, r * cy - r * cr * 0.75, 2 * r * cr, 1.5 * r * cr), paint(dark, 0.8 * a))
    # cracks
    if crack > 0:
        for k, cr in enumerate(CRACKS):
            prog = clamp(crack * 1.6 - k * 0.2)
            if prog <= 0: continue
            pth = skia.Path(); pth.moveTo(cr[0][0] * r, cr[0][1] * r)
            segs = len(cr) - 1; L = prog * segs
            for i in range(1, len(cr)):
                f = clamp(L - (i - 1))
                if f <= 0: break
                px = lerp(cr[i - 1][0], cr[i][0], f) * r; py = lerp(cr[i - 1][1], cr[i][1], f) * r
                pth.lineTo(px, py)
            c.drawPath(pth, paint((40, 22, 36), a, stroke=r * 0.07))
            if heat > 0.2: c.drawPath(pth, paint(GOLD, heat * a, stroke=r * 0.03))
    c.restore()
    # face
    blink = 1.0 if (t % 3.7) < 0.12 else 0.0
    eyes(c, -r * 0.05, -r * 0.08, r * 0.16, look=look, blink=blink, mood=mood, a=a)
    m = skia.Path()
    if mood == 'happy':
        m.addArc(skia.Rect.MakeXYWH(-r * 0.18, r * 0.12, r * 0.36, r * 0.3), 20, 140)
    else:
        m.addArc(skia.Rect.MakeXYWH(-r * 0.16, r * 0.28, r * 0.32, r * 0.24), 200, 140)
    c.drawPath(m, paint((34, 26, 50), a, stroke=r * 0.05))
    c.restore()
    # sweat drops
    if sweat > 0:
        for k in range(3):
            ph = (t * 0.9 + k * 0.33) % 1.0
            dx = x + r * (0.55 + 0.25 * k) * (1 if k % 2 else -1) * 0.9
            dy = y - r * 0.55 + ph * r * 1.1
            s = r * 0.1
            p = skia.Path(); p.moveTo(dx, dy - s * 1.8); p.quadTo(dx + s, dy - s * 0.2, dx, dy + s); p.quadTo(dx - s, dy - s * 0.2, dx, dy - s * 1.8)
            c.drawPath(p, paint((140, 210, 255), sweat * a * (1 - ph)))

def crumb(c, x, y, s, t, seed=0, hot=0.0, a=1.0, face=True):
    col = lc((150, 128, 160), (255, 170, 90), hot)
    c.drawPath(blob_path(x, y, s, seed, n=7, rough=0.2), paint(col, a))
    c.drawCircle(x - s * 0.3, y - s * 0.35, s * 0.4, paint(CREAM, 0.18 * a))
    if face and s > 5:
        for side in (-1, 1):
            c.drawCircle(x + side * s * 0.32, y - s * 0.05, s * 0.17, paint((30, 22, 44), a))
        c.drawCircle(x + s * 0.0, y + s * 0.32, s * 0.08, paint((30, 22, 44), a))

def comet(c, x, y, r, t, a=1.0, mood='happy', tail_dir=(1, -0.4)):
    dx, dy = tail_dir; L = math.hypot(dx, dy); dx /= L; dy /= L
    for k in range(6):
        f = (k + 1) / 6
        cx, cy = x + dx * r * 4.5 * f, y + dy * r * 3.2 * f
        c.drawCircle(cx, cy, r * (1.05 - 0.13 * k), paint((170, 230, 255), a * 0.22 * (1 - f * 0.55), blur=r * 0.3))
    glow(c, x, y, r * 2.2, (160, 220, 255), 0.4 * a)
    c.drawPath(blob_path(x, y, r, 21, n=9, rough=0.1), paint((215, 240, 255), a))
    c.drawPath(blob_path(x + r * 0.15, y + r * 0.2, r * 0.8, 22, n=8, rough=0.15), paint((160, 190, 225), 0.5 * a))
    for (ox, oy, s) in [(-0.4, 0.3, 0.12), (0.35, 0.4, 0.09)]:
        c.drawCircle(x + ox * r, y + oy * r, s * r, paint((110, 120, 150), 0.6 * a))
    if mood == 'happy':
        happy_eyes(c, x - r * 0.05, y - r * 0.05, r * 0.14, a=a)
    else:
        eyes(c, x - r * 0.05, y - r * 0.08, r * 0.15, mood='none', look=(-1, 0), a=a)
        c.drawCircle(x, y + r * 0.35, r * 0.09, paint((40, 40, 70), a))

def earth(c, x, y, r, t, a=1.0, happy=True):
    glow(c, x, y, r * 1.45, (120, 190, 255), 0.5 * a)
    c.drawCircle(x, y, r * 1.06, paint((150, 210, 255), 0.35 * a))
    c.drawCircle(x, y, r, rgrad(x - r * 0.3, y - r * 0.35, r * 1.4, [((90, 170, 255), a), ((40, 90, 200), a), ((25, 50, 140), a)], [0, 0.6, 1]))
    c.save(); c.clipPath(skia.Path().addCircle(x, y, r), doAntiAlias=True)
    off = (t * 0.05 % 1.0) * r * 2.4
    for k, (ox, oy, s, sd) in enumerate([(-0.5, -0.35, 0.42, 3), (0.35, 0.25, 0.5, 4), (-0.2, 0.55, 0.3, 5), (0.7, -0.55, 0.3, 6)]):
        for rep in (0, -2.4):
            cx = x + (ox * r + off + rep * r)
            if cx > x + r * 1.7: cx -= r * 2.4 * 2
            c.drawPath(blob_path(cx, y + oy * r, s * r, sd, n=8, rough=0.3), paint((96, 200, 120), a))
    c.drawCircle(x + r * 0.35, y + r * 0.4, r * 0.95, paint((10, 20, 70), 0.28 * a))
    c.restore()
    if happy:
        happy_eyes(c, x, y - r * 0.05, r * 0.12, rgb=(20, 30, 70), a=a)
        m = skia.Path(); m.addArc(skia.Rect.MakeXYWH(x - r * 0.12, y + r * 0.08, r * 0.24, r * 0.18), 20, 140)
        c.drawPath(m, paint((20, 30, 70), a, stroke=r * 0.04))
        for side in (-1, 1):
            c.drawCircle(x + side * r * 0.36, y + r * 0.12, r * 0.08, paint(PINK, 0.45 * a))

def sun(c, x, y, r, t, a=1.0):
    glow(c, x, y, r * 3.2, ORANGE, 0.55 * a)
    glow(c, x, y, r * 1.8, GOLD, 0.6 * a)
    for k in range(14):
        ang = k / 14 * 2 * math.pi + t * 0.15
        L = r * (1.25 + 0.08 * math.sin(t * 2 + k))
        p = skia.Path(); w = 0.11
        p.moveTo(x + math.cos(ang - w) * r * 0.95, y + math.sin(ang - w) * r * 0.95)
        p.lineTo(x + math.cos(ang) * L, y + math.sin(ang) * L)
        p.lineTo(x + math.cos(ang + w) * r * 0.95, y + math.sin(ang + w) * r * 0.95)
        p.close(); c.drawPath(p, paint(GOLD, 0.55 * a))
    c.drawCircle(x, y, r, rgrad(x - r * 0.3, y - r * 0.3, r * 1.3, [((255, 245, 180), a), ((255, 200, 70), a), ((255, 140, 50), a)], [0, 0.55, 1]))

# ---------- background ----------
RNG = np.random.default_rng(5)
STARS = [(RNG.uniform(0, W), RNG.uniform(0, H * 1.6), RNG.uniform(0.6, 2.6), RNG.uniform(0, 6.28), lay) for lay in range(3) for _ in range(140)]

def space_bg(c, t, pan=0.0, tint=0.0, a=1.0):
    c.drawRect(skia.Rect.MakeWH(W, H), lgrad(0, 0, 0, H, [(NAVY0, 1), (NAVY1, 1), (PLUM, 1)], [0, 0.6, 1]))
    for (cx, cy, rr, col, al) in [(200, 500, 420, PINK, 0.12), (880, 1300, 520, (120, 80, 255), 0.13), (600, 1800, 600, ORANGE, 0.08 + 0.1 * tint)]:
        glow(c, cx, cy - pan * 0.2, rr, col, al)
    for (sx, sy, sr, ph, lay) in STARS:
        yy = (sy - pan * (0.15 + 0.25 * lay)) % (H * 1.2) - 50
        tw = 0.55 + 0.45 * math.sin(t * (1.5 + lay) + ph)
        c.drawCircle(sx, yy, sr * (0.6 + 0.3 * lay), paint(CREAM, tw * (0.4 + 0.2 * lay)))

def meteor(c, x, y, ang, L, prog, a=1.0, w=4.0, col=(255, 236, 210)):
    """streak: head at prog along path"""
    if prog <= 0 or prog >= 1.2: return
    hx = x + math.cos(ang) * L * min(prog, 1); hy = y + math.sin(ang) * L * min(prog, 1)
    tl = L * 0.45 * min(1, prog * 2)
    tx = hx - math.cos(ang) * tl; ty = hy - math.sin(ang) * tl
    fade = a * (1 - clamp((prog - 0.85) / 0.35))
    p = skia.Paint(AntiAlias=True, StrokeWidth=w, Style=skia.Paint.kStroke_Style, StrokeCap=skia.Paint.kRound_Cap)
    p.setShader(skia.GradientShader.MakeLinear([(tx, ty), (hx, hy)], [C(col, 0), C(col, fade)]))
    c.drawLine(tx, ty, hx, hy, p)
    p2 = skia.Paint(p); p2.setStrokeWidth(w * 4); p2.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, w * 2.5))
    p2.setShader(skia.GradientShader.MakeLinear([(tx, ty), (hx, hy)], [C(PINK, 0), C(PINK, fade * 0.6)]))
    c.drawLine(tx, ty, hx, hy, p2)
    glow(c, hx, hy, w * 5, (255, 240, 220), fade * 0.9)

# rooftop / landscape scene (original design: Indian rooftop at night)
def rooftop(c, t, pan=0.0, a=1.0, people=True):
    yoff = pan
    glow(c, 540, 1380 + yoff * 0.4, 900, (255, 120, 120), 0.28 * a)
    glow(c, 540, 1450 + yoff * 0.4, 600, ORANGE, 0.25 * a)
    # crescent moon low on the west
    mx, my = 190, 1180 + yoff * 0.3
    glow(c, mx, my, 120, CREAM, 0.25 * a)
    c.save(); cp = skia.Path().addCircle(mx + 18, my - 12, 44); c.clipPath(cp, skia.ClipOp.kDifference, True)
    c.drawCircle(mx, my, 46, paint(CREAM, a)); c.restore()
    # far hills
    for k, (yb, col, amp, fq, ph) in enumerate([(1330, (52, 30, 92), 60, 0.006, 1.0), (1440, (36, 22, 70), 50, 0.009, 2.0)]):
        p = skia.Path(); p.moveTo(0, H + 400)
        for xx in range(0, W + 41, 40):
            p.lineTo(xx, yb + yoff * (0.4 + 0.3 * k) + amp * math.sin(xx * fq + ph) + 25 * math.sin(xx * fq * 2.7))
        p.lineTo(W, H + 400); p.close(); c.drawPath(p, paint(col, a))
    # skyline
    rnd = random.Random(11); x = -20; base = 1560 + yoff * 0.85
    while x < W + 20:
        bw = rnd.randint(70, 150); bh = rnd.randint(90, 260)
        c.drawRect(skia.Rect.MakeXYWH(x, base - bh, bw, bh + 600), paint((24, 16, 52), a))
        if rnd.random() < 0.5:  # water tank
            c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x + bw * 0.25, base - bh - 34, 40, 34), 8, 8), paint((24, 16, 52), a))
        for wy in range(int(base - bh + 25), int(base - 10), 40):
            for wx in range(int(x + 14), int(x + bw - 20), 32):
                if rnd.random() < 0.28:
                    c.drawRect(skia.Rect.MakeXYWH(wx, wy, 12, 16), paint(GOLD, 0.75 * a))
        x += bw + rnd.randint(4, 18)
    # our rooftop (foreground)
    fy = 1640 + yoff * 1.3
    c.drawRect(skia.Rect.MakeXYWH(-10, fy, W + 20, 600), paint((14, 10, 34), a))
    c.drawRect(skia.Rect.MakeXYWH(-10, fy - 22, W + 20, 26), paint((20, 14, 44), a))
    # tree silhouette left
    for (cx, cy, rr) in [(70, fy - 230, 120), (160, fy - 300, 110), (30, fy - 350, 90), (200, fy - 190, 90)]:
        c.drawPath(blob_path(cx, cy, rr, int(cx), n=9, rough=0.2), paint((12, 9, 30), a))
    c.drawRect(skia.Rect.MakeXYWH(95, fy - 200, 26, 200), paint((12, 9, 30), a))
    if people:
        # two friends sitting, one pointing (original simple figures)
        for (px, hr, pointing) in [(640, 30, True), (760, 26, False)]:
            c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(px - hr, fy - hr * 3.4, hr * 2, hr * 3.4), hr, hr), paint((12, 9, 30), a))
            c.drawCircle(px, fy - hr * 4.1, hr, paint((12, 9, 30), a))
            if pointing:
                ang = -2.2 + 0.05 * math.sin(t * 2)
                c.drawLine(px, fy - hr * 2.7, px + math.cos(ang) * hr * 3, fy - hr * 2.7 + math.sin(ang) * hr * 3, paint((12, 9, 30), a, stroke=hr * 0.55))

RADIANT = (760, 640)
def meteor_shower(c, t, rate=1.0, a=1.0, seed=3, ymax=1500):
    rnd = random.Random(seed)
    for k in range(int(520*rate)):
        t0 = rnd.uniform(-1.2, 60); dur = rnd.uniform(0.55, 1.0)
        ang = rnd.uniform(0, 2 * math.pi)
        if 0.9 < ang % (2 * math.pi) < 2.3: ang += 1.6  # avoid straight down-hidden
        d0 = rnd.uniform(40, 300); L = rnd.uniform(320, 720)
        prog = (t - t0) / dur
        if 0 < prog < 1.2:
            x0 = RADIANT[0] + math.cos(ang) * d0; y0 = RADIANT[1] + math.sin(ang) * d0
            if y0 > ymax: continue
            meteor(c, x0, y0, ang, L, prog, a=a, w=rnd.uniform(4, 8))
