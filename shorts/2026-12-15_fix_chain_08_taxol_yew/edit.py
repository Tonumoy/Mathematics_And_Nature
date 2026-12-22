"""FC8 v2: photoreal shots (one per spoken line) + our own data layers. python3 edit.py a b | ffmpeg ... ; --png t,t"""
import sys, math, numpy as np
from PIL import Image, ImageDraw, ImageFilter
import comp, tl
comp.SHOW_A1=False
from comp import F, W, H, FPS, rich, band, pill, icon, Y, WH, CY, RED, GRN, AMB, fade
from tl import KW as k, TOTAL, pr
# shot list: (image, start, end, zoom0, zoom1, (cx0,cy0)->(cx1,cy1) focus in 0..1)
S = [
 ('I01', 0.0,              k['y1962']-0.15, 1.00, 1.14, (0.50,0.55),(0.52,0.62)),
 ('I02', k['y1962']-0.15,  10.55,           1.04, 1.16, (0.50,0.45),(0.45,0.40)),
 ('I03', 10.55,            13.10,           1.00, 1.18, (0.50,0.50),(0.50,0.50)),
 ('I04', 13.10,            k['patient']-0.15,1.10,1.00, (0.50,0.55),(0.50,0.55)),
 ('I05', k['patient']-0.15,k['peel']-0.15,  1.00, 1.10, (0.30,0.55),(0.70,0.55)),
 ('I06', k['peel']-0.15,   k['fix1']-0.1,   1.18, 1.02, (0.50,0.62),(0.50,0.55)),
 ('I07', k['fix1']-0.1,    k['chemists']-0.1,1.00,1.14, (0.50,0.50),(0.55,0.42)),
 ('I08', k['chemists']-0.1,k['prob2']-0.1,  1.02, 1.12, (0.50,0.55),(0.50,0.50)),
 ('I09', k['prob2']-0.1,   k['now']-0.1,    1.00, 1.16, (0.50,0.50),(0.50,0.48)),
 ('I10', k['now']-0.1,     k['moved']-0.1,  1.12, 1.00, (0.45,0.55),(0.50,0.50)),
 ('I11', k['moved']-0.1,   k['leaves']-0.1, 1.00, 1.16, (0.50,0.55),(0.52,0.52)),
 ('I12', k['leaves']-0.1,  k['yes']-0.1,    1.14, 1.00, (0.50,0.50),(0.50,0.55)),
 ('I13', k['yes']-0.1,     k['lab']-0.1,    1.00, 1.12, (0.50,0.55),(0.50,0.50)),
 ('I14', k['lab']-0.1,     k['from']-0.1,   1.00, 1.10, (0.45,0.45),(0.45,0.42)),
 ('I06', k['from']-0.1,    k['growing']-0.15,1.05,1.10, (0.50,0.58),(0.50,0.58)),
 ('I13', k['growing']-0.15,k['send']-0.1,   1.06, 1.12, (0.50,0.52),(0.50,0.50)),
 ('I01', k['send']-0.1,    TOTAL+0.1,       1.14, 1.00, (0.52,0.62),(0.50,0.55)),
]
XF = 0.22  # crossfade seconds
_img = {}
def img(n):
    if n not in _img: _img[n] = Image.open(f'img/{n}.jpg').convert('RGB')
    return _img[n]
def shot_frame(i, t):
    n, a, b, z0, z1, c0, c1 = S[i]
    u = tl.ss(min(max((t - a) / (b - a), 0), 1)) * 0.85 + 0.15 * min(max((t - a) / (b - a), 0), 1)
    z = z0 + (z1 - z0) * u
    cx = c0[0] + (c1[0] - c0[0]) * u; cy = c0[1] + (c1[1] - c0[1]) * u
    src = img(n); sw, sh = src.size
    cw, ch = sw / z, sh / z
    x0 = min(max(cx * sw - cw / 2, 0), sw - cw); y0 = min(max(cy * sh - ch / 2, 0), sh - ch)
    # tiny handheld drift
    x0 += 3 * math.sin(t * 0.9 + i); y0 += 3 * math.cos(t * 0.7 + i)
    x0 = min(max(x0, 0), sw - cw); y0 = min(max(y0, 0), sh - ch)
    return src.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + cw, y0 + ch))
def base(t):
    cur = [i for i, s in enumerate(S) if s[1] <= t < s[2]]
    i = cur[0] if cur else len(S) - 1
    fr = shot_frame(i, t)
    # crossfade into next shot
    if i + 1 < len(S) and t > S[i][2] - XF:
        a = (t - (S[i][2] - XF)) / XF
        fr = Image.blend(fr, shot_frame(i + 1, t), min(max(a, 0), 1) * 0.5)
    if i > 0 and t < S[i][1] + XF:
        a = (t - S[i][1]) / XF
        fr = Image.blend(shot_frame(i - 1, t), fr, 0.5 + 0.5 * min(max(a, 0), 1))
    return fr
_grain = [np.random.default_rng(s).normal(0, 2.2, (H // 2, W // 2)).astype(np.float32) for s in range(8)]
_vig = None
def finish(im, t):
    global _vig
    a = np.asarray(im).astype(np.float32)
    if _vig is None:
        yy, xx = np.mgrid[0:H, 0:W]; d = ((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2
        _vig = (1 - 0.28 * np.clip(d, 0, 1.6) / 1.6)[..., None].astype(np.float32)
    g = _grain[int(t * FPS) % 8]; g = np.kron(g, np.ones((2, 2), np.float32))[..., None]
    a = np.clip(a * _vig + g, 0, 255)
    return Image.fromarray(a.astype(np.uint8)).convert('RGBA')
def taxol_pill(d, t):
    a = 255 * fade(t, k['taxol'] - 0.1, 10.55, 0.2, 0.2)
    if a > 2: pill(d, 540, 760, 'TAXOL (paclitaxel)', Y, a, 40)
def cells_label(d, t):
    a = 255 * fade(t, 10.6, 13.0, 0.2, 0.2)
    if a > 2: pill(d, 540, 760, 'cancer cells dividing (microscope)', CY, a, 32)
def genes_count(d, t):
    a = fade(t, k['recipe'] - 0.4, k['leaves'] + 0.3, 0.3, 0.4)
    if a < 0.01: return
    n = int(min(20, max(0, (t - k['recipe'] + 0.3) / (k['twenty'] - k['recipe'] + 0.3) * 20)))
    band(d, 540, 470, 640, 120, 190 * a)
    rich(d, 540, 470, [("yew genes moved: ", WH), (f"{n}+" if n >= 20 else f"{n}", Y)], 46, 255 * a)
def notree(d, t):
    a = 255 * fade(t, k['notree'] - 0.1, k['yes'] - 0.1, 0.2, 0.2)
    if a > 2:
        band(d, 540, 470, 560, 110, 190 * a / 255); icon(d, 330, 470, 30, 'v', a)
        d.text((560, 470), "no tree cut down", font=F(44), fill=WH + (int(a),), anchor='mm')
def frame(t):
    im = finish(base(t), t)
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    comp.tag(d); comp.hud(d, t); taxol_pill(d, t)
    comp.math_card(d, t); comp.steps(d, t); comp.still_open(d, t); genes_count(d, t); notree(d, t)
    comp.hook(d, t)
    im.alpha_composite(lay)
    comp.mol_panel(im, ImageDraw.Draw(im), t)
    cl = Image.new('RGBA', (W, H), (0, 0, 0, 0)); comp.captions(ImageDraw.Draw(cl), t); im.alpha_composite(cl)
    return im.convert('RGB')
if __name__ == '__main__':
    if sys.argv[1] == '--png':
        for ts in sys.argv[2].split(','):
            frame(float(ts)).save(f'e_{float(ts):05.1f}.png')
    else:
        a, b = int(sys.argv[1]), int(sys.argv[2]); out = sys.stdout.buffer
        for f in range(a, b): out.write(frame(f / FPS).tobytes())
