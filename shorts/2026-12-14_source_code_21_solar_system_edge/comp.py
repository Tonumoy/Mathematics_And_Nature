"""Overlays on 3D frames -> raw RGB to stdout. python3 comp.py a b | ffmpeg ...  or --png t1,t2"""
import sys, math, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import tl, data_v1
from tl import S, E, KW, pr, lerp
W, H, FPS = 1080, 1920, 30
FB = '/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf'
FM = '/usr/share/fonts/truetype/google-fonts/Poppins-Medium.ttf'
Y = (255, 214, 0); WH = (255, 255, 255); CY = (90, 225, 255); RED = (255, 90, 80); GRN = (90, 230, 140); AMB = (255, 170, 60); BLU = (110, 170, 255)
_fc = {}
def F(s, p=FB):
    if (p, s) not in _fc: _fc[(p, s)] = ImageFont.truetype(p, s)
    return _fc[(p, s)]
def fade(t, a, b, fi=0.25, fo=0.25): return pr(t, a, a + fi) * (1 - pr(t, b - fo, b))
def rich(d, x, y, parts, size, alpha=255, stroke=0):
    f = F(size); tw = sum(d.textlength(t, font=f) for t, _ in parts); cx = x - tw / 2
    for t, c in parts:
        d.text((cx, y), t, font=f, fill=c + (int(alpha),), anchor='lm', stroke_width=stroke, stroke_fill=(0, 0, 0, int(alpha * 0.8))); cx += d.textlength(t, font=f)
    return tw
def band(d, cx, cy, w, h, a, r=26, col=(6, 8, 16)): d.rounded_rectangle((cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), r, fill=col + (int(a),))
def pill(d, x, y, text, col, a, size=32):
    f = F(size); tw = d.textlength(text, font=f); pad = 22; w = tw + pad * 2 + 26
    x = min(max(x, 45 + w / 2), 1035 - w / 2)
    d.rounded_rectangle((x - w / 2, y - size * 0.85, x + w / 2, y + size * 0.85), size * 0.85, fill=(8, 10, 20, int(205 * a / 255)), outline=col + (int(a),), width=3)
    d.ellipse((x - w / 2 + pad - 4, y - 8, x - w / 2 + pad + 12, y + 8), fill=col + (int(a),))
    d.text((x - w / 2 + pad + 26, y), text, font=f, fill=WH + (int(a),), anchor='lm')
CAP = {
 'L01': None,
 'L02': [("Where does our ", WH), ("solar system", Y), (" end?", WH)],
 'L03': [("One answer: where the Sun's ", WH), ("wind gives up", Y)],
 'L04': [("A nonstop wind, like a ", WH), ("hair dryer", Y)],
 'L05': [("It ", WH), ("spreads out", Y), (" like spray", WH)],
 'L06': [("2x as far = ", WH), ("4x the space", Y)],
 'L07': [("Too weak to push back the ", WH), ("gas between stars", Y)],
 'L08': [("That's where the ", WH), ("bubble ends", Y)],
 'L09': [("2012: ", WH), ("Voyager 1", Y), (" got there", WH)],
 'L10': [("The Sun's particles ", WH), ("dropped", Y)],
 'L11': [("Earth = 1 step. Voyager = ", WH), ("121", Y)],
 'L12': [("NASA's ", WH), ("IMAP", Y), (" mapped the bubble", WH)],
 'L13': [("A ", WH), ("windsock", Y), (" with a swirl?", WH)],
 'L14': [("A radio hello takes ", WH), ("a whole day", Y)],
 'L15': [("Send this to someone who thinks ", WH), ("space has no walls", Y)],
}
def captions(d, t):
    for k, parts in CAP.items():
        if not parts: continue
        a, b = S(k) - 0.1, E(k) + 0.25
        if k == 'L15': b = tl.TOTAL - 0.45
        al = 255 * fade(t, a, b, 0.15, 0.2)
        if al < 2: continue
        f = F(46); tw = sum(d.textlength(x, font=f) for x, _ in parts)
        if tw > 900:  # two lines for long caption
            band(d, 540, 1500, 960, 150, 180 * al / 255)
            rich(d, 540, 1465, parts[:1], 44, al); rich(d, 540, 1532, parts[1:], 46, al)
        else:
            band(d, 540, 1500, tw + 70, 92, 180 * al / 255); rich(d, 540, 1500, parts, 46, al)
def ring(d, x, y, r, col, a, w=5):
    d.ellipse((x - r, y - r, x + r, y + r), outline=col + (int(a),), width=w)
def glow_layer(size=(W, H)): return Image.new('RGBA', size, (0, 0, 0, 0))
# wind particles (fixed random directions), radial outward flow
rng = np.random.default_rng(7)
PD = rng.normal(size=(420, 3)); PD /= np.linalg.norm(PD, axis=1, keepdims=True); PH = rng.random(420)
def wind(img, t):
    a = fade(t, S('L04') - 0.3, E('L08') + 0.3, 0.6, 0.6) * (1 - 0.5 * pr(t, S('L05'), S('L05') + 0.4) * (1 - pr(t, S('L07'), S('L07') + 0.4)))
    if a < 0.01: return
    lay = glow_layer(); d = ImageDraw.Draw(lay)
    for i in range(len(PD)):
        r = ((PH[i] + t * 0.22) % 1.0) ** 0.8 * 1.0
        p1 = PD[i] * r; p0 = PD[i] * max(r - 0.05, 0.0)
        q1 = tl.project(p1, t); q0 = tl.project(p0, t)
        if q1 is None or q0 is None: continue
        bri = a * min(1.0, 0.03 / (r * r + 0.03)) * 1.6 * (1 - pr(r, 0.85, 1.0))
        if bri < 0.03: continue
        d.line((q0[0], q0[1], q1[0], q1[1]), fill=(255, 200, 120, int(255 * min(bri, 1))), width=3)
    img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(1.2)))
def spray(d, t):
    a = 255 * fade(t, S('L05') + 0.1, E('L06') + 0.3, 0.3, 0.3)
    if a < 2: return
    # x-ray panel: sun at left, cone, square at 1 and 2x2 at 2
    band(d, 540, 980, 980, 620, 0.75 * a, 30, (4, 8, 20))
    d.text((90, 710), "X-RAY: WHY THE WIND FADES", font=F(30), fill=CY + (int(a),), anchor='lm')
    sx, sy = 140, 1000
    d.ellipse((sx - 26, sy - 26, sx + 26, sy + 26), fill=(255, 220, 140, int(a)))
    d1, d2 = 470, 860
    u = pr(t, S('L05') + 0.3, S('L05') + 1.2)
    for s in (-1, 1): d.line((sx, sy, sx + (d2 - sx) * u, sy + s * 200 * u), fill=AMB + (int(a * 0.6),), width=3)
    if t > S('L05') + 0.8:
        h1 = 100; d.rectangle((d1 - 6, sy - h1, d1 + 6, sy + h1), fill=(255, 200, 120, int(a)))
        d.text((d1, sy - h1 - 34), "1 square", font=F(28), fill=WH + (int(a),), anchor='mm')
        d.text((d1, sy + h1 + 34), "full push", font=F(28), fill=Y + (int(a),), anchor='mm')
    v = pr(t, S('L06'), KW['four'] + 0.3)
    if v > 0:
        h2 = 200
        for i in range(2):
            for j in range(2):
                y0 = sy - h2 + i * h2; z0 = -0 + j
                d.rectangle((d2 - 6 + j * 0, y0 + 4, d2 + 6, y0 + h2 - 4), fill=(255, 200, 120, int(a * 0.35 * v)), outline=WH + (int(a * v),))
        d.text((d2, sy - h2 - 34), "4 squares", font=F(28), fill=WH + (int(a * v),), anchor='mm')
        d.text((d2, sy + h2 + 34), "1/4 push each", font=F(28), fill=Y + (int(a * v),), anchor='mm')
    w = pr(t, KW['four'] + 0.2, KW['four'] + 0.8)
    if w > 0:
        rich(d, 420, 1250, [("push falls as  1 / ", WH), ("r²", Y)], 48, a * w)
def curve(d, t):
    a = 255 * fade(t, S('L07') - 0.1, E('L08') + 0.4, 0.3, 0.4)
    if a < 2: return
    band(d, 540, 980, 980, 620, 0.75 * a, 30, (4, 8, 20))
    x0, x1, y0, y1 = 130, 990, 1220, 760
    d.line((x0, y0, x1, y0), fill=WH + (int(a * 0.6),), width=3); d.line((x0, y0, x0, y1), fill=WH + (int(a * 0.6),), width=3)
    d.text(((x0 + x1) / 2, y0 + 40), "distance from the Sun", font=F(28, FM), fill=WH + (int(a * 0.8),), anchor='mm')
    d.text((x0 + 6, y1 - 30), "push", font=F(28, FM), fill=WH + (int(a * 0.8),), anchor='lm')
    u = pr(t, S('L07'), S('L07') + 1.6)
    pts = []
    for i in range(int(200 * u) + 1):
        r = 0.05 + i / 200 * 1.45
        v = min(1.0, (0.12 / r) ** 2)
        pts.append((x0 + (r - 0.05) / 1.45 * (x1 - x0), y0 - v * (y0 - y1)))
    if len(pts) > 1: d.line(pts, fill=AMB + (int(a),), width=6)
    gy = y0 - 0.018 * 1 * (y0 - y1) - 40
    gv = pr(t, KW['between'] - 0.4, KW['between'] + 0.3)
    d.line((x0, gy, x1, gy), fill=BLU + (int(a * gv),), width=5)
    d.text((x1, gy - 30), "gas between stars", font=F(28), fill=BLU + (int(a * gv),), anchor='rm')
    d.text((x0 + 200, y1 + 60), "Sun's wind", font=F(30), fill=AMB + (int(a * u),), anchor='lm')
    c = pr(t, S('L08') - 0.2, S('L08') + 0.3)
    if c > 0:
        # crossing where (0.12/r)^2 = level
        lev = (y0 - gy) / (y0 - y1); rc = 0.12 / math.sqrt(lev); xc = x0 + (rc - 0.05) / 1.45 * (x1 - x0)
        ring(d, xc, gy, 26 + 10 * (1 - c), Y, a * c, 5)
        d.text((xc, gy - 70), "EDGE", font=F(36), fill=Y + (int(a * c),), anchor='mm')
def chart(d, t):
    a = 255 * fade(t, S('L10') - 0.2, E('L10') + 0.5, 0.3, 0.4)
    if a < 2: return
    band(d, 540, 960, 980, 640, 0.86 * a, 30, (4, 8, 20))
    d.text((90, 690), "VOYAGER 1 · REAL NASA DATA · 2012", font=F(28), fill=CY + (int(a),), anchor='lm')
    d.text((90, 735), "Sun's particles hitting its detector, per day", font=F(28, FM), fill=WH + (int(a * 0.85),), anchor='lm')
    x0, x1, y0, y1 = 120, 990, 1180, 790
    d.line((x0, y0, x1, y0), fill=WH + (int(a * 0.5),), width=2)
    D = [(x, f) for x, f in data_v1.LECP if 150 <= x <= 274]
    u = pr(t, S('L10') + 0.1, KW['overnight'] + 0.6)
    n = max(2, int(len(D) * u))
    pts = [(x0 + (x - 150) / 125 * (x1 - x0), y0 - min(f, 1.5) / 1.5 * (y0 - y1)) for x, f in D[:n]]
    d.line(pts, fill=AMB + (int(a),), width=5)
    for p in pts[-1:]: d.ellipse((p[0] - 9, p[1] - 9, p[0] + 9, p[1] + 9), fill=Y + (int(a),))
    xa = x0 + (238 - 150) / 125 * (x1 - x0)
    m = pr(t, KW['drop'] + 0.2, KW['drop'] + 0.7)
    if m > 0:
        for yy in range(int(y1), int(y0), 18): d.line((xa, yy, xa, yy + 9), fill=Y + (int(a * m),), width=3)
        d.text((xa, y1 - 22), "25 Aug 2012", font=F(30), fill=Y + (int(a * m),), anchor='mm')
        d.text((xa + 125, y0 - 255), "sharp drop", font=F(40), fill=Y + (int(a * m),), anchor='mm')
    for lab, dd in (("Jun", 153), ("Jul", 183), ("Aug", 214), ("Sep", 245)):
        d.text((x0 + (dd - 150) / 125 * (x1 - x0), y0 + 28), lab, font=F(26, FM), fill=WH + (int(a * 0.7),), anchor='mm')
    d.text((990, 1250), "NASA SPDF · Voyager 1 LECP low-energy protons · Jun-Sep 2012", font=F(22, FM), fill=WH + (int(a * 0.6),), anchor='rm')
def probe_marks(d, t):
    q = tl.project(tl.VP, t)
    if q is None: return
    x, y = q[0], q[1]
    # hook ring (frame 0) is probe sized: use projected size
    a = 255 * fade(t, -1, 2.5, 0.01, 0.4) + 255 * pr(t, tl.TOTAL - 0.4, tl.TOTAL - 0.1)
    if a > 2:
        rr = 0.0075 / q[2] * 1.4 * H * 0.55
        ring(d, x + 10, y - 20, min(rr, 300), CY, min(a, 255), 6)
        pill(d, x + 10, y - 20 - min(rr, 300) - 45, 'VOYAGER 1 (1977)', CY, min(a, 255), 30)
    a2 = 255 * fade(t, S('L09') - 0.2, E('L11') + 0.3, 0.3, 0.3) * (1 - fade(t, S('L10') - 0.2, E('L10') + 0.5, 0.2, 0.4))
    if a2 > 2:
        ring(d, x, y, 22, CY, a2, 4)
        pill(d, x - 170, y - 70, "VOYAGER 1", CY, a2, 30)
        o = tl.project([0, 0, 0], t)
        if o is not None:
            u = pr(t, S('L09'), S('L09') + 1.4)
            d.line((o[0], o[1], lerp(o[0], x, u), lerp(o[1], y, u)), fill=CY + (int(a2 * 0.7),), width=3)
            s = pr(t, KW['one'] - 0.2, KW['steps121'] + 0.9)
            if s > 0:
                n = max(1, int(121 * s))
                for i in range(n):
                    f_ = (i + 1) / 121
                    px, py = lerp(o[0], x, f_), lerp(o[1], y, f_)
                    d.ellipse((px - 3.5, py - 3.5, px + 3.5, py + 3.5), fill=Y + (int(a2),))
                d.text((o[0] + 30, o[1] - 50), "Earth: 1 step", font=F(30), fill=WH + (int(a2 * pr(t, KW['one'], KW['one'] + 0.3)),), anchor='lm')
                cnt = f"{n} steps"
                band(d, 540, 330, 420, 110, 0.8 * a2); rich(d, 540, 330, [(str(n), Y), (" steps", WH)], 60, a2)
def imap(d, t):
    a = 255 * fade(t, S('L12') + 0.2, E('L13') + 0.3, 0.3, 0.3)
    if a < 2: return
    pill(d, 540, 330, "NASA IMAP · first maps · Dec 2026", GRN, a, 30)
    w = pr(t, KW['windsock'], KW['windsock'] + 0.4)
    if w > 0:
        tail = tl.project([-2.2, 0, 0], t)
        if tail is not None: pill(d, tail[0], tail[1] + 120, "WINDSOCK TAIL", AMB, a * w, 30)
    s = pr(t, KW['swirl'] - 0.3, KW['swirl'] + 0.3)
    if s > 0:
        q = tl.project([0.053, 0.774, 0.631], t)
        if q is not None:
            ring(d, q[0], q[1], 90, CY, a * s, 4); pill(d, q[0], q[1] - 140, "SWIRL? (being checked)", CY, a * s, 28)
    d.text((540, 1640), "Illustration based on NASA IMAP results", font=F(30), fill=WH + (int(a * 0.9),), anchor='mm', stroke_width=2, stroke_fill=(0, 0, 0, int(a * 0.8)))
def radio(d, t):
    a = 255 * fade(t, KW['radio'] - 0.3, E('L14') + 0.4, 0.3, 0.3)
    if a < 2: return
    hrs = 24 * pr(t, KW['radio'] - 0.3, KW['day'] + 0.4)
    band(d, 540, 340, 560, 110, 0.8 * a)
    rich(d, 540, 340, [(f"{int(hrs):02d}", Y), (" hours one way", WH)], 54, a)
    q = tl.project(tl.VP, t)
    if q is not None and hrs > 23.5: ring(d, q[0], q[1], 30, GRN, a, 5)
def hook(d, t):
    a = 255 * (1 - pr(t, 2.2, 2.7)) + 0 
    a = max(a, 255 * pr(t, tl.TOTAL - 0.45, tl.TOTAL - 0.12))
    if a < 2: return
    rich(d, 540, 1330, [("IT LEFT THE", WH)], 84, a, 4)
    rich(d, 540, 1435, [("SUN'S ", WH), ("BUBBLE", Y)], 100, a, 4)
def tag(d, t):
    f = F(26); txt = "SOURCE CODE #21"; tw = d.textlength(txt, font=f)
    d.rounded_rectangle((1040 - tw - 30, 170, 1040, 216), 23, fill=(8, 10, 20, 170), outline=CY + (200,), width=2)
    d.text((1040 - tw / 2 - 15, 193), txt, font=f, fill=WH + (235,), anchor='mm')
def frame(t, idx):
    p = f'f3d/{idx:05d}.jpg'
    base = Image.open(p).convert('RGB').resize((W, H), Image.LANCZOS)
    img = base.convert('RGBA')
    wind(img, t)
    lay = glow_layer(); d = ImageDraw.Draw(lay)
    spray(d, t); curve(d, t); chart(d, t)
    probe_marks(d, t); imap(d, t); radio(d, t)
    hook(d, t); captions(d, t); tag(d, t)
    img.alpha_composite(lay)
    return img.convert('RGB')
if __name__ == '__main__':
    if sys.argv[1] == '--png':
        for s in sys.argv[2].split(','):
            t = float(s); frame(t, int(round(t * FPS))).save(f'c_{s}.png')
    else:
        a, b = int(sys.argv[1]), int(sys.argv[2])
        for i in range(a, b):
            sys.stdout.buffer.write(frame(i / FPS, i).tobytes())
