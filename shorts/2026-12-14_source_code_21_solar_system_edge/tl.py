"""Timeline for SC21: VO word times (raw take) / tempo K, camera + uniforms."""
import math, numpy as np
K = 1.07
RAW = {'L01': (0.0, 2.48), 'L02': (3.04, 5.56), 'L03': (5.84, 8.96), 'L04': (9.2, 12.56), 'L05': (12.96, 15.36),
 'L06': (15.76, 20.16), 'L07': (20.64, 24.4), 'L08': (24.88, 26.52), 'L09': (26.72, 29.36), 'L10': (29.76, 33.68),
 'L11': (34.08, 39.04), 'L12': (39.28, 42.96), 'L13': (43.36, 48.4), 'L14': (48.64, 53.32), 'L15': (53.6, 56.8)}
WR = {'four': 18.64, 'ends': 25.92, 'drop': 31.84, 'overnight': 33.04, 'one': 34.88, 'steps121': 36.88, 'windsock': 44.16,
      'swirl': 47.2, 'radio': 50.8, 'day': 52.64, 'send': 53.6, 'between': 23.56, 'wind': 7.68, 'spray': 14.24}
L = {k: (a / K, b / K) for k, (a, b) in RAW.items()}
KW = {k: v / K for k, v in WR.items()}
TOTAL = round(56.8 / K + 0.7, 2)
def S(k): return L[k][0]
def E(k): return L[k][1]
def ss(x): x = min(max(x, 0.0), 1.0); return x * x * (3 - 2 * x)
def pr(t, a, b): return ss((t - a) / max(b - a, 1e-6))
def lerp(a, b, u): return a + (b - a) * u
D0 = np.array([0.62, 0.72, 0.40]); D0 /= np.linalg.norm(D0)
VP = D0 * 1.03
_tan = np.cross(D0, [0, 0, 1.0]); _tan /= np.linalg.norm(_tan); _b = np.cross(D0, _tan)
F0_POS = VP + _tan * 0.042 + D0 * 0.008 + _b * 0.012
F0_TGT = VP - D0 * 0.004
def key(pos, tgt): pos, tgt = np.array(pos, float), np.array(tgt, float); v = pos - tgt; d = np.linalg.norm(v); return (tgt, v / d, d)
side = np.cross(D0, [0, 1, 0]); side /= np.linalg.norm(side)
KF = [  # (time, (tgt, dir, dist), fov)
 (0.0, key(F0_POS, F0_TGT), 1.4),
 (2.2, key(F0_POS + (F0_POS - F0_TGT) * 0.25, F0_TGT), 1.4),
 (4.0, key(VP * 0.95 + (F0_POS - F0_TGT) / 0.037 * 0.9 + D0 * 0.5, VP * 0.85), 1.45),
 (S('L03') + 1.6, key([3.1, 1.7, 2.7], [0, 0, 0]), 1.55),
 (S('L04') + 0.2, key([3.0, 1.4, 2.9], [0, 0, 0]), 1.55),
 (E('L06'), key([2.7, 1.1, 3.2], [0, 0, 0]), 1.55),
 (E('L08'), key([3.0, 1.3, 3.0], [0, 0, 0]), 1.55),
 (S('L09') + 1.5, key(VP * 0.62 + side * 2.7 + np.array([0, 0.5, 0]), VP * 0.62), 1.5),
 (E('L11'), key(VP * 0.6 + side * 2.8 + np.array([0, 0.6, 0.2]), VP * 0.6), 1.5),
 (S('L12') + 1.4, key([3.0, 2.4, 3.4], [-0.9, 0, 0]), 1.55),
 (E('L13'), key([2.6, 2.0, 3.6], [-0.9, 0.1, 0]), 1.55),
 (S('L14') + 0.6, key(VP * 0.5 + side * 2.8 + np.array([0, 0.8, 0]), VP * 0.45), 1.55),
 (S('L15') + 0.4, key(VP * 0.5 + side * 2.8 + np.array([0, 0.8, 0]), VP * 0.5), 1.55),
 (TOTAL - 0.35, key(F0_POS, F0_TGT), 1.4),
 (TOTAL + 1, key(F0_POS, F0_TGT), 1.4)]
def cam(t):
    for i in range(len(KF) - 1):
        a, b = KF[i], KF[i + 1]
        if a[0] <= t <= b[0]:
            u = ss((t - a[0]) / max(b[0] - a[0], 1e-6))
            ta, da, la = a[1]; tb, db, lb = b[1]
            tg = ta + (tb - ta) * u
            dr = da + (db - da) * u; dr /= np.linalg.norm(dr)
            dist = math.exp(math.log(la) + (math.log(lb) - math.log(la)) * u)
            return tg + dr * dist, tg, lerp(a[2], b[2], u)
    t_, d_, l_ = KF[-1][1]; return t_ + d_ * l_, t_, KF[-1][2]
def uni(t):
    pos, tgt, fov = cam(t)
    elong = pr(t, KW['windsock'] - 1.6, KW['windsock'] + 0.4) * (1 - pr(t, S('L14') + 0.5, S('L14') + 2.0))
    swirl = pr(t, KW['swirl'] - 0.6, KW['swirl'] + 0.6) * (1 - pr(t, S('L14') + 0.5, S('L14') + 2.0))
    dim = 0.6 * pr(t, S('L05') - 0.2, S('L05') + 0.4) * (1 - pr(t, E('L08') - 0.2, E('L08') + 0.4))
    dim = max(dim, 0.45 * pr(t, S('L10') - 0.2, S('L10') + 0.3) * (1 - pr(t, E('L10') + 0.2, E('L10') + 0.6)))
    flash = math.exp(-((t - KW['ends'] - 0.15) / 0.35) ** 2)
    pulse = -1.0
    if KW['radio'] - 0.3 <= t <= E('L14') + 1.2: pulse = 1.03 * pr(t, KW['radio'] - 0.3, KW['day'] + 0.4) + 0.001
    shellB = 1.0 + 0.6 * pr(t, S('L07'), E('L07'))*(1-pr(t,E('L08'),E('L08')+0.6))
    return dict(T=t, camPos=list(pos), camTgt=list(tgt), fov=fov, elong=elong, swirl=swirl, wind=0.0, shellB=shellB,
                dimAll=dim, probeOn=1.0, pulse=pulse, edgeFlash=flash, vpos=list(VP), vscale=0.004, sunSize=0.012)
def project(X, t, W=1080, H=1920):
    pos, tgt, fov = cam(t); X = np.asarray(X, float)
    f = tgt - pos; f /= np.linalg.norm(f); r = np.cross(f, [0, 1, 0]); r /= np.linalg.norm(r); u = np.cross(r, f)
    v = X - pos; z = v @ f
    if np.ndim(z) == 0:
        if z <= 1e-6: return None
        return (W / 2 + (v @ r) / z * fov * H, H / 2 - (v @ u) / z * fov * H, z)
    return np.stack([W / 2 + (v @ r) / z * fov * H, H / 2 - (v @ u) / z * fov * H, z], -1)
if __name__ == '__main__':
    print('TOTAL', TOTAL, 'frames', int(TOTAL * 30)); print({k: (round(a, 2), round(b, 2)) for k, (a, b) in L.items()})
