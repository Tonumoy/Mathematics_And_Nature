"""Drawing helpers for FC#5: star fields, lit spheres, glow, HUD text (own render)."""
import numpy as np, cv2, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H = 1080, 1920
FD = '/usr/share/fonts/truetype/google-fonts/'
def F(n, s): return ImageFont.truetype(FD + n, s)
CY = (80, 230, 255); YEL = (255, 214, 64); WH = (240, 244, 255); RED = (255, 84, 84); GRN = (90, 235, 140); AMB = (255, 170, 60)

def ease(x):
    x = min(1, max(0, x)); return x * x * (3 - 2 * x)
def lerp(a, b, x): return a + (b - a) * x
def seg(t, a, b): return ease((t - a) / max(1e-6, b - a))

# ---------- star fields ----------
_r = np.random.default_rng(5)
SF_N = 4200
SF_X = _r.uniform(-0.1, 1.1, SF_N); SF_Y = _r.uniform(-0.1, 1.1, SF_N)
SF_B = np.clip(_r.pareto(2.6, SF_N) * 0.22 + 0.06, 0, 1.4)
SF_C = np.stack([np.ones(SF_N), 0.9 + 0.1 * _r.random(SF_N), 0.8 + 0.2 * _r.random(SF_N)], 1)
SF_C[_r.random(SF_N) < 0.25] = [0.75, 0.85, 1.0]
SF_D = _r.uniform(0.2, 1.0, SF_N)  # depth factor for parallax

def starfield(shift=(0, 0), depth_par=0.0, scale=1.0, twinkle=0.0, t=0.0, bright=1.0, sharp=1.0, size=(W, H)):
    w, h = size
    a = np.zeros((h, w, 3), np.float32)
    x = (SF_X * w + shift[0] + depth_par * (1 - SF_D) * 0) .astype(np.int32)
    y = (SF_Y * h + shift[1]).astype(np.int32)
    b = SF_B * bright
    if twinkle > 0:
        b = b * (1 + twinkle * np.sin(t * 23 + SF_X * 91) * np.sin(t * 17 + SF_Y * 57))
    ok = (x >= 0) & (x < w) & (y >= 0) & (y < h)
    np.add.at(a, (y[ok], x[ok]), (b[ok, None] * SF_C[ok]))
    a = cv2.GaussianBlur(a, (0, 0), 0.7 / sharp + 0.01) * 3.0 + _fb(a, 3.5) * 2.0
    return a

_NEB = {}
def nebula(t=0, seed=2, tint=(0.25, 0.35, 0.7), amt=0.35, size=(W, H)):
    key = (seed, tint, amt, size)
    if key in _NEB: return _NEB[key]
    _NEB[key] = _nebula(seed, tint, amt, size); return _NEB[key]
def _nebula(seed, tint, amt, size):
    w, h = size
    r = np.random.default_rng(seed)
    n = r.random((h // 64 + 2, w // 64 + 2)).astype(np.float32)
    n = cv2.resize(n, (w, h), interpolation=cv2.INTER_CUBIC)
    n2 = cv2.resize(r.random((h // 16 + 2, w // 16 + 2)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC)
    v = np.clip(n * 0.7 + n2 * 0.3 - 0.35, 0, 1) ** 2 * amt
    return v[..., None] * np.array(tint, np.float32)[None, None]

def _fb(a, r):
    if r < 4: return cv2.GaussianBlur(a, (0, 0), r)
    k = max(1, int(r // 3)); h, w = a.shape[:2]
    s = cv2.resize(a, (max(1, w // k), max(1, h // k)), interpolation=cv2.INTER_AREA)
    return cv2.resize(cv2.GaussianBlur(s, (0, 0), r / k), (w, h), interpolation=cv2.INTER_LINEAR)
def glow(img, k=(0.45, 0.3, 0.2), r=(6, 22, 70)):
    g = sum(kk * _fb(img, rr) for kk, rr in zip(k, r))
    return img + g

def tonemap(a, e=1.0):
    return np.clip(1 - np.exp(-a * e * 1.4), 0, 1)

def to8(a): return (np.clip(a, 0, 1) * 255).astype(np.uint8)

# ---------- lit spheres ----------
def _noise_tex(seed, sz=512, octaves=5):
    r = np.random.default_rng(seed); out = np.zeros((sz, sz * 2), np.float32); amp = 1
    for o in range(octaves):
        n = r.random((4 * 2 ** o, 8 * 2 ** o)).astype(np.float32)
        out += cv2.resize(n, (sz * 2, sz), interpolation=cv2.INTER_CUBIC) * amp; amp *= 0.5
    out -= out.min(); out /= out.max(); return out
_TEX = {}
def tex(kind):
    if kind not in _TEX:
        if kind == 'earth':
            n = _noise_tex(4)
            land = (n > 0.56).astype(np.float32)
            c = np.zeros(n.shape + (3,), np.float32)
            c[:] = [0.05, 0.16, 0.42]
            c = c * (1 - land[..., None]) + land[..., None] * (np.array([0.22, 0.42, 0.16]) * (0.7 + 0.6 * n[..., None]))
            cl = _noise_tex(9); cl = np.clip((cl - 0.5) * 3, 0, 1)
            c = c * (1 - cl[..., None] * 0.85) + cl[..., None] * 0.95
            _TEX[kind] = c
        elif kind == 'moon':
            n = _noise_tex(12, octaves=6)
            c = (0.45 + 0.35 * n)[..., None] * np.array([1, 0.98, 0.94])
            r = np.random.default_rng(3)
            for _ in range(70):
                cx, cy, rr = r.integers(0, 1024), r.integers(0, 512), r.integers(3, 26)
                cv2.circle(c, (int(cx), int(cy)), int(rr), (0.40, 0.39, 0.38), -1)
                cv2.circle(c, (int(cx) - 1, int(cy) - 1), int(rr), (0.62, 0.6, 0.58), 1)
            c = cv2.GaussianBlur(c.astype(np.float32), (0, 0), 2.0)
            mare = _noise_tex(21, octaves=3); c *= (1 - 0.35 * (mare > 0.6))[..., None]
            _TEX[kind] = c
        elif kind == 'sun':
            n = _noise_tex(7, octaves=6)
            _TEX[kind] = (0.85 + 0.3 * n)[..., None] * np.array([1.0, 0.72, 0.32])
        T = _TEX[kind].astype(np.float32); tw = T.shape[1]
        m = np.abs(np.sin(np.pi * np.arange(tw) / tw)).astype(np.float32)[None, :, None]
        _TEX[kind] = T * m + np.roll(T, tw // 2, axis=1) * (1 - m)
    return _TEX[kind]

def sphere(canvas, cx, cy, R, kind, light=(-0.6, -0.5, 0.62), rot=0.0, atmo=None, emissive=False):
    """draw lit textured sphere onto float canvas (in place)."""
    R = max(2, int(R)); x0, x1 = int(cx - R), int(cx + R); y0, y1 = int(cy - R), int(cy + R)
    hh, ww = canvas.shape[:2]
    xs = np.arange(max(0, x0), min(ww, x1)); ys = np.arange(max(0, y0), min(hh, y1))
    if len(xs) == 0 or len(ys) == 0: return
    X, Y = np.meshgrid((xs - cx) / R, (ys - cy) / R)
    r2 = X ** 2 + Y ** 2; m = r2 < 1
    Z = np.sqrt(np.clip(1 - r2, 0, 1))
    lon = (np.arctan2(X, Z) + rot) % (2 * np.pi); lat = np.arcsin(np.clip(-Y, -1, 1))
    T = tex(kind); th, tw = T.shape[:2]
    u = (lon / (2 * np.pi) * tw).astype(int) % tw; v = ((0.5 - lat / np.pi) * th).astype(int).clip(0, th - 1)
    c = T[v, u]
    L = np.array(light, float); L /= np.linalg.norm(L)
    if emissive:
        shade = (0.75 + 0.45 * Z ** 0.5)[..., None]
    else:
        d = np.clip(X * L[0] + Y * L[1] + Z * L[2], 0, 1)
        shade = (0.03 + 1.1 * d ** 0.9)[..., None]
    col = c * shade
    a = np.clip((1 - r2) * R * 0.8, 0, 1)[..., None] * m[..., None]
    sub = canvas[ys[0]:ys[-1] + 1, xs[0]:xs[-1] + 1]
    sub[:] = sub * (1 - a) + col * a
    if atmo is not None:
        rr = np.sqrt(r2)
        ring = np.exp(-((rr - 1.0) / 0.035) ** 2) * (0.25 + 0.75 * np.clip(-(X * L[0] + Y * L[1]) * -1 + 0.4, 0, 1))
        sub += ring[..., None] * np.array(atmo, np.float32)

def add_glow_point(canvas, x, y, rad, col, amp=1.0):
    hh, ww = canvas.shape[:2]
    R = int(rad * 4)
    x0, x1, y0, y1 = max(0, int(x - R)), min(ww, int(x + R)), max(0, int(y - R)), min(hh, int(y + R))
    if x0 >= x1 or y0 >= y1: return
    X, Y = np.meshgrid(np.arange(x0, x1) - x, np.arange(y0, y1) - y)
    d2 = (X ** 2 + Y ** 2) / (rad ** 2)
    g = (np.exp(-d2 * 4) * 1.5 + np.exp(-d2 * 0.6) * 0.35 + 0.08 / (1 + d2 * 2)) * amp
    canvas[y0:y1, x0:x1] += g[..., None] * np.array(col, np.float32)

# ---------- HUD (PIL RGBA layer) ----------
def layer(): return Image.new('RGBA', (W, H), (0, 0, 0, 0))

def spaced(d, cx, y, txt, font, fill, sp=6):
    w = sum(d.textlength(c, font=font) + sp for c in txt) - sp; x = cx - w / 2
    for c in txt:
        d.text((x, y), c, font=font, fill=fill); x += d.textlength(c, font=font) + sp

def shadow_text(img, xy, txt, font, fill, anchor='mm', blur=10, alpha=1.0, stroke=0):
    if alpha <= 0.01: return
    g = layer(); ImageDraw.Draw(g).text(xy, txt, font=font, fill=(0, 0, 0, int(210 * alpha)), anchor=anchor, stroke_width=stroke + 4, stroke_fill=(0, 0, 0, int(160 * alpha)))
    img.alpha_composite(g.filter(ImageFilter.GaussianBlur(blur)))
    t = layer(); ImageDraw.Draw(t).text(xy, txt, font=font, fill=fill[:3] + (int(255 * alpha),), anchor=anchor); img.alpha_composite(t)

def pill(img, x, y, txt, col, alpha=1.0, size=34, anchor='mm'):
    if alpha <= 0.01: return
    f = F('Poppins-Bold.ttf', size); L = layer(); d = ImageDraw.Draw(L)
    w = d.textlength(txt, font=f); h = size * 1.5
    if anchor == 'mm': x0 = x - w / 2 - 22
    else: x0 = x
    d.rounded_rectangle((x0, y - h / 2, x0 + w + 44, y + h / 2), int(h / 2), fill=(10, 12, 20, int(190 * alpha)), outline=col + (int(255 * alpha),), width=3)
    d.text((x0 + 22 + w / 2, y), txt, font=f, fill=col + (int(255 * alpha),), anchor='mm')
    img.alpha_composite(L)

def tag(img):
    L = layer(); d = ImageDraw.Draw(L); f = F('Poppins-Bold.ttf', 30); t = 'FIX CHAIN #5'
    w = d.textlength(t, font=f); d.rounded_rectangle((930 - w - 24, 160, 930, 206), 12, fill=(0, 0, 0, 140)); d.text((930 - w - 12, 166), t, font=f, fill=(255, 255, 255, 230))
    img.alpha_composite(L)

def caption(img, words, yellow=(), alpha=1.0, y=1440, size=58):
    """key-word caption on a dark band; words list, yellow = set of words to colour."""
    if alpha <= 0.01 or not words: return
    f = F('Poppins-Bold.ttf', size); L = layer(); d = ImageDraw.Draw(L)
    txt = ' '.join(words); w = d.textlength(txt, font=f)
    d.rounded_rectangle((540 - w / 2 - 30, y - size * 0.85, 540 + w / 2 + 30, y + size * 0.85), 22, fill=(0, 0, 0, int(150 * alpha)))
    x = 540 - w / 2
    for i, wd in enumerate(words):
        c = YEL if wd.strip('.,?!:') in yellow or wd in yellow else WH
        d.text((x, y), wd, font=f, fill=c + (int(255 * alpha),), anchor='lm'); x += d.textlength(wd + ' ', font=f)
    img.alpha_composite(L)

def ring(d, c, r, col=CY, w=5, a=255):
    d.ellipse((c[0] - r, c[1] - r, c[0] + r, c[1] + r), outline=col + (a,), width=w)
