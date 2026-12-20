import gl, numpy as np, render as R
from PIL import Image, ImageDraw, ImageFilter
zoom=1.35; pan=R.OP*0.55
base=gl.render(dict(MODE=0,ZOOM=zoom,PAN=tuple(pan),NST=1500,SHIFT=1,OBJ=3.0,T=3.3))
o=R.Ov(); c=R.w2s(R.OP,zoom,pan)
d=np.array([R.OV[0],-R.OV[1]])/np.linalg.norm(R.OV)
rng=np.random.default_rng(7); ang=np.sort(rng.uniform(0,2*np.pi,260)); ln=rng.uniform(120,520,260)
for k in range(260): o.line([c,(c[0]+np.cos(ang[k])*ln[k],c[1]+np.sin(ang[k])*ln[k])],R.CY,0.10,1,glow=False)
o.line([c,(c[0]+d[0]*330,c[1]+d[1]*330)],R.YE,1,6)
o.ring(c,74,col=R.CY,a=1,w=6); o.d.ellipse((c[0]-7,c[1]-7,c[0]+7,c[1]+7),fill=(235,245,255,255)); o.gd.ellipse((c[0]-16,c[1]-16,c[0]+16,c[1]+16),fill=(200,235,255,255))
lay=Image.new('RGBA',(1080,1920),(0,0,0,0)); ld=ImageDraw.Draw(lay)
for y in range(0,760): ld.line([(0,y),(1080,y)],fill=(0,0,0,int(190*(1-y/760)**1.3)))
o.im.alpha_composite(lay); o.d=ImageDraw.Draw(o.im)
f=R.F('Poppins-Bold.ttf',150)
o.text((540,330),'AI FOUND',f); o.text((540,500),'A NEW',f); o.text((540,670),'WORLD',f,fill=R.YE,glow=True)
o.pill((540,1560),'dwarf-planet candidate · hidden since 2019',R.fSM,fg=R.WH,edge=R.CY)
o.text((1040,90),'SOURCE CODE #24',R.fTAG,fill=(200,220,240),anchor='rm',shadow=False)
b=base.convert('RGBA'); b.alpha_composite(o.done()); b=b.convert('RGB'); b.save('thumbnail.jpg',quality=93)
b.resize((360,640),Image.LANCZOS).save('thumb_small.jpg')
