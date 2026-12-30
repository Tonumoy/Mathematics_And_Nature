# SOURCE CODE #30: How to Build a Fly (and Why You Always Miss)
A fly is put together part by part. Every part solves one problem and brings a new one. 82 s, 1080x1920, 30 fps.
YouTube: https://youtube.com/shorts/bT9xybrSDa4

Order: `exp.py` (fly meshes from the flybody model) · `poses.py` (real leg joints: walking, folding, foot rubbing; nerve cells) · `voice.py` (tightens the voice, word times) · `film.html` (three.js scene, every shot driven by `words.json`) · `rend.py` (frames in headless Chromium) · `mix.py` (sound) · `comp.py` (captions, labels, final film) · `cover.py`.
Needs: three.js 0.188, mujoco, trimesh, numpy, pillow, playwright, ffmpeg. Font: Inter Display (OFL). Paths inside the scripts are from the build machine: change them to yours.
Not in the repo: voice, music, and the mesh files, which come from the sources below.

Data: flybody (Vaxenburg et al., Nature 2025, Apache 2.0) https://github.com/TuragaLab/flybody · brain shapes and nerve cells from the Janelia hemibrain, BANC and FlyWire projects through the `flybrains` and `navis` packages.
See FACTS.md for what is real and what is ours.
