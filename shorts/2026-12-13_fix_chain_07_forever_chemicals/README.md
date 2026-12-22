# FIX CHAIN #7 · Why Can't We Destroy Forever Chemicals? 🍳🧪

YouTube Short: https://youtube.com/shorts/D_SHfVRlxM8 · 58.5 s · 13 Dec 2026

One hero object, a non-stick pan, is rebuilt by every link of the chain: a 1938 lab accident gives PTFE -> fluorine wraps carbon like armour (the C–F bond, strongest in organic chemistry) -> the whole PFAS family barely breaks down -> factories release it into water and people -> the worst two are phased out -> thousands of others take their place -> carbon filters catch them but stay full -> 2026: hydrogen on palladium threads strips 83% of the fluorine -> palladium costs ~$50,000 a kilo.

Open data on screen: CDC NHANES blood PFOS geometric means 1999–2018 (30.3 -> 4.25 ng/mL, −86%; PFOA −73%), and the body half-life curve (Olsen et al. 2007): amount left = start × ½ every ~4 years.

| File | What it does |
|---|---|
| `scene.glsl` | raymarched kitchen: pan with radial PTFE coat wipe, egg, glass with glowing PFAS dots, carbon filter |
| `scene_mol.glsl` | raymarched PFAS chain (carbon spine + fluorine shell), fluorine strip-off, palladium fibres + hydrogen bubbles |
| `gl.py` | moderngl/EGL renderer (headless, llvmpipe) |
| `tl.py` | voice-timed timeline: line times from word timestamps, camera keys, scene parameters |
| `r3d.py` | renders the 3D layer (crossfades kitchen <-> molecule) |
| `comp.py` | overlays: chain HUD, captions, CDC chart, half-life curve, counters, bloom |
| `mix.py` | voice + music + SFX, sidechain ducking, two-pass loudnorm |
| `build.sh` | composite + encode 1080p and 4K |
| `thumb.py` | cover from the same scene |
| `FACTS.md` / `SEO.md` | every number with its source / title, description, tags, captions |

Run: `python3 r3d.py 1080 1920 30 0 1759 f3d && ./build.sh` (needs `moderngl`, `numpy`, `Pillow`, `ffmpeg`, Poppins fonts).

Narration: AI voice (ElevenLabs). Music: original (ElevenLabs Music). No footage, no AI images: every frame is rendered by this code.
