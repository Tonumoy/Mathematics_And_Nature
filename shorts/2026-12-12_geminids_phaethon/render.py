# SC#20 render: CC-FLAT world <-> real-maths layer. Usage: python3 render.py start end out.mp4 [step]
import sys, json, math, random, subprocess, numpy as np, skia
from lib import *

Q = json.load(open('cues.json'))
FPS = 30; DUR = 51.0
# --- real orbit, JPL SBDB (soln 2026-12-10): a=1.2714 AU, e=0.8899, q=0.140 AU, i=22.3 deg
A_AU, E_ECC = 1.2714, 0.8899
SUNP = (540, 650); AU = 250.0

def orbit_xy(nu, a=A_AU, e=E_ECC, sun=SUNP, sc=AU):
    r = a * (1 - e * e) / (1 + e * math.cos(nu))
    return sun[0] + r * math.sin(nu) * sc, sun[1] - r * math.cos(nu) * sc, r

def kepler_nu(M, e=E_ECC):
    E = M
    for _ in range(30): E = E - (E - e * math.sin(E) - M) / (1 - e * math.cos(E))
    return 2 * math.atan2(math.sqrt(1 + e) * math.sin(E / 2), math.sqrt(1 - e) * math.cos(E / 2))

def ellipse_path(a, e, sun=SUNP, sc=AU, upto=1.0):
    p = skia.Path(); n = 260
    for i in range(int(n * upto) + 1):
        nu = -math.pi + 2 * math.pi * i / n
        x, y, _ = orbit_xy(nu, a, e, sun, sc)
        (p.moveTo if i == 0 else p.lineTo)(x, y)
    return p

def headline(c, l1, l2, t, t0, t1, col2=YEL, y=300, s1=56, s2=96, col1=CREAM):
    a = clamp((t - t0) / 0.25) * clamp((t1 - t) / 0.2)
    if a <= 0: return
    pop = 1 + 0.12 * (1 - eout(clamp((t - t0) / 0.3)))
    c.save(); c.translate(540, y); c.scale(pop, pop)
    if l1: text(c, l1, 0, 0, s1, col1, a)
    if l2: text(c, l2, 0, s2 * 1.05, s2, col2, a)
    c.restore()

def hook_text(c, t, t0, t1):
    a = clamp((t - t0) / 0.25) * clamp((t1 - t) / 0.2)
    if a <= 0: return
    text(c, 'UP TO', 540, 205, 50, CREAM, a)
    text(c, '120', 540, 405, 230, YEL, a)
    text(c, 'SHOOTING STARS AN HOUR', 540, 500, 56, CREAM, a)

# ---------------- maths layer ----------------
def maths(c, t):
    c.drawRect(skia.Rect.MakeWH(W, H), lgrad(0, 0, 0, H, [((6, 16, 40), 1), ((8, 26, 58), 1)]))
    gp = paint(CYAN, 0.07, stroke=1.2)
    for x in range(0, W + 1, 50): c.drawLine(x, 0, x, H, gp)
    for y in range(0, H + 1, 50): c.drawLine(0, y, W, y, gp)
    T = t - Q['L5']
    # zoom toward Sun in part F
    z = 1 + 1.6 * eio(win(t, Q['L7'], Q['L7'] + 1.2))
    c.save(); c.translate(SUNP[0], SUNP[1] + 120 * eio(win(t, Q['L7'], Q['L7'] + 1.2))); c.scale(z, z); c.translate(-SUNP[0], -SUNP[1])
    # Earth + Mercury reference orbits
    ap = clamp(T / 0.8)
    c.drawCircle(SUNP[0], SUNP[1], AU * 1.0, paint((120, 190, 255), 0.55 * ap, stroke=3 / z))
    mx = SUNP[1]
    merc = ellipse_path(0.387, 0.2056)
    c.drawPath(merc, paint((200, 200, 215), 0.6 * ap, stroke=2.5 / z))
    # Sun
    glow(c, SUNP[0], SUNP[1], 60, ORANGE, 0.7 * ap); c.drawCircle(SUNP[0], SUNP[1], 14, paint(GOLD, ap))
    # Phaethon orbit: rubber-band stretch e 0 -> 0.89 between 'L6' and 'band'
    st = eio(win(t, Q['L6'] - 0.2, Q['band'] + 0.3))
    e_now = E_ECC * st
    draw_up = clamp((t - Q['L5'] - 0.3) / 1.4)
    c.drawPath(ellipse_path(A_AU, e_now, upto=draw_up), paint(CYAN, 0.35, stroke=14 / z, ))
    c.drawPath(ellipse_path(A_AU, e_now, upto=draw_up), paint(CYAN, 1.0, stroke=4.5 / z))
    # moving dot (Kepler timing), shown from 'oval'
    if t > Q['look']:
        M = (t - Q['look']) * 1.25 + math.pi * 0.6
        nu = kepler_nu(M % (2 * math.pi), e_now if e_now > 0.01 else 0.0)
        x, y, _ = orbit_xy(nu, A_AU, e_now)
        glow(c, x, y, 34 / z, CYAN, 0.8); c.drawCircle(x, y, 9 / z, paint(CREAM))
    c.restore()
    # labels (screen space)
    la = clamp((t - Q['L5'] - 0.4) / 0.4) * clamp((Q['L7'] - t) / 0.3)
    if la > 0:
        text(c, 'Earth', SUNP[0] + AU * 0.78, SUNP[1] - AU * 0.72, 30, (140, 200, 255), la, TF_SB, shadow=False)
        text(c, 'Mercury', SUNP[0] - 135, SUNP[1] + 30, 26, (210, 210, 225), la, TF_SB, shadow=False)
        text(c, 'Sun', SUNP[0] + 50, SUNP[1] - 18, 28, GOLD, la, TF_SB, shadow=False)
        text(c, 'Phaethon', SUNP[0] + 250, SUNP[1] + 560, 32, CYAN, la * clamp((t - Q['look']) / 0.4), TF_SB, shadow=False)
    # top tag + equation card
    ta = clamp((t - Q['L5']) / 0.3) * clamp((Q['L7'] + 0.5 - t) / 0.3)
    pill(c, 540, 228, 690, 60, (10, 30, 70), 0.85 * ta)
    text(c, 'NASA JPL  ·  REAL ORBIT DATA', 540, 240, 30, CYAN, ta, TF_MO, shadow=False)
    ea = clamp((t - Q['L6']) / 0.35) * clamp((Q['L7'] + 0.2 - t) / 0.3)
    if ea > 0:
        cy = 1390
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(100, cy - 110, 820, 300), 36, 36), paint((255, 244, 226), 0.95 * ea))
        f = skia.Font(TF_MO, 46); s = 'r = a(1−e²) / (1 + e·cos θ)'
        c.drawString(s, 510 - f.measureText(s) / 2, cy, f, paint((20, 26, 60), ea))
        rich(c, [('a = 1.27 AU    ', (20, 26, 60)), ('e = %.2f' % e_now, (230, 80, 40))], 510, cy + 95, 46, ea, TF_MO, shadow=False)
        text(c, 'e = 0 circle  ·  e near 1 = thin oval', 510, cy + 160, 30, (90, 96, 130), ea, TF_SB, shadow=False)
    # F: closer than Mercury bars
    fa = clamp((t - Q['L7'] - 0.6) / 0.4) * clamp((Q['L8'] + 0.15 - t) / 0.3)
    if fa > 0:
        text(c, 'CLOSER THAN', 540, 330, 60, CREAM, fa)
        text(c, 'MERCURY', 540, 432, 100, YEL, fa)
        y0 = 1450
        for k, (lab, d, col) in enumerate([('Phaethon', 0.140, CYAN), ('Mercury', 0.307, (210, 210, 225))]):
            yy = y0 + k * 120; ww = d * 1100 * eout(clamp((t - Q['sun'] - k * 0.4) / 0.6))
            glow(c, 160, yy, 50, GOLD, 0.8 * fa); c.drawCircle(160, yy, 18, paint(GOLD, fa))
            c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(185, yy - 14, ww, 28), 14, 14), paint(col, fa))
            text(c, '%s  %.2f AU' % (lab, d), 200 + ww + 20, yy + 14, 40, col, fa, TF_SB, align='l')
        text(c, 'closest distance to the Sun', 540, y0 + 230, 30, (160, 170, 200), fa, TF_SB, shadow=False)

# ---------------- flat world ----------------
def pizza(c, x, y, r, a):
    c.drawCircle(x, y, r, paint((230, 160, 70), a)); c.drawCircle(x, y, r * 0.85, paint((240, 90, 60), a))
    for (ox, oy) in [(-0.4, -0.2), (0.3, -0.35), (0.1, 0.35), (-0.3, 0.4), (0.45, 0.15)]:
        c.drawCircle(x + ox * r, y + oy * r, r * 0.12, paint((255, 230, 170), a))

def glass(c, x, y, s, t, a, crack):
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x - s * 1.6, y - s * 0.2, s * 3.2, s * 1.6), 20, 20), paint((80, 150, 230), 0.55 * a))  # cold water
    p = skia.Path(); p.moveTo(x - s * 0.6, y - s * 1.2); p.lineTo(x + s * 0.6, y - s * 1.2); p.lineTo(x + s * 0.48, y + s * 0.8); p.lineTo(x - s * 0.48, y + s * 0.8); p.close()
    glow(c, x, y - s * 0.2, s * 1.8, ORANGE, 0.45 * a); c.drawPath(p, paint((255, 214, 170), 0.9 * a)); c.drawLine(x - s * 0.35, y - s, x - s * 0.28, y + s * 0.6, paint(CREAM, 0.8 * a, stroke=s * 0.1))
    if crack > 0:
        q = skia.Path(); q.moveTo(x - s * 0.1, y - s * 1.2)
        for i, (dx, dy) in enumerate([(0.15, -0.8), (-0.1, -0.4), (0.12, 0.0), (-0.05, 0.4)]):
            if i / 4 < crack: q.lineTo(x + dx * s, y + dy * s)
        c.drawPath(q, paint((40, 22, 36), a, stroke=s * 0.08))

def flat(c, t):
    # ---- A hook / N end: rooftop ----
    if t < Q['L2'] + 0.9 or t >= Q['L14']:
        tl = t if t < Q['L2'] + 0.9 else t
        pan = 0.0
        if t < Q['L14']:
            pan = 900 * eio(win(t, Q['L2'], Q['L2'] + 0.9))  # tilt up into space: ground slides down
        else:
            pan = 900 * (1 - eio(win(t, Q['L14'], Q['L14'] + 0.8)))
        space_bg(c, t, pan=-pan * 0.3)
        glow(c, 540, 1500 + pan, 700, PINK, 0.22)
        glow(c, 540, 1600 + pan, 500, ORANGE, 0.14)
        rate = 1.0 if t < 20 else 1.0
        c.save(); c.translate(0, pan * 0.25); meteor_shower(c, t, rate=rate, a=1.0); c.restore()
        c.save(); c.translate(0, pan); rooftop(c, t, 0.0); c.restore()
        # M: the crumb becomes the streak
        if Q['L14'] <= t < Q['L15'] + 0.3:
            u = clamp((t - Q['L14']) / 0.9)
            x0, y0 = 300, 380; ang = 0.72
            hx = x0 + math.cos(ang) * 520 * u; hy = y0 + math.sin(ang) * 520 * u
            meteor(c, x0, y0, ang, 520, u, a=1, w=9)
            if u < 0.6: crumb(c, hx, hy, 22, t, seed=4, hot=u * 1.5)
        if t < Q['L2'] + 0.9:
            hook_text(c, t, -1, Q['L2'] + 0.1)
            pa = clamp((Q['L2'] + 0.1 - t) / 0.2)
            pill(c, 540, 600, 520, 70, (255, 122, 162), 0.92 * pa)
            text(c, 'THIS SUNDAY NIGHT', 540, 614, 40, (40, 16, 50), pa, shadow=False)
        else:
            headline(c, '= A SHOOTING', 'STAR', t, Q['star'] - 0.1, Q['L15'], y=320)
            headline(c, 'SUNDAY NIGHT TO', 'MONDAY DAWN', t, Q['L15'], Q['L16'], y=300, s1=56, s2=84)
            ta = clamp((t - Q['am2']) / 0.3) * clamp((DUR - 0.75 - t) / 0.2)
            if ta > 0:
                pill(c, 540, 560, 520, 76, (255, 122, 162), 0.92 * ta)
                text(c, 'LOOK UP ~2 AM', 540, 576, 44, (40, 16, 50), ta, shadow=False)
            headline(c, 'SEND THIS TO WHO', "YOU'LL WATCH WITH", t, Q['L16'], DUR - 0.75, y=300, s1=50, s2=68)
            # loop: frame-0 text returns
            if t > DUR - 0.75:
                hook_text(c, t, DUR - 0.75, 99)
                pa = clamp((t - (DUR - 0.75)) / 0.25)
                pill(c, 540, 600, 520, 70, (255, 122, 162), 0.92 * pa)
                text(c, 'THIS SUNDAY NIGHT', 540, 614, 40, (40, 16, 50), pa, shadow=False)
        return
    # ---- space scenes ----
    pan = 900 * 0.3 + (t - Q['L2']) * 30
    heat_tint = 0.0
    if Q['L8'] - 0.3 <= t < Q['L9'] + 0.5: heat_tint = 1.0
    space_bg(c, t, pan=-pan, tint=heat_tint)
    if t < Q['L5'] + 0.8:
        # B comet, C Phae entrance, D question
        cx = 540 + 700 * (1 - eout(win(t, Q['L2'] + 0.3, Q['L2'] + 1.3))) - 900 * eio(win(t, Q['L3'], Q['L3'] + 0.9))
        comet(c, cx, 900 + 30 * math.sin(t * 2), 150, t, mood='happy' if t < Q['L3'] else 'surprised', tail_dir=(1, -0.35))
        headline(c, 'MOST COME FROM', 'COMETS', t, Q['L2'] + 0.25, Q['L3'], col2=CYAN, y=320)
        la = clamp((t - Q['comets'] - 0.3) / 0.3) * clamp((Q['L3'] - t) / 0.2)
        if la > 0:
            pill(c, 540, 1180, 440, 64, (20, 30, 70), 0.8 * la); text(c, 'a dirty snowball', 540, 1193, 38, CREAM, la, TF_SB, shadow=False)
        if t >= Q['L3'] - 0.1:
            u = win(t, Q['L3'] - 0.1, Q['rock'])
            py = lerp(-300, 980, eout(u))
            land = t - Q['rock']
            sq = 0.0
            if 0 < land < 0.5: sq = 0.6 * math.sin(land / 0.5 * math.pi) * math.exp(-land * 3)
            elif u < 1: sq = -0.35 * u
            mood = 'grumpy'
            look = (0, 0)
            phae(c, 540, py, 190, t, sq=sq, mood=mood, look=look)
            headline(c, 'THESE COME FROM A', 'ROCK', t, Q['L3'] + 0.1, Q['L4'], y=320)
            la = clamp((t - Q['phaethon']) / 0.3) * clamp((Q['L4'] - t) / 0.2)
            if la > 0:
                pill(c, 540, 1300, 560, 70, (20, 30, 70), 0.85 * la); text(c, 'PHAETHON  ·  ~6 km wide', 540, 1314, 38, CREAM, la, TF_SB, shadow=False)
            # D: shrug + crumbs + question
            if t > Q['L4']:
                for k in range(5):
                    u2 = (t - Q['L4'] - k * 0.35)
                    if u2 > 0:
                        crumb(c, 540 + (k - 2) * 60 + u2 * 30 * (k - 2), 1150 + u2 * u2 * 260, 14, t, seed=k)
                headline(c, 'HOW DOES A ROCK', 'MAKE DUST?', t, Q['L4'] + 0.05, Q['L5'] + 0.2, y=320)
        return
    if t < Q['L9']:
        # G hot near the Sun
        u = win(t, Q['L8'], Q['L8'] + 1.0)
        sun(c, -40, 820, 330, t)
        heat = eio(win(t, Q['L8'] + 0.2, Q['n750']))
        px = lerp(700, 560, eout(u)); py = 1000
        phae(c, px, py, 170, t, heat=heat, sweat=heat, mood='worried', look=(-1, 0), shiver=0.0)
        # heat shimmer lines
        for k in range(4):
            ph = (t * 0.8 + k * 0.25) % 1
            c.drawLine(px - 120 + k * 80, py - 230 - ph * 160, px - 110 + k * 80, py - 260 - ph * 160, paint(GOLD, 0.6 * (1 - ph) * heat, stroke=6))
        headline(c, '', '750 °C', t, Q['n750'] - 0.05, Q['pizza'] - 1.2, y=280, s2=150)
        pa = clamp((t - Q['pizza'] + 1.2) / 0.3) * clamp((Q['L9'] + 0.1 - t) / 0.2)
        if pa > 0:
            headline(c, 'HOTTER THAN A', 'PIZZA OVEN', t, Q['pizza'] - 1.2, Q['L9'] + 0.1, y=320)
            pizza(c, 760, 1360, 100 * back(clamp((t - Q['pizza'] + 1.2) / 0.4)), pa)
            text(c, 'oven ~450 °C', 760, 1530, 46, CREAM, pa, TF_SB)
        return
    if t < Q['L11']:
        # H cold, I crack
        u = win(t, Q['L9'], Q['L9'] + 1.4)
        sun(c, -40 - 500 * eio(u), 820, 330 * (1 - 0.6 * eio(u)), t, a=1 - 0.7 * eio(u))
        cold = eio(win(t, Q['L9'] + 0.5, Q['cold'] + 0.2))
        heat = 1 - eio(win(t, Q['L9'], Q['L9'] + 0.8))
        crack = 0.0
        if t > Q['L10']:
            # hot/cold flicker
            ph = t - Q['L10']
            hot_pulse = math.exp(-((t - Q['hot']) ** 2) / 0.08); cold_pulse = math.exp(-((t - Q['cold2']) ** 2) / 0.08)
            heat = max(heat, hot_pulse); cold = cold * (1 - hot_pulse) + cold_pulse * 0.0
            crack = eout(win(t, Q['cracks'] - 0.1, Q['cracks'] + 0.5))
        sq = 0
        if Q['cracks'] < t < Q['cracks'] + 0.4: sq = 0.35 * math.sin((t - Q['cracks']) / 0.4 * math.pi)
        phae(c, 540, 1000, 190, t, heat=heat, cold=cold, crack=crack, sq=sq, mood='worried', shiver=cold * (1 - crack), look=(0, 1 if crack > 0.3 else 0))
        # snowflakes when cold
        rnd = random.Random(7)
        for k in range(26):
            sx = rnd.uniform(60, 1020); sy = (rnd.uniform(0, H) + t * 80) % H
            c.drawCircle(sx, sy, rnd.uniform(3, 7), paint(ICE, 0.5 * cold))
        headline(c, 'THEN... DEEP', 'COLD', t, Q['L9'] + 0.1, Q['L10'], col2=ICE, y=320)
        headline(c, 'HOT + COLD =', 'CRACK!', t, Q['L10'] + 0.05, Q['L11'], y=320)
        if Q['cracks'] < t < Q['cracks'] + 0.25:
            c.drawRect(skia.Rect.MakeWH(W, H), paint(CREAM, 0.25 * (1 - (t - Q['cracks']) / 0.25)))
        ga = clamp((t - Q['glass'] + 0.2) / 0.3) * clamp((Q['L11'] - t) / 0.2)
        if ga > 0:
            glass(c, 760, 1330, 80, t, ga, clamp((t - Q['glass']) / 0.5))
            text(c, 'hot glass + cold water', 700, 1500, 40, CREAM, ga, TF_SB)
        sa = clamp((t - Q['L10']) / 0.3) * clamp((Q['L11'] - t) / 0.2)
        if sa > 0:
            pill(c, 485, 1570, 520, 66, (20, 30, 70), 0.8 * sa); text(c, "scientists' best idea", 485, 1584, 40, CREAM, sa, TF_SB, shadow=False)
        return
    # J crumbs trail, K Earth drives through, L atmosphere hit
    if t < Q['L13']:
        u = win(t, Q['L11'], Q['L12'])
        # trail ribbon (sweeping arc)
        def arc(s):  # s 0..1 along arc
            ang = math.radians(200 + 140 * s)
            return 540 + math.cos(ang) * 620, 1700 + math.sin(ang) * 1150
        zoom_out = eio(win(t, Q['L11'], Q['L12'] + 0.3))
        c.save(); c.translate(540, 1000); c.scale(1 - 0.35 * zoom_out, 1 - 0.35 * zoom_out); c.translate(-540, -1000)
        tp = skia.Path()
        for i in range(61):
            x, y = arc(i / 60); (tp.moveTo if i == 0 else tp.lineTo)(x, y)
        ta = eio(win(t, Q['L11'] + 0.3, Q['follow'] + 0.8))
        c.drawPath(tp, paint(PINK, 0.25 * ta, stroke=90, ))
        c.drawPath(tp, paint(GOLD, 0.25 * ta, stroke=26))
        # Phae travelling along arc front
        sP = 0.55 + 0.1 * u
        px, py = arc(sP)
        rnd = random.Random(3)
        for k in range(70):
            s0 = rnd.uniform(0.0, sP - 0.02); off = rnd.uniform(-38, 38)
            born = Q['L11'] + rnd.uniform(0, 1.6) * (sP - s0) / sP
            if t < born: continue
            fly = clamp((t - born) / 0.8)
            x, y = arc(lerp(sP, s0, eout(fly)))
            crumb(c, x + off * 0.6, y + off, rnd.uniform(7, 15), t, seed=k)
        phae(c, px, py, 120, t, crack=1.0, mood='grumpy', look=(1, 0))
        c.restore()
        headline(c, 'CRUMBS FOLLOW', 'THE SAME PATH', t, Q['L11'] + 0.05, Q['L12'], y=320)
        if t > Q['L12']:
            # Earth arrives
            v = win(t, Q['L12'], Q['trail'] + 0.3)
            ex, ey = lerp(-250, 351, eout(v)), lerp(1650, 800, eout(v))
            if t > Q['trail']:
                for k in range(14):
                    ph = (t * 1.3 + k / 14) % 1
                    ang = k * 2.4
                    glow(c, 351 + math.cos(ang) * 170 * ph, 800 + math.sin(ang) * 170 * ph, 22, GOLD, 0.8 * (1 - ph))
            earth(c, ex, ey, 140, t)
            headline(c, 'EVERY DECEMBER', 'EARTH DRIVES IN', t, Q['L12'] + 0.05, Q['L13'], col2=(140, 200, 255), y=320)
            if t > Q['trail'] - 0.3:
                pa = clamp((t - Q['trail'] + 0.3) / 0.3)
                pill(c, 540, 1600, 560, 60, (20, 30, 70), 0.8 * pa); text(c, 'mid-December, every year', 540, 1612, 32, CREAM, pa, TF_SB, shadow=False)
        return
    # L: hit the air
    ER = 1500; ecx, ecy = 540, 1550 + ER
    zoom = eout(win(t, Q['L13'], Q['L13'] + 0.6))
    c.drawCircle(ecx, ecy, ER + 70, rgrad(ecx, ecy, ER + 70, [((120, 190, 255), 0.0), ((120, 190, 255), 0.0), ((150, 210, 255), 0.55), ((150, 210, 255), 0)], [0, ER / (ER + 70) - 0.01, ER / (ER + 70) + 0.005, 1]))
    c.drawCircle(ecx, ecy, ER, rgrad(ecx, ecy - ER * 0.2, ER * 1.1, [((70, 150, 240), 1), ((30, 70, 170), 1)]))
    c.save(); c.clipPath(skia.Path().addCircle(ecx, ecy, ER), doAntiAlias=True)
    for (ox, s, sd) in [(-380, 160, 2), (260, 220, 3), (650, 140, 4)]:
        c.drawPath(blob_path(ecx + ox - (t - Q['L13']) * 25, 1700, s, sd, n=8, rough=0.3), paint((96, 200, 120)))
    c.restore()
    rnd = random.Random(9)
    for k in range(90):
        t0 = Q['L13'] + rnd.uniform(-0.6, 4.4); x0 = rnd.uniform(-200, 1100); dur = 1.0
        u = (t - t0) / dur
        if u < 0 or u > 1.6: continue
        ang = 1.05
        hitY = 1490
        y = lerp(-80, hitY, clamp(u)); x = x0 + (y + 80) / math.tan(ang)
        if u < 1:
            crumb(c, x, y, 18, t, seed=k, hot=clamp(u * 1.3 - 0.4))
        else:
            v = (u - 1) / 0.6
            meteor(c, x - 260 * math.cos(ang) * 0.3, y - 260 * math.sin(ang) * 0.3, ang, 420, 0.5 + v, a=1, w=10)
            glow(c, x, y, 120, ORANGE, 0.8 * (1 - clamp(v)))
    # speed counter climbing to 35
    ca = clamp((t - Q['air']) / 0.3) * clamp((Q['L14'] - t) / 0.2)
    if ca > 0:
        val = 35 * eout(clamp((t - Q['air']) / (Q['n35'] - Q['air'] + 0.6)))
        text(c, 'HITS OUR AIR AT', 540, 300, 58, CREAM, ca)
        text(c, '%d km/s' % round(val), 540, 440, 130, YEL, ca)
        if t > Q['burns'] - 0.1:
            pa = clamp((t - Q['burns'] + 0.1) / 0.25)
            pill(c, 540, 600, 420, 70, ORANGE, 0.9 * pa); text(c, '...AND BURNS', 540, 615, 42, (40, 16, 50), pa, shadow=False)

# ---------------- compositor ----------------
GRAIN = [np.random.default_rng(i).integers(0, 255, (H * SS // 2, W * SS // 2), dtype=np.uint8) for i in range(4)]
GRAIN_IMG = []
for g in GRAIN:
    rgba = np.dstack([g, g, g, np.full_like(g, 255)])
    GRAIN_IMG.append(skia.Image.fromarray(np.ascontiguousarray(rgba), colorType=skia.kRGBA_8888_ColorType))

def draw_layer(fn, t):
    s = skia.Surface(W * SS, H * SS); cv = s.getCanvas(); cv.scale(SS, SS); fn(cv, t); return s.makeImageSnapshot()

def frame(t):
    surf = skia.Surface(W * SS, H * SS); c = surf.getCanvas()
    P1, P2 = Q['L5'], Q['L8']   # peel to maths, fold back
    PD = 0.7
    def peel(t0, from_fn, to_fn, edge_col):
        u = eio((t - t0) / PD)
        A = draw_layer(from_fn, t); B = draw_layer(to_fn, t)
        c.drawImage(B, 0, 0)
        # diagonal edge sweeping from bottom-right to top-left
        d = lerp(-0.1, 1.25, u) * (W + H) * SS
        clip = skia.Path();
        clip.moveTo(0, 0); clip.lineTo(max(0, (W + H) * SS - d), 0); clip.lineTo(0, max(0, (W + H) * SS - d)); clip.close()
        c.save(); c.clipPath(clip, doAntiAlias=True); c.drawImage(A, 0, 0); c.restore()
        # curled flap: thin band along the edge
        L = (W + H) * SS - d; band = 90 * SS * math.sin(math.pi * clamp(u))
        fl = skia.Path(); fl.moveTo(L, 0); fl.lineTo(L + band, 0); fl.lineTo(0, L + band); fl.lineTo(0, L); fl.close()
        sh = skia.Path(); sh.moveTo(L + band, 0); sh.lineTo(L + band + 60 * SS, 0); sh.lineTo(0, L + band + 60 * SS); sh.lineTo(0, L + band); sh.close()
        c.drawPath(sh, paint((0, 0, 0), 0.35, blur=20 * SS))
        p = skia.Paint(AntiAlias=True)
        p.setShader(skia.GradientShader.MakeLinear([(L / 2, L / 2), ((L + band) / 2, (L + band) / 2)], [C(edge_col, 1), C((255, 255, 255), 1)]))
        c.drawPath(fl, p)
    if P1 <= t < P1 + PD:
        peel(P1, flat, maths, (200, 190, 230))
    elif P2 <= t < P2 + PD:
        peel(P2, maths, flat, (60, 140, 200))
    elif P1 + PD <= t < P2:
        c.drawImage(draw_layer(maths, t), 0, 0)
    else:
        c.drawImage(draw_layer(flat, t), 0, 0)
    # grain
    gp = skia.Paint(); gp.setAlphaf(0.07); gp.setBlendMode(skia.BlendMode.kOverlay)
    c.drawImageRect(GRAIN_IMG[int(t * FPS) % 4], skia.Rect.MakeWH(W * SS, H * SS), skia.SamplingOptions(), gp)
    # vignette
    c.drawRect(skia.Rect.MakeWH(W * SS, H * SS), rgrad(W * SS / 2, H * SS / 2, H * SS * 0.75, [((0, 0, 0), 0), ((0, 0, 0), 0), ((0, 0, 0), 0.35)], [0, 0.6, 1]))
    return surf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)

if __name__ == '__main__':
    a, b, out = float(sys.argv[1]), float(sys.argv[2]), sys.argv[3]
    step = int(sys.argv[4]) if len(sys.argv) > 4 else 1
    if out.endswith('.png'):
        from PIL import Image
        Image.fromarray(frame(a)[:, :, :3]).resize((540, 960), Image.LANCZOS).save(out); sys.exit()
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', '%dx%d' % (W * SS, H * SS), '-r', str(FPS),
                          '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '16', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    n0, n1 = int(round(a * FPS)), int(round(b * FPS))
    for n in range(n0, n1, step):
        p.stdin.write(frame(n / FPS).tobytes())
    p.stdin.close(); p.wait()
