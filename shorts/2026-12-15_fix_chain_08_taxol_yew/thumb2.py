from PIL import Image, ImageDraw
import comp
base=Image.open('img/I01.png').convert('RGB').resize((1080,1920),Image.LANCZOS).convert('RGBA')
ov=Image.new('RGBA',base.size,(0,0,0,0)); d=ImageDraw.Draw(ov)
for i in range(75): d.rectangle((0,i*8,1080,8+i*8),fill=(5,9,10,max(0,215-i*3)))
comp.rich(d,540,250,[("THIS TREE",comp.WH)],128)
comp.rich(d,540,395,[("FIGHTS ",comp.WH),("CANCER",comp.Y)],128)
comp.pill(d,540,545,'1 patient = 3 to 6 old trees',comp.CY,255,40)
d.ellipse((540-170,1080-330,540+170,1080+330),outline=comp.CY+(255,),width=8)
comp.tag(d)
base.alpha_composite(ov); base.convert('RGB').save('thumbnail.jpg',quality=92)
base.convert('RGB').resize((360,640)).save('thumb_small.jpg')
