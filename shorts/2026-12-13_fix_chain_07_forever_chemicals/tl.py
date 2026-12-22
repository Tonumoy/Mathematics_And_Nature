"""Timeline: line times from Scribe word timings / atempo 1.07, plus 3D uniforms(t)."""
import math
K = 1.07
RAW = {  # line: (start, end) seconds in the raw take (v2 take, Scribe 13 Dec)
 'L01': (0.08, 4.68), 'L02': (4.72, 8.84), 'L03': (8.88, 11.00), 'L04': (11.04, 15.63), 'L05': (15.65, 22.04),
 'L06': (22.08, 25.85), 'L07': (25.92, 28.92), 'L08': (29.04, 33.49), 'L09': (33.55, 36.25), 'L10': (36.32, 39.48),
 'L11': (39.52, 44.17), 'L12': (44.24, 47.32), 'L13': (47.36, 51.94), 'L14': (52.06, 57.31), 'L15': (57.44, 62.08)}
L = {k: (a / K, b / K) for k, (a, b) in RAW.items()}
W_ = {'forever': 20.16, 'blood': 28.56, 'seventy': 32.32, 'half': 34.32, 'thousands': 36.64, 'sponge2': 42.56,
 'broke': 46.44, 'eighty': 50.0, 'fifty': 55.68, 'fix': 57.76, 'send': 59.6, 'sixth': 0}
KW = {k: v / K for k, v in W_.items()}
TOTAL = round(62.08 / K + 0.6, 2)
def S(k): return L[k][0]
def E(k): return L[k][1]
def ss(x): x = min(max(x, 0.0), 1.0); return x * x * (3 - 2 * x)
def pr(t, a, b): return ss((t - a) / max(b - a, 1e-6))
def lerp(a, b, u): return a + (b - a) * u
def vl(a, b, u): return [lerp(x, y, u) for x, y in zip(a, b)]

# kitchen camera keys (t, pos, tgt, fov). Pan at origin, glass at (-15.5,0,7) (appears screen-right)
HERO = ([3, 21, -25], [0.5, 0.8, 1.0], 1.55)
WIDE = ([-9, 30, -38], [-6, 2.0, 3.5], 1.5)
GLASS = ([-9, 10, -13], [-15.5, 4.0, 7.0], 1.45)
KK = [
 (0.0, [2, 19, -23], HERO[1], 1.55), (4.4, [5, 22, -27], HERO[1], 1.55),
 (S('L04') - 0.3, [4, 17, -20], HERO[1], 1.55), (S('L04') + 1.0, [0.5, 6, -5], [-0.5, 0.4, 1.0], 1.7),
 (S('L06') - 0.01, WIDE[0], WIDE[1], WIDE[2]), (S('L06') + 0.3, WIDE[0], WIDE[1], WIDE[2]),
 (E('L06') + 0.2, GLASS[0], GLASS[1], GLASS[2]), (E('L10'), [-10, 11, -15], GLASS[1], 1.45),
 (S('L11') + 0.6, [-8, 13, -17], [-15.5, 6.5, 7.0], 1.35), (E('L11'), [-9, 12, -16], [-15.5, 6.0, 7.0], 1.4),
 (S('L15') - 0.01, HERO[0], HERO[1], HERO[2]), (TOTAL - 0.5, [2, 19, -23], HERO[1], 1.55), (TOTAL + 1, [2, 19, -23], HERO[1], 1.55)]
def kcam(t):
    for i in range(len(KK) - 1):
        a, b = KK[i], KK[i + 1]
        if a[0] <= t <= b[0]:
            u = ss((t - a[0]) / max(b[0] - a[0], 1e-6))
            return vl(a[1], b[1], u), vl(a[2], b[2], u), lerp(a[3], b[3], u)
    return KK[-1][1], KK[-1][2], KK[-1][3]

def mol_weight(t):
    """0 = kitchen, 1 = molecule; crossfades."""
    a = pr(t, S('L04') + 0.6, S('L04') + 1.2) * (1 - pr(t, E('L05') - 0.4, E('L05') + 0.15))
    b = pr(t, S('L12') - 0.1, S('L12') + 0.5) * (1 - pr(t, E('L14') - 0.5, E('L14') + 0.05))
    return max(a, b)

def kitchen_u(t):
    pos, tgt, fov = kcam(t)
    # coat: on at start (hero), off during L02 (1938 rewind), sweeps on in L03, on afterwards
    off = pr(t, S('L02') - 0.2, S('L02') + 0.5)
    on = pr(t, S('L03') - 0.4, E('L03') - 0.1)
    coat = 1 - off + off * on
    stick = off * (1 - pr(t, S('L03') + 0.3, E('L03')))
    # egg glides in a slow loop when coated (alive at frame 0)
    ang = t * 0.55
    glide = 1 - stick
    ex = -1.5 + glide * 2.2 * math.sin(ang); ez = 0.5 + glide * 1.6 * math.sin(ang * 1.3 + 0.7)
    # loop: last 1.2 s ease egg to frame-0 position
    lp = pr(t, TOTAL - 1.4, TOTAL - 0.1)
    ex = lerp(ex, -1.5, lp); ez = lerp(ez, 0.5 + 1.6 * math.sin(0.7), lp)
    drip = 0.0
    dots = 0.0
    dots = lerp(dots, 0.75, pr(t, S('L06') + 0.6, E('L06') + 0.3))
    dots = lerp(dots, 0.38, pr(t, S('L08') + 0.5, E('L09')))
    dots = lerp(dots, 1.0, pr(t, S('L10'), E('L10')))
    filt = pr(t, S('L11') - 0.2, S('L11') + 0.9)
    pull = pr(t, S('L11') + 0.8, KW['sponge2'] - 0.2)
    dots *= 1 - 0.85 * pull
    dots *= 1 - pr(t, S('L15') - 0.6, S('L15'))
    filt *= 1 - pr(t, S('L15') - 0.6, S('L15'))
    return dict(T=t, mode=0.0, camPos=pos, camTgt=tgt, fov=fov, coat=coat, eggStick=stick, eggPos=[ex, 0.75, ez],
                dots=dots, filt=filt, filtFill=pull, drip=drip, steam=1.0 - 0.6 * stick)

def mol_u(t):
    second = t > S('L10')
    if not second:
        u = pr(t, S('L04'), E('L05'))
        cp = vl([2, 7, -38], [5, 3, -29], u)
        return dict(T=t, mode=1.0, camPos=cp, camTgt=[0, 0, 0], fov=1.45, pd=0.0, fstrip=0.0,
                    glowF=0.6 + 0.6 * pr(t, KW['forever'] - 0.3, KW['forever'] + 0.5))
    u = pr(t, S('L12'), E('L14'))
    cp = vl([-4, 5, -32], [3, 2, -28], u)
    return dict(T=t, mode=1.0, camPos=cp, camTgt=[0, -1.0, 0], fov=1.4, pd=pr(t, S('L12'), S('L12') + 1.4),
                fstrip=0.92 * pr(t, KW['eighty'] - 1.8, KW['eighty'] + 1.6), glowF=1.0)
