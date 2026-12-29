# SOURCE CODE #25: Why Does the Moon Look So Huge? 🌕

The rising Moon looks giant, yet it is almost the same size all night and slightly *farther* away at moonrise. This Short shows it with real JPL distances and NASA's own map of the Moon.

- `data.py`: NASA/JPL Horizons numbers (Moon from Delhi on 24-25 Dec 2026, every full Moon of 2026)
- `moon.py`: full Moon rendered from the LRO colour map and normal map with a Lommel-Seeliger surface
- `lib.py`: sky matte, camera, Moon compositing, rotating Earth, text overlays
- `render.py`: the scenes, 1080x1920 at 30 fps
- `vo.py`, `mix.py`, `thumb.py`: voice timing, sound mix, cover
- `FACTS.md`: every number with its source; `SEO.md`: YouTube and Instagram text

Angular width = 2 atan(1737.4 km / distance).

The scripts expect the AI stills and the texture files in `img/`; these are not in the repo. Moon and Earth textures: CelestiaProject/CelestiaContent `textures/hires`.

Rooftop, hands, road and head are AI-generated illustrations. Voice and music: ElevenLabs. Everything else is code in this folder.
