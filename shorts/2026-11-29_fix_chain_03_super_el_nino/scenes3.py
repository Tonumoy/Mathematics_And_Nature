# FIX CHAIN #3 scenes: "The Ocean With a Fever" (El Nino chain)
from lib3 import *
import sim
from PIL import ImageDraw

PAC = -140.0        # Pacific view centre longitude
IND = 80.0
D0 = 1020           # globe sprite size
GCY = 900

def L():
    lay = new_layer(); return lay, ImageDraw.Draw(lay)

def comp(base, lay, g=0.0):
    lay = down(lay)
    if g: base = add_light(base, glow(lay, 14, g))
    return over(base, lay)

def hud(d, n, t, a=255): chain_hud(d, n, t, alpha=a)

def globe_px(D, cx, cy, vlat, lon0, la, lo):
    x, y, v = project(D, vlat, lon0, np.array(la, float), np.array(lo, float))
    return x + cx - D / 2, y + cy - D / 2, v

# --- shared amp curve for the hook / loop
def hook_amp(t): return 1.05 + 0.12 * math.sin(t * 2.2)

HOOK = 'B'
def scene_hook(t, T):
    b = space()
    D = int(D0 * (1.0 + 0.05 * t / max(T, 1)))
    if HOOK == 'B': return hook_b(t, T)
    vlat = math.radians(6); lon0 = PAC - 2 * t
    b = put_globe(b, D, 540, GCY, vlat, lon0, t, amp=hook_amp(t))
    lay, d = L()
    x, y, v = globe_px(D, 540, GCY, vlat, lon0, [-2], [-118])
    ring(d, (x[0], y[0]), 150 + 6 * math.sin(t * 3), CYAN, 230, 5)
    draw_text(d, (485, 330), "This ocean", 92, WHITE, stroke=5)
    draw_text(d, (485, 440), "has a fever", 92, YELLOW, stroke=5)
    pill(d, (x[0], y[0] + 205), "+2.5°C  ·  NOAA, Nov 2026", RED, 32, int(255 * ramp(t, 0.6, 1.2)))
    return comp(b, lay, 0.4)

def scene_india(t, T):
    b = space()
    k = ease(ramp(t, 0.0, 1.8))
    lon0 = PAC + (IND + 360 - 360 - PAC) * k if False else PAC + ((IND - PAC + 540) % 360 - 180) * k
    vlat = math.radians(6 + 12 * k)
    dry = ease(ramp(t, 1.8, T * 0.85))
    b = put_globe(b, D0, 540, GCY, vlat, lon0, t, amp=1.0 * (1 - 0.3 * k), dry=dry, monsoon=0.9 * (1 - dry))
    lay, d = L()
    hud(d, ramp(t, 0.3, 0.9), t)
    if k > 0.95:
        x, y, v = globe_px(D0, 540, GCY, vlat, lon0, [22], [79])
        ring(d, (x[0], y[0]), 120, CYAN, int(230 * ramp(t, 1.8, 2.3)), 5)
        pill(d, (x[0], y[0] - 160), "INDIA · 1877", AMBER, 34, int(255 * ramp(t, 1.9, 2.4)))
        pill(d, (x[0], y[0] + 160), "monsoon rain  ↓", RED, 32, int(255 * ramp(t, 2.6, 3.1)))
    a = ramp(t, T * 0.55, T * 0.7)
    caption(d, "Millions starved", 1500, 70, hl=("starved",), alpha=int(255 * a))
    return comp(b, lay, 0.3)

DARWIN = (-12.46, 130.84); TAHITI = (-17.65, -149.43)
LEDGER = None
def ledger_lines():
    global LEDGER
    if LEDGER is None:
        r = np.random.default_rng(9); LEDGER = []
        for i in range(60):
            yr = 1880 + i
            LEDGER.append(f"{yr}  {r.normal(1010, 2):7.1f}  {r.normal(1012, 2):7.1f}  {r.normal(0, 9):+5.1f}")
    return LEDGER

def scene_walker(t, T, t_saw):
    b = space()
    vlat = math.radians(-6); lon0 = 168 + 0.6 * t
    sw = math.sin(max(t - t_saw, 0) * 1.6) * ramp(t, t_saw, t_saw + 0.6)
    b = put_globe(b, D0, 540, GCY + 80, vlat, lon0, t, amp=0.0)
    lay, d = L()
    # ledger of hand-crunched numbers (backdrop)
    lines = ledger_lines(); off = (t * 2.2) % 1
    fa = 1 - ramp(t, t_saw - 0.3, t_saw + 0.4) * 0.6
    for i in range(16):
        yy = 330 + (i - off) * 44
        a = int(120 * fa * min(1, (yy - 300) / 60) * min(1, (900 - yy) / 80)) if 300 < yy < 900 else 0
        if a > 5: draw_text(d, (80, yy), lines[(i + int(t * 2.2)) % 60], 30, CYAN + (int(a * 0.6),), path=FONT_MONO, anchor="lm")
    hud(d, 1 + ramp(t, 0.2, 0.8), t)
    pill(d, (540, 1480), "Gilbert Walker · India, 1904–1924", AMBER, 34, int(255 * ramp(t, 0.4, 0.9))) if t < t_saw else None
    draw_text(d, (80, 300), "weather ledger (illustrative)", 24, GREY + (int(160 * fa),), path=FONT_SB, anchor="lm")
    # pressure columns at Darwin / Tahiti
    if t > t_saw - 0.2:
        ga = ramp(t, t_saw - 0.2, t_saw + 0.3)
        for (la, lo), sgn, name in ((DARWIN, 1, "DARWIN"), (TAHITI, -1, "TAHITI")):
            x, y, v = globe_px(D0, 540, GCY + 80, vlat, lon0, [la], [lo])
            x, y = x[0], y[0]
            hgt = 150 + 110 * sgn * sw
            col = RED if sgn * sw > 0.2 else (GREEN if sgn * sw < -0.2 else AMBER)
            w = 26
            d.rounded_rectangle([(x - w) * SS, (y - hgt) * SS, (x + w) * SS, y * SS], radius=10 * SS, fill=col + (int(200 * ga),))
            d.ellipse([(x - w) * SS, (y - 10) * SS, (x + w) * SS, (y + 10) * SS], fill=col + (int(255 * ga),))
            pill(d, (x, y - hgt - 40), name, CYAN, 28, int(255 * ga))
        # see-saw beam
        xa, ya, _ = globe_px(D0, 540, GCY + 80, vlat, lon0, [DARWIN[0]], [DARWIN[1]])
        xb, yb, _ = globe_px(D0, 540, GCY + 80, vlat, lon0, [TAHITI[0]], [TAHITI[1]])
        pa = (xa[0], ya[0] - 150 - 110 * sw); pb = (xb[0], yb[0] - 150 + 110 * sw)
        d.line([pa[0] * SS, pa[1] * SS, pb[0] * SS, pb[1] * SS], fill=WHITE + (int(200 * ga),), width=5 * SS)
        mx = (pa[0] + pb[0]) / 2; my = (pa[1] + pb[1]) / 2
        d.polygon([(mx * SS, my * SS), ((mx - 24) * SS, (my + 40) * SS), ((mx + 24) * SS, (my + 40) * SS)], fill=YELLOW + (int(230 * ga),))
        pill(d, (540, 1520), "air pressure see-saw  →  India's rain swings too", YELLOW, 32, int(255 * ramp(t, t_saw + 0.8, t_saw + 1.3)))
    return comp(b, lay, 0.35)

def scene_why(t, T):
    b = space()
    vlat = math.radians(-6); lon0 = 168 + 0.6 * (t + 6)
    b = put_globe(b, D0, 540, GCY + 80, vlat, lon0, t + 6)
    lay, d = L()
    hud(d, 2 + ramp(t, 0.1, 0.6), t)
    for i in range(7):
        ph = (t * 0.6 + i / 7) % 1
        x = 160 + (i * 137) % 760; y = 1300 - ph * 800
        draw_text(d, (x, y), "?", 90 + 20 * (i % 3), RED + (int(220 * math.sin(ph * math.pi)),), stroke=3)
    caption(d, "But WHY?", 1500, 84, hl=("why?",), alpha=int(255 * ramp(t, 0.2, 0.6)))
    pill(d, (540, 1630 - 40), "1924 → 1969 · no explanation", AMBER, 30, int(255 * ramp(t, 0.8, 1.2)))
    return comp(b, lay, 0.3)

def scene_bjerknes(t, T, t_weak):
    # tilt: normal (1) -> after t_weak sloshes to -0.15; wind 1 -> 0.15
    k = ease(ramp(t, t_weak, t_weak + 3.2))
    tilt = 1.0 - 1.15 * k; wind = 1.0 - 0.85 * k
    yaw = -0.35 + 0.10 * math.sin(t * 0.25); pitch = 0.40
    b, P = slab(t, tilt, wind, yaw, pitch, heat=k)
    lay, d = L()
    hud(d, 3 + ramp(t, 0.1, 0.6), t)
    pill(d, (540, 360), "Jacob Bjerknes · 1969", AMBER, 34, int(255 * ramp(t, 0.2, 0.7)))
    w = cam(0, 0, 1.08, yaw, pitch); e2 = cam(1, 0, 1.08, yaw, pitch)
    pill(d, (max(w[0] + 40, 150), w[1] + 70), "WEST · Asia", CYAN, 32)
    pill(d, (min(e2[0] - 40, 900), e2[1] + 70), "EAST · Peru", CYAN, 32)
    pill(d, (540, 470), "WIND", WHITE, 38, int(255 * (0.4 + 0.6 * wind)))
    # warm water tag
    tw = cam(0.15 + 0.6 * k, 0.5, 0.15, yaw, pitch)
    pill(d, (tw[0], tw[1] - 10), "WARM WATER", RED, 38, int(255 * ramp(t, 0.6, 1.0)))
    # feedback loop chip
    la = ramp(t, t_weak + 2.0, t_weak + 2.6)
    if la > 0:
        cy0 = 1330
        items = [("weaker wind", WHITE), ("warmer east", RED), ("weaker wind", WHITE)]
        for i, (txt, c) in enumerate(items):
            pill(d, (200 + i * 340, cy0), txt, c, 30, int(255 * ramp(t, t_weak + 2.0 + i * 0.35, t_weak + 2.4 + i * 0.35)))
            if i < 2 and la > 0.5:
                draw_text(d, (370 + i * 340, cy0), "→", 44, YELLOW + (int(255 * la),))
        caption(d, "Ocean and sky feed each other", 1490, 58, hl=("feed",), alpha=int(255 * ramp(t, t_weak + 3.2, t_weak + 3.6)))
    return comp(b, lay, 0.3)

# recharge oscillator runs (precomputed)
RUNS = {}
def runs():
    if not RUNS:
        RUNS['lo'] = sim.run(0.56, 16000, T0=0.7)
        RUNS['hi'] = sim.run(0.80, 16000, T0=0.25, eps=0.0)
        RUNS['ok'] = sim.run(sim.MU_CRIT, 16000, T0=0.55)
    return RUNS

def scene_dial(t, T):
    """3D helix of the recharge oscillator: x = east temp, y = west warm-water depth, depth = time"""
    R = runs()
    b = starfield(5).astype(np.float32) * 0.55
    lay, d = L()
    hud(d, 4, t)
    t1, t2 = T * 0.32, T * 0.64
    if t < t1: key, mu, col, lab = 'lo', 0.56, RED, "weak feedback: the swing dies"
    elif t < t2: key, mu, col, lab = 'hi', 0.80, RED, "strong feedback: runaway swings"
    else: key, mu, col, lab = 'ok', 0.667, GREEN, "toy Pacific: a swing every ~3–4 yrs (real: 2–7)"
    t0 = 0 if key == 'lo' else (t1 if key == 'hi' else t2)
    WIN = 8000; n0 = WIN if key == 'ok' else 600
    run = R[key]; n = int(min((t - t0) * 2400 + n0, len(run) - 1)) + 1
    tr = run[max(0, n - WIN):n]
    m = len(tr)
    yaw = 0.62 + 0.05 * math.sin(t * 0.4); f = 760; dist = 3.1
    age = (m - 1 - np.arange(m)) / WIN * 7.0           # older points go deeper
    nrm = max(1.0, np.abs(tr[-600:, 0]).max() * 1.6 / 1.1, np.abs(tr[-600:, 1]).max() * 3.0 / 1.0) if key == 'hi' else 1.0
    X = 1.3 * np.tanh(tr[:, 0] * 1.6 / nrm / 1.3); Y = 1.15 * np.tanh(tr[:, 1] * 3.0 / nrm / 1.15); Z = age
    cy_, sy_ = math.cos(yaw), math.sin(yaw)
    Xr = X * cy_ + Z * sy_; Zr = -X * sy_ + Z * cy_ + dist
    Zr = np.maximum(Zr, 0.4)
    u = 540 + f * Xr / Zr - 120; v = 860 - f * Y / Zr
    # time axis line
    for zz in np.linspace(0, 7, 8):
        p = (540 + f * (zz * sy_) / (-0 * sy_ + zz * cy_ + dist) - 120, 880)
        d.ellipse([(p[0] - 3) * SS, (p[1] - 3) * SS, (p[0] + 3) * SS, (p[1] + 3) * SS], fill=(120, 140, 170, 150))
    p0 = (540 - 120, 880); p1 = (540 + f * (7 * sy_) / (7 * cy_ + dist) - 120, 880)
    d.line([p0[0] * SS, p0[1] * SS, p1[0] * SS, p1[1] * SS], fill=(120, 140, 170, 120), width=2 * SS)
    step = 3
    for i in range(m - 1 - step, 0, -step)[::-1]:
        j = i + step
        fade = 1 - age[i] / 7.0
        w = max(2.0, 10.0 * 2.6 / Zr[i])
        c = tuple(int(col[k] * (0.45 + 0.55 * fade) + 255 * 0.25 * fade ** 6) for k in range(3))
        d.line([u[i] * SS, v[i] * SS, u[j] * SS, v[j] * SS], fill=c + (int(110 * fade ** 0.7),), width=int(w * 2.2 * SS))
        d.line([u[i] * SS, v[i] * SS, u[j] * SS, v[j] * SS], fill=c + (int(255 * fade ** 0.7),), width=int(w * SS))
    hx, hy = u[-1], v[-1]
    d.ellipse([(hx - 16) * SS, (hy - 16) * SS, (hx + 16) * SS, (hy + 16) * SS], fill=WHITE + (255,))
    ring(d, (hx, hy), 30, CYAN, 220, 4)
    pill(d, (840, 990), "time → (into screen)", GREY, 28)
    if key == 'hi': pill(d, (540, 1150), f"zoomed out ×{nrm:.0f}", RED, 30)
    pill(d, (300, 610), "warm water piled west", CYAN, 30)
    pill(d, (300, 1130), "east Pacific hot", RED, 30)
    # dial
    dx, dy, r = 540, 1320, 105
    d.arc([(dx - r) * SS, (dy - r) * SS, (dx + r) * SS, (dy + r) * SS], 180, 360, fill=(90, 100, 120, 255), width=10 * SS)
    ang = math.pi * (1 - (mu - 0.5) / 0.35)
    d.line([dx * SS, dy * SS, (dx + r * 0.9 * math.cos(ang)) * SS, (dy - r * 0.9 * math.sin(ang)) * SS], fill=col + (255,), width=8 * SS)
    draw_text(d, (dx, dy + 42), f"feedback  {mu:.2f}", 42, col, path=FONT_MONO)
    caption(d, lab, 1500, 50, hl=("dies", "runaway", "3–4"))
    if t < 3.0:
        chip(d, (540, 380), "dT/dt = R·T + γ·h", AMBER, 38, int(255 * ramp(t, 0.1, 0.4)))
        chip(d, (540, 460), "dh/dt = −r·h − α·b·T", AMBER, 38, int(255 * ramp(t, 0.1, 0.4)))
    else:
        pill(d, (540, 400), "recharge oscillator · Jin 1997", AMBER, 30)
    return comp(b, lay, 0.9)

def scene_1982(t, T):
    b = space()
    vlat = math.radians(6); lon0 = PAC
    amp = 0.3 + 1.1 * ease(ramp(t, 0.2, T * 0.8))
    b = put_globe(b, D0, 540, GCY, vlat, lon0, t + 20, amp=amp)
    # "no data" static fog over the ocean until near peak
    fog = 1 - ramp(t, T * 0.72, T * 0.9)
    if fog > 0:
        r = np.random.default_rng(int(t * 30))
        nz = r.random((H // 6, W // 6)).astype(np.float32)
        nz = np.asarray(Image.fromarray((nz * 255).astype(np.uint8)).resize((W, H), Image.NEAREST)).astype(np.float32)
        y, x = np.mgrid[0:H, 0:W]
        m = np.exp(-(((x - 540) / 430.0) ** 2 + ((y - GCY) / 430.0) ** 2) ** 2)[..., None]
        b = b * (1 - 0.55 * fog * m) + (nz[..., None] * 0.45 + 40) * 0.55 * fog * m
    lay, d = L()
    hud(d, 4 + ramp(t, 0.1, 0.6), t)
    draw_text(d, (540, 380), "1982", 110, RED, stroke=5)
    if fog > 0.05: pill(d, (540, 1450), "almost blind: few buoys", GREY, 38, int(255 * fog))
    pill(d, (540, 1540), "biggest on record then · spotted only near its peak", RED, 31, int(255 * ramp(t, T * 0.75, T * 0.9)))
    return comp(b, lay, 0.3)

def tao_sites():
    lats = [8, 5, 2, 0, -2, -5, -8]
    lons = [137, 147, 156, 165, 180, -170, -155, -140, -125, -110, -95]
    s = [(la, lo) for lo in lons for la in lats]
    drop = {(8, 137), (-8, 137), (8, 147), (-8, 147), (-5, 137), (8, -95), (-8, -95), (-5, -95)}
    return [p for p in s if p not in drop]      # 69 moorings
SITES = tao_sites()

def scene_buoys(t, T):
    b = space()
    vlat = math.radians(4); lon0 = -170 + 3 * t
    b = put_globe(b, D0, 540, GCY, vlat, lon0, t + 30, amp=0.6)
    lay, d = L()
    hud(d, 5 + ramp(t, 0.1, 0.6), t)
    n = max(3, int(len(SITES) * ease(ramp(t, 0.4, T * 0.75))))
    order = sorted(range(len(SITES)), key=lambda i: (SITES[i][1] + 360) % 360)
    for j in order[:n]:
        la, lo = SITES[j]
        x, y, v = globe_px(D0, 540, GCY, vlat, lon0, [la], [lo])
        if not v[0]: continue
        x, y = x[0], y[0]
        d.ellipse([(x - 7) * SS, (y - 7) * SS, (x + 7) * SS, (y + 7) * SS], fill=YELLOW + (255,))
        ph = (t * 0.8 + j * 0.37) % 1
        rr = 8 + 40 * ph
        d.ellipse([(x - rr) * SS, (y - rr) * SS, (x + rr) * SS, (y + rr) * SS], outline=CYAN + (int(160 * (1 - ph)),), width=2 * SS)
    draw_text(d, (540, 380), f"{n}", 120, YELLOW, stroke=5)
    draw_text(d, (540, 470), "buoys watching", 44, WHITE, stroke=3)
    pill(d, (540, 1520), "TAO array · complete Dec 1994 · NOAA", CYAN, 34, int(255 * ramp(t, T * 0.5, T * 0.65)))
    return comp(b, lay, 0.5)

def scene_now(t, T):
    b = space()
    vlat = math.radians(6); lon0 = PAC + 2 * (T - t) * 0 - 2 * t * 0.3
    b = put_globe(b, D0, 540, GCY, vlat, lon0, t + 40, amp=hook_amp(t) * ease(ramp(t, 0, 1.0)) + 0.3)
    lay, d = L()
    hud(d, 6 + ramp(t, 0.1, 0.6), t)
    v = 2.5 * ease(ramp(t, 0.3, 2.3))
    draw_text(d, (540, 380), f"+{v:.1f}°C", 120, RED, stroke=5)
    draw_text(d, (540, 480), "2026 · Super El Niño", 46, WHITE, stroke=3)
    pill(d, (540, 1500), ">79% chance: strong–very strong into 2027 · NOAA", RED, 30, int(255 * ramp(t, T * 0.45, T * 0.6)))
    return comp(b, lay, 0.3)

def scene_end(t, T, t_next):
    b = space()
    k = ease(ramp(t, T - 1.2, T))
    vlat = math.radians(6 - 2 * k); lon0 = PAC + 15 * k
    Dk = int(D0 + (1900 - D0) * k); cyk = GCY + (1250 - GCY) * k
    b = put_globe(b, Dk, 540, cyk, vlat, lon0, t + 50, amp=1.0 + 0.05 * k)
    lay, d = L()
    hud(d, 7, t, a=int(255 * (1 - k)))
    caption(d, "We see it coming. We can't stop it.", 1330, 54, hl=("see", "stop"), alpha=int(255 * ramp(t, 0.2, 0.5) * (1 - ramp(t, t_next - 0.4, t_next))))
    caption(d, "Every fix made a new problem.", 1480, 54, hl=("new",), alpha=int(255 * ramp(t, 1.6, 2.0) * (1 - ramp(t, t_next - 0.4, t_next))))
    if t > t_next:
        a = int(255 * ramp(t, t_next, t_next + 0.3) * (1 - k))
        pill(d, (540, 1420), "NEXT CHAIN: how did we beat the dark?", YELLOW, 34, a)
    return comp(b, lay, 0.3)

def hook_b(t, T):
    """close-up: the hot tongue fills the frame"""
    b = space()
    D = int(1900 * (1.0 + 0.03 * t / max(T, 1)))
    vlat = math.radians(4); lon0 = -125 - 1.5 * t
    b = put_globe(b, D, 540, 1250, vlat, lon0, t, amp=hook_amp(t))
    lay, d = L()
    x, y, v = globe_px(D, 540, 1250, vlat, lon0, [-2], [-115])
    ring(d, (x[0], y[0]), 210 + 6 * math.sin(t * 3), CYAN, 230, 5)
    ta = 1 - ramp(t, 3.0, 3.4)
    if ta > 0:
        draw_text(d, (485, 300), "This ocean", 92, WHITE + (int(255 * ta),), stroke=5)
        draw_text(d, (485, 405), "has a fever", 92, YELLOW + (int(255 * ta),), stroke=5)
        pill(d, (x[0], y[0] - 265), "+2.5°C  ·  NOAA, Nov 2026", RED, 34, int(255 * ramp(t, 0.6, 1.2) * ta))
    ca = ramp(t, 3.2, 3.6)
    if ca > 0:
        v = 2.5 * ease(ramp(t, 3.3, 4.6))
        draw_text(d, (540, 360), f"+{v:.1f}°C", 150, RED + (int(255 * ca),), stroke=6)
        draw_text(d, (540, 470), "too hot", 50, WHITE + (int(255 * ca),), stroke=4)
    sa = ramp(t, 5.6, 6.2)
    if sa > 0:   # heat streaks spreading out from the band (teleconnections)
        rng2 = np.random.default_rng(1)
        for k in range(46):
            ang = rng2.uniform(0, 2 * math.pi); sp = rng2.uniform(0.6, 1.0)
            ph = ((t - 5.6) * 0.45 * sp + rng2.random()) % 1
            r0 = 150 + ph * 650; r1 = r0 + 70
            c = AMBER if k % 3 else RED
            al = int(220 * sa * math.sin(ph * math.pi))
            d.line([(x[0] + r0 * math.cos(ang)) * SS, (y[0] + r0 * math.sin(ang) * 0.8) * SS,
                    (x[0] + r1 * math.cos(ang)) * SS, (y[0] + r1 * math.sin(ang) * 0.8) * SS], fill=c + (al,), width=5 * SS)
        pill(d, (540, 1060), "rain fails half a world away", AMBER, 36, int(255 * ramp(t, 6.0, 6.5)))
    return comp(b, lay, 0.4)
