"""Cover: the big swirl from the film's own renderer, one ant stepping out."""
from film import *
r=R(1.); s=ms(44.8); A=at(MA,s); g=np.zeros(len(A)); P=pack(A,'m',g); one=np.array([[3.6,-9.9,-.55,3.,.2,.6,1.9,0]])
im=r.draw(np.vstack([P,one]),(0,-20.5,27.5),(.6,.6,0),40.,None,(0,0,44,44),0.,sun=SUN,ap=2,spot=(0,0,34,.12),expo=1.32,seed=1)
x,y,_=r.proj((3.6,-9.9,.1)); l=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(l); parts(d,540,330,[('WHY CAN’T',WH)],150); parts(d,540,490,[('THEY ',WH),('STOP?',AMB)],150)
d.ellipse((x-95,y-95,x+95,y+95),outline=(90,235,235,255),width=10); d.text((1010,150),'SOURCE CODE #27',font=F(PS,38),fill=(255,255,255,220),anchor='rs')
o=over(im,l,.8); cv2.imwrite('thumbnail.jpg',cv2.cvtColor(o,cv2.COLOR_RGB2BGR),[1,93]); print(x,y)
