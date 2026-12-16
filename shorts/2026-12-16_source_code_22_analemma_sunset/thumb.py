import render as R
from PIL import Image, ImageDraw
t=0.5
fr,_=R.base(t); import numpy as np
L=R.ana_layer(365,today=200,step=7)
im=Image.alpha_composite(fr.convert('RGBA'),L)
d=ImageDraw.Draw(im)
sc=Image.new('RGBA',im.size,(0,0,0,0)); ds=ImageDraw.Draw(sc)
for i in range(300): ds.rectangle((0,1150+i*2,1080,1152+i*2),fill=(4,8,18,int(min(200,i*1.2))))
im=Image.alpha_composite(im,sc); d=ImageDraw.Draw(im)
f=R.F(128)
for j,(parts) in enumerate([[('THE SUN',R.WH)],[('DRAWS AN ',R.WH),('8',R.YEL)]]):
    R.text_rich(d,540,1250+j*150,[(p,c+(255,)) for p,c in parts],116)
R.pill(d,540,1580,'EARLIEST SUNSET: ALREADY OVER',38,fg=R.CY+(255,),outline=R.CY+(255,))
R.tag(d)
im.convert('RGB').save('thumbnail.jpg',quality=92)
im.convert('RGB').resize((360,640)).save('thumb_small.jpg')
