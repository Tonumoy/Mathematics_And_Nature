import gl, render
from PIL import Image, ImageDraw, ImageFilter
u=render.uniforms(1.5); u['camPos']=[212,34,-30]; u['T']=1.5
im=gl.render(u,1080,1920,ss=2).convert('RGBA')
ov=Image.new('RGBA',im.size,(0,0,0,0)); d=ImageDraw.Draw(ov)
# scrim top
for y in range(0,760): d.line([(0,y),(1080,y)],fill=(3,8,14,int(200*(1-y/760)**1.2)))
F=render.font(render.FX,140)
for i,(parts,y) in enumerate([([('WHY DID IT',(255,255,255))],170),([('FALL',(255,214,0)),('?',(255,255,255))],340)]):
    tw=sum(d.textlength(t,font=F) for t,c in parts); x=(1080-tw)/2
    for t,c in parts:
        d.text((x+5,y+6),t,font=F,fill=(0,0,0,170)); d.text((x,y),t,font=F,fill=c); x+=d.textlength(t,font=F)
f=render.font(render.FB,40); txt='Pacifica Pier · 25 Nov 2026'; tw=d.textlength(txt,font=f)
d.rounded_rectangle([(1080-tw)/2-30,560,(1080+tw)/2+30,630],34,fill=(4,10,18,210),outline=(90,225,255,255),width=4)
d.text(((1080-tw)/2,568),txt,font=f,fill=(90,225,255))
d.rounded_rectangle([780,70,1040,120],22,fill=(4,10,18,190)); d.text((800,76),'FIX CHAIN #4',font=render.font(render.FB,30),fill=(90,225,255))
c=(670,1010); r=150; d.ellipse([c[0]-r,c[1]-r,c[0]+r,c[1]+r],outline=(90,225,255,240),width=9)
im.alpha_composite(ov); im.convert('RGB').save('thumbnail.jpg',quality=93)
im.convert('RGB').resize((360,640),Image.LANCZOS).save('thumb_small.png')
