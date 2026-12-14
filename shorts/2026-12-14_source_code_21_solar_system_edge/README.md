# SOURCE CODE #21 — Where Does the Solar System End? 🌌🛰️

YouTube Short: https://youtube.com/shorts/FkA77w3SIdI · Instagram Reel: https://www.instagram.com/reel/Dg7rj7Bz9ZS/

Voyager 1 flew out of the Sun's bubble (the heliosphere) on 25 Aug 2012, ~121 AU from the Sun. This Short explains the edge with one continuous 3D camera move, the inverse-square law (push ∝ 1/r²), a chart of **real NASA SPDF Voyager 1 data** (low-energy protons from the Sun dropping sharply at the crossing), and NASA IMAP's Dec 2026 map (windsock shape, a possible swirl at the edge).

## Files
| File | What it does |
|---|---|
| `scene.glsl` | GLSL ray-marcher: volumetric heliosphere shell (round -> windsock), solar wind, filament swirl, radio pulse, procedural Voyager 1 (SDF), starfield |
| `gl.py` | moderngl EGL renderer (headless, CPU llvmpipe) |
| `tl.py` | timeline: voiceover line times, camera keyframes (log-distance zoom), shader uniforms, 3D->screen projection |
| `r3d.py` | renders the 3D frames (540x960) |
| `comp.py` | overlays: captions, x-ray spray diagram, 1/r² curve, real-data chart, 121 steps, IMAP labels |
| `data_v1.py` | NASA SPDF `voyager1_daily.asc` 2012 extract (distance AU, LECP 0.57-1.78 MeV, CRS 133-155 MeV) |
| `mix.py` | voice + music + SFX mix, two-pass loudnorm |
| `thumb.py` | cover |
| `FACTS.md`, `SEO.md` | sources and publishing text |

Narration: AI voice (ElevenLabs). Music: ElevenLabs Music (instrumental). Picture: our own code render; bubble and probe are illustrations, not to scale.
