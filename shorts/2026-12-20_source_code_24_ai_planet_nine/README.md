# SOURCE CODE #24 — An AI Was Asked to Find Planet 9. It Found This 🪐

A 51-second Short about how an AI found a dwarf-planet candidate (TESS TNO-2) hiding in NASA TESS telescope photos, and the maths that made the faint dot appear: **shift-and-stack**.

## What the code does
- `scene.glsl` — fragment shader (run headless with moderngl/EGL):
  - a simulated TESS-like star field with detector pixels and Gaussian noise whose size falls as **σ/√N** for N stacked frames;
  - stars that smear into trails when frames are **shifted** to follow a moving object, while the object itself condenses into a sharp dot (the real effect of shift-and-stack);
  - a 3D deck of photo cards, a procedural icy world, a true-scale Moon / Pluto / candidate line-up, and a star sky.
- `render.py` — the timeline: camera moves, karaoke captions synced to the narration's word timestamps, counters (photos stacked, ×√N clarity, routes tried), the AI prompt terminal, orbit diagram, bloom + vignette; streams frames to ffmpeg.
- `gl.py` — tiny moderngl wrapper. `thumb.py` — the cover. `mix.sh` — voice + music + SFX mix, two-pass loudnorm to −14 LUFS.

## The maths
Stack N frames: the object's light adds up ×N, random noise only ×√N, so the signal-to-noise ratio grows ×√N (≈31 for 1,000 frames, ideal case).

## Facts and sources
See `FACTS.md`. Primary: Nolan Koblischke, "A new dwarf planet hidden in public data", Anthropic, 8 Dec 2026; Han, T. et al. (MIT), arXiv:2611.18452.
Telescope frames are simulated (not real pixels); the orbit shape is illustrative. Narration and music: ElevenLabs. The AI in the story is Claude (Anthropic); this Short was also made with Claude.

Run: `pip install moderngl numpy pillow` · `python3 render.py video 0 51.2 out.mp4` · `./mix.sh music.mp3 mix.wav`
