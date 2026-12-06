from PIL import Image, ImageDraw, ImageFilter
import numpy as np
from lib import *
base = Image.open('rawA.png').convert('RGBA')
SUN = (335, 1074)
L = layer(); d = ImageDraw.Draw(L)
# scrim behind title
sc = layer(); ds = ImageDraw.Draw(sc); ds.rectangle((0, 250, 1080, 760), fill=(0, 0, 0, 150)); base.alpha_composite(sc.filter(ImageFilter.GaussianBlur(40)))
ring(d, SUN, 46, w=6); d.ellipse((SUN[0]-7, SUN[1]-7, SUN[0]+7, SUN[1]+7), fill=(255, 236, 170, 255))
d.line((SUN[0]+46, SUN[1]-14, SUN[0]+110, SUN[1]-80), fill=CY+(255,), width=4)
d.text((SUN[0]+116, SUN[1]-110), 'YOU', font=F('Poppins-Bold.ttf', 44), fill=CY+(255,), stroke_width=4, stroke_fill=(0,0,0,200))
base.alpha_composite(L)
shadow_text(base, (540, 400), 'HOW FAR ARE', F('Poppins-Bold.ttf', 120), WH)
shadow_text(base, (540, 540), 'STARS?', F('Poppins-Bold.ttf', 150), YEL)
pill(base, 540, 1600, '2 BILLION STARS = ONLY 1%', CY, size=46)
tag(base)
base.convert('RGB').save('thumbnail.jpg', quality=92)
base.convert('RGB').resize((360, 640), Image.LANCZOS).save('/tmp/thumb360.png')
