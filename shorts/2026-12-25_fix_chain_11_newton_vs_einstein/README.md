# Newton vs Einstein: Who Was Right? (FIX CHAIN #11)
One orbit, redrawn by each fix: Newton's closed loop, Mercury's 43 leftover arcseconds, the planet Vulcan that never was, Einstein's bent space, and 180 simulated laps of the star S301.

- YouTube: https://youtube.com/shorts/WzdgUN4F9ag
- Maths: extra turn per lap = 6πGM / c²a(1 − e²). Mercury: 42.98 arcseconds a century. S301: 2.0 degrees a lap (a prediction, not measured yet).
- `render.py` ink pages and the physics · `render3.py` timing and camera · `solid.py` the lit 3D world, with light bent around the black hole ray by ray (GLSL) · `render4.py` the final film · `mix_v4.py` the sound mix (voice and music files are not included).

Run: `sh fonts.sh`, then `python3 render4.py video 0 1500 film.mp4`. Needs numpy, numba, opencv, pillow, moderngl. Sources: `FACTS.md`.
