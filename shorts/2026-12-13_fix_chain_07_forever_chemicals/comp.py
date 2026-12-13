"""Composite overlays on 3D frames -> raw RGB to stdout (pipe to ffmpeg). python3 comp.py [a b] [--png t1,t2]"""
import sys, math, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import tl
from tl import S, E, KW, pr, ss, lerp
W, H, FPS = 1080, 1920, 30
FB = '/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf'
FM = '/usr/share/fonts/truetype/google-fonts/Poppins-Medium.ttf'
Y = (255, 214, 0); WH = (255, 255, 255); CY = (90, 225, 255); RED = (255, 90, 80); GRN = (90, 230, 140); AMB = (255, 170, 60)
_fc = {}
def F(s, p=FB):
    if (p, s) not in _fc: _fc[(p, s)] = ImageFont.truetype(p, s)
    return _fc[(p, s)]

def rich(d, x, y, parts, size, anchor='mm', alpha=255, stroke=0):
    """parts = [(text, color)], centered at x."""
    f = F(size); tw = sum(d.textlength(t, font=f) for t, _ in parts)
    cx = x - tw / 2 if anchor == 'mm' else x
    for t, c in parts:
        d.text((cx, y), t, font=f, fill=c + (alpha,), anchor='lm', stroke_width=stroke, stroke_fill=(0, 0, 0, int(alpha * 0.85)))
        cx += d.textlength(t, font=f)
    return tw

def band(d, cx, cy, w, h, alpha, r=26, col=(8, 10, 18)):
    d.rounded_rectangle((cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), r, fill=col + (int(alpha),))

def pill(d, x, y, text, col, alpha, size=34, dot=True):
    f = F(size, FB); tw = d.textlength(text, font=f); pad = 22
    w = tw + pad * 2 + (26 if dot else 0)
    d.rounded_rectangle((x - w / 2, y - size * 0.85, x + w / 2, y + size * 0.85), size * 0.85, fill=(10, 12, 22, int(200 * alpha / 255)), outline=col + (alpha,), width=3)
    if dot: d.ellipse((x - w / 2 + pad - 4, y - 8, x - w / 2 + pad + 12, y + 8), fill=col + (alpha,))
    d.text((x - w / 2 + pad + (26 if dot else 0), y), text, font=f, fill=WH + (alpha,), anchor='lm')

def fade(t, a, b, fi=0.25, fo=0.25):
    return pr(t, a, a + fi) * (1 - pr(t, b - fo, b))

# ---------------- captions (key words, 1-2 yellow)
CAP = {
 'L02': [("1938: a ", WH), ("slippery powder", Y), (" by accident", WH)],
 'L03': [("It became the ", WH), ("non-stick pan", Y)],
 'L04': [("Fluorine wraps carbon like ", WH), ("armour", Y)],
 'L05': [("It barely breaks down in ", WH), ("nature", Y)],
 'L06': [("Factories, then water, then ", WH), ("us", Y)],
 'L07': [("In almost every American's ", WH), ("blood", Y)],
 'L08': [("Worst two dropped. Blood levels ", WH), ("fell", Y)],
 'L09': [("Your body clears ", WH), ("half", Y), (" every ~4 years", WH)],
 'L10': [("Thousands", Y), (" of other PFAS took over", WH)],
 'L11': [("Filters soak them up, then ", WH), ("stay full", Y)],
 'L12': [("2026: a new way to ", WH), ("break the armour", Y)],
 'L13': [("Hydrogen + metal threads ", WH), ("strip fluorine", Y)],
 'L14': [("Palladium: ", WH), ("$50,000 a kilo", Y)],
 'L15': [("Every fix made a ", WH), ("new problem", Y)],
}
# chain HUD nodes: (time, kind, label)
NODES = [(S('L03') + 0.3, 'ok', 'Non-stick'), (KW['forever'], 'bad', 'Forever'), (KW['blood'], 'bad', 'In blood'),
         (S('L08') + 0.2, 'ok', 'Phase-out'), (KW['thousands'], 'bad', '1000s more'), (S('L11') + 0.3, 'ok', 'Filters'),
         (KW['sponge2'], 'bad', 'Still held'), (KW['broke'], 'ok', 'Break it'), (KW['fifty'], 'bad', '$50K/kg')]

PFOS = [(1999.5, 30.3), (2003.5, 20.7), (2005.5, 17.1), (2007.5, 13.2), (2009.5, 9.32), (2011.5, 6.31), (2013.5, 5.01), (2015.5, 4.72), (2017.5, 4.25)]

def hud(d, t):
    shown = [n for n in NODES if t >= n[0] - 0.05]
    if not shown or t > S('L15') + 1.2: return
    a = 255 * (1 - pr(t, S('L15') + 0.6, S('L15') + 1.2))
    n = len(NODES); x0, x1, y = 95, 985, 205
    step = (x1 - x0) / (n - 1)
    for i, (tn, kind, lab) in enumerate(NODES):
        x = x0 + i * step
        if t < tn:
            d.ellipse((x - 7, y - 7, x + 7, y + 7), outline=(255, 255, 255, int(a * 0.25)), width=2); continue
        u = pr(t, tn, tn + 0.35); col = GRN if kind == 'ok' else RED
        if i > 0: d.line((x - step + 18, y, x - 18, y), fill=(255, 255, 255, int(a * 0.5)), width=3)
        r = 16 + 8 * (1 - u) * (t - tn < 0.35)
        d.ellipse((x - r, y - r, x + r, y + r), fill=col + (int(a),))
        if kind == 'ok': d.line([(x - 8, y), (x - 2, y + 7), (x + 9, y - 7)], fill=(10, 10, 15, int(a)), width=5)
        else: d.text((x, y + 1), '!', font=F(26), fill=(10, 10, 15, int(a)), anchor='mm')
        if i == len(shown) - 1:
            la = a * u
            fl = F(30); lw = d.textlength(lab, font=fl); lx = min(max(x, 45 + lw / 2), 1035 - lw / 2)
            d.text((lx, y + 44), lab, font=fl, fill=WH + (int(la),), anchor='mm')

def chart(d, t):
    a0 = fade(t, S('L08') - 0.1, E('L09') + 0.1, 0.35, 0.35)
    if a0 <= 0: return
    a = int(255 * a0)
    x0, y0, x1, y1 = 120, 640, 960, 1180
    d.rounded_rectangle((x0 - 50, y0 - 170, x1 + 50, y1 + 120), 30, fill=(8, 12, 22, int(225 * a0)), outline=CY + (int(120 * a0),), width=2)
    hvt = pr(t, S('L09') - 0.3, S('L09') + 0.1)
    d.text(((x0 + x1) / 2, y0 - 120), 'PFOS in US blood (ng/mL)' if hvt < 0.5 else 'After exposure stops', font=F(40), fill=WH + (a,), anchor='mm')
    d.text(((x0 + x1) / 2, y0 - 72), 'CDC NHANES · real measurements · 1999–2018' if hvt < 0.5 else 'half-life ~3.5-5 years (Olsen et al. 2007)', font=F(28, FM), fill=CY + (a,), anchor='mm')
    hv0 = pr(t, S('L09') - 0.1, S('L09') + 0.3)
    a = int(a * (1 - 0.8 * hv0)) if False else a
    grow = pr(t, S('L08') + 0.1, KW['seventy'] + 0.4)
    ab = int(a * (1 - 0.9 * hv0)); at = int(a * (1 - pr(t, S('L09') - 0.5, S('L09') - 0.15)))
    bw = (x1 - x0) / len(PFOS)
    for i, (yr, v) in enumerate(PFOS):
        g = ss(grow * len(PFOS) * 0.7 - i * 0.6)
        h = (v / 32) * (y1 - y0) * g
        x = x0 + i * bw + bw * 0.15
        c = tuple(int(lerp(RED[k], GRN[k], i / (len(PFOS) - 1))) for k in range(3))
        k = ab / max(a, 1); pc = (8, 12, 22)
        cc = tuple(int(pc[q] + (c[q] - pc[q]) * k) for q in range(3))
        d.rounded_rectangle((x, y1 - h, x + bw * 0.7, y1), 8, fill=cc + (int(225 * a0),))
        if g > 0.9 and i in (0, len(PFOS) - 1) and at > 8:
            d.text((x + bw * 0.35, y1 - h - 30), f'{v:g}', font=F(34), fill=WH + (at,), anchor='mm')
        if i in (0, 4, 8) and at > 8: d.text((x + bw * 0.35, y1 + 34), ['1999-00', '2007-08', '2017-18'][(0, 4, 8).index(i)], font=F(26, FM), fill=(200, 200, 210, at), anchor='mm')
    if t > KW['seventy'] and at > 8:
        u = pr(t, KW['seventy'], KW['seventy'] + 0.5)
        d.text((x1 - 140, y0 + 50), 'PFOS −86%', font=F(int(52 + 14 * (1 - u))), fill=GRN + (int(at * u),), anchor='mm')
        d.text((x1 - 140, y0 + 115), 'PFOA −73%', font=F(40), fill=GRN + (int(at * u * 0.85),), anchor='mm')
    # half-life curve overlay during L09
    hv = fade(t, S('L09') - 0.05, E('L09') + 0.3, 0.3, 0.2)
    if hv > 0:
        ha = int(255 * hv * a0)
        pts = []
        for k in range(0, 101):
            yrs = k / 100 * 16
            pts.append((x0 + yrs / 16 * (x1 - x0), y1 - (1 / (2 ** (yrs / 4))) * (y1 - y0) * 0.9))
        dr = pr(t, S('L09'), E('L09'))
        n = max(2, int(len(pts) * dr))
        d.line(pts[:n], fill=Y + (ha,), width=7)
        for j in range(1, 4):
            if dr * 16 >= j * 4:
                px, py = pts[j * 25]
                d.ellipse((px - 10, py - 10, px + 10, py + 10), fill=Y + (ha,))
                d.text((px + 14, py - 30), ['1/2', '1/4', '1/8'][j - 1], font=F(40), fill=Y + (ha,), anchor='lm')
        d.text(((x0 + x1) / 2, y0 - 10), 'Your body: half gone every ~4 years', font=F(38), fill=Y + (ha,), anchor='mm')
        for j, lab in enumerate(['0', '4', '8', '12', '16 yr']):
            d.text((x0 + j / 4 * (x1 - x0), y1 + 70), lab, font=F(26, FM), fill=Y + (ha,), anchor='mm')
        d.text(((x0 + x1) / 2, y1 + 105), 'amount left = start × ½ each ~4 yr (Olsen 2007)', font=F(28, FM), fill=Y + (ha,), anchor='mm')

def frame(t, base):
    im = base.convert('RGB')
    # bloom
    arr = np.asarray(im, 'f4')
    br = np.clip(arr - 215, 0, 255)
    bl = np.asarray(Image.fromarray(br.astype('u1')).resize((W // 8, H // 8), Image.BILINEAR).filter(ImageFilter.GaussianBlur(4)).resize((W, H), Image.BILINEAR), 'f4')
    arr = np.clip(arr * 0.97 + bl * 0.45, 0, 255)
    im = Image.fromarray(arr.astype('u1'))
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    # top gradient for HUD legibility
    # series tag
    d.text((1010, 110), 'FIX CHAIN #7', font=F(30), fill=CY + (230,), anchor='rm')
    hud(d, t)
    # HOOK (frame 0 and loop end)
    hk = max(1 - pr(t, E('L01') - 0.3, E('L01') + 0.1), pr(t, tl.TOTAL - 0.45, tl.TOTAL - 0.12))
    if hk > 0:
        a = int(255 * hk)
        band(d, 540, 420, 940, 250, 175 * hk)
        rich(d, 540, 370, [("THIS ", WH), ("NEVER", Y)], 96, alpha=a)
        rich(d, 540, 470, [("BREAKS DOWN", WH)], 96, alpha=a)
        # cyan ring on the coating
        pill(d, 540, 1520, 'non-stick coating (PTFE)', CY, int(255 * hk), 34)
    # captions
    for k, parts in CAP.items():
        a = fade(t, S(k) - 0.05, E(k) + 0.1, 0.15, 0.2)
        if a <= 0: continue
        fs = 50
        while sum(d.textlength(x, font=F(fs)) for x, _ in parts) > 860: fs -= 2
        tw = sum(d.textlength(x, font=F(fs)) for x, _ in parts)
        band(d, 540, 1640, tw + 70, 100, 170 * a)
        rich(d, 540, 1640, parts, fs, alpha=int(255 * a))
    # beat labels
    a = fade(t, S('L02') + 0.2, E('L02'))
    if a: pill(d, 540, 420, '6 April 1938 · Roy Plunkett · DuPont lab', AMB, int(255 * a), 34)
    a = fade(t, S('L02') + 0.6, E('L02'))
    if a: pill(d, 540, 1250, 'bare steel: egg sticks', RED, int(255 * a), 34)
    a = fade(t, S('L04') + 1.3, E('L05') - 0.4)
    if a:
        pill(d, 540, 420, 'green = fluorine armour', GRN, int(255 * a), 36)
        pill(d, 540, 500, 'dark = carbon spine', (170, 170, 190), int(255 * a), 36)
        pill(d, 540, 1500, 'C–F: strongest bond in organic chemistry', CY, int(255 * a * pr(t, S('L04') + 2.2, S('L04') + 2.6)), 30)
    a = fade(t, KW['forever'] - 0.1, E('L05') + 0.2)
    if a:
        band(d, 540, 470, 900, 150, 170 * a)
        rich(d, 540, 470, [("FOREVER ", Y), ("CHEMICALS", WH)], 80, alpha=int(255 * a))
    a = fade(t, S('L06') + 0.2, E('L06'))
    if a: pill(d, 540, 420, 'factory waste > rivers > drinking water', CY, int(255 * a), 32)
    a = fade(t, KW['blood'] - 0.2, E('L07') + 0.1)
    if a:
        band(d, 540, 430, 900, 190, 180 * a)
        rich(d, 540, 395, [("Found in ", WH), ("nearly everyone", RED)], 56, alpha=int(255 * a))
        d.text((540, 470), 'CDC blood tests, US (NHANES)', font=F(30, FM), fill=CY + (int(255 * a),), anchor='mm')
    chart(d, t)
    a = fade(t, KW['thousands'] - 0.1, E('L10') + 0.1)
    if a:
        band(d, 540, 430, 900, 150, 170 * a)
        rich(d, 540, 430, [("THOUSANDS", Y), (" more PFAS", WH)], 70, alpha=int(255 * a))
    a = fade(t, S('L11') + 0.5, E('L11') + 0.1)
    if a:
        pill(d, 540, 1440, 'carbon filter = sponge', CY, int(255 * a), 34)
        aa = int(255 * a * pr(t, KW['sponge2'] - 0.2, KW['sponge2'] + 0.2))
        if aa > 8: pill(d, 540, 1530, 'full filter still holds them', RED, aa, 34)
    a = fade(t, S('L12') + 0.3, E('L13') + 0.2)
    if a: pill(d, 540, 1330, 'palladium threads + hydrogen (PNAS, 2026)', CY, int(255 * a), 30)
    a = fade(t, S('L13') - 0.2, KW['fifty'] - 0.5)
    if a:
        v = 83 * pr(t, KW['eighty'] - 1.8, KW['eighty'] + 1.6)
        band(d, 540, 450, 760, 210, 180 * a)
        d.text((540, 395), 'FLUORINE STRIPPED', font=F(40), fill=WH + (int(255 * a),), anchor='mm')
        d.text((540, 475), f'{v:0.0f}%', font=F(96), fill=GRN + (int(255 * a),), anchor='mm')
    a = fade(t, KW['fifty'] - 0.4, E('L14') + 0.1)
    if a:
        band(d, 540, 450, 820, 260, 210 * a, col=(30, 8, 10))
        d.text((540, 380), 'PALLADIUM', font=F(44), fill=WH + (int(255 * a),), anchor='mm')
        d.text((540, 460), '$50,000 / kg', font=F(86), fill=Y + (int(255 * a),), anchor='mm')
        d.text((540, 535), 'STILL OPEN · scaling up is the next problem', font=F(28, FM), fill=RED + (int(255 * a),), anchor='mm')
    a = fade(t, KW['send'] - 0.1, tl.TOTAL - 0.45, 0.2, 0.15)
    if a:
        band(d, 540, 420, 960, 150, 180 * a)
        rich(d, 540, 400, [("Send this to someone who'd ", WH), ("never guess", Y)], 44, alpha=int(255 * a))
        d.text((540, 455), 'forever chemicals · 1938 to 2026', font=F(28, FM), fill=CY + (int(255 * a),), anchor='mm')
    im.paste(ov, (0, 0), ov)
    return im

if __name__ == '__main__':
    if '--png' in sys.argv:
        ts = [float(x) for x in sys.argv[sys.argv.index('--png') + 1].split(',')]
        ims = []
        for t in ts:
            f = int(round(t * FPS)); ims.append(frame(t, Image.open(f'f3d/{f:05d}.jpg')).resize((360, 640), Image.LANCZOS))
        c = Image.new('RGB', (360 * len(ims), 640))
        for i, m in enumerate(ims): c.paste(m, (i * 360, 0))
        c.save('csheet.jpg', quality=88); sys.exit()
    a, b = int(sys.argv[1]), int(sys.argv[2])
    out = sys.stdout.buffer
    for f in range(a, b):
        t = f / FPS
        base = Image.open(f'f3d/{min(f, 1758):05d}.jpg')
        if base.size != (W, H): base = base.resize((W, H), Image.LANCZOS)
        out.write(frame(t, base).tobytes())
