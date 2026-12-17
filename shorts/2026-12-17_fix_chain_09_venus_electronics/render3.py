"""FC#9 Why does everything we send to Venus die? Photoreal stills (AI, labelled) + our own data/maths layers.
python3 render.py raw > pipe   |   python3 render.py png t1,t2,...  -> f_<t>.png"""
import sys, math, json, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, H, FPS = 1080, 1920, 30
FB = '/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf'
FM = '/usr/share/fonts/truetype/google-fonts/Poppins-Medium.ttf'
_f = {}
def F(s, b=True):
    k = (s, b)
    if k not in _f: _f[k] = ImageFont.truetype(FB if b else FM, s)
    return _f[k]
YEL = (255, 214, 64); CY = (90, 220, 255); AMB = (255, 170, 60); WH = (255, 255, 255); GRN = (110, 235, 140); RED = (255, 80, 70)
SEG = json.load(open('segs.json'))
ST = {k: t0 / 1.10 for t0, t1, a, b, k in SEG}; EN = {k: t1 / 1.10 for t0, t1, a, b, k in SEG}
KS = [s[4] for s in SEG]
TOTAL = EN[32] + 0.7
def ss(u): u = min(max(u, 0), 1); return u * u * (3 - 2 * u)
def ramp(t, a, b): return ss((t - a) / max(b - a, 1e-6))
_img = {}
def img(n):
    if n not in _img: _img[n] = Image.open(f'img/{n}.png').convert('RGB')
    return _img[n]
F0 = (1.12, (0.47, 0.55))  # frame-0 framing: molten metal on Venus rock
SH = [  # name, start, end, z0, z1, c0, c1, dim, fx
 ('lead', 0.0, ST[2], F0[0], 1.30, F0[1], (0.45, 0.56), 0, 'hot'),
 ('sub', ST[2], ST[3], 1.0, 1.18, (0.5, 0.5), (0.5, 0.55), 0, 'sea'),
 ('frost', ST[3], ST[6], 1.0, 1.15, (0.5, 0.55), (0.5, 0.52), 0, 'cold'),
 ('frost', ST[6], ST[9], 1.15, 1.30, (0.5, 0.52), (0.5, 0.50), 0.35, 'cook'),
 ('chip', ST[9], ST[11], 1.0, 1.25, (0.5, 0.55), (0.55, 0.55), 0, 'smoke'),
 ('chip', ST[11], ST[18], 1.25, 1.40, (0.55, 0.55), (0.55, 0.55), 0.72, 'smoke'),
 ('wafer', ST[18], ST[22], 1.0, 1.15, (0.55, 0.45), (0.6, 0.45), 0, ''),
 ('chamber', ST[22], ST[24], 1.0, 1.15, (0.45, 0.48), (0.45, 0.45), 0, 'flick'),
 ('chamber', ST[24], ST[26], 1.15, 1.35, (0.45, 0.45), (0.45, 0.45), 0.5, 'flick'),
 ('wafer', ST[26], ST[30], 1.25, 1.9, (0.62, 0.45), (0.62, 0.42), 0, 'kyoto'),
 ('frost', ST[30], ST[32], 1.30, 1.45, (0.5, 0.50), (0.5, 0.48), 0, 'cooked'),
 ('lead', ST[32], TOTAL + 0.1, 1.45, F0[0], (0.45, 0.56), F0[1], 0, 'hot'),
]
_rng = np.random.default_rng(7)
EMB = _rng.random((260, 4))
YY, XX = np.mgrid[0:H, 0:W].astype(np.float32)
def shimmer(a, t, amp, y0=0, y1=H):
    """heat haze: horizontal row displacement, stronger lower in frame"""
    sh = (amp * np.sin(YY[y0:y1, 0] * 0.045 + t * 9.0) * np.sin(YY[y0:y1, 0] * 0.011 - t * 3.1)).astype(np.int32)
    out = a.copy()
    for k in np.unique(sh):
        rows = np.where(sh == k)[0] + y0
        out[rows] = np.roll(a[rows], k, axis=1)
    return out
def particles(fr, t, kind, a=1.0):
    L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    for i, (px, py, s, ph) in enumerate(EMB):
        if kind == 'ember':
            u = (py + t * (0.10 + 0.12 * s)) % 1; x = px * W + 30 * math.sin(t * 1.7 + ph * 9); y = H * (1 - u)
            r = 2 + 4 * s; c = (255, int(150 + 80 * s), 60, int(220 * a * (1 - u) * (0.5 + 0.5 * math.sin(t * 8 + ph * 20))))
        elif kind == 'frost':
            u = (py + t * (0.04 + 0.05 * s)) % 1; x = px * W + 40 * math.sin(t * 0.8 + ph * 7); y = H * u
            r = 2 + 3 * s; c = (225, 245, 255, int(170 * a))
        else:  # snow
            u = (py + t * (0.015 + 0.03 * s)) % 1; x = px * W + 15 * math.sin(t * 0.5 + ph * 7); y = H * (1 - u)
            r = 1.5 + 2.5 * s; c = (200, 230, 255, int(140 * a))
        d.ellipse((x - r, y - r, x + r, y + r), fill=c)
    L = L.filter(ImageFilter.GaussianBlur(1.2))
    return Image.alpha_composite(fr.convert('RGBA'), L).convert('RGB')
def heat_grade(fr, h, t):
    """frost capsule -> red-hot metal: tint by luminance, add glow"""
    a = np.asarray(fr).astype(np.float32) / 255
    lum = (a[..., 0] * 0.3 + a[..., 1] * 0.59 + a[..., 2] * 0.11)[..., None]
    hot = np.concatenate([np.clip(lum * 1.6 + 0.08, 0, 1), np.clip(lum * 0.75, 0, 1), np.clip(lum * 0.25, 0, 1)], 2)
    pulse = 0.92 + 0.08 * math.sin(t * 4.0)
    out = a * (1 - h) + hot * h * pulse
    img = Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8))
    if h > 0.05:
        g = img.filter(ImageFilter.GaussianBlur(28)); img = Image.blend(img, ImageChops_screen(img, g), 0.45 * h)
    return img
from PIL import ImageChops
def ImageChops_screen(a, b): return ImageChops.screen(a, b)
XF = 0.24
def shot_frame(i, t):
    n, a, b, z0, z1, c0, c1, dim, fx = SH[i]
    u = ss((t - a) / (b - a)) * 0.7 + 0.3 * min(max((t - a) / (b - a), 0), 1)
    z = z0 + (z1 - z0) * u; cx = c0[0] + (c1[0] - c0[0]) * u; cy = c0[1] + (c1[1] - c0[1]) * u
    src = img(n); sw, sh = src.size; cw, ch = sw / z, sh / z
    dr = 0 if (i == 0 or i == len(SH) - 1) else 1
    x0 = cx * sw - cw / 2 + dr * 3 * math.sin(t * 0.9 + i); y0 = cy * sh - ch / 2 + dr * 3 * math.cos(t * 0.7 + i)
    x0 = min(max(x0, 0), sw - cw); y0 = min(max(y0, 0), sh - ch)
    fr = src.resize((W, H), Image.BILINEAR, box=(x0, y0, x0 + cw, y0 + ch))
    if fx == 'hot':
        fr = Image.fromarray(shimmer(np.asarray(fr), t, 3, 700, H)); fr = particles(fr, t, 'ember', 0.9)
    elif fx == 'sea': fr = particles(fr, t, 'snow')
    elif fx == 'cold': fr = particles(fr, t, 'frost', 1 - ramp(t, ST[5] + 0.8, ST[6]))
    elif fx == 'cook':
        h = ramp(t, ST[6] - 0.1, ST[7] + 0.6); fr = heat_grade(fr, h, t)
        fr = Image.fromarray(shimmer(np.asarray(fr), t, int(1 + 3 * h))); fr = particles(fr, t, 'ember', h)
    elif fx == 'cooked':
        fr = heat_grade(fr, 0.72, t); fr = Image.fromarray(shimmer(np.asarray(fr), t, 3)); fr = particles(fr, t, 'ember', 0.8)
    elif fx == 'flick':
        f = 1.0 + 0.10 * math.sin(t * 6.3) + 0.06 * math.sin(t * 17.0)
        a = np.asarray(fr).astype(np.float32); m = (a[..., 0] > 150) & (a[..., 2] < 120)
        a[m] = np.clip(a[m] * f, 0, 255); fr = Image.fromarray(a.astype(np.uint8))
    elif fx == 'kyoto':
        h = ramp(t, ST[28], EN[28]); 
        if h > 0: fr = Image.blend(fr, Image.new('RGB', (W, H), (255, 90, 30)), 0.18 * h); fr = particles(fr, t, 'ember', 0.6 * h)
    if dim: fr = Image.blend(fr, Image.new('RGB', (W, H), (4, 6, 14)), dim)
    return fr
def base(t):
    i = next((k for k, s in enumerate(SH) if s[1] <= t < s[2]), len(SH) - 1)
    fr = shot_frame(i, t)
    if i + 1 < len(SH) and t > SH[i][2] - XF / 2:
        fr = Image.blend(fr, shot_frame(i + 1, t), ss((t - (SH[i][2] - XF / 2)) / XF))
    if i > 0 and t < SH[i][1] + XF / 2:
        fr = Image.blend(shot_frame(i - 1, t), fr, ss((t - (SH[i][1] - XF / 2)) / XF))
    return fr
def glow_layer(fn, blur=9, k=1.5):
    L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); fn(ImageDraw.Draw(L))
    g = np.array(L.filter(ImageFilter.GaussianBlur(blur))); g[..., 3] = np.clip(g[..., 3] * k, 0, 255)
    return Image.alpha_composite(Image.fromarray(g), L)
def pill(d, x, y, txt, size=34, fg=WH, bg=(8, 12, 22, 200), center=True, outline=None, a=1.0):
    f = F(size, False); w = d.textlength(txt, font=f); h = size * 1.55
    x0 = x - w / 2 - 24 if center else x
    d.rounded_rectangle((x0, y, x0 + w + 48, y + h), int(h / 2), fill=bg[:3] + (int(bg[3] * a),), outline=None if outline is None else outline + (int(255 * a),), width=3)
    d.text((x0 + 24, y + h * 0.17), txt, font=f, fill=fg + (int(255 * a),))
def rich(d, x, y, parts, size, a=1.0):
    f = F(size); w = sum(d.textlength(p, font=f) for p, c in parts); xx = x - w / 2
    for p, c in parts:
        d.text((xx + 3, y + 3), p, font=f, fill=(0, 0, 0, int(160 * a))); d.text((xx, y), p, font=f, fill=c + (int(255 * a),)); xx += d.textlength(p, font=f)
    return w
# ---------- captions ----------
CAP = {1: [('HOT ENOUGH TO MELT ', WH), ('LEAD', YEL)], 2: [('LIKE ', WH), ('900 M', YEL), (' UNDER THE SEA', WH)],
 3: [('FIX 1: ', GRN), ('A SUBMARINE', WH)], 4: [('FIX 1: ', GRN), ('A SUBMARINE', WH)], 5: [('SEALED · THICK · ', WH), ('CHILLED', CY)],
 6: [('IT STILL ', WH), ('COOKED', RED)], 7: [('RECORD: ', WH), ('127 MINUTES', YEL)], 8: [('RECORD: ', WH), ('127 MINUTES', YEL)],
 9: [('WHY?', YEL)], 10: [('HEAT BREAKS ', WH), ('THE CHIP', YEL)], 11: [('ELECTRONS', CY), (' =', WH)], 12: [('TINY BITS OF ', WH), ('ELECTRICITY', CY)],
 13: [('TO FLOW: ', WH), ('HOP UP A STEP', YEL)], 14: [('HEAT MAKES THEM ', WH), ('HOP', RED)], 15: [("CAN'T SWITCH ", WH), ('OFF', RED)],
 16: [('SILICON QUITS ', WH), ('~250 °C', YEL)], 17: [('VENUS: ', WH), ('465 °C', RED)], 18: [('FIX 2: ', GRN), ('SILICON CARBIDE', WH)],
 19: [('FIX 2: ', GRN), ('SILICON CARBIDE', WH)], 20: [('FIX 2: ', GRN), ('SILICON CARBIDE', WH)], 21: [('STEP ~', WH), ('3× HIGHER', YEL)],
 22: [('60 DAYS', YEL), (' IN FAKE VENUS', WH)], 23: [('NO SHELL', YEL)], 24: [('A BIT HOTTER: ', WH), ('LEAKS', RED)], 25: [('LIKE A ', WH), ('DRIPPING TAP', CY)],
 26: [('FIX 3: ', GRN), ('PAST 600 °C', YEL)], 27: [('FIX 3: ', GRN), ('PAST 600 °C', YEL)], 28: [('FIX 3: ', GRN), ('PAST 600 °C', YEL)],
 30: [('NOT ', WH), ('FLOWN', YEL), (' YET', WH)], 31: [('A ROBOT FOR ', WH), ('MONTHS', YEL), ('?', WH)], 32: [('SEND THIS', YEL), (' TO A FRIEND', WH)]}
def cur_k(t):
    k = None
    for kk in KS:
        if ST[kk] - 0.05 <= t: k = kk
    return k
def caption(d, t):
    k = cur_k(t)
    if k is None or k not in CAP or t > EN[32] + 0.15: return
    a = ramp(t, ST[k] - 0.05, ST[k] + 0.1); parts = CAP[k]; f = F(54); w = sum(d.textlength(p, font=f) for p, c in parts)
    y = 1440; d.rounded_rectangle((540 - w / 2 - 30, y - 14, 540 + w / 2 + 30, y + 84), 24, fill=(8, 10, 18, int(215 * a)))
    xx = 540 - w / 2
    for p, c in parts: d.text((xx, y), p, font=f, fill=c + (int(255 * a),)); xx += d.textlength(p, font=f)
# ---------- chain HUD ----------
NODES = [(0.25, '!', RED, 'COOKED'), (ST[3], '✓', GRN, 'SHELL'), (ST[7], '!', RED, '127 MIN'), (ST[18], '✓', GRN, 'SiC CHIP'),
         (ST[24], '!', RED, 'LEAKS'), (ST[26], '✓', GRN, '600 °C'), (ST[30], '?', YEL, 'OPEN')]
def hud(d, t):
    if t > EN[32] + 0.1 or t < 0.2: return
    n = [nd for nd in NODES if t >= nd[0]]
    x0 = 70; dx = 118; y = 235
    for i, (t0, sym, col, lab) in enumerate(n):
        a = ramp(t, t0, t0 + 0.25); x = x0 + i * dx
        if i: d.line((x - dx + 26, y, x - 26, y), fill=(220, 230, 255, int(160 * a)), width=3)
        r = 22 + 6 * (1 - a)
        d.ellipse((x - r, y - r, x + r, y + r), fill=(10, 14, 24, int(220 * a)), outline=col + (int(255 * a),), width=4)
        f = F(26) if sym != '✓' else ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 26)
        w = d.textlength(sym, font=f); d.text((x - w / 2, y - 17), sym, font=f, fill=col + (int(255 * a),))
        f2 = F(19, False); w2 = d.textlength(lab, font=f2)
        d.rounded_rectangle((x - w2 / 2 - 8, y + 29, x + w2 / 2 + 8, y + 57), 10, fill=(8, 10, 18, int(170 * a)))
        d.text((x - w2 / 2, y + 30), lab, font=f2, fill=(235, 240, 255, int(255 * a)))
def tag(d):
    f = F(26, False); txt = 'FIX CHAIN #9'; w = d.textlength(txt, font=f)
    d.rounded_rectangle((930 - w - 30, 150, 930, 196), 23, fill=(8, 12, 22, 150))
    d.text((930 - w - 15, 157), txt, font=f, fill=(200, 235, 255, 255))
def ai_tag(d):
    d.text((60, 1545), 'AI illustrations, animated in code · data: NASA', font=F(22, False), fill=(230, 235, 245, 150))
# ---------- scene layers ----------
MIN = [('V7', 1970, 23), ('V8', 1972, 50), ('V9', 1975, 53), ('V10', 1975, 65), ('V11', 1978, 95), ('V12', 1978, 110), ('V13', 1982, 127), ('V14', 1982, 57)]
def chart_minutes(d, t):
    a = ramp(t, ST[7] - 0.1, ST[7] + 0.3)
    d.rounded_rectangle((60, 330, W - 60, 1180), 30, fill=(6, 10, 22, int(215 * a)))
    d.text((100, 360), 'Soviet Venera landers, 1970-1982', font=F(36), fill=WH + (int(255 * a),))
    d.text((100, 412), 'minutes alive on the surface · dashes = planned 32', font=F(26, False), fill=(180, 195, 220, int(255 * a)))
    x0, x1, yb, top = 130, W - 110, 1060, 520; sc = (yb - top) / 135
    yd = yb - 32 * sc
    for xx in range(x0, x1, 26): d.line((xx, yd, xx + 13, yd), fill=(120, 220, 255, int(200 * a)), width=3)
    bw = (x1 - x0) / len(MIN)
    for i, (n, yr, m) in enumerate(MIN):
        u = ramp(t, ST[7] + 0.1 + i * 0.12, ST[7] + 0.5 + i * 0.12); h = m * sc * u
        col = YEL if n == 'V13' else AMB
        xa = x0 + i * bw + 10; d.rectangle((xa, yb - h, xa + bw - 20, yb), fill=col + (int(255 * a),))
        if u > 0.6:
            lab = str(int(round(m * u))) if n != 'V13' or t < ST[8] + 1.0 else '127'
            f = F(30 if n == 'V13' else 26); w = d.textlength(lab, font=f)
            d.text((xa + (bw - 20) / 2 - w / 2, yb - h - 42), lab, font=f, fill=col + (int(255 * a),))
        f = F(22, False); w = d.textlength(n, font=f); d.text((xa + (bw - 20) / 2 - w / 2, yb + 10), n, font=f, fill=(200, 210, 230, int(255 * a)))
    d.text((100, 1128), 'Data: NASA NSSDCA / mission records', font=F(22, False), fill=(150, 165, 190, int(255 * a)))
def step_diagram(d, t, x, top, label, gap_px, col, hop, a=1.0, seed=0):
    """band diagram: lower band (full), upper band (flow). hop 0..1 = how many electrons jumped"""
    w = 380; yl = top + 120 + gap_px
    d.rounded_rectangle((x - w / 2, top, x + w / 2, top + 90), 16, fill=(40, 80, 120, int(150 * a)), outline=CY + (int(200 * a),), width=3)
    d.text((x - w / 2 + 6, top - 40), 'FLOW LEVEL', font=F(26, False), fill=(200, 235, 255, int(255 * a)))
    d.rounded_rectangle((x - w / 2, yl, x + w / 2, yl + 90), 16, fill=(60, 60, 80, int(170 * a)), outline=(200, 200, 220, int(200 * a)), width=3)
    d.line((x + w / 2 + 30, top + 90, x + w / 2 + 30, yl), fill=col + (int(255 * a),), width=5)
    d.polygon([(x + w / 2 + 18, top + 108), (x + w / 2 + 42, top + 108), (x + w / 2 + 30, top + 90)], fill=col + (int(255 * a),))
    f = F(30); d.text((x + w / 2 + 44, (top + 90 + yl) / 2 - 22), label, font=f, fill=col + (int(255 * a),))
    rng = np.random.default_rng(seed); N = 16
    for i in range(N):
        ex = x - w / 2 + 30 + (w - 60) * (i + 0.5) / N + 4 * math.sin(t * 9 + i * 2.1) * (1 + 3 * hop)
        jumped = i < int(N * hop * 0.5)
        ey = (top + 45 if jumped else yl + 45) + 5 * math.cos(t * 11 + i) * (1 + 3 * hop)
        d.ellipse((ex - 9, ey - 9, ex + 9, ey + 9), fill=(120, 230, 255, int(255 * a)))
def scene_chip(d, t):
    a = ramp(t, ST[11], ST[11] + 0.35)
    hop = ramp(t, ST[14], ST[14] + 1.6)
    temp = 25 + 440 * ramp(t, ST[14] - 0.2, ST[14] + 1.6)
    step_diagram(d, t, 470, 560, '1.1 eV step', 200, YEL, hop, a)
    d.text((110, 450), 'INSIDE A SILICON CHIP (simple picture)', font=F(30), fill=WH + (int(255 * a),))
    if t > ST[13]:
        b = ramp(t, ST[13], ST[13] + 0.3)
        if hop < 0.2: pill(d, 540, 1100, 'SWITCH OFF = nobody hops', 34, fg=GRN, a=b)
    if t > ST[14] - 0.2:
        b = ramp(t, ST[14] - 0.2, ST[14] + 0.2)
        pill(d, 540, 340, f'CHIP TEMPERATURE  {temp:.0f} °C', 36, fg=RED if temp > 250 else WH, outline=RED if temp > 250 else None, a=b)
        if hop > 0.5: pill(d, 540, 1100, 'SWITCH "OFF"... still leaking', 34, fg=RED, a=ramp(hop, 0.5, 0.8))
def ni(T, eg):
    k = 8.617e-5; return (T ** 1.5) * np.exp(-eg / (2 * k * T))
def scene_curve(d, t):
    a = ramp(t, ST[16], ST[16] + 0.35)
    d.rounded_rectangle((60, 330, W - 60, 1200), 30, fill=(6, 10, 22, int(220 * a)))
    d.text((100, 360), 'Electrons that hop by heat alone', font=F(34), fill=WH + (int(255 * a),))
    d.text((100, 410), 'relative, log scale, simple model', font=F(26, False), fill=(180, 195, 220, int(255 * a)))
    x0, x1, ya, yb = 140, W - 110, 500, 1020; T0, T1 = 0, 700
    ref = ni(273.15 + 25, 1.12)
    def X(c): return x0 + (x1 - x0) * (c - T0) / (T1 - T0)
    def Y(v): return yb - (yb - ya) * (v + 20) / 29  # log10 range -20..9
    for c in (0, 200, 400, 600):
        d.text((X(c) - 30, yb + 12), f'{c} °C', font=F(22, False), fill=(190, 200, 220, int(255 * a)))
    cs = np.linspace(T0, T1, 200)
    u = ramp(t, ST[16] + 0.2, ST[16] + 1.4)
    for eg, col, lab in [(1.12, AMB, 'silicon'), (3.26, GRN, 'silicon carbide')]:
        v = np.log10(ni(cs + 273.15, eg) / ref); m = max(2, int(200 * (u if eg < 2 else ramp(t, ST[18], ST[19]))))
        pts = [(X(c), Y(max(vv, -20))) for c, vv in zip(cs[:m], v[:m])]
        d.line(pts, fill=col + (int(255 * a),), width=6)
        if m > 150: d.text((pts[-1][0] - 230, pts[-1][1] - 50 if eg < 2 else pts[-1][1] - 50), lab, font=F(28), fill=col + (int(255 * a),))
    yq = Y(np.log10(ni(273.15 + 250, 1.12) / ref))
    for xx in range(x0, x1, 26): d.line((xx, yq, xx + 13, yq), fill=(255, 120, 110, int(180 * a)), width=3)
    d.text((x0 + 10, yq - 40), 'too leaky: silicon quits ~250 °C', font=F(24, False), fill=(255, 150, 140, int(255 * a)))
    if t > ST[17] - 0.1:
        b = ramp(t, ST[17] - 0.1, ST[17] + 0.3)
        d.line((X(465), ya - 20, X(465), yb), fill=RED + (int(255 * b),), width=5)
        d.text((X(465) - 70, ya - 60), 'VENUS 465 °C', font=F(28), fill=RED + (int(255 * b),))
    if ST[16] + 0.8 < t < ST[18] + 0.3:
        b = ramp(t, ST[16] + 0.8, ST[16] + 1.2) * (1 - ramp(t, ST[18], ST[18] + 0.3))
        fe=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',42); txt='hops ∝ e^(−step / 2kT)'; w=d.textlength(txt,font=fe); d.text((540-w/2,1090),txt,font=fe,fill=YEL+(int(255*b),))
def scene_steps(d, t):
    a = ramp(t, ST[21] - 0.1, ST[21] + 0.3)
    d.rounded_rectangle((60, 380, W - 60, 1160), 30, fill=(6, 10, 22, int(205 * a)))
    step_diagram(d, t, 320, 470, '1.1 eV', 120, AMB, 0, a, 1)
    d.text((150, 920), 'SILICON', font=F(32), fill=AMB + (int(255 * a),))
    step_diagram(d, t, 760, 470, '', 330, GRN, 0, a, 2)
    d.text((610, 1100 - 10), 'SILICON CARBIDE', font=F(30), fill=GRN + (int(255 * a),))
    d.text((790, 700), '3.3 eV', font=F(30), fill=GRN + (int(255 * a),))
def scene_nasa(d, t):
    a = ramp(t, ST[22], ST[22] + 0.3); day = int(60 * ramp(t, ST[22] + 0.2, EN[22] - 0.2))
    pill(d, 540, 330, f'DAY {day:2d}', 64, fg=YEL, a=a)
    pill(d, 540, 470, 'NASA Glenn test · 460 °C · 93 bar · Venus gas', 30, a=a)
    if t > ST[23]: pill(d, 540, 560, 'chips bare: no shell, no cooling', 30, fg=GRN, a=ramp(t, ST[23], ST[23] + 0.3))
def scene_leak(d, t):
    a = ramp(t, ST[24], ST[24] + 0.3)
    pill(d, 540, 340, 'Push hotter, and SiC switches leak:', 32, fg=RED, a=a)
    pill(d, 540, 420, 'current sneaks past, even when "off"', 32, fg=RED, a=a)
    if t > ST[25] - 0.3:
        b = ramp(t, ST[25] - 0.3, ST[25])
        for i in range(5):
            ph = ((t - ST[25]) * 0.9 + i / 5) % 1
            x = 540 + (i - 2) * 26; y = 620 + 520 * ph * ph
            r = 14; d.ellipse((x - r, y - r * 1.2, x + r, y + r * 1.2), fill=(120, 220, 255, int(220 * b * (1 - ph))))
def scene_kyoto(d, t):
    a = ramp(t, ST[28], ST[28] + 0.3); temp = 25 + 600 * ramp(t, ST[28] + 0.1, EN[28] - 0.3)
    pill(d, 540, 340, f'TEST TEMPERATURE  {temp:.0f} °C', 40, fg=GRN if temp >= 600 else WH, outline=GRN if temp >= 600 else None, a=a)
    pill(d, 540, 450, 'Kyoto University · SiC transistor · 2026', 30, a=a)
    if t > EN[28] - 0.6: pill(d, 540, 540, 'made with a standard chip-factory step', 28, fg=CY, a=ramp(t, EN[28] - 0.6, EN[28] - 0.2))
def scene_open(d, t):
    a = ramp(t, ST[30], ST[30] + 0.3) * (1 - ramp(t, ST[32] - 0.1, ST[32] + 0.2))
    pill(d, 540, 360, 'STILL OPEN: not tested on Venus yet', 36, fg=YEL, outline=YEL, a=a)
def scene_lead(d, t):
    a = ramp(t, ST[1], ST[1] + 0.3)
    pill(d, 540, 340, 'VENUS 465 °C', 46, fg=RED, a=a); pill(d, 540, 445, 'lead melts at 327 °C', 34, a=a)
def scene_sea(d, t):
    a = ramp(t, ST[2], ST[2] + 0.3); m = int(900 * ramp(t, ST[2] + 0.1, EN[2] - 0.3))
    pill(d, 540, 340, f'DEPTH {m} m', 52, fg=CY, a=a)
    pill(d, 540, 455, 'Venus air: ~90× Earth\'s air pressure', 32, a=a)
def scene_frost(d, t):
    a = ramp(t, ST[5], ST[5] + 0.3)
    pill(d, 540, 340, 'sealed metal sphere, chilled before entry', 32, fg=CY, a=a)
def hook(d, t):
    a = 1.0 if t < ST[1] - 0.25 else 1 - ramp(t, ST[1] - 0.25, ST[1])
    if t > EN[32] + 0.05: a = ramp(t, EN[32] + 0.05, EN[32] + 0.35)
    if a <= 0: return
    d.rounded_rectangle((90, 350, 990, 590), 34, fill=(8, 8, 14, int(150 * a)))
    rich(d, 540, 370, [('VENUS KILLS', WH)], 88, a)
    rich(d, 540, 475, [('EVERY ', WH), ('ROBOT', YEL)], 88, a)
def frame(t):
    fr = base(t).convert('RGBA')
    L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    k = cur_k(t) if t >= ST[1] - 0.05 else 0
    if k == 1: scene_lead(d, t)
    elif k == 2: scene_sea(d, t)
    elif k == 5: scene_frost(d, t)
    elif k in (7, 8): chart_minutes(d, t)
    elif 11 <= k <= 15: scene_chip(d, t)
    elif k in (16, 17, 18, 19): scene_curve(d, t)
    elif k == 21: scene_steps(d, t)
    elif k in (22, 23): scene_nasa(d, t)
    elif k in (24, 25): scene_leak(d, t)
    elif k == 28: scene_kyoto(d, t)
    elif k in (30, 31): scene_open(d, t)
    hook(d, t); hud(d, t); tag(d); ai_tag(d); caption(d, t)
    return Image.alpha_composite(fr, L).convert('RGB')
if __name__ == '__main__':
    if sys.argv[1] == 'png':
        for s in sys.argv[2].split(','): frame(float(s)).save(f'f_{s}.png')
    else:
        a, b = (int(x) for x in sys.argv[2:4]) if len(sys.argv) > 3 else (0, int(TOTAL * FPS))
        out = sys.stdout.buffer
        for i in range(a, b): out.write(frame(i / FPS).tobytes())
