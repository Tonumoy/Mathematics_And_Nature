# Jin (1997) recharge oscillator — the textbook 2-equation El Nino model.
# T = east-Pacific temperature anomaly, h = west-Pacific warm-water depth anomaly.
# dT/dt = R*T + gamma*h - eps*T^3 ;  dh/dt = -r*h - alpha*b*T ;  R = gamma*b - c ; b = b0*mu
# Time unit = 2 months; T unit = 7.5 C; h unit = 150 m (Jin 1997 scalings).
import numpy as np
C, GAM, R_, ALPHA, B0, EPS = 1.0, 0.75, 0.25, 0.125, 2.5, 0.0
def run(mu, n=4000, dt=0.01, T0=0.12, h0=0.0, eps=EPS):
    T, h = T0, h0; out = np.zeros((n, 2))
    b = B0 * mu; R = GAM * b - C
    for i in range(n):
        dT = R * T + GAM * h - eps * T ** 3
        dh = -R_ * h - ALPHA * b * T
        T += dT * dt; h += dh * dt
        out[i] = T, h
    return out
MU_CRIT = (R_ + C) / (GAM * B0)   # 0.667: swings neither grow nor die
if __name__ == "__main__":
    for mu in (0.55, MU_CRIT, 0.80):
        o = run(mu, eps=0.6 if mu > MU_CRIT else 0)
        print(round(mu, 3), "max T (C):", round(np.abs(o[-1000:, 0]).max() * 7.5, 2))
    # period (years) at critical
    o = run(MU_CRIT, 20000); s = np.sign(o[:, 0]); z = np.where(np.diff(s) > 0)[0]
    print("period yrs:", round(np.diff(z).mean() * 0.01 * 2 / 12, 2))
