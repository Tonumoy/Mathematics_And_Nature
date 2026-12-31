# Millions of People Use This Planet as a Clock
Jupiter moves about one twelfth of the sky a year. The film draws the sky as a clock with Jupiter as the hand, and shows how that hand sets the date of the Haridwar Kumbh Mela. 97 s, 1080x1920 (4K upload), 30 fps.
YouTube: https://youtube.com/shorts/VszhR0Bg66Q

Files: `film.py` (every shot, timed to `words.json`) · `gl.py` (Jupiter, Earth and the clock, GLSL) · `zod.py` (the 12 constellations from real star positions) · `figs.py` (places the engraved pictures behind the stars, saved in `figs.npz`) · `check_sky.py` (compares the drawn stars with a star catalogue) · `iss.py`, `iss2.py` (line up the two night photos) · `score.py` (second half of the music) · `mix.py` (sound) · `cover.py` · `story2.py` (the 16 s Instagram story).

Test sheet: `python3 film.py s out.jpg 5 20 40`. One part of the frames: `python3 film.py r 0 2` (part 0 of 2).

Needs: moderngl (EGL), numpy, scipy, opencv-python, pillow, ffmpeg. Fonts: Inter Display and a Devanagari font at `tex/deva.ttf`. Paths are from the build machine: change them to yours.

Not in the repo: voice and music (ElevenLabs), planet textures, photos and star files. They come from:
- Night photos: NASA ISS072-E-790110 and ISS072-E-572432, https://eol.jsc.nasa.gov
- Photos: Ninara, Kumbh Mela 2019, CC BY 2.0
- Stars and names: `d3-celestial` (npm), Hipparcos positions
- Jupiter map: Celestia project. Earth map: three.js examples (NASA based)

The engraved pictures behind the stars were made with AI and fitted to the real stars. See FACTS.md for what is real, what is drawn bigger, and the sources.
