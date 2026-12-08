# FIX CHAIN #6 — How NASA Took One Photo of 300 Million Stars 🔭

YouTube Short (8 Dec 2026): https://youtube.com/shorts/q3x1VRydSCk

NASA's Roman Space Telescope released its first images on 7 Dec 2026, including a 10-gigapixel picture of the Milky Way's core with about 300 million stars. This Short tells it as a chain of 4 problems and 4 fixes: a wider view (18 sensors), infrared to see through dust, flying to L2 to stay cold, and a coronagraph to block starlight.

## Assets
- Galaxy-core picture: NASA/STScI Roman Milky Way core mosaic (public domain, NASA).
- Telescope: NASA's official Roman 3D model (science.nasa.gov 3D resources), lit and animated with our own moderngl renderer (`mesh.py`).
- Illustrations (visible-light view, Sun–Earth–L2 diagram, star + planets, overlays) are drawn by `render.py` and labelled on screen.

## Files
- `render.py` – scene timeline and compositor (frames at 1080x1920, 30 fps)
- `mesh.py` – OpenGL rasteriser for the NASA STL with simple PBR-like shading
- `vo_build2.py` – voice timing (gap tightening, word map)
- `mix.py` – music bed + voice + SFX mix, loudness to -14 LUFS
- `thumb.py` – cover
- `FACTS.md`, `SEO.md`, `script.txt`, `timeline.json`

Narration: AI voice (ElevenLabs). Music: ElevenLabs Music (original).
