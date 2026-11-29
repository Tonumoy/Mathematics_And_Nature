# FIX CHAIN #3 render kit: globe with SST anomaly, 3D Pacific cross-section, phase spiral
import numpy as np, math, functools
from PIL import Image, ImageDraw
import lib
from lib import *

lib.CHAIN = [("India's monsoon fails", "p"), ("Walker's see-saw", "f"), ("Nobody knows why", "p"),
             ("Bjerknes' loop", "f"), ("1982: nobody saw it", "p"), ("~70 buoys watch", "f"),
             ("2026: Super El Niño", "p")]
CHAIN = lib.CHAIN

@functools.lru_cache(8)
def geom(D, vlat_r, lon0_r):
    vlat = vlat_r / 100.0; lon0 = lon0_r / 100.0
    y, x = np.mgrid[0:D, 0:D].astype(np.float32)
    R = D / 2 * 0.80; cx = cy = D / 2
    nx = (x - cx) / R; ny = (y - cy) / R
    rr = nx * nx + ny * ny; nz = np.sqrt(np.clip(1 - rr, 0, 1))
    X, Y, Z = nx, -ny, nz
    c, s = math.cos(vlat), math.sin(vlat)
    Yw = Y * c + Z * s; Zw = -Y * s + Z * c
    lat = np.degrees(np.arcsin(np.clip(Yw, -1, 1)))
    lon = (np.degrees(np.arctan2(X, Zw)) + lon0 + 180) % 360 - 180
    return X, Y, Z, rr, nz, lat, lon

def project(D, vlat, lon0, la, lo):
    """lat/lon -> pixel in globe sprite (x,y,visible)."""
    R = D / 2 * 0.80
    la, lo = np.radians(la), np.radians(lo - lon0)
    Xw = np.cos(la) * np.sin(lo); Yw = np.sin(la); Zw = np.cos(la) * np.cos(lo)
    c, s = math.cos(vlat), math.sin(vlat)
    Y = Yw * c - Zw * s; Z = Yw * s + Zw * c
    return D / 2 + Xw * R, D / 2 - Y * R, Z > 0.05

def bil(arr, lat, lon, shift=0.0):
    NI, NJ = arr.shape
    fi = np.clip((lat + 90) / 180 * NI - 0.5, 0, NI - 1.001)
    fj = (((lon + 180 + shift) % 360) / 360 * NJ - 0.5) % NJ
    i0 = fi.astype(int); j0 = fj.astype(int) % NJ; di = fi - i0; dj = np.clip(fj - fj.astype(int), 0, 1)
    j1 = (j0 + 1) % NJ
    return (arr[i0, j0] * (1 - di) * (1 - dj) + arr[i0 + 1, j0] * di * (1 - dj) +
            arr[i0, j1] * (1 - di) * dj + arr[i0 + 1, j1] * di * dj)

def heat_rgb(a):
    """anomaly 0..1.3 -> glow colour (orange->red->white hot)"""
    a = np.clip(a, 0, 1.4)[..., None]
    c1 = np.array([255, 120, 30], np.float32); c2 = np.array([255, 40, 40], np.float32)
    c3 = np.array([255, 235, 200], np.float32)
    return np.where(a < 0.8, c1 + (c2 - c1) * (a / 0.8), c2 + (c3 - c2) * np.clip((a - 0.8) / 0.6, 0, 1))

def anomaly_field(lat, lon, amp, t):
    """El Nino warm tongue: equatorial east-central Pacific, ragged edges."""
    lo = (lon + 360) % 360            # 0..360, Pacific 120..290
    core = np.exp(-(lat / 7.5) ** 2) * np.exp(-((lo - 245) / 42) ** 2)
    tongue = np.exp(-(lat / 5) ** 2) * np.clip(1 - np.abs(lo - 220) / 75, 0, 1)
    f = np.maximum(core, 0.8 * tongue)
    ctex, vtex = textures()
    li = np.clip(((lat + 90) / 180 * 720).astype(int), 0, 719)
    lj = np.clip((((lon + 180 + t * 4) % 360) / 360 * 1440).astype(int), 0, 1439)
    lj3 = (lj * 3) % 1440; li3 = np.clip(li * 3 - 900, 0, 719)
    f = f * (0.55 + 0.55 * vtex[li, lj] + 0.45 * ctex[li3, lj3])
    return f * amp

def globe(D, vlat, lon0, t, amp=0.0, dry=0.0, monsoon=0.0, cool=0.0):
    """RGBA float globe. amp: El Nino strength; dry: browning India; monsoon: cloud mass over India."""
    X, Y, Z, rr, nz, lat, lon = geom(D, int(round(vlat * 100)), int(round(lon0 * 100)))
    land = land_grid(); ctex, vtex = textures()
    li = np.clip(((lat + 90) / 180 * 720).astype(int), 0, 719)
    lj = np.clip(((lon + 180) / 360 * 1440).astype(int), 0, 1439)
    Lr = bil(LAND_HI, lat, lon); L = np.clip((Lr - 0.5) * 2.2 + 0.5, 0, 1); lt = np.abs(lat); vv = bil(vtex, lat, lon)
    ocean = np.array([10, 38, 88], np.float32); ocean2 = np.array([22, 78, 140], np.float32)
    col = ocean + (ocean2 - ocean) * (nz[..., None] ** 2)
    landc = np.array([52, 96, 50], np.float32); desert = np.array([158, 128, 78], np.float32)
    dryz = np.clip(1 - np.abs(lt - 24) / 10, 0, 1)
    india = np.exp(-((lat - 21) / 9) ** 2 - ((lon - 79) / 10) ** 2)
    dmix = np.clip(dryz + (vv - 0.5) * 0.9 + dry * 2.2 * india, 0, 1)
    lc = (landc + (desert - landc) * dmix[..., None]) * (0.75 + 0.5 * vv[..., None])
    lc = lc * (1 - 0.45 * dry * india[..., None]) + np.array([150, 75, 35], np.float32) * 0.45 * dry * india[..., None]
    col = col * (1 - L[..., None]) + lc * L[..., None]
    ice = np.clip((lt - 62) / 6, 0, 1) * L + np.clip((lt - 82) / 4, 0, 1)
    col = col * (1 - ice[..., None]) + 200 * ice[..., None]
    lj2 = np.clip(((lon + 180 + t * 1.5) % 360 / 360 * 1440).astype(int), 0, 1439)
    ctl = bil(ctex, lat, lon, t * 1.5)
    cl = np.clip((ctl - 0.60) * 2.6, 0, 0.6) * np.clip((70 - lt) / 12, 0, 1)
    cl = np.clip(cl * (1 - 0.6 * dry * india) + monsoon * india * np.clip((ctl - 0.3) * 2.5, 0, 1), 0, 0.92)
    col = col * (1 - cl[..., None]) + 238 * cl[..., None]
    Ls = np.array([-0.35, 0.25, 0.90]); Ls /= np.linalg.norm(Ls)
    nd = X * Ls[0] + Y * Ls[1] + Z * Ls[2]
    lit = np.clip(nd * 0.95 + 0.14, 0.07, 0.97)
    col = col * lit[..., None] + (np.clip(nd, 0, 1) ** 40 * (1 - L) * 80)[..., None]
    # SST anomaly: emissive glow on ocean
    glowc = np.zeros_like(col)
    if amp > 0:
        a = anomaly_field(lat, lon, amp, t) * (1 - L) * (nz > 0)
        hc = heat_rgb(a)
        k = np.clip(a * 1.2, 0, 1)[..., None]
        col = col * (1 - 0.75 * k) + hc * 0.75 * k * np.clip(lit[..., None] + 0.45, 0, 1)
        glowc = hc * np.clip(a - 0.15, 0, 1)[..., None] * 0.9
    if cool > 0:   # La Nina-ish cold tongue / cold upwelling hint
        a = anomaly_field(lat, lon, cool, t) * (1 - L)
        col = col * (1 - 0.5 * np.clip(a, 0, 1)[..., None]) + np.array([90, 200, 255]) * 0.5 * np.clip(a, 0, 1)[..., None]
    haze = (1 - nz) ** 3
    col = col * (1 - 0.5 * haze[..., None]) + np.array([90, 160, 255], np.float32) * 0.5 * haze[..., None] * np.clip(lit[..., None] * 1.5, 0.2, 1)
    R = np.sqrt(rr); inside = rr <= 1
    a = np.clip((1 - R) * D * 0.4, 0, 1) * inside
    shell = np.exp(-((R - 1.0) / 0.03) ** 2) * 0.8 + 0.45 * np.exp(-np.clip(R - 1, 0, None) / 0.05) * (R > 1)
    out = np.zeros((D, D, 4), np.float32)
    out[..., :3] = col * a[..., None] + np.array([80, 170, 255], np.float32) * shell[..., None] * 0.8
    out[..., 3] = np.clip(a + shell * 0.85, 0, 1) * 255
    out[..., :3] = out[..., :3] / np.maximum(out[..., 3:4] / 255, 1e-3)
    return out, glowc * a[..., None]

def put_globe(base, D, cx, cy, vlat, lon0, t, **kw):
    g, gl = globe(D, vlat, lon0, t, **kw)
    x0, y0 = int(cx - D / 2), int(cy - D / 2)
    paste_float(base, g, x0, y0)
    if gl.max() > 0:      # bloom of the hot water
        im = Image.fromarray(np.clip(gl, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(D / 40))
        im2 = Image.fromarray(np.clip(gl, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(D / 12))
        b = np.asarray(im).astype(np.float32) * 0.9 + np.asarray(im2).astype(np.float32) * 0.7
        X0, Y0 = max(x0, 0), max(y0, 0); X1, Y1 = min(x0 + D, W), min(y0 + D, H)
        base[Y0:Y1, X0:X1] += b[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0]
    return base

from PIL import ImageFilter
STARS = None
import os as _os
LAND_HI = np.load(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), 'land_hi.npy'))
def space():
    global STARS
    if STARS is None: STARS = starfield(5).astype(np.float32)
    return STARS.copy()

# ---------- 3D cross-section of the equatorial Pacific ----------
rng = np.random.default_rng(4)
NP = 14000
PX = rng.random(NP); PY = rng.random(NP); PZ = rng.random(NP)   # x along basin (0 west .. 1 east), y across, z depth (0 top .. 1 bottom)
def thermo(x, tilt):
    """thermocline depth (0 top .. 1 bottom) along basin; tilt 1 = normal (deep west), 0 = flat, -0.3 = El Nino reverse"""
    return 0.40 + 0.30 * tilt * (0.5 - x) * 2

def cam(px, py, pz, yaw, pitch, dist=2.4, f=960, cx=540, cy=860):
    # world: X = basin x (-1..1), Y = up (top 0.. -0.8), Z = across (-0.35..0.35)
    Xw = (px - 0.5) * 2.0; Yw = -pz * 0.8 + 0.4; Zw = (py - 0.5) * 0.7
    cyw, syw = math.cos(yaw), math.sin(yaw)
    X = Xw * cyw + Zw * syw; Z = -Xw * syw + Zw * cyw
    cp, sp = math.cos(pitch), math.sin(pitch)
    Y = Yw * cp - Z * sp; Z = Yw * sp + Z * cp
    Z = Z + dist
    return cx + f * X / Z, cy - f * Y / Z, Z

def slab(t, tilt, wind, yaw=-0.35, pitch=0.42, heat=0.0, labels=True):
    """returns float RGB frame of the 3D ocean box with warm/cold particles + wind streams."""
    base = np.zeros((H, W, 3), np.float32) + np.array(BG, np.float32)
    layer = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
    # box edges
    corners = [(x, y, z) for x in (0, 1) for y in (0, 1) for z in (0, 1)]
    P = {c: cam(*c, yaw, pitch) for c in corners}
    edges = [(a, b) for a in corners for b in corners if a < b and sum(i != j for i, j in zip(a, b)) == 1]
    for a, b in edges:
        d.line([P[a][0] * SS, P[a][1] * SS, P[b][0] * SS, P[b][1] * SS], fill=(90, 150, 210, 110), width=2 * SS)
    # particles: slow drift; warm above thermocline
    x = (PX + 0.004 * np.sin(t * 0.7 + PY * 9)) % 1; z = PZ
    th = thermo(x, tilt)
    warm = z < th
    u, v, Z = cam(x, PY, z, yaw, pitch)
    depthfade = np.clip(1.6 - Z / 2.6, 0.35, 1.0)
    wc = np.array([255, 120, 40]) + np.array([0, 60, 120]) * heat
    for sel, col, r in ((~warm, np.array([60, 150, 255]), 2.2), (warm, wc, 2.6)):
        idx = np.where(sel)[0]
        for i in idx[::1]:
            a = int(170 * depthfade[i]); rr = r * SS * (2.6 / Z[i])
            cc = tuple(int(c) for c in col)
            d.ellipse([u[i] * SS - rr, v[i] * SS - rr, u[i] * SS + rr, v[i] * SS + rr], fill=cc + (a,))
    # thermocline sheet edge line (front face)
    xs = np.linspace(0, 1, 60)
    for yy, al in ((0.0, 230), (1.0, 120)):
        pts = [cam(xx, yy, thermo(xx, tilt), yaw, pitch)[:2] for xx in xs]
        d.line([(p[0] * SS, p[1] * SS) for p in pts], fill=(255, 214, 60, al), width=3 * SS)
    # wind streams above the surface (east -> west)
    nw = 40
    for k in range(nw):
        ph = (k * 0.6180339 + t * 0.35 * wind) % 1
        xx = 1 - ph; yy = (k * 0.37) % 1
        if wind < 0.05: continue
        p0 = cam(xx, yy, -0.10 - 0.05 * ((k * 7) % 3), yaw, pitch); p1 = cam(min(xx + 0.10 * wind, 1), yy, -0.10 - 0.05 * ((k * 7) % 3), yaw, pitch)
        d.line([p0[0] * SS, p0[1] * SS, p1[0] * SS, p1[1] * SS], fill=(225, 240, 255, int(200 * wind)), width=3 * SS)
        d.polygon([(p0[0] * SS - 10 * SS, p0[1] * SS), (p0[0] * SS + 2 * SS, p0[1] * SS - 6 * SS), (p0[0] * SS + 2 * SS, p0[1] * SS + 6 * SS)], fill=(225, 240, 255, int(200 * wind)))
    lay = down(layer)
    base = add_light(base, glow(lay, 10, 0.8)) if True else base
    base = over(base, lay)
    return base, P
