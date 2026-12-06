"""Procedural 3D Milky Way model (own render): clumpy log-spiral arms, bar, bulge,
dust clouds as absorbers (exp(-tau)), additive star splats, multi-radius bloom."""
import numpy as np
from PIL import Image, ImageFilter

rng = np.random.default_rng(11)
PITCH = np.deg2rad(19.0)

def arm_angle(r, arm):
    return np.log(r) / np.tan(PITCH) + arm * np.pi / 2

def make_galaxy(n=2_400_000):
    narm = int(n * 0.55); ndisk = int(n * 0.30); nb = n - narm - ndisk
    # arm stars concentrated in clumps
    nclump = 9000
    rc = rng.gamma(2.3, 2.4, nclump) + 1.2
    ac = rng.integers(0, 4, nclump)
    thc = arm_angle(rc, ac) + rng.normal(0, 0.20, nclump) + 0.25*np.sin(rc*1.7+ac)
    cx, cy = rc * np.cos(thc), rc * np.sin(thc)
    pick = rng.integers(0, nclump, narm)
    sz = 0.05 + 0.25 * rng.random(nclump)
    xa = cx[pick] + rng.normal(0, 1, narm) * sz[pick]
    ya = cy[pick] + rng.normal(0, 1, narm) * sz[pick]
    za = rng.normal(0, 0.10, narm)
    rd = rng.gamma(2.0, 2.9, ndisk); td = rng.uniform(0, 2 * np.pi, ndisk)
    # disk weakly follows arms
    td = td + 0.25 * np.sin(2 * (td - np.log(rd + 0.1) / np.tan(PITCH)))
    xd = rd * np.cos(td); yd = rd * np.sin(td); zd = rng.normal(0, 0.22, ndisk)
    xb = rng.normal(0, 1.5, nb); yb = rng.normal(0, 0.55, nb); zb = rng.normal(0, 0.5, nb)
    g = np.deg2rad(27); xb, yb = xb * np.cos(g) - yb * np.sin(g), xb * np.sin(g) + yb * np.cos(g)
    P = np.stack([np.concatenate([xa, xd, xb]), np.concatenate([ya, yd, yb]), np.concatenate([za, zd, zb])], 1)
    kind = np.concatenate([np.zeros(narm), np.ones(ndisk), 2 * np.ones(nb)])
    col = np.zeros((n, 3))
    col[kind == 0] = [0.60, 0.76, 1.00]
    col[kind == 1] = [1.00, 0.90, 0.78]
    col[kind == 2] = [1.00, 0.76, 0.46]
    pink = (kind == 0) & (rng.random(n) < 0.02)
    col[pink] = [1.0, 0.32, 0.52]
    lum = rng.pareto(2.2, n) + 0.5
    lum[pink] *= 2.5
    # dust clouds: along arms, slightly inside (trailing inner edge), thin layer
    nd = 600_000
    rdust = rng.gamma(2.4, 2.3, nd) + 1.0
    adust = rng.integers(0, 4, nd)
    thd = arm_angle(rdust, adust) - 0.22 + rng.normal(0, 0.09, nd)
    D = np.stack([rdust * np.cos(thd), rdust * np.sin(thd), rng.normal(0, 0.06, nd)], 1)
    D = np.concatenate([D, np.stack([rng.normal(0, 3, 150000), rng.normal(0, 3, 150000), rng.normal(0, 0.05, 150000)], 1)])
    return P, col, lum, D

def project(X, cam, look, up, W, H, fov):
    f = np.asarray(look, float) - cam; f /= np.linalg.norm(f)
    r = np.cross(f, up); r /= np.linalg.norm(r); u = np.cross(r, f)
    d = X - cam; zc = d @ f
    fp = (H / 2) / np.tan(np.deg2rad(fov) / 2)
    with np.errstate(divide='ignore', invalid='ignore'):
        px = d @ r / zc * fp + W / 2; py = -(d @ u) / zc * fp + H / 2
    return px, py, zc

def splat(px, py, w, W, H, ch=None):
    ok = (px >= 0) & (px < W) & (py >= 0) & (py < H) & np.isfinite(px)
    idx = py[ok].astype(np.int64) * W + px[ok].astype(np.int64)
    if ch is None:
        return np.bincount(idx, weights=w[ok], minlength=W * H).reshape(H, W)
    return np.stack([np.bincount(idx, weights=w[ok] * ch[ok, c], minlength=W * H).reshape(H, W) for c in range(3)], -1)

def blur(a, r):
    if a.ndim == 2:
        m = a.max() + 1e-9
        return np.asarray(Image.fromarray((a / m * 65535).astype(np.uint16).astype(np.float32)).filter(ImageFilter.GaussianBlur(r)), np.float32) / 65535 * m
    return np.stack([blur(a[..., c], r) for c in range(3)], -1)

def gblur(a, r):
    from scipy.ndimage import gaussian_filter
    if a.ndim == 3:
        return np.stack([gaussian_filter(a[..., c], r) for c in range(3)], -1)
    return gaussian_filter(a, r)

def render(G, cam, look, up=(0, 0, 1), W=1080, H=1920, fov=55, scale=2, exposure=1.0, dust_k=1.0, reveal=None):
    P, col, lum, D = G
    Ws, Hs = W * scale, H * scale
    cam = np.asarray(cam, float)
    px, py, zc = project(P, cam, look, up, Ws, Hs, fov)
    w = np.where(zc > 0.05, lum / np.maximum(zc, 0.05) ** 0.5, 0)
    if reveal is not None:
        w = w * reveal
    img = splat(px, py, w, Ws, Hs, col)
    # soft body (unresolved stars) + crisp stars
    body = gblur(img, 2.2 * scale)
    img = 0.55 * img + 1.6 * body
    if dust_k > 0:
        dx, dy, dz = project(D, cam, look, up, Ws, Hs, fov)
        # only dust in front of the bulk: weight by depth ordering approximated by full column
        tau = splat(dx, dy, np.where(dz > 0.05, 1.0 / np.maximum(dz, 0.3) ** 0.3, 0), Ws, Hs)
        tau = gblur(tau, 3.0 * scale)
        tau = tau / (np.percentile(tau[tau > 0], 97) + 1e-9) * 1.6 * dust_k
        img = img * np.exp(-tau)[..., None]
    ref = np.percentile(img[img > 0], 99.6) + 1e-9
    img = img / ref * exposure
    glow = 0.5 * gblur(img, 6 * scale) + 0.35 * gblur(img, 25 * scale) + 0.25 * gblur(img, 80 * scale)
    out = img + glow
    out = 1 - np.exp(-out * 1.5)
    out = np.clip(out, 0, 1)
    im = Image.fromarray((out * 255).astype(np.uint8)).resize((W, H), Image.LANCZOS)
    return im

def sky_bg(W=1080, H=1920, n=3000, seed=3):
    r = np.random.default_rng(seed)
    a = np.zeros((H, W, 3), np.float32)
    xs = r.integers(0, W, n); ys = r.integers(0, H, n); b = r.pareto(3, n) * 0.22 + 0.04
    a[ys, xs] = np.clip(b, 0, 1)[:, None] * np.array([0.9, 0.95, 1.0])
    return Image.fromarray((np.clip(gblur(a, 0.5) * 2.2, 0, 1) * 255).astype(np.uint8))

# ---------- fast path for animation ----------
import cv2
def fblur(a, r):
    if r < 1.5: return cv2.GaussianBlur(a, (0, 0), r)
    k = max(1, int(r // 3))
    h, w = a.shape[:2]
    s = cv2.resize(a, (max(1, w // k), max(1, h // k)), interpolation=cv2.INTER_AREA)
    s = cv2.GaussianBlur(s, (0, 0), r / k)
    return cv2.resize(s, (w, h), interpolation=cv2.INTER_LINEAR)

def render_fast(G, cam, look, up=(0, 0, 1), W=1080, H=1920, fov=55, exposure=1.0, dust_k=1.0, star_w=None, ref=None, ss=1.5):
    P, col, lum, D = G
    Ws, Hs = int(W * ss), int(H * ss)
    cam = np.asarray(cam, float)
    px, py, zc = project(P, cam, look, up, Ws, Hs, fov)
    w = np.where(zc > 0.05, lum / np.maximum(zc, 0.05) ** 0.5, 0)
    if star_w is not None: w = w * star_w
    img = splat(px, py, w, Ws, Hs, col).astype(np.float32)
    body = fblur(img, 2.2 * ss)
    img = 0.55 * img + 1.6 * body
    if dust_k > 0:
        dx, dy, dz = project(D, cam, look, up, Ws, Hs, fov)
        tau = splat(dx, dy, np.where(dz > 0.05, 1.0 / np.maximum(dz, 0.3) ** 0.3, 0), Ws, Hs).astype(np.float32)
        tau = fblur(tau, 3.0 * ss)
        tr = np.percentile(tau[tau > 0], 97) + 1e-9 if ref is None else ref[1]
        img = img * np.exp(-tau / tr * 1.6 * dust_k)[..., None]
    else:
        tr = None
    rr = (np.percentile(img[img > 0], 99.6) + 1e-9) if ref is None else ref[0]
    img = img / rr * exposure
    glow = 0.5 * fblur(img, 6 * ss) + 0.35 * fblur(img, 25 * ss) + 0.25 * fblur(img, 80 * ss)
    out = 1 - np.exp(-(img + glow) * 1.5)
    out = cv2.resize(np.clip(out, 0, 1), (W, H), interpolation=cv2.INTER_AREA)
    return (out * 255).astype(np.uint8), (rr, tr)
