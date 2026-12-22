# How Do You Kill a Superbug? (FIX CHAIN #10)

A 55 s Short: penicillin, resistance, new drugs, resistance again, phages, and phages written with AI.

**Watch:** https://youtube.com/shorts/XtNRV2emBbU

| File | What it does |
|---|---|
| `sim.py` | Agent model of rod-shaped bacteria that grow, split and push each other apart |
| `cells.py` | Draws the cells as lit 3D capsules (numba) |
| `render.py` | Timeline, charts, penicillin molecule, counters, captions, compositing |
| `vo.py`, `mix.py` | Voice timing, music bed and loudness |
| `thumb.py` | Cover |
| `FACTS.md`, `SEO.md` | Sources and publishing text |

Maths: N = 2^(minutes/20), ideal growth. Data: CDC resistance dates, WHO GLASS 2025, King et al., Science 2026.

Stills and two clips are AI-generated illustrations and are not included, so `render.py` needs your own images in `img/`.
Run: `pip install numpy numba opencv-python pillow scipy rdkit soundfile librosa pyloudnorm`, then `python sim.py`, `python vo.py`, `python render.py video 0 1651 out.mp4`.
