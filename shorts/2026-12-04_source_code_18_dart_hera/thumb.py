import render as r, numpy as np
from PIL import Image, ImageDraw, ImageFilter
im,v=r.view(r.PL['P1'],1.08,r.cP1); im=im.convert('RGBA')
# ejecta glow for motion
g=Image.new('RGBA',im.size,(0,0,0,0)); r.ejecta(g,0,1.6,r.CA,1.45,v,(255,235,200))
im=r.glowadd(im.convert('RGB'),g,5).convert('RGBA')
ov=Image.new('RGBA',im.size,(0,0,0,0)); d=ImageDraw.Draw(ov)
for y in range(0,760): d.line([(0,y),(1080,y)],fill=(3,8,14,int(210*(1-y/760)**1.2)))
from PIL import ImageFont
F=ImageFont.truetype(r.FB,118)
for parts,y in [([('NASA PUNCHED',(255,255,255))],170),([('THIS ',(255,255,255)),('HOLE',(255,214,0))],330)]:
    tw=sum(d.textlength(t,font=F) for t,c in parts); x=(1080-tw)/2
    for t,c in parts: d.text((x+5,y+6),t,font=F,fill=(0,0,0,170)); d.text((x,y),t,font=F,fill=c); x+=d.textlength(t,font=F)
f=ImageFont.truetype(r.FB,40); txt='Orbit moved 27× more than needed'; tw=d.textlength(txt,font=f)
d.rounded_rectangle([(1080-tw)/2-30,540,(1080+tw)/2+30,610],34,fill=(4,10,18,210),outline=(90,225,255,255),width=4)
d.text(((1080-tw)/2,548),txt,font=f,fill=(90,225,255))
r.pill(d,1020,70,'SOURCE CODE #18',ImageFont.truetype(r.FB,30),r.CY,anchor='r')
c=r.tos(r.cP1,v); R=300; d.ellipse([c[0]-R,c[1]-R*0.8,c[0]+R,c[1]+R*0.8],outline=(90,225,255,240),width=9)
im.alpha_composite(ov); im.convert('RGB').save('thumbnail.jpg',quality=93)
im.convert('RGB').resize((360,640),Image.LANCZOS).save('thumb_small.png')
