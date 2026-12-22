"""Render 3D layer frames: python3 r3d.py W H fps a b outdir  (frames a..b-1). Crossfades kitchen/molecule."""
import sys, os, numpy as np
from PIL import Image
import gl, tl
W, H, FPS, A, B, OUT = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]), sys.argv[6]
os.makedirs(OUT, exist_ok=True)
for f in range(A, B):
    p = f'{OUT}/{f:05d}.jpg'
    if os.path.exists(p): continue
    t = f / FPS
    w = tl.mol_weight(t)
    if w <= 0.001: im = gl.render(tl.kitchen_u(t), W, H)
    elif w >= 0.999: im = gl.render(tl.mol_u(t), 720, 1280, shader='scene_mol.glsl').resize((W, H), Image.LANCZOS)
    else:
        a = np.asarray(gl.render(tl.kitchen_u(t), W, H), 'f4'); b = np.asarray(gl.render(tl.mol_u(t), 720, 1280, shader='scene_mol.glsl').resize((W, H), Image.LANCZOS), 'f4')
        # flash-through dissolve
        m = a * (1 - w) + b * w + 90 * (1 - abs(2 * w - 1)) ** 2
        im = Image.fromarray(np.clip(m, 0, 255).astype('u1'))
    im.save(p, quality=94)
print('done', A, B)
