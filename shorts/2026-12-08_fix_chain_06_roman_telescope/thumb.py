import render as R
from PIL import Image, ImageDraw
import numpy as np
im = Image.fromarray(R.view(R.SW*0.43, R.SH*0.58, R.SW*0.40)).convert('RGBA')
sc = Image.new('RGBA', (R.W, R.H), (0,0,0,0)); d = ImageDraw.Draw(sc)
for y in range(0, 760): d.line([0, y, R.W, y], fill=(0,0,0,int(190*(1-y/760))))
im.alpha_composite(sc)
tel = R.tele(1000, yaw=0.0)
im.alpha_composite(tel, (60, 720))
R.ring(im, 560, 1220, 430)
d = ImageDraw.Draw(im)
R.ctext(d, 250, '300 MILLION', R.F[112], R.YEL)
R.ctext(d, 390, 'STARS. ONE PHOTO.', R.F[96], R.WHT)
L = Image.new('RGBA', (R.W, R.H), (0,0,0,0))
R.pill(L, 0, 560, "NASA's Roman telescope · first images", R.F[34], center=True)
R.tag(L); im.alpha_composite(L)
im.convert('RGB').save('thumbnail.jpg', quality=92)
im.convert('RGB').resize((360,640), Image.LANCZOS).save('thumb_small.png')
