# FC#3 mix: VO on measured timeline + ElevenLabs music (ducked 8 dB), highpass 30 Hz; loudnorm done by ffmpeg two-pass
import numpy as np, subprocess, os, sys, wave
import timeline3 as X
SR = 48000; T = X.T; take = sys.argv[1]
def load(p, ch):
    return np.frombuffer(subprocess.check_output(['ffmpeg', '-loglevel', 'error', '-i', p, '-f', 's16le', '-ac', str(ch), '-ar', str(SR), '-']), np.int16) / 32767.
n = int((T + 0.05) * SR); vo = np.zeros(n)
for k in X.LINES:
    x = load(f'vo/{k}.mp3', 1); x = x / np.abs(x).max() * 0.9
    i = int(X.TL[k][0] * SR); vo[i:i + len(x)] += x[:n - i]
m = load(f'music{take}.mp3', 2).reshape(-1, 2)
if len(m) < n:   # loop the tail with a crossfade if the take is short
    xf = int(2.0 * SR); need = n - len(m) + xf
    seg = m[-need - xf:-xf] if need + xf < len(m) else m[:need]
    seg = seg[:need].copy(); seg[:xf] *= np.linspace(0, 1, xf)[:, None]
    m2 = m.copy(); m2[-xf:] *= np.linspace(1, 0, xf)[:, None]
    m = np.concatenate([m2[:-xf], m2[-xf:] + seg[:xf], seg[xf:]])
m = m[:n]
env = np.convolve((np.abs(vo) > 0.01).astype(float), np.ones(int(0.25 * SR)) / int(0.25 * SR), 'same').clip(0, 1)
env = np.convolve(env, np.ones(int(0.15 * SR)) / int(0.15 * SR), 'same')
m = m / np.abs(m).max() * 0.5 * (10 ** (-8.0 * env / 20))[:, None]
fo = int(1.0 * SR); m[-fo:] *= np.linspace(1, 0.35, fo)[:, None]
mix = np.clip(m + vo[:, None], -1, 1)
w = wave.open(f'mix{take}_raw.wav', 'w'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype(np.int16).tobytes()); w.close()
print('ok', take, round(T, 2))
