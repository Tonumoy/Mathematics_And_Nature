# SOURCE CODE #19 — Does Chernobyl's Black Mould Eat Radiation? ☢️🍄

51 s YouTube Short / Instagram Reel (Coded Cosmos, 7 Dec 2026).
- `render.py`: own 2D/2.5D renderer. A space-colonisation growth model grows the mould (each tip steers toward nearby attraction points plus a pull toward the radioactive speck), drawn at 2x with rim light, bloom and a procedural lit concrete wall. Eight scenes timed to the voice (`timeline.json`): wall, reactor walls, three dishes (radiotropism, 2 of 3 lean), melanin x-ray, black vs pale, ISS dish + growth chart, Mars dome, loop back to frame 0.
- `f0.py`: frame-0 candidates; `thumb.py`: cover rebuilt from the render.
- `mix.py`: voice + music (pre-normalised, ducked) + SFX, two-pass loudnorm to −14 LUFS.
- Facts and sources: `FACTS.md` (Dadachova 2007, Dadachova & Casadevall 2008, Averesch 2022). Script: `script.txt`. Title/description/caption: `SEO.md`.
- Honest line: eating radiation (radiosynthesis) and a living space shield are NOT proven.

Run: `python3 render.py frames 0 1539 out.mp4` (needs numpy, scipy, Pillow, ffmpeg; Poppins fonts path in `FD`).
