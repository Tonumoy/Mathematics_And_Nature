from PIL import Image, ImageDraw, ImageFilter
import numpy as np, comp
base=Image.open('cover_base.png').convert('RGB')
arr=np.asarray(base).astype(np.float32); br=np.clip(arr-170,0,255)*1.4
bl=Image.fromarray(br.astype(np.uint8)).filter(ImageFilter.GaussianBlur(24))
base=Image.fromarray(np.clip(arr+np.asarray(bl).astype(np.float32)*0.55,0,255).astype(np.uint8)).convert('RGBA')
u=dict(camPos=(6.8,2.6,10.0),camTgt=(0.9,4.4,0.9),fov=1.45,leafGlow=0.8)
comp.leafglow(base,3.0,u)
ov=Image.new('RGBA',base.size,(0,0,0,0)); d=ImageDraw.Draw(ov)
for i in range(70): d.rectangle((0,i*8,1080,8+i*8),fill=(5,9,10,max(0,210-i*3)))
comp.rich(d,540,250,[("THIS TREE",comp.WH)],128)
comp.rich(d,540,395,[("FIGHTS ",comp.WH),("CANCER",comp.Y)],128)
comp.pill(d,540,540,'1 patient = 3 to 6 old trees',comp.CY,255,40)
c=comp.proj(u,(0,2.0,0)); d.ellipse((c[0]-110,c[1]-200,c[0]+110,c[1]+200),outline=comp.CY+(255,),width=8)

comp.tag(d)
base.alpha_composite(ov); base.convert('RGB').save('thumbnail.jpg',quality=92)
base.convert('RGB').resize((360,640)).save('thumb_small.jpg')
