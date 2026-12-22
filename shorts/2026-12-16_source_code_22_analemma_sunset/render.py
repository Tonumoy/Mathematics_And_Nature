"""SC#22 analemma / earliest sunset. Photoreal stills (AI, labelled) + our own data layers.
python3 render.py [--png t1,t2,...]  -> frames to stdout (raw rgb24 1080x1920 @30) or PNGs"""
import sys, math, json, datetime as dt, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from zoneinfo import ZoneInfo
from astral import LocationInfo
from astral.sun import sun
W, H, FPS = 1080, 1920, 30
FB = '/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf'
FM = '/usr/share/fonts/truetype/google-fonts/Poppins-Medium.ttf'
_f = {}
def F(s, b=True):
    k = (s, b)
    if k not in _f: _f[k] = ImageFont.truetype(FB if b else FM, s)
    return _f[k]
YEL = (255, 214, 64); CY = (90, 220, 255); AMB = (255, 170, 60); WH = (255, 255, 255); GRN = (110, 235, 140)
SEG = json.load(open('vo/segs_final.json'))
st = [s['start'] for s in SEG]; en = [s['end'] for s in SEG]
TOTAL = en[-1] + 0.55
def ss(u): u = min(max(u, 0), 1); return u * u * (3 - 2 * u)
def ramp(t, a, b): return ss((t - a) / max(b - a, 1e-6))
# ---------- data ----------
A = json.load(open('ana_delhi_1200.json')); P = np.array(A['xy']); DATES = A['dates']
EL = np.array(A['el'])
SC = 1100.0; CX, CY0 = 540, 770
def ana_xy(i, xfac=1.0):
    return (CX + P[i, 0] * SC * xfac, CY0 - P[i, 1] * SC)
loc = LocationInfo('Delhi', 'IN', 'Asia/Kolkata', 28.6139, 77.2090); Z = ZoneInfo('Asia/Kolkata')
DD = [dt.date(2026, 11, 10) + dt.timedelta(k) for k in range(80)]
SUNS = [sun(loc.observer, date=d, tzinfo=Z) for d in DD]
SUNSET = np.array([(s['sunset'].hour * 60 + s['sunset'].minute + s['sunset'].second / 60) for s in SUNS])
DAYLEN = np.array([(s['sunset'] - s['sunrise']).total_seconds() / 3600 for s in SUNS])
NOON = np.array([(s['noon'].hour * 3600 + s['noon'].minute * 60 + s['noon'].second) for s in SUNS])
# ---------- shots ----------
_img = {}
def img(n):
    if n not in _img: _img[n] = Image.open(f'img/{n}.png').convert('RGB')
    return _img[n]
#   name, start, end, z0, z1, focus0, focus1
SH = [
 ('I02', 0.0, 2.05, 1.00, 1.05, (0.5, 0.45), (0.5, 0.45)),
 ('I01', 2.05, st[1], 1.02, 1.14, (0.45, 0.45), (0.40, 0.40)),
 ('I02', st[1], st[2], 1.05, 1.00, (0.5, 0.45), (0.5, 0.45)),
 ('I03', st[2], st[4], 1.00, 1.15, (0.5, 0.55), (0.55, 0.45)),
 ('I05', st[4], st[5], 1.12, 1.00, (0.5, 0.5), (0.5, 0.5)),
 ('I06', st[5], st[6], 1.00, 1.18, (0.5, 0.45), (0.5, 0.45)),
 ('I05', st[6], st[8], 1.00, 1.10, (0.55, 0.45), (0.45, 0.5)),
 ('I07', st[8], st[10], 1.00, 1.08, (0.5, 0.45), (0.5, 0.45)),
 ('I07', st[10], st[11], 1.15, 1.35, (0.52, 0.45), (0.52, 0.45)),
 ('I06', st[11], st[12], 1.10, 1.00, (0.5, 0.5), (0.5, 0.5)),
 ('I07', st[12], st[13], 1.20, 1.30, (0.52, 0.45), (0.52, 0.45)),
 ('I08', st[13], st[14], 1.00, 1.16, (0.55, 0.5), (0.65, 0.45)),
 ('I09', st[14], st[16], 1.00, 1.14, (0.5, 0.5), (0.5, 0.6)),
 ('I10', st[16], st[18], 1.10, 1.00, (0.5, 0.45), (0.5, 0.5)),
 ('I02', st[18], st[22], 1.00, 1.04, (0.5, 0.45), (0.5, 0.45)),
 ('I12', st[22], st[23] + 1.6, 1.00, 1.10, (0.5, 0.5), (0.5, 0.45)),
 ('I02', st[23] + 1.6, TOTAL + 0.1, 1.05, 1.00, (0.5, 0.45), (0.5, 0.45)),
]
XF = 0.24
def shot_frame(i, t):
    n, a, b, z0, z1, c0, c1 = SH[i]
    u = ss((t - a) / (b - a)) * 0.8 + 0.2 * min(max((t - a) / (b - a), 0), 1)
    z = z0 + (z1 - z0) * u; cx = c0[0] + (c1[0] - c0[0]) * u; cy = c0[1] + (c1[1] - c0[1]) * u
    src = img(n); sw, sh = src.size; cw, ch = sw / z, sh / z
    x0 = cx * sw - cw / 2 + 3 * math.sin(t * 0.9 + i); y0 = cy * sh - ch / 2 + 3 * math.cos(t * 0.7 + i)
    x0 = min(max(x0, 0), sw - cw); y0 = min(max(y0, 0), sh - ch)
    return src.resize((W, H), Image.BILINEAR, box=(x0, y0, x0 + cw, y0 + ch))
def base(t):
    i = next((k for k, s in enumerate(SH) if s[1] <= t < s[2]), len(SH) - 1)
    fr = shot_frame(i, t)
    if i + 1 < len(SH) and t > SH[i][2] - XF / 2:
        fr = Image.blend(fr, shot_frame(i + 1, t), ss((t - (SH[i][2] - XF / 2)) / XF))
    if i > 0 and t < SH[i][1] + XF / 2:
        fr = Image.blend(shot_frame(i - 1, t), fr, ss((t - (SH[i][1] - XF / 2)) / XF))
    return fr, SH[i][0]
# ---------- drawing helpers (all overlays on their own RGBA layer, alpha-composited) ----------
def glow_layer(draw_fn, blur=10, strength=1.0):
    L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L); draw_fn(d)
    g = L.filter(ImageFilter.GaussianBlur(blur))
    if strength != 1.0:
        a = np.array(g); a[..., 3] = np.clip(a[..., 3] * strength, 0, 255); g = Image.fromarray(a)
    return Image.alpha_composite(g, L)
def comp(fr, L): return Image.alpha_composite(fr.convert('RGBA'), L).convert('RGB')
def text_rich(d, x, y, parts, size, anchor_center=True, shadow=True):
    """parts: list of (text, colour). returns width"""
    f = F(size); wsum = sum(d.textlength(p[0], font=f) for p in parts)
    xx = x - wsum / 2 if anchor_center else x
    for p, c in parts:
        if shadow: d.text((xx + 3, y + 3), p, font=f, fill=(0, 0, 0, 170))
        d.text((xx, y), p, font=f, fill=c + (255,) if len(c) == 3 else c); xx += d.textlength(p, font=f)
    return wsum
def band(d, y0, y1, a=150):
    d.rounded_rectangle((40, y0, W - 40, y1), 28, fill=(8, 10, 18, a))
def pill(d, x, y, txt, size=34, fg=WH, bg=(8, 12, 22, 190), center=True, outline=None):
    f = F(size, False); w = d.textlength(txt, font=f); h = size * 1.55
    x0 = x - w / 2 - 24 if center else x
    d.rounded_rectangle((x0, y, x0 + w + 48, y + h), int(h / 2), fill=bg, outline=outline, width=3 if outline else 0)
    d.text((x0 + 24, y + h * 0.17), txt, font=f, fill=fg)
def sun_dot(d, x, y, r, col=(255, 236, 170, 255)):
    d.ellipse((x - r, y - r, x + r, y + r), fill=col)
# ---------- captions: key words per VO line, 1-2 yellow ----------
CAP = {
 0: [('SAME TIME, ', WH), ('EVERY DAY', YEL)],
 1: [('A GIANT ', WH), ('8', YEL), (' IN THE SKY', WH)],
 2: [('EARLIEST SUNSET: ', WH), ('EARLY DEC', YEL)],
 3: [('SHORTEST DAY: ', WH), ('DEC 22', YEL)],
 4: [('CLOCK ', WH), ('vs', YEL), (' SUN', WH)],
 5: [('CLOCK NOON: EVERY ', WH), ('24 H', YEL)],
 6: [('IN DECEMBER...', WH)],
 7: [('SUN\'S NOON: ', WH), ('~30 S LATER', YEL), (' A DAY', WH)],
 8: [('WHY?', YEL)],
 9: [('EARTH ALSO ', WH), ('ORBITS', YEL), (' THE SUN', WH)],
 10: [('A BIT ', WH), ('EXTRA', YEL), (' TURN', WH)],
 11: [('DECEMBER: ', WH), ('BIGGEST EXTRA', YEL)],
 12: [('REASON 1: ', WH), ('TILT', YEL)],
 13: [('REASON 2: ', WH), ('SPEED', YEL)],
 14: [('NOON COMES ', WH), ('LATER', YEL)],
 15: [('SO THE AFTERNOON ', WH), ('SHIFTS', YEL)],
 16: [('SUNSET MOVES ', WH), ('LATER', YEL)],
 17: [('EVEN AS DAYS ', WH), ('SHRINK', YEL)],
 18: [('TILT: ', WH), ('HIGH AND LOW', YEL)],
 19: [('PLUS ', WH), ('EARLY AND LATE', YEL)],
 20: [('TOGETHER: ', WH), ('THE 8', YEL)],
 21: [('REAL ', WH), ('NOAA', YEL), (' SUN MATHS', WH)],
 22: [('EARLIEST SUNSET: ', WH), ('OVER', YEL)],
 23: [('SEND THIS', YEL), (' TO A FRIEND', WH)],
}
def caption(d, t):
    i = next((k for k in range(len(SEG)) if st[k] - 0.05 <= t < (st[k + 1] - 0.05 if k + 1 < len(SEG) else TOTAL)), None)
    if i is None or i == 0 and t < 2.05: return
    if i == 23 and t > en[23] + 0.1: return
    parts = CAP[i]; a = ramp(t, st[i] - 0.05, st[i] + 0.12)
    f = F(52); w = sum(d.textlength(p[0], font=f) for p in parts)
    y = 1470
    d.rounded_rectangle((540 - w / 2 - 30, y - 14, 540 + w / 2 + 30, y + 80), 24, fill=(8, 10, 18, int(165 * a)))
    xx = 540 - w / 2
    for p, c in parts:
        d.text((xx, y), p, font=f, fill=c + (int(255 * a),)); xx += d.textlength(p, font=f)
def tag(d):
    f = F(26, False); txt = 'SOURCE CODE #22'; w = d.textlength(txt, font=f)
    d.rounded_rectangle((W - 60 - w - 30, 150, W - 60, 196), 23, fill=(8, 12, 22, 150))
    d.text((W - 60 - w - 15, 157), txt, font=f, fill=(200, 235, 255, 255))
# ---------- analemma layer ----------
def ana_layer(n_show, xfac=1.0, today=None, alpha=1.0, step=7, line=False, label=None):
    idx = list(range(0, 365, step))
    def dr(d):
        if line:
            pts = [ana_xy(i, xfac) for i in range(0, min(n_show, 365))]
            if len(pts) > 1: d.line(pts, fill=(255, 220, 150, int(90 * alpha)), width=3)
        for i in idx:
            if i >= n_show: break
            x, y = ana_xy(i, xfac); sun_dot(d, x, y, 13, (255, 238, 180, int(255 * alpha)))
    L = glow_layer(dr, blur=9, strength=1.6)
    d = ImageDraw.Draw(L)
    if today is not None:
        x, y = ana_xy(today, xfac)
        d.ellipse((x - 22, y - 22, x + 22, y + 22), outline=CY + (int(255 * alpha),), width=5)
        sun_dot(d, x, y, 12, (255, 255, 235, int(255 * alpha)))
    return L
def counter(d, t, i, txt2='12:00 PM, DELHI'):
    pill(d, 60, 150, f'{DATES[i].upper()}  ·  {txt2}', 30, fg=WH, center=False)
# ---------- scene overlays ----------
AI_SHOTS = {'I01','I02','I03','I05','I06','I07','I08','I09','I10','I12'}
# solar-day length through the year (NOAA via astral): 86400 s + change in noon time
_YD = [dt.date(2026, 1, 1) + dt.timedelta(k) for k in range(366)]
from astral.sun import noon as _noon
_YN = [_noon(loc.observer, date=d, tzinfo=Z) for d in _YD]
SDAY = np.array([(_YN[k + 1] - _YN[k]).total_seconds() - 86400 for k in range(365)])
SDAY = np.convolve(np.r_[SDAY[-3:], SDAY, SDAY[:3]], np.ones(7) / 7, 'valid')
def dayplot(t):
    L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    d.rounded_rectangle((60, 260, W - 60, 1000), 30, fill=(6, 10, 22, 215))
    d.text((100, 290), 'Length of one Sun day, Delhi 2026', font=F(34), fill=WH + (255,))
    d.text((100, 340), 'noon to noon, minus 24 hours (seconds)', font=F(26, False), fill=(180, 195, 220, 255))
    x0, x1, ya, yb = 130, W - 110, 430, 880; lo, hi = -25, 35
    def Y(v): return yb - (yb - ya) * (v - lo) / (hi - lo)
    for v in (-20, 0, 20):
        d.line((x0, Y(v), x1, Y(v)), fill=(120, 140, 180, 120), width=2); d.text((x0 - 60, Y(v) - 16), f'{v:+d}' if v else '0', font=F(24, False), fill=(170, 185, 210, 255))
    u = ramp(t, st[11] + 0.1, st[11] + 1.8); m = max(2, int(365 * u))
    pts = [(x0 + (x1 - x0) * k / 364, Y(SDAY[k])) for k in range(365)]
    d.line(pts[:m], fill=AMB + (255,), width=6)
    k = int(np.argmax(SDAY))
    if m > k:
        x, y = pts[k]; d.ellipse((x - 13, y - 13, x + 13, y + 13), fill=YEL + (255,), outline=WH + (255,), width=3)
        txt = f'longest: late Dec  +{SDAY[k]:.0f} s'; f = F(30); w = d.textlength(txt, font=f)
        d.text((x - w - 20, y - 50), txt, font=f, fill=YEL + (255,))
    for lab, mo in [('Jan', 1), ('Apr', 4), ('Jul', 7), ('Oct', 10), ('Dec', 12)]:
        k = (dt.date(2026, mo, 1) - _YD[0]).days; d.text((x0 + (x1 - x0) * k / 364 - 22, 900), lab, font=F(26, False), fill=(190, 200, 220, 255))
    d.text((100, 950), 'Data: NOAA solar equations (astral)', font=F(22, False), fill=(150, 165, 190, 255))
    return L
def tiltfig(t):
    def dr(d):
        cx, cy = 540, 760; ang = math.radians(23.4); r = 420
        d.line((cx - r * math.sin(ang), cy - r * math.cos(ang), cx + r * math.sin(ang), cy + r * math.cos(ang)), fill=CY + (255,), width=6)
        d.line((cx, cy - 470, cx, cy + 470), fill=(255, 255, 255, 110), width=3)
    L = glow_layer(dr, blur=7, strength=1.3); d = ImageDraw.Draw(L)
    pill(d, 540, 250, 'EARTH IS TILTED 23.4°', 38, outline=CY + (255,))
    return L
def arrows_layer(t, kind):
    def dr(d):
        if kind == 'v':
            x = CX + 150; y0 = CY0 - 0.42 * SC; y1 = CY0 + 0.43 * SC
            d.line((x, y0, x, y1), fill=CY + (255,), width=6)
            for y, s_ in ((y0, 1), (y1, -1)): d.polygon([(x, y), (x - 16, y + 30 * s_), (x + 16, y + 30 * s_)], fill=CY + (255,))
        else:
            y = CY0 + 0.25 * SC; xl = CX + P[:, 0].min() * SC - 40; xr = CX + P[:, 0].max() * SC + 40
            d.line((xl - 80, y, xr + 80, y), fill=YEL + (255,), width=6)
            d.polygon([(xl - 100, y), (xl - 70, y - 16), (xl - 70, y + 16)], fill=YEL + (255,))
            d.polygon([(xr + 100, y), (xr + 70, y - 16), (xr + 70, y + 16)], fill=YEL + (255,))
    L = glow_layer(dr, blur=6, strength=1.2); d = ImageDraw.Draw(L)
    if kind == 'v':
        d.text((CX + 175, CY0 - 0.42 * SC - 10), 'high: June', font=F(32), fill=WH + (255,))
        d.text((CX + 175, CY0 + 0.43 * SC - 40), 'low: December', font=F(32), fill=WH + (255,))
    else:
        y = CY0 + 0.25 * SC; d.text((120, y - 70), 'late', font=F(36), fill=YEL + (255,)); w = d.textlength('early', font=F(36)); d.text((W - 120 - w, y - 70), 'early', font=F(36), fill=YEL + (255,))
    return L
def ov(t):
    L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    layers = []
    if t < 2.05 or t >= SH[-1][1]:
        k = int((t * 60 + 349) % 365) if t < 2.05 else int(((t - TOTAL) * 60 + 349) % 365)
        layers.append(ana_layer(365, today=k, step=7))
        counter(d, t, k)
        a = 1.0 if t < 2.05 else ramp(t, en[23] + 0.12, en[23] + 0.35)
        f = F(92); y = 1310
        for j, (ln, col) in enumerate([('THE SUN', WH), ('DRAWS AN 8', YEL)]):
            w = d.textlength(ln, font=f)
            d.text((540 - w / 2 + 4, y + j * 110 + 4), ln, font=f, fill=(0, 0, 0, int(160 * a)))
            d.text((540 - w / 2, y + j * 110), ln, font=f, fill=col + (int(255 * a),))
    elif t < st[1]:
        k = int(ramp(t, 2.05, st[1]) * 364); counter(d, t, k, '12:00 PM, EVERY DAY')
    elif t < st[2]:
        n = int(ramp(t, st[1], st[2] - 0.3) * 365); layers.append(ana_layer(max(n, 1), today=min(n, 364)))
        counter(d, t, min(n, 364))
    elif t < st[3]:
        pill(d, 540, 300, 'DELHI  ·  EARLIEST SUNSET 2026', 32)
        a = ramp(t, st[2] + 0.4, st[2] + 0.8)
        text_rich(d, 540, 380, [('1-2 DEC  ·  ', WH + (int(255 * a),)), ('5:23 PM', YEL + (int(255 * a),))], 64)
    elif t < st[4]:
        layers.append(chart(t))
    elif t < st[5]:
        pass
    elif t < st[6]:
        pill(d, 540, 300, 'CLOCK DAY  =  24 h 00 min', 40)
    elif t < st[8]:
        d.rectangle((0, 0, W, H), fill=(0, 0, 0, 110))
        u = ramp(t, st[6] + 0.2, st[8] - 0.2); k0 = (dt.date(2026, 12, 1) - DD[0]).days; k1 = (dt.date(2026, 12, 31) - DD[0]).days
        k = int(k0 + u * (k1 - k0)); s_ = int(NOON[k])
        pill(d, 540, 330, "SUN'S NOON IN DELHI  ·  " + DD[k].strftime('%d %b').upper(), 32)
        txt = f'{s_ // 3600}:{s_ // 60 % 60:02d}:{s_ % 60:02d}'
        f = F(170); w = d.textlength(txt, font=f); d.text((540 - w / 2, 430), txt, font=f, fill=WH + (255,))
        text_rich(d, 540, 660, [('≈ +28 s ', YEL + (255,)), ('LATER EVERY DAY (DEC AVERAGE)', WH + (255,))], 42)
    elif t < st[10]:
        layers.append(orbit(t))
    elif t < st[11]:
        layers.append(spin(t))
    elif t < st[12]:
        d.rectangle((0, 0, W, H), fill=(0, 0, 0, 90)); layers.append(dayplot(t))
    elif t < st[13]:
        layers.append(tiltfig(t))
    elif t < st[14]:
        pass
    elif t < st[16]:
        pass
    elif t < st[18]:
        u = ramp(t, st[16] + 0.1, st[18] - 0.3); k0 = (dt.date(2026, 12, 2) - DD[0]).days; k1 = (dt.date(2027, 1, 11) - DD[0]).days
        k = int(k0 + u * (k1 - k0)); m = SUNSET[k]; hh = int(m // 60) - 12; mm = int(m % 60)
        d.rounded_rectangle((150, 280, 930, 660), 40, fill=(6, 8, 16, 120))
        pill(d, 540, 300, 'DELHI SUNSET  ·  ' + DD[k].strftime('%d %b').upper(), 32)
        f = F(150); txt = f'{hh}:{mm:02d} PM'; w = d.textlength(txt, font=f); d.text((540 - w / 2, 390), txt, font=f, fill=YEL + (255,))
        dl = DAYLEN[k]; text_rich(d, 540, 590, [(f'daylight {int(dl)} h {int(round(dl % 1 * 60)):02d} min', WH + (230,))], 40)
    elif t < st[22]:
        if t < st[19]:
            layers.append(ana_layer(365, step=7, alpha=0.55)); layers.append(arrows_layer(t, 'v'))
            label = 'UP AND DOWN: THE SEASONS'
        elif t < st[21]:
            layers.append(ana_layer(365, step=7)); layers.append(arrows_layer(t, 'h'))
            label = 'EARLY AND LATE: TILT + SPEED'
        else:
            d.rectangle((0, 0, W, H), fill=(4, 10, 24, 150)); layers.append(xray(t)); label = None
        if label: pill(d, 540, 1320, label, 34, outline=CY + (255,))
    elif t < st[23] + 1.6:
        a = ramp(t, st[22] + 0.2, st[22] + 0.6)
        f = F(80)
        for j, (ln, col) in enumerate([('EVENINGS ARE', WH), ('GETTING LONGER', YEL)]):
            w = d.textlength(ln, font=f); d.text((540 - w / 2 + 3, 300 + j * 95 + 3), ln, font=f, fill=(0, 0, 0, int(150 * a)))
            d.text((540 - w / 2, 300 + j * 95), ln, font=f, fill=col + (int(255 * a),))
    for l in layers: L = Image.alpha_composite(L, l)
    d = ImageDraw.Draw(L); caption(d, t); tag(d)
    _, nm = base_name(t)
    if nm in AI_SHOTS and not (st[21] <= t < st[22]):
        d.text((62, 212), 'AI illustration', font=F(22, False), fill=(235, 240, 250, 190))
    return L
def base_name(t):
    i = next((k for k, s_ in enumerate(SH) if s_[1] <= t < s_[2]), len(SH) - 1); return i, SH[i][0]
def chart(t):
    L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    d.rounded_rectangle((60, 230, W - 60, 1300), 30, fill=(6, 10, 22, 205))
    x0, x1 = 130, W - 110; n = len(DD); u = ramp(t, st[3] + 0.1, st[3] + 1.6); m = max(2, int(n * u))
    def plot(vals, ya, yb, col, title, mark_i, mark_txt):
        lo, hi = vals.min(), vals.max()
        pts = [(x0 + (x1 - x0) * k / (n - 1), yb - (yb - ya) * (vals[k] - lo) / (hi - lo)) for k in range(n)]
        d.text((x0, ya - 70), title, font=F(34), fill=WH + (255,))
        d.line(pts[:m], fill=col + (255,), width=7)
        if m > mark_i:
            x, y = pts[mark_i]; d.ellipse((x - 13, y - 13, x + 13, y + 13), fill=col + (255,), outline=WH + (255,), width=3)
            f = F(30, False); w = d.textlength(mark_txt, font=f); xx = min(max(x - w / 2, x0 - 40), x1 - w + 40)
            d.text((xx, y + 22), mark_txt, font=f, fill=col + (255,))
    ie = int(np.argmin(SUNSET)); isd = int(np.argmin(DAYLEN))
    plot(SUNSET, 360, 640, AMB, 'Sunset time, Delhi', ie, 'earliest: ' + DD[ie].strftime('%d %b'))
    plot(DAYLEN, 860, 1140, CY, 'Hours of daylight, Delhi', isd, 'shortest: ' + DD[isd].strftime('%d %b'))
    f = F(26, False)
    for lab, dd in [('Nov', dt.date(2026, 11, 15)), ('Dec', dt.date(2026, 12, 1)), ('Jan', dt.date(2027, 1, 1))]:
        k = (dd - DD[0]).days; d.text((x0 + (x1 - x0) * k / (n - 1) - 20, 1225), lab, font=f, fill=(190, 200, 220, 255))
    d.text((x0, 1258), 'Data: NOAA solar equations (astral)', font=F(22, False), fill=(150, 165, 190, 255))
    return L
def orbit(t):
    def dr(d):
        cx, cy, a, b = 540, 560, 360, 250  # exaggerated ellipse
        c = math.sqrt(a * a - b * b)
        d.ellipse((cx - a, cy - b, cx + a, cy + b), outline=(160, 200, 255, 200), width=4)
        sx = cx - c; sun_dot(d, sx, cy, 40, (255, 210, 120, 255))
        u = ramp(t, st[8] + 0.1, st[10] - 0.3)
        # Earth sweeps toward perihelion (left end) and accelerates (Kepler-ish)
        th = math.pi * (0.35 + 0.65 * u ** 1.6)
        ex, ey = cx + a * math.cos(th), cy - b * math.sin(th)
        d.ellipse((ex - 20, ey - 20, ex + 20, ey + 20), fill=(90, 160, 255, 255), outline=WH + (255,), width=3)
    L = glow_layer(dr, blur=8, strength=1.3); d = ImageDraw.Draw(L)
    pill(d, 230, 830, 'CLOSEST: EARLY JAN', 30, fg=YEL + (255,))
    pill(d, 750, 830, 'FARTHEST: EARLY JULY', 30)
    d.text((60, 250), 'orbit shape exaggerated', font=F(24, False), fill=(170, 180, 200, 255))
    return L
def spin(t):
    def dr(d):
        cx, cy, r = 540, 760, 330; u = ramp(t, st[10] + 0.1, st[11] - 0.3)
        d.arc((cx - r, cy - r, cx + r, cy + r), -200, -200 + 330 * u, fill=CY + (255,), width=10)
        if u > 0.7:
            v = ramp(u, 0.7, 1.0); d.arc((cx - r, cy - r, cx + r, cy + r), 130, 130 + 35 * v, fill=YEL + (255,), width=16)
    L = glow_layer(dr, blur=8, strength=1.3); d = ImageDraw.Draw(L)
    a = ramp(t, st[10] + 1.4, st[10] + 1.8); d.rounded_rectangle((220, 1130, 860, 1225), 30, fill=(6, 8, 16, int(200 * a))); text_rich(d, 540, 1145, [('one turn', CY + (int(255 * a),)), (' + a bit extra', YEL + (int(255 * a),))], 50)
    return L
def xray(t):
    def dr(d):
        for k in range(-6, 7):
            y = CY0 - k * 0.07 * SC; d.line((140, y, W - 140, y), fill=(80, 140, 220, 70), width=1)
        for k in range(-3, 4):
            x = CX + k * 0.07 * SC; d.line((x, 140, x, 1290), fill=(80, 140, 220, 70), width=1)
        pts = [ana_xy(i) for i in range(365)]; d.line(pts + [pts[0]], fill=CY + (255,), width=5)
        for i in range(0, 365, 7): x, y = ana_xy(i); d.ellipse((x - 6, y - 6, x + 6, y + 6), fill=(255, 236, 170, 255))
    L = glow_layer(dr, blur=7, strength=1.4); d = ImageDraw.Draw(L)
    for i, lab in [(0, 'Jan 1'), (171, 'Jun 21'), (355, 'Dec 22'), (41, 'Feb 11'), (306, 'Nov 3')]:
        x, y = ana_xy(i); d.text((x + 24, y - 18), lab, font=F(28, False), fill=WH + (235,))
    d.rounded_rectangle((60, 1300, W - 60, 1440), 22, fill=(6, 10, 22, 225), outline=CY + (200,), width=2)
    d.text((90, 1312), 'sun early (+) / late (−), min ≈ 9.87 sin 2B − 7.53 cos B − 1.5 sin B', font=F(27, False), fill=WH + (255,))
    d.text((90, 1366), 'B = 360°/365 × (day − 81)   ·   NOAA · Delhi · 12:00 IST', font=F(28, False), fill=(170, 220, 255, 255))
    return L
# ---------- finish ----------
_gr = [np.random.default_rng(s).normal(0, 2.0, (H, W, 1)).astype(np.float32) for s in range(6)]
yy, xx = np.mgrid[0:H, 0:W]; _vig = (1 - 0.32 * (((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2) ** 1.2).clip(0.55, 1)[..., None].astype(np.float32)
def frame(t):
    fr, _ = base(t)
    a = np.asarray(fr).astype(np.float32) * _vig + _gr[int(t * FPS) % 6]
    fr = Image.fromarray(a.clip(0, 255).astype(np.uint8))
    return comp(fr, ov(t))
if __name__ == '__main__':
    if len(sys.argv) > 2 and sys.argv[1] == '--png':
        for s in sys.argv[2].split(','): frame(float(s)).save(f'chk_{float(s):05.2f}.png')
    else:
        a = int(sys.argv[1]) if len(sys.argv) > 1 else 0; b = int(sys.argv[2]) if len(sys.argv) > 2 else int(TOTAL * FPS)
        out = sys.stdout.buffer
        for n in range(a, b): out.write(frame(n / FPS).tobytes())
