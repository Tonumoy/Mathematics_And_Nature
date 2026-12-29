import render as R
from lib import *
im,m=citycam(1.42,535,1290,0,x0=775);mx,my,D=540,960,880
im=putmoon(im,mx,my,D,R.R0,R.LOW,R.LOW2,1.06,m,1.,.08,.6,.42,(1.,.70,.42));im=np.clip(im*R._vg*1.04,0,255);o=O()
g=np.clip(1-yy/620,0,1)[...,None];im=im*(1-.55*g)
o.lay(lambda d:d.ellipse((mx-D/2-16,my-D/2-16,mx+D/2+16,my+D/2+16),outline=CY+(255,),width=9),True)
sk=np.asarray(o.im).copy();mm=cv2.GaussianBlur(m,(0,0),1);sk[...,3]=(sk[...,3]*mm).astype('u1');o.im=Image.fromarray(sk);o.d=ImageDraw.Draw(o.im)
gk=np.asarray(o.g).copy();gk[...,3]=(gk[...,3]*mm).astype('u1');o.g=Image.fromarray(gk);o.gd=ImageDraw.Draw(o.g)
o.rich(225,[('YOUR BRAIN',WH)],150);o.rich(385,[('MADE IT BIG',YE)],150,glow=True)
o.pill(540,1500,[('a pea can hide it',CY)],62,1.,CY,235,40)
o.d.text((1010,92),'SOURCE CODE #25',font=F(34,'SemiBold'),fill=(225,235,245,255),anchor='rm')
q=o.over(im);q.save('thumbnail.jpg',quality=93);q.resize((360,640),Image.LANCZOS).save('thumb_small.jpg')
