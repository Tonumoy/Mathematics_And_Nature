# FIX CHAIN #5 · How Do We Know How Far Stars Are? 🌌

YouTube Short: https://youtube.com/shorts/NWouC4_kx7c (public 6 Dec 2026, 7:30 PM IST) · 60 s · Instagram Reel 7:35 PM IST

ESA's Gaia DR4 (2 Dec 2026) released measurements of 2 billion stars. This Short follows the fix chain behind star distances:
every star looks equally far → parallax (thumb blink, Earth in January vs July) → the jump is tiny (a 2 cm coin 6 km away) → Bessel measures 61 Cygni in 1838 (0.314 arcsec; Gaia 0.286) → air makes stars twinkle → Gaia above the air (can measure a jump as small as a coin on the Moon) → twist: that is only ~1 in 100 of the Milky Way's stars.

Maths: distance (parsecs) = 1 / parallax (arcseconds).

## Files
- `galaxy.py` · procedural 3D Milky Way-like model (clumpy log-spiral arms, bar, dust absorption, bloom), particle splatting with numpy + OpenCV
- `lib.py` · star fields, lit textured spheres (Sun, Earth, Moon), HUD text
- `hand.py` · thumbs-up hand silhouette with rim light
- `render.py` · all scenes and the timeline (`python3 render.py vid t0 t1 out.mp4`)
- `mix.py` · voice + music + SFX mix, two-pass loudnorm to -14 LUFS, VO-over-music check per line
- `thumb.py` · cover
- `script.txt`, `timeline.json`, `FACTS.md` (sources + computed numbers), `SEO.md`

The galaxy is our own model, labelled on screen; it is not ESA's image. Narration: AI voice (ElevenLabs). Music: ElevenLabs Music.
