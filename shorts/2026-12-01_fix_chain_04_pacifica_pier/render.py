"""FIX CHAIN #4 Pacifica Pier - full render. python3 render.py [W H fps out.mp4] [--sheet]"""
import json, math, sys, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import gl

TL = json.load(open('timeline.json'))
L = {l['id']: l for l in TL['lines']}
TOTAL = TL['total']
FX = '/usr/share/fonts/truetype/google-fonts/Poppins-ExtraBold.ttf'
import os
if not os.path.exists(FX): FX = '/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf'
FB = '/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf'
Y = (255, 214, 0); WH = (255, 255, 255); CY = (90, 225, 255); RED = (255, 90, 80); GRN = (90, 230, 140)
_fc = {}
def font(p, s):
    k = (p, s)
    if k not in _fc: _fc[k] = ImageFont.truetype(p, s)
    return _fc[k]

def ss(x): x = min(max(x, 0.0), 1.0); return x * x * (3 - 2 * x)
def lerp(a, b, t): return a + (b - a) * t
def vl(a, b, t): return [lerp(x, y, t) for x, y in zip(a, b)]
def S(id): return L[id]['start']
def E(id): return L[id]['end']
def prog(t, a, b): return ss((t - a) / max(b - a, 1e-6))

# ---------------- camera keyframes (time, pos, tgt, fov)
K0 = ([200, 40, -25], [315, 3, 12], 1.2)
KEYS = [
    (0.0, [206, 38, -27], [315, 3, 12], 1.2),
    (4.2, K0[0], K0[1], K0[2]),
    (8.6, [190, 50, -45], [300, 3, 8], 1.25),
    (11.6, [175, 24, -50], [230, 3, 2], 1.35),
    (15.5, [160, 9, -30], [205, 3, 0], 1.4),
    (21.0, [163, 7, -24], [200, 2.5, -2], 1.45),
    (27.0, [150, 14, -40], [210, 4, 0], 1.4),
    (31.5, [140, 30, -70], [232, 4, 0], 1.45),
    (35.0, [170, 6, -21], [189, 2.6, -2.4], 1.35),
    (42.5, [172, 6, -20], [189, 2.4, -2.4], 1.45),
    (46.8, [150, 22, -62], [250, 3, 0], 1.4),
    (52.6, [215, 34, -48], [320, 4, 8], 1.25),
    (TOTAL - 0.6, [206, 38, -27], K0[1], K0[2]),
    (TOTAL + 1, [206, 38, -27], K0[1], K0[2]),
]
def camera(t):
    for i in range(len(KEYS) - 1):
        a, b = KEYS[i], KEYS[i + 1]
        if a[0] <= t <= b[0]:
            u = ss((t - a[0]) / (b[0] - a[0]))
            return vl(a[1], b[1], u), vl(a[2], b[2], u), lerp(a[3], b[3], u)
    return KEYS[-1][1], KEYS[-1][2], KEYS[-1][3]

def uniforms(t):
    pos, tgt, fov = camera(t)
    u = dict(T=t, camPos=pos, camTgt=tgt, fov=fov, plumeC=[316, 9, 10])
    # opening: wave hits, end breaks (0 -> L02 end), then REWIND during L03
    rew = prog(t, S('L03') - 0.2, E('L03'))
    hit0 = prog(t, 0.0, 3.0)
    brk = lerp(0.6, 0.8, hit0) * (1 - rew)
    plume = (0.75 + 0.25 * math.sin(t * 1.3)) * (1 - rew)
    waveH = 7 * (1 - rew); waveX = lerp(322, 314, hit0)
    stormy = lerp(0.62, 0.12, rew); surf = lerp(0.8, 0.1, rew)
    material = 1.0; worm = 0.0; tar = 0.0; rust = 0.0; seaRise = 0.0; sun = lerp(0.4, 0.7, rew)
    # wood era
    wood_in = prog(t, S('L03') + 0.5, S('L04') + 1.0)
    material = 1 - wood_in
    worm = prog(t, S('L05') - 0.3, E('L05'))
    tar = prog(t, S('L06'), S('L06') + 1.5)
    worm = max(worm * (1 - 0.3 * tar), 0)  # holes stay (borers still get in)
    # concrete era
    conc = prog(t, S('L07') - 0.2, S('L07') + 1.8)
    if conc > 0:
        material = conc; worm *= 1 - conc; tar *= 1 - conc
    rust = max(prog(t, S('L08') + 0.5, E('L09') - 0.5), 1.0 * (1 - rew))
    # sea rise + king tide
    seaRise = 0.6 * prog(t, S('L10'), E('L10'))
    stormy = max(stormy, 0.62 * prog(t, S('L10'), E('L10')))
    sun = lerp(sun, 0.4, prog(t, S('L10'), E('L10')))
    surf = max(surf, 0.8 * prog(t, S('L10'), S('L11') + 2))
    # final wave
    w = prog(t, S('L11'), S('L12') + 0.8)
    if w > 0:
        waveH = 7 * w; waveX = lerp(430, 322, w)
    hit = prog(t, S('L12') + 0.6, TOTAL - 0.8)
    if hit > 0:
        brk = 0.3 + 0.3 * hit; plume = max(plume, (0.75 + 0.25 * math.sin(t * 1.3)) * ss(hit * 2))
        waveX = lerp(330, 322, hit); seaRise = lerp(seaRise, 0.0, hit)
    u.update(waveH=waveH, waveX=waveX, breakAmt=brk, plume=plume, stormy=stormy, surf=surf, material=material,
             worm=worm, tar=tar, rust=rust, seaRise=seaRise, sunAng=sun)
    return u

# ---------------- overlays
W0, H0 = 1080, 1920
CAPS = {
 'L01': [('Pacifica Pier, ', WH), ('25 Nov', Y)],
 'L02': [('The wave was the ', WH), ('last push', Y)],
 'L03': [('Every fix = a ', WH), ('new problem', Y)],
 'L04': [('Piers were ', WH), ('wood', Y)],
 'L05': [('A clam ', WH), ('drills', Y), (' the wood', WH)],
 'L06': [('Fix: ', WH), ('poison tar', Y)],
 'L07': [('Fix: ', WH), ('concrete', Y), (' + steel', WH)],
 'L08': [('Salt in, steel ', WH), ('rusts', Y)],
 'L09': [('Rust ', WH), ('swells', Y), (', concrete cracks', WH)],
 'L10': [('Sea ', WH), ('+10 in', Y), (' since 1900', WH)],
 'L11': [('2× taller = ', WH), ('4× energy', Y)],
 'L12': [('Every fix = a ', WH), ('new problem', Y)],
}
CHAIN = [  # (label, kind, appear-line)
 ('wood', 'fix', 'L04'), ('clam', 'prob', 'L05'), ('tar', 'fix', 'L06'),
 ('concrete', 'fix', 'L07'), ('rust', 'prob', 'L08'), ('sea rise', 'prob', 'L10'), ('waves', 'prob', 'L11')]

def text_line(d, ov, parts, cx, y, size, alpha=1.0, band=True):
    f = font(FX, size)
    tw = sum(d.textlength(t, font=f) for t, c in parts)
    x = cx - tw / 2
    if band:
        od = ImageDraw.Draw(ov)
        od.rounded_rectangle([x - 28, y - 14, x + tw + 28, y + size + 24], 26, fill=(4, 10, 18, int(165 * alpha)))
    for t, c in parts:
        d.text((x + 3, y + 3), t, font=f, fill=(0, 0, 0, int(150 * alpha)))
        d.text((x, y), t, font=f, fill=c + (int(255 * alpha),))
        x += d.textlength(t, font=f)

def wood_disc(p, tarp, R=200):
    im = Image.new('RGBA', (2 * R, 2 * R), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    rng = np.random.default_rng(3)
    d.ellipse([0, 0, 2 * R, 2 * R], fill=(150, 104, 62, 255))
    for r in range(R, 8, -14):
        d.ellipse([R - r, R - r, R + r, R + r], outline=(118, 80, 46, 255), width=3)
    if tarp > 0:
        th = int(R * 0.12 * tarp)
        d.ellipse([0, 0, 2 * R, 2 * R], outline=(20, 16, 12, 255), width=th)
    # tunnels (shipworm burrows) growing inward
    for k in range(9):
        a0 = rng.uniform(0, 2 * math.pi); curl = rng.uniform(-1.2, 1.2); L0 = rng.uniform(0.45, 0.85)
        n = int(40 * min(1, p * 1.2)); pts = []
        for j in range(n):
            s = j / 40 * L0
            a = a0 + curl * s
            r = R * (0.97 - s)
            pts.append((R + r * math.cos(a), R + r * math.sin(a)))
        if len(pts) > 1:
            d.line(pts, fill=(238, 228, 210, 255), width=11, joint='curve')
            hx, hy = pts[-1]; d.ellipse([hx - 9, hy - 9, hx + 9, hy + 9], fill=(250, 250, 245, 255), outline=(90, 70, 50, 255), width=2)
    m = Image.new('L', (2 * R, 2 * R), 0); ImageDraw.Draw(m).ellipse([0, 0, 2 * R, 2 * R], fill=255)
    im.putalpha(Image.fromarray(np.minimum(np.array(im.split()[3]), np.array(m))))
    return im

def conc_disc(p_salt, p_rust, R=200):
    im = Image.new('RGBA', (2 * R, 2 * R), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse([0, 0, 2 * R, 2 * R], fill=(168, 168, 162, 255))
    rng = np.random.default_rng(7)
    for _ in range(140):
        x, y = rng.uniform(0, 2 * R, 2)
        if (x - R) ** 2 + (y - R) ** 2 < (R - 6) ** 2:
            s = rng.uniform(2, 6); d.ellipse([x - s, y - s, x + s, y + s], fill=(140, 140, 134, 255))
    # salt dots moving in
    for k in range(70):
        a = rng.uniform(0, 2 * math.pi); r0 = R * 1.05; r = lerp(r0, R * rng.uniform(0.55, 0.8), p_salt)
        if p_salt > 0.02:
            x, y = R + r * math.cos(a), R + r * math.sin(a)
            d.ellipse([x - 5, y - 5, x + 5, y + 5], fill=(80, 190, 255, 230))
    for k in range(8):
        a = k / 8 * 2 * math.pi + 0.2; x, y = R + 0.7 * R * math.cos(a), R + 0.7 * R * math.sin(a)
        rr = 16 * (1 + 0.8 * p_rust)
        if p_rust > 0.45:  # cracks
            cl = (p_rust - 0.45) / 0.55
            px, py = x, y; ang = a
            for s in range(6):
                ang += rng.uniform(-0.5, 0.5); ln = 0.33 * R * cl / 6 * 1.4
                nx, ny = px + ln * math.cos(ang), py + ln * math.sin(ang)
                d.line([px, py, nx, ny], fill=(30, 30, 30, 255), width=4); px, py = nx, ny
        d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=(int(lerp(70, 170, p_rust)), int(lerp(74, 70, p_rust)), int(lerp(80, 30, p_rust)), 255))
        d.ellipse([x - 14, y - 14, x + 14, y + 14], outline=(40, 44, 50, 255), width=3)
    m = Image.new('L', (2 * R, 2 * R), 0); ImageDraw.Draw(m).ellipse([0, 0, 2 * R, 2 * R], fill=255)
    im.putalpha(Image.fromarray(np.minimum(np.array(im.split()[3]), np.array(m))))
    return im

MSL = [(int(a), float(b)) for a, b in (x.split(':') for x in open('data/sf_msl_annual.txt').read().split())]
def noaa_panel(p, w=820, h=470):
    im = Image.new('RGBA', (w, h), (6, 14, 24, 248)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], 30, outline=CY + (255,), width=4)
    d.text((30, 22), 'NOAA tide gauge · San Francisco', font=font(FB, 30), fill=WH)
    x0, x1, y0, y1 = 60, w - 40, h - 70, 215
    ys = [v for _, v in MSL]; lo, hi = -0.9, 0.6
    def P(yr, v): return (x0 + (yr - 1897) / (2026 - 1897) * (x1 - x0), y0 - (v - lo) / (hi - lo) * (y0 - y1))
    d.line([x0, y0, x1, y0], fill=(120, 140, 160, 255), width=2)
    d.text((x0 + 480, 70), 'yearly mean sea level', font=font(FB, 24), fill=(170, 190, 210, 255))
    for yr in (1900, 1950, 2000):
        X, _ = P(yr, lo); d.text((X - 30, y0 + 10), str(yr), font=font(FB, 24), fill=(170, 190, 210, 255))
    n = max(2, int(len(MSL) * p))
    pts = [P(a, b) for a, b in MSL[:n]]
    d.line(pts, fill=CY + (255,), width=4, joint='curve')
    k, b0 = np.polyfit([a for a, _ in MSL], ys, 1)
    if p > 0.6:
        q = (p - 0.6) / 0.4; ye = lerp(1897, 2026, q)
        d.line([P(1897, k * 1897 + b0), P(ye, k * ye + b0)], fill=Y + (255,), width=6)
    if p > 0.85:
        d.text((x0 + 10, 96), '+10 in since 1900  (2.0 mm/yr)', font=font(FX, 34), fill=Y)
    return im

def energy_panel(p, w=820, h=470):
    im = Image.new('RGBA', (w, h), (6, 14, 24, 248)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], 30, outline=CY + (255,), width=4)
    d.text((30, 22), 'Wave energy grows with height²', font=font(FB, 30), fill=WH)
    B = 70; base = h - 60
    # small wave: 1 block
    def wave(cx, hgt):
        pts = [(cx - 170 + i * 4, base - hgt * math.exp(-((i * 4 - 170) / 70) ** 2)) for i in range(86)]
        d.line(pts, fill=CY + (255,), width=6)
    wave(210, B); d.rectangle([210 - B // 2, base - B, 210 + B // 2, base], outline=Y + (255,), width=5, fill=(255, 214, 0, 70))
    d.text((180, 80), '1×', font=font(FX, 44), fill=WH)
    if p > 0.25:
        q = ss((p - 0.25) / 0.5)
        wave(580, 2 * B * q)
        nb = int(1 + 3 * q + 0.001)
        cells = [(0, 0), (1, 0), (0, 1), (1, 1)][:nb]
        for cx, cy in cells:
            x = 580 - B + cx * B; y = base - B - cy * B
            d.rectangle([x, y, x + B, y + B], outline=Y + (255,), width=5, fill=(255, 214, 0, 70))
        d.text((440, 80), '2× taller', font=font(FX, 40), fill=WH)
        if q > 0.9: d.text((660, 80), '= 4×', font=font(FX, 44), fill=Y)
    return im

def disc_with_rim(img, label):
    R = img.width // 2
    PADX = 230; out = Image.new('RGBA', (img.width + 40 + 2 * PADX, img.height + 110), (0, 0, 0, 0)); d = ImageDraw.Draw(out)
    d.ellipse([PADX + 4, 4, PADX + img.width + 36, img.height + 36], fill=(4, 10, 18, 190))
    out.alpha_composite(img, (PADX + 20, 20))
    d.ellipse([PADX + 14, 14, PADX + img.width + 26, img.height + 26], outline=CY + (255,), width=6)
    f = font(FB, 38); tw = d.textlength(label, font=f)
    d.rounded_rectangle([(out.width - tw) / 2 - 20, img.height + 46, (out.width + tw) / 2 + 20, img.height + 106], 22, fill=(4, 10, 18, 215))
    d.text(((out.width - tw) / 2, img.height + 54), label, font=f, fill=WH)
    return out

def overlay(t, W=W0, H=H0):
    ov = Image.new('RGBA', (W0, H0), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    # series tag
    d.rounded_rectangle([780, 70, 1040, 120], 22, fill=(4, 10, 18, 170)); d.text((800, 76), 'FIX CHAIN #4', font=font(FB, 30), fill=CY)
    # frame-0 hook title (0 - L02 start) and end title
    a0 = 1 - prog(t, S('L02') - 0.4, S('L02'))
    a0 = max(a0, prog(t, TOTAL - 0.9, TOTAL - 0.3))
    if a0 > 0: text_line(d, ov, [('This pier ', WH), ('fell.', Y), (' Why?', WH)], 540, 250, 80, a0)
    # chain HUD (small, top)
    shown = [c for c in CHAIN if t >= S(c[2])][-4:]
    if shown and t < S('L12') + 0.5:
        f = font(FB, 32); x = 60; y = 150
        widths = [d.textlength(c[0], font=f) + 72 for c in shown]
        tot = sum(widths) + 14 * (len(shown) - 1); sc = min(1.0, 960 / tot)
        f = font(FB, int(26 * sc)); x = (W0 - tot * sc) / 2
        for (lab, kind, ln), w in zip(shown, widths):
            w *= sc; col = GRN if kind == 'fix' else RED
            al = prog(t, S(ln), S(ln) + 0.4)
            d.rounded_rectangle([x, y, x + w, y + 54 * sc], 22, fill=(4, 10, 18, int(190 * al)), outline=col + (int(255 * al),), width=3)
            gf = font('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', int(30 * sc)); d.text((x + 12 * sc, y + 8 * sc), '✓' if kind == 'fix' else '!', font=gf, fill=col + (int(255 * al),)); d.text((x + 46 * sc, y + 6 * sc), lab, font=f, fill=col + (int(255 * al),))
            x += w + 14 * sc
    # captions
    for ln in TL['lines']:
        if ln['start'] - 0.05 <= t <= ln['end'] + 0.25:
            al = min(prog(t, ln['start'] - 0.05, ln['start'] + 0.15), 1 - prog(t, ln['end'], ln['end'] + 0.25))
            text_line(d, ov, CAPS[ln['id']], 540, 1440, 64, al)
    # insets
    def place(img, alpha, cx=540, cy=640):
        if alpha <= 0: return
        if alpha < 1:
            a = np.array(img); a[..., 3] = (a[..., 3] * alpha).astype(np.uint8); img = Image.fromarray(a)
        ov.alpha_composite(img, (int(cx - img.width / 2), int(cy - img.height / 2)))
    a = min(prog(t, S('L05') + 0.3, S('L05') + 0.8), 1 - prog(t, E('L06') - 0.2, E('L06') + 0.3))
    if a > 0:
        p = prog(t, S('L05') + 0.3, E('L05')); tp = prog(t, S('L06'), S('L06') + 1.2)
        lab = 'Shipworm tunnels (it\'s a clam)' if tp < 0.5 else 'Tar soaks in only ~2 inches'
        place(disc_with_rim(wood_disc(p if tp < 0.5 else 1.0, tp), lab), a, 540, 620)
    a = min(prog(t, S('L08') + 0.2, S('L08') + 0.7), 1 - prog(t, E('L09') - 0.2, E('L09') + 0.3))
    if a > 0:
        ps = prog(t, S('L08') + 0.2, S('L08') + 2.6); pr = prog(t, S('L08') + 2.4, E('L09') - 1.0)
        lab = 'Inside a concrete pile' if pr < 0.4 else 'Rust swells, concrete cracks'
        place(disc_with_rim(conc_disc(ps, pr), lab), a, 540, 620)
    a = min(prog(t, S('L10') - 0.1, S('L10') + 0.4), 1 - prog(t, E('L10') + 0.2, E('L10') + 0.6))
    if a > 0:
        p = prog(t, S('L10'), E('L10') - 0.3); pn = noaa_panel(p)
        if t > S('L10') + 2.2:
            dd = ImageDraw.Draw(pn); dd.text((70, 146), 'Nov record (prelim.) 8.23 ft · 24 Nov', font=font(FB, 28), fill=(255, 150, 120, 255))
        place(pn, a, 540, 560)
    a = min(prog(t, S('L11') + 1.2, S('L11') + 1.6), 1 - prog(t, E('L11') + 0.1, E('L11') + 0.5))
    if a > 0:
        place(energy_panel(prog(t, S('L11') + 1.4, E('L11') - 0.4)), a, 540, 560)
    # cyan ring on the breaking end at frame 0 + end
    ra = max(1 - prog(t, 1.8, 2.6), prog(t, TOTAL - 1.6, TOTAL - 1.0))
    if ra > 0:
        od = ImageDraw.Draw(ov); c = (670, 1010); r = 140
        od.ellipse([c[0] - r, c[1] - r, c[0] + r, c[1] + r], outline=CY + (int(230 * ra),), width=7)
    return ov

def frame(t, W=W0, H=H0, ss_=1):
    im = gl.render(uniforms(t), W, H, ss=ss_).convert('RGBA')
    ov = overlay(t)
    if (W, H) != (W0, H0): ov = ov.resize((W, H), Image.LANCZOS)
    im.alpha_composite(ov)
    return im.convert('RGB')

if __name__ == '__main__':
    if '--sheet' in sys.argv:
        ts = [0.0, 0.5, 2.0, 6.0, 10.5, 14.0, 18.5, 24.0, 29.5, 34.5, 40.0, 44.5, 50.5, 55.0, TOTAL - 0.05]
        ims = [frame(t, 540, 960) for t in ts]
        sh = Image.new('RGB', (5 * 280, 3 * 500), 'black')
        for i, im in enumerate(ims): sh.paste(im.resize((270, 480)), ((i % 5) * 280, (i // 5) * 500))
        sh.save('sheet.png'); [im.save(f'chk_{t:.1f}.png') for t, im in zip(ts, ims)]
        sys.exit()
    W, H, fps, out = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    t0 = float(sys.argv[5]) if len(sys.argv) > 5 else 0.0
    t1 = float(sys.argv[6]) if len(sys.argv) > 6 else TOTAL
    n0, n1 = int(round(t0 * fps)), int(round(t1 * fps))
    p = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(fps),
                          '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '17', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    import time; st = time.time()
    for i in range(n0, n1):
        p.stdin.write(frame(i / fps, W, H).tobytes())
        if i % 60 == 0: print(i, round(time.time() - st, 1), flush=True)
    p.stdin.close(); p.wait(); print('done', out)
