import render as R,cv2,numpy as np
from PIL import Image
b=R.cam(R.img('phage'),1.0,.5,.5).astype('f4');hi=np.clip(b-165,0,None);b=b*1.06+cv2.GaussianBlur(hi,(0,0),22)*.6
b=R.motes(b,3.,R.AM);b=np.clip(b*(R.yv*.9+.1),0,255).astype('u1');o=R.O()
o.rich(245,[('VIRUS',R.YE)],220,glow=True);o.rich(412,[('vs SUPERBUG',R.WH)],128)
o.gd.ellipse((300,505,960,1165),outline=(90,225,255,255),width=12);o.d.ellipse((300,505,960,1165),outline=(90,225,255,255),width=7);o.used=True
o.panel((170,1440,910,1560),1.,al=225,out=(90,225,255),r=60);o.rich(1500,[('it hunts bacteria, not us',(200,245,255))],48)
o.d.text((1010,86),'FIX CHAIN #10',font=R.F(34,'SemiBold'),fill=(220,235,245,255),anchor='rm')
im=o.over(b);im.save('thumbnail.jpg',quality=93);im.resize((360,640),Image.LANCZOS).save('thumb_small.jpg')
