# SOURCE CODE #20 · Why Do the Geminids Come From a Rock? 🌠

YouTube Short: https://youtube.com/shorts/e6zbkpEBxho · 51 s · 12 Dec 2026

The Geminids come from asteroid **3200 Phaethon**, not a comet. This Short is drawn entirely in code in a flat-vector style. Our own cast (Phae the grumpy cracked rock, dust-crumb kids, a calm Earth) tells the story. The cartoon world then peels away to the real maths: Phaethon's orbit from the NASA JPL Small-Body Database, drawn with

    r = a(1 − e²) / (1 + e cos θ),   a = 1.27 AU,  e = 0.89,  q = 0.14 AU

The dot moves with real Kepler timing (fast near the Sun). The ellipse "stretches" from e = 0 to 0.89 like a rubber band.

| File | What it does |
|---|---|
| `lib.py` | flat-vector drawing kit (skia): characters, sky, meteors, rooftop scene, glow, grain |
| `render.py` | timeline + scenes, maths layer, page-peel transition; renders 2160×3840 at 30 fps |
| `tighten.py` | trims voice gaps, maps script cue times |
| `mix.py` | voice + music + SFX mix, two-pass loudnorm to −14 LUFS |
| `thumb.py` | cover built from the same scene code |
| `fk.py` | readability check (Flesch-Kincaid) of the script |
| `FACTS.md` | every number with its source |
| `SEO.md` | title, description, tags, captions |

Run: `python3 render.py 0 51 out.mp4` (needs `skia-python`, `numpy`, `ffmpeg`, Poppins + JetBrains Mono fonts).

Narration: AI voice (ElevenLabs). Music: original (ElevenLabs Music). No AI images: every frame is drawn by this code.
