# FIX CHAIN #3 timeline: voice lines -> scene windows (measured if vo/Lxx.mp3 exists, else estimated)
import os, subprocess, json
HERE = os.path.dirname(os.path.abspath(__file__))
LINES = {
 'L01': "Right now, this patch of ocean has a fever. Two and a half degrees too hot. And it can dry up rain across the planet.",
 'L02': "1877. India's monsoon failed. Millions starved, and nobody knew why.",
 'L03': "Fix: send a mathematician. Gilbert Walker crunched decades of weather records by hand.",
 'L04': "He found a see-saw: air pressure over the Pacific rocks, and India's rain rocks with it.",
 'L05': "Problem: he couldn't explain why. For forty-five years, nobody could.",
 'L06': "Fix: 1969. Jacob Bjerknes. Winds push warm water west. When they weaken, it sloshes east, and that weakens the wind more.",
 'L07': "Turn that feedback up a little, and calm wobbles become giant swings.",
 'L08': "Problem: 1982. The biggest El Niño on record so far, and nobody spotted it until it had nearly peaked.",
 'L09': "Fix: nearly seventy buoys across the Pacific, watching the warm water every day since 1994.",
 'L10': "That's how we saw this one coming: about an eighty percent chance it stays strong into 2027.",
 'L11': "We can see it now. We can't stop it. Every fix made a new problem.",
 'L12': "Next chain: how did we beat the dark?",
}
GAP = {'L01': 0.25, 'L02': 0.3, 'L04': 0.25, 'L05': 0.3, 'L06': 0.2, 'L07': 0.3, 'L08': 0.25, 'L09': 0.25, 'L10': 0.3, 'L11': 0.3}

def dur(k):
    p = os.path.join(HERE, 'vo', k + '.mp3')
    if os.path.exists(p):
        return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p]))
    w = len(LINES[k].split())
    return w / 2.75 + 0.2 + 0.15 * LINES[k].count(".")

TL = {}; t = 0.0
for k in LINES:
    d = dur(k); TL[k] = (t, t + d); t += d + GAP.get(k, 0.2)
T = TL['L12'][1] + 0.9
s = lambda k: TL[k][0]; e = lambda k: TL[k][1]
SCENES = [
 ('hook',    0.0,       s('L02')),
 ('india',   s('L02'),  s('L03')),
 ('walker',  s('L03'),  s('L05')),
 ('why',     s('L05'),  s('L06')),
 ('bjerknes', s('L06'), s('L07')),
 ('dial',    s('L07'),  s('L08')),
 ('y1982',   s('L08'),  s('L09')),
 ('buoys',   s('L09'),  s('L10')),
 ('now',     s('L10'),  s('L11')),
 ('end',     s('L11'),  T),
]
if __name__ == '__main__':
    for k, (a, b) in TL.items(): print(k, round(a, 2), round(b, 2))
    print('T', round(T, 2), 'words', sum(len(v.split()) for v in LINES.values()))
