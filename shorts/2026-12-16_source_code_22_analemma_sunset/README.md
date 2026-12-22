# SOURCE CODE #22 — Why Is the Earliest Sunset Before the Solstice? ☀️

Photograph the Sun at the same clock time every day for a year and it draws a figure eight: the **analemma**. This Short draws Delhi's real one and uses it to explain why the year's earliest sunset (1-2 Dec 2026) comes three weeks before the shortest day (22 Dec).

- `ana.py` — Sun azimuth/elevation at 12:00 IST for every day of 2027 (NOAA solar-position algorithm via `astral`), gnomonic projection -> `ana_delhi_1200.json`
- `render.py` — 1080x1920 compositor: AI-generated stills (Ken Burns) + our own data layers (analemma, sunset/daylight chart, Sun-noon counter, solar-day-length chart, orbit, equation-of-time x-ray, captions)
- `tighten5.py` — trims/splices the ElevenLabs voiceover and writes line timings
- `mix.py` — voice + music + SFX mix, loudness to -14 LUFS
- `thumb.py` — cover from the Short's own frame
- `FACTS.md` — every number with its source and the line-by-line shot list; `SEO.md` — YouTube + Instagram text

Equation of time (minutes) ≈ 9.87 sin 2B − 7.53 cos B − 1.5 sin B, B = 360°/365 × (day − 81).

Images: AI-generated illustrations (labelled on screen). Voice and music: ElevenLabs. Everything else is code in this folder.
