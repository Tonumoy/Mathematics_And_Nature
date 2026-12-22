# FIX CHAIN #4 — Why Did Pacifica Pier Fall Into the Sea? 🌊

YouTube Short (1 Dec 2026): https://youtube.com/shorts/LtaeT8CIUd8

One 3D pier, rebuilt by every fix: wood → shipworm (a clam) → creosote tar → concrete + steel → chloride rust swells and cracks → sea +10 in since 1900 (NOAA 9414290) → a wave twice as tall carries 4× the energy (E = ρgH²/8) → the end breaks (25 Nov 2026).

## How it is made
- `scene.glsl` — fragment-shader ray-marcher: ocean height field (Fresnel sky reflection, foam), SDF pier (deck, rails, lamps, piles; wood/concrete/tar/rust/shipworm uniforms), breaking-end transform, volumetric spray.
- `gl.py` — headless OpenGL (moderngl + EGL, Mesa llvmpipe; no GPU needed).
- `render.py` — the timeline: camera keyframes + uniforms per voice line, captions, chain HUD, cut-away insets (shipworm tunnels, rust in a pile, NOAA chart, 1 block vs 2×2 blocks). `python3 render.py 1080 1920 30 out.mp4 [t0 t1]`.
- `mix.py` — voice + music (side-chain ducked) + SFX, two-pass loudnorm to −14 LUFS.
- `thumb.py` — cover rebuilt from the render.
- `sf_msl_annual.txt` — NOAA CO-OPS San Francisco annual mean sea level (ft, MSL datum) used for the chart.
- `FACTS.md` — every on-screen fact with its source. `SEO.md` — title, description, captions.

Narration: AI voice (ElevenLabs). Music: ElevenLabs Music (original).
