"""Cover from the film's own renderer; also tag.png (series tag for the space scenes)"""
from film import *
r=WD.World(3); k=front(0); k=dict(k); k['ER']=5.6; k['E']=k['E']+V(0,0,.5); k['ringA']=1.; k['T']=0; im=WD.grade(r.draw(**k)); l=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(l)
parts(d,540,330,[('EARTH WILL',WH)],150); parts(d,540,492,[('BE ',WH),('LATE',AMB)],150); x,y,z=r.proj(k['E']); R=k['foc']*5.6/z*1.09; d.ellipse((x-R,y-R,x+R,y+R),outline=(90,235,235,255),width=9)
pill(d,540,1500,'5 h 49 min late',(110,232,250),1.,66); d.text((1010,162),'FIX CHAIN #12',font=F('px',38),fill=(255,255,255,225),anchor='rs')
A=np.asarray(l).astype('f4'); a=A[...,3:]/255; q=np.clip(cv2.GaussianBlur(a[...,0],(0,0),14)*1.8,0,1)[...,None]*.6; o=(im*(1-q)*(1-a)+A[...,:3]*a).clip(0,255).astype('u1'); Image.fromarray(o).save('thumbnail.jpg',quality=93)
g=Image.new('RGBA',(W,H),(0,0,0,0)); ImageDraw.Draw(g).text((1010,162),'FIX CHAIN #12',font=F('px',36),fill=(255,255,255,205),anchor='rs'); g.save('tag.png')
