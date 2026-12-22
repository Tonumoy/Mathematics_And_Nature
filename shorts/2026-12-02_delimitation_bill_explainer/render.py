"""Delimitation Bill explainer - full render. python3 render.py [start end] [--sheet] [--fps N] [--out dir]"""
import json, math, sys, os, numpy as np
from PIL import Image, ImageDraw, ImageFilter
import map3d, ui
from shapely.geometry import shape, Point, Polygon, MultiPolygon
from scipy.spatial import Voronoi

W, H = 1080, 1920
TL = json.load(open('timeline.json')); L = {l['id']: l for l in TL['lines']}; TOTAL = TL['total']
def S(i): return L[i]['start']
def E(i): return L[i]['end']
def ss(x): x = min(max(x, 0.0), 1.0); return x * x * (3 - 2 * x)
def pr(t, a, b): return ss((t - a) / max(b - a, 1e-6))
def lerp(a, b, u): return a + (b - a) * u
def vl(a, b, u): return [lerp(x, y, u) for x, y in zip(a, b)]
def win(t, a, b, f=0.35): return min(pr(t, a, a + f), 1 - pr(t, b - f, b))

MAP = None
def get_map():
    global MAP
    if MAP is None: MAP = map3d.Map(W, H, ss=2)
    return MAP

_bg = None
def bg():
    global _bg
    if _bg is None:
        y = np.linspace(0, 1, H)[:, None]; x = np.linspace(-1, 1, W)[None, :]
        r = np.sqrt(x ** 2 * 0.6 + (y - 0.42) ** 2); a = np.clip(r / 0.95, 0, 1)[..., None]
        c0 = np.array([26, 31, 42]); c1 = np.array([7, 8, 12])
        _bg = Image.fromarray((c0 * (1 - a) + c1 * a).astype('uint8'), 'RGB').convert('RGBA')
    return _bg.copy()

# ---------------- camera keyframes: (time, eye, tgt, fovy)
HOME = ([0.5, 88, 58], [0.5, 0, 2.0], 31)
SOUTH = ([-1.0, 62, 36], [-1.5, 0, 9.0], 30)
RAJ = ([-6.0, 60, 36], [-6.0, 0, -1.0], 30)
HIGH = ([0.5, 98, 50], [0.5, 0, -6.0], 31)
def keys():
    return [
        (0.0, *HOME), (S('L06'), *HOME), (S('L06') + 1.2, *SOUTH), (E('L07') - 0.3, *SOUTH), (S('L08') + 0.4, *HOME),
        (S('L12'), *HOME), (S('L12') + 1.0, *RAJ), (E('L12'), *RAJ), (S('L13') + 0.6, *HOME),
        (S('L14'), *HOME), (S('L14') + 0.8, *HIGH), (E('L17'), *HIGH), (S('L18') + 0.8, *HOME), (TOTAL + 1, *HOME)]
KEYS = None
def camera(t):
    global KEYS
    if KEYS is None: KEYS = keys()
    for a, b in zip(KEYS, KEYS[1:]):
        if a[0] <= t <= b[0]:
            u = ss((t - a[0]) / max(b[0] - a[0], 1e-6))
            return vl(a[1], b[1], u), vl(a[2], b[2], u), lerp(a[3], b[3], u)
    return KEYS[-1][1], KEYS[-1][2], KEYS[-1][3]

def growth(t):
    # frame 0 = grown (loop); back to today for the story; grows again on L08-L09; stays grown to the end
    g = 1.5
    g = lerp(g, 1.0, pr(t, S('L02'), S('L02') + 0.7))
    g = lerp(g, 1.5, pr(t, S('L08') + 0.5, S('L09') + 1.5))
    return g

SOUTH_ST = ['Kerala', 'Tamil Nadu']

def map_layer(t):
    m = get_map(); eye, tgt, fov = camera(t); g = growth(t)
    hts = {n: 0.07 * s * g for n, s in map3d.SEATS.items()}
    amber = (g - 1.0) / 0.5 * 0.45
    hl = {n: amber for n in map3d.SEATS}
    col = (0.95, 0.68, 0.25)
    w = win(t, S('L06'), E('L07'))
    if w > 0:
        col = (0.35, 0.85, 1.0)
        for n in SOUTH_ST: hl[n] = 0.9 * w
    w2 = win(t, S('L09'), E('L09'))
    if w2 > 0:
        for n in ('Uttar Pradesh', 'Tamil Nadu'): hl[n] = max(hl[n], 0.9 * w2)
    w3 = win(t, S('L12'), E('L12'))
    if w3 > 0: hl['Rajasthan'] = 0.7 * w3
    dim = 1.0 - 0.8 * win(t, S('L14'), E('L17'), 0.6)
    im, M = m.render(hts, hl=hl, eye=eye, tgt=tgt, fovy=fov, dim=dim, hlCol=col)
    return im, M, hts

# ---------------- hemicycle
HEMI = ui.hemicycle_pos(816, W / 2, 1790, 150, 440, rows=12)
_perm = np.random.default_rng(3).permutation(816)
WOMEN = set(np.random.default_rng(7).choice(816, 272, replace=False))
def draw_hemi(d, t, alpha, mode='grow'):
    g = growth(t); n_new = int(round(273 * (g - 1.0) / 0.5))
    cols = [(205, 212, 222)] * 543 + [(255, 184, 51)] * n_new + [None] * (273 - n_new)
    cc = [None] * 816
    for k, i in enumerate(_perm): cc[i] = cols[k]
    wv = win(t, S('L13'), E('L13'))
    for i, (p, c) in enumerate(zip(HEMI, cc)):
        if c is None: continue
        if mode == 'frozen': c = (150, 200, 235)
        if wv > 0 and i in WOMEN: c = tuple(int(lerp(a, b, wv)) for a, b in zip(c, (196, 120, 255)))
        r = 5.5; x, y = p
        d.ellipse([x - r, y - r, x + r, y + r], fill=c + (int(255 * alpha),))

# ---------------- headers (one text layer, top)
HEAD = {
 'L01': [[("INDIA'S PARLIAMENT", ui.WH)], [("COULD GROW ", ui.WH), ("×1.5", ui.Y)]],
 'L02': [[("DELIMITATION", ui.Y)], [("= SEATS PER STATE", ui.WH)]],
 'L03': [[("SEATS FROZEN ON", ui.WH)], [("1971 ", ui.Y), ("CENSUS", ui.WH)]],
 'L04': [[("INDIA MORE THAN", ui.WH)], [("DOUBLED", ui.Y)]],
 'L05': [[("543 SEATS", ui.WH)], [("SPLIT ", ui.WH), ("FROZEN", ui.CY)]],
 'L06': [[("WHY FREEZE?", ui.Y)]],
 'L07': [[("SEATS BY POPULATION?", ui.WH)], [("FAILED ", ui.Y), ("· APRIL 2026", ui.WH)]],
 'L08': [[("NEW BILL:", ui.WH)], [("EVERY STATE ", ui.WH), ("×1.5", ui.Y)]],
 'L09': [[("EVERY STATE ", ui.WH), ("×1.5", ui.Y)]],
 'L10': [[("SAME SLICE", ui.Y)], [("UNTIL 2051", ui.WH)]],
 'L11': [[("SEATS PER PERSON", ui.WH)], [("STILL ", ui.WH), ("DIFFER", ui.Y)]],
 'L12': [[("NEW LINES", ui.Y)], [("INSIDE EACH STATE", ui.WH)]],
 'L13': [[("1 IN 3 SEATS", ui.WH)], [("FOR ", ui.WH), ("WOMEN", ui.Y)]],
 'L14': [[("TWO VIEWS", ui.WH)]], 'L15': [[("TWO VIEWS", ui.WH)]],
 'L16': [[("PASSED LOK SABHA", ui.WH)], [("NOT LAW ", ui.WH), ("YET", ui.Y)]],
 'L17': [[("STEPS ", ui.WH), ("LEFT", ui.Y)]],
 'L18': [[("YOUR PART", ui.Y)]], 'L19': [[("YOUR PART", ui.Y)]],
}
ORDER = [l['id'] for l in TL['lines']]
def cur_line(t):
    c = ORDER[0]
    for i in ORDER:
        if t >= L[i]['start'] - 0.15: c = i
    return c

def draw_header(d, t):
    if t > E('L19') + 0.2:  # loop tail = frame 0 header
        lines = HEAD['L01']; a = pr(t, E('L19') + 0.2, E('L19') + 0.6)
    else:
        lid = cur_line(t); lines = HEAD[lid]
        st = L[lid]['start'] - 0.15
        prev = ORDER[ORDER.index(lid) - 1] if ORDER.index(lid) > 0 else None
        same = prev and HEAD[prev] == lines
        a = 1.0 if (same or t < 0.05) else pr(t, st, st + 0.25)
    y = 150 if len(lines) == 2 else 200
    for k, parts in enumerate(lines):
        ui.text_line(d, parts, W / 2, y + k * 108, 84 if k == 0 else 96, alpha=int(255 * a))

# ---------------- helper drawing
def proj(M, x, y, z):
    return get_map().project(M, x, y, z)

def seat_pill(d, M, hts, name, txt, alpha, fg=ui.WH, dy=0):
    cx, cz = get_map().cent[name]
    x, y = proj(M, cx, hts[name] + 0.05, cz)
    ui.pill(d, txt, x, y - 36 + dy, 32, fg=fg, alpha=int(255 * alpha))

def census_panel(d, t):
    a = win(t, S('L03'), E('L04') + 0.3)
    if a <= 0: return
    u = pr(t, S('L04') + 2.6, S('L04') + 4.2)
    val = lerp(54.8, 121.1, u)
    ui.icon_people(d, 230, 1560, 70, col=ui.WH + (int(255 * a),), w=6)
    F = ui.font(ui.FX, 92); txt = f"{val:,.1f} crore"
    d.text((330, 1490), txt, font=F, fill=ui.Y + (int(255 * a),))
    yr = '1971' if u <= 0 else '2011'
    d.text((334, 1605), f"people counted · census {yr}", font=ui.font(ui.FB, 36), fill=(200, 206, 216, int(255 * a)))
    # bars
    for k, (v, lab) in enumerate(((54.8, '1971'), (val if u > 0 else 0, '2011'))):
        x0 = 140; y0 = 1700 + k * 70; wd = 800 * v / 121.1
        d.rounded_rectangle([x0, y0, x0 + 800, y0 + 40], 20, fill=(255, 255, 255, int(28 * a)))
        if wd > 4: d.rounded_rectangle([x0, y0, x0 + wd, y0 + 40], 20, fill=((205, 212, 222) if k == 0 else ui.Y) + (int(255 * a),))
        d.text((x0 + 810 if False else x0 - 110, y0 - 2), lab, font=ui.font(ui.FB, 32), fill=(200, 206, 216, int(255 * a)))
    ui.pill(d, 'Seats: still 543', W / 2, 1860, 30, fg=ui.CY, alpha=int(255 * a))

def south_panel(d, t, M, hts):
    a = win(t, S('L06') + 0.6, E('L07'))
    if a <= 0: return
    seat_pill(d, M, hts, 'Kerala', 'Kerala', a, fg=ui.CY, dy=70); seat_pill(d, M, hts, 'Tamil Nadu', 'Tamil Nadu', a, fg=ui.CY, dy=-10)
    ui.pill(d, 'Some states had slower population growth', W / 2, 1520, 36, fg=ui.CY, alpha=int(255 * a))
    b = win(t, S('L07') + 2.0, E('L07'))
    if b > 0:
        d.rounded_rectangle([110, 1620, 970, 1840], 30, fill=(10, 14, 22, int(225 * b)), outline=(150, 165, 185, int(255 * b)), width=3)
        d.text((150, 1645), 'April 17, 2026 · Lok Sabha', font=ui.font(ui.FB, 34), fill=(200, 206, 216, int(255 * b)))
        d.text((150, 1700), '298 for · 230 against', font=ui.font(ui.FX, 56), fill=ui.WH + (int(255 * b),))
        d.text((150, 1778), 'Needed 352 (two-thirds) · bill defeated', font=ui.font(ui.FB, 32), fill=(215, 220, 230, int(255 * b)))

def grow_pills(d, t, M, hts):
    a = win(t, S('L09'), E('L09') + 0.2)
    if a <= 0: return
    u1 = pr(t, S('L09') + 0.3, S('L09') + 2.2); u2 = pr(t, S('L09') + 2.3, S('L09') + 3.7)
    seat_pill(d, M, hts, 'Uttar Pradesh', f"Uttar Pradesh {int(round(lerp(80, 120, u1)))}", a, fg=ui.Y)
    if t > S('L09') + 2.2: seat_pill(d, M, hts, 'Tamil Nadu', f"Tamil Nadu {int(round(lerp(39, 59, u2)))}", a, fg=ui.Y)

def intro_pills(d, t, M, hts):
    a = win(t, S('L02') + 0.4, E('L02') + 0.3)
    if a <= 0: return
    for n, s in (('Uttar Pradesh', 80), ('Maharashtra', 48), ('West Bengal', 42), ('Bihar', 40), ('Tamil Nadu', 39), ('Kerala', 20)):
        seat_pill(d, M, hts, n, str(s), a)

PIE = None
def donut(d, cx, cy, r, alpha, label):
    global PIE
    if PIE is None:
        top = sorted(map3d.SEATS.items(), key=lambda kv: -kv[1])[:8]
        rest = 543 - sum(v for _, v in top); PIE = top + [('Others', rest)]
    pal = [(110, 170, 200), (200, 170, 120), (150, 190, 150), (190, 140, 160), (130, 150, 210), (210, 190, 140), (160, 200, 200), (190, 160, 210), (95, 100, 115)]
    a0 = -90
    for (n, v), c in zip(PIE, pal):
        a1 = a0 + 360 * v / 543
        d.pieslice([cx - r, cy - r, cx + r, cy + r], a0, a1, fill=c + (int(255 * alpha),), outline=(15, 18, 25, int(255 * alpha)), width=3)
        a0 = a1
    d.ellipse([cx - r * 0.55, cy - r * 0.55, cx + r * 0.55, cy + r * 0.55], fill=(14, 17, 24, int(255 * alpha)))
    F = ui.font(ui.FB, 30); tw = d.textlength(label, font=F)
    d.text((cx - tw / 2, cy - 20), label, font=F, fill=ui.WH + (int(255 * alpha),))

def pie_panel(d, t):
    a = win(t, S('L10'), E('L10') + 0.2)
    if a <= 0: return
    donut(d, 300, 1620, 170, a, 'today')
    donut(d, 780, 1620, 170, a * pr(t, S('L10') + 0.6, S('L10') + 1.4), 'after')
    d.text((505, 1585), '=', font=ui.font(ui.FX, 90), fill=ui.Y + (int(255 * a),))
    ui.pill(d, 'Each slice = one state’s share', W / 2, 1850, 30, fg=(210, 216, 226), alpha=int(255 * a))

def prs_panel(d, t):
    a = win(t, S('L11'), E('L11') + 0.2)
    if a <= 0: return
    d.text((110, 1450), 'Seats per person vs India average', font=ui.font(ui.FB, 38), fill=ui.WH + (int(255 * a),))
    cx = W / 2; u = pr(t, S('L11') + 0.5, S('L11') + 2.0)
    for k, (n, v) in enumerate((('Tamil Nadu', 32), ('Bihar', -22))):
        y = 1540 + k * 120
        d.line([cx, 1520, cx, 1780], fill=(200, 206, 216, int(160 * a)), width=3)
        wd = 9 * v * u
        c = (90, 225, 255) if v > 0 else (255, 184, 51)
        d.rounded_rectangle([min(cx, cx + wd), y, max(cx, cx + wd) + 1, y + 60], 14, fill=c + (int(255 * a),))
        lab = f"{n} {'+' if v > 0 else '−'}{abs(v)}%"
        F = ui.font(ui.FX, 40); tw = d.textlength(lab, font=F)
        x = cx + 20 if v < 0 else cx - tw - 20
        d.text((x, y + 4), lab, font=F, fill=ui.WH + (int(255 * a),))
    d.text((110, 1805), 'Source: PRS Legislative Research', font=ui.font(ui.FB, 34), fill=(170, 176, 186, int(255 * a)))

VOR = None
def voronoi_lines(M, hts, a, d, u):
    global VOR
    if VOR is None:
        g = shape(map3d.geo['Rajasthan'])
        if isinstance(g, MultiPolygon): g = max(g.geoms, key=lambda p: p.area)
        poly = Polygon([map3d.proj(*p) for p in g.exterior.coords])
        rng = np.random.default_rng(11); minx, miny, maxx, maxy = poly.bounds; pts = []
        while len(pts) < 38:
            p = (rng.uniform(minx, maxx), rng.uniform(miny, maxy))
            if poly.contains(Point(p)): pts.append(p)
        v = Voronoi(np.array(pts + [(minx - 50, miny - 50), (maxx + 50, miny - 50), (minx - 50, maxy + 50), (maxx + 50, maxy + 50)]))
        segs = []
        for (i, j) in v.ridge_vertices:
            if i < 0 or j < 0: continue
            from shapely.geometry import LineString
            ln = LineString([v.vertices[i], v.vertices[j]]).intersection(poly)
            if ln.is_empty: continue
            for gg in getattr(ln, 'geoms', [ln]):
                if gg.geom_type == 'LineString': segs.append(list(gg.coords))
        VOR = segs
    h = hts['Rajasthan'] + 0.03
    n = int(len(VOR) * u)
    for seg in VOR[:n]:
        pts = [proj(M, x, h, -z) for x, z in seg]
        d.line(pts, fill=(255, 255, 255, int(230 * a)), width=4)

def lines_panel(d, t, M, hts):
    a = win(t, S('L12'), E('L12') + 0.1)
    if a <= 0: return
    voronoi_lines(M, hts, a, d, pr(t, S('L12') + 0.6, E('L12') - 0.2))
    ui.pill(d, 'Example only · not the real new lines', W / 2, 1560, 36, fg=(210, 216, 226), alpha=int(255 * a))
    ui.pill(d, 'A commission redraws them, using the latest census', W / 2, 1660, 30, fg=ui.CY, alpha=int(255 * a))

def women_panel(d, t):
    a = win(t, S('L13'), E('L13') + 0.2)
    if a <= 0: return
    ui.icon_woman(d, 150, 1310, 70, col=(206, 150, 255, int(255 * a)), w=6)
    d.text((220, 1265), '33% of seats · for 15 years', font=ui.font(ui.FB, 40), fill=(225, 190, 255, int(255 * a)))

def views_panel(d, t):
    a = win(t, S('L14'), E('L15') + 0.2)
    if a <= 0: return
    b = pr(t, S('L15') - 0.1, S('L15') + 0.4)
    for k, (title, l1, l2, ic, al) in enumerate((('GOVERNMENT SAYS', 'Brings women’s seats', 'in faster', ui.icon_speech, a),
                                                 ('CRITICS SAY', 'Give women’s seats now,', 'without the redraw', ui.icon_speech, a * max(b, 0.35)))):
        y0 = 640 + k * 420
        d.rounded_rectangle([90, y0, 990, y0 + 360], 36, fill=(16, 22, 34, int(235 * al)), outline=(150, 165, 185, int(255 * al)), width=3)
        ic(d, 200, y0 + 175, 70, col=(220, 226, 236, int(255 * al)), w=6)
        d.text((310, y0 + 50), title, font=ui.font(ui.FB, 38), fill=(170, 200, 230, int(255 * al)))
        d.text((310, y0 + 125), l1, font=ui.font(ui.FX, 46), fill=ui.WH + (int(255 * al),))
        d.text((310, y0 + 200), l2, font=ui.font(ui.FX, 46), fill=ui.WH + (int(255 * al),))
    ui.pill(d, 'Both views, as stated in Parliament and the press', W / 2, 1530, 28, fg=(190, 196, 206), alpha=int(255 * a))

def status_panel(d, t):
    a = win(t, S('L16'), E('L17') + 0.2)
    if a <= 0: return
    steps = [('Lok Sabha', '363 for · 166 against · 1 Dec', True), ('Rajya Sabha', 'needs two-thirds', False),
             ('Half the state assemblies', 'must agree', False), ('President', 'signs it into law', False)]
    d.rounded_rectangle([80, 570, 1000, 1500], 40, fill=(10, 13, 20, int(200 * a)))
    for k, (n, sub, done) in enumerate(steps):
        rev = pr(t, S('L16') + 0.2 if k == 0 else S('L17') + 0.5 * k, (S('L16') + 0.7) if k == 0 else S('L17') + 0.5 * k + 0.5)
        al = a * rev; y = 600 + k * 230
        if k < 3: d.line([170, y + 70, 170, y + 230], fill=(150, 160, 175, int(200 * al)), width=6)
        d.ellipse([110, y + 10, 230, y + 130], fill=(16, 22, 34, int(255 * al)), outline=((90, 225, 255) if done else (150, 160, 175)) + (int(255 * al),), width=5)
        (ui.icon_check if done else ui.icon_pending)(d, 170, y + 70, 60, col=((90, 225, 255) if done else (180, 188, 200)) + (int(255 * al),))
        d.text((270, y + 15), n, font=ui.font(ui.FX, 56), fill=ui.WH + (int(255 * al),))
        d.text((272, y + 88), sub, font=ui.font(ui.FB, 34), fill=(190, 198, 210, int(255 * al)))
    ui.pill(d, 'Status: 2 Dec 2026 · not law yet', W / 2, 1560, 32, fg=ui.Y, alpha=int(255 * a))

def citizen_panel(d, t):
    a = win(t, S('L18'), E('L19') + 0.15)
    if a <= 0: return
    ui.icon_doc(d, 175, 1530, 80, col=ui.Y + (int(255 * a),), w=6)
    items = [('1', 'Watch for your state’s draft map', S('L18') + 0.6), ('2', 'Send objections · attend public hearings', S('L18') + 2.2),
             ('3', 'Read the bill: prsindia.org', S('L19') + 1.0)]
    for k, (n, txt, t0) in enumerate(items):
        al = a * pr(t, t0, t0 + 0.4); y = 1400 + k * 130
        d.rounded_rectangle([290, y, 1010, y + 100], 26, fill=(16, 22, 34, int(235 * al)), outline=(90, 225, 255, int(200 * al)), width=3)
        d.text((320, y + 22), n, font=ui.font(ui.FX, 46), fill=ui.Y + (int(255 * al),))
        d.text((372, y + 31), txt, font=ui.font(ui.FB, 30), fill=ui.WH + (int(255 * al),))

SCRIM = None
def frame(t):
    im, M, hts = map_layer(t)
    b = bg(); a = im.split()[3].filter(ImageFilter.GaussianBlur(22))
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); sh.putalpha(a.point(lambda v: int(v * 0.55)))
    b.alpha_composite(sh, (16, 30)); b.alpha_composite(im)
    global SCRIM
    if SCRIM is None:
        SCRIM = Image.new('RGBA', (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(SCRIM)
        for y in range(0, 430): sd.line([(0, y), (W, y)], fill=(7, 9, 14, int(235 * (1 - (y / 430) ** 1.6))))
    b.alpha_composite(SCRIM)
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    draw_header(d, t)
    # hemicycle: frame 0 / L01, L05 (frozen), L08-L09 (grow), L13 (women), loop tail
    ha = max(win(t, -1, S('L02') + 0.3), win(t, S('L08'), E('L09') + 0.2), win(t, S('L13'), E('L13') + 0.2), pr(t, E('L19') + 0.1, E('L19') + 0.6))
    hf = win(t, S('L05'), E('L05') + 0.2)
    if hf > 0: draw_hemi(d, t, hf, 'frozen'); ui.pill(d, 'Seat split frozen since 1976', W / 2, 1860, 30, fg=ui.CY, alpha=int(255 * hf))
    if ha > 0: draw_hemi(d, t, ha)
    if win(t, -1, S('L02')) > 0 or t > E('L19') + 0.1:
        al = max(win(t, -1, S('L02')), pr(t, E('L19') + 0.1, E('L19') + 0.6))
        ui.pill(d, '543 seats today', W / 2 - 210, 1860, 30, fg=(215, 220, 230), alpha=int(255 * al))
        ui.pill(d, '+ half more', W / 2 + 215, 1860, 30, fg=ui.AMB, alpha=int(255 * al))
        ui.pill(d, 'DELIMITATION BILL 2026', W / 2, 410, 30, fg=ui.CY, outline=ui.CY, alpha=int(255 * al))
    if win(t, S('L08'), E('L09')) > 0:
        ui.pill(d, 'Lok Sabha: up to 850 seats', W / 2, 1860, 30, fg=ui.AMB, alpha=int(255 * win(t, S('L08'), E('L09') + 0.2)))
    intro_pills(d, t, M, hts); census_panel(d, t); south_panel(d, t, M, hts); grow_pills(d, t, M, hts)
    pie_panel(d, t); prs_panel(d, t); lines_panel(d, t, M, hts); women_panel(d, t); views_panel(d, t)
    status_panel(d, t); citizen_panel(d, t)
    ui.pill(d, 'Map: datameet / Survey of India · data: PRS', W / 2, 1890, 20, fg=(140, 146, 156), bg=(0, 0, 0, 0)) if False else None
    b.alpha_composite(ov)
    return b.convert('RGB')

if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    if '--sheet' in sys.argv:
        ts = [float(x) for x in args] if args else [0.1, 5, 14, 19, 27, 30, 35, 39, 43, 47, 50, 52, 56, 62, 67, 72]
        ims = [frame(t).resize((270, 480), Image.LANCZOS) for t in ts]
        cols = 8; rows = math.ceil(len(ims) / cols)
        sh = Image.new('RGB', (cols * 275, rows * 485), (30, 30, 30))
        for i, im in enumerate(ims): sh.paste(im, ((i % cols) * 275, (i // cols) * 485))
        sh.save('sheet.png'); print('sheet ok')
    else:
        a, b = float(args[0]), float(args[1]); fps = 30
        od = 'frames'; os.makedirs(od, exist_ok=True)
        n0, n1 = int(round(a * fps)), int(round(b * fps))
        for n in range(n0, n1):
            p = f'{od}/{n:05d}.jpg'
            if os.path.exists(p): continue
            frame(n / fps).save(p, quality=93)
        print('done', n0, n1)
