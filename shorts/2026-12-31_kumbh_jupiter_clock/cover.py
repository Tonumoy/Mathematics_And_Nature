import film as f,numpy as np,cv2
from PIL import Image
from gl import GL,tone
f.g=GL(1.5)
k,info=f.shot(0,30*2,60,.0,0,0,79.)
def base(**q): return tone(f.g.draw(**dict(k,**q)))
o=[]
# A: big clock, giant Jupiter as the hand
kk=dict(k);kk.update(ro_=(0.,-6.0,17.2),ta_=(0.,.15,0.),jp=f.pol(315+60),jR=1.55,eRd=1.15,hot=1.15,T=.55,pie=60.,pieA=1.,cur=2.)
im=tone(f.g.draw(**kk));d=f.T(f.finish(im.astype('f4'),0));i2=dict(ro=kk['ro_'],ta=kk['ta_'],o=60,h6=0)
P=lambda l,r=5.1:f.proj((*f.pol(l,r),0.),i2['ro'],i2['ta'],1500.)
for i in range(12):
    if i in(1,2,3): continue
    x,y=P(315+30*i);d.t(x,y,str(12 if i==0 else i),'B',74,f.Y if i==0 else f.WH,.95,'mm')
d.t(540,300,'THIS PLANET','B',146,f.WH,1,'ms');d.t(540,440,'IS A CLOCK','B',160,f.Y,1,'ms')
d.d.rounded_rectangle((190,1530,890,1640),55,fill=(255,196,70,255));d.t(540,1606,'millions follow it','B',62,(16,14,10),1,'ms',sh=False)
o.append(d.done())
# B: close Jupiter with the title from the first frame
im=tone(f.g.draw(**dict(f.gate_shot(0.),hC=(0.,-.18,-3.6),hR=1.12)));d=f.T(f.finish(im.astype('f4'),0))
d.t(540,300,'THIS PLANET','B',146,f.WH,1,'ms');d.t(540,440,'IS A CLOCK','B',160,f.Y,1,'ms');d.d.rounded_rectangle((190,1530,890,1640),55,fill=(255,196,70,255));d.t(540,1606,'millions follow it','B',62,(16,14,10),1,'ms',sh=False);o.append(d.done())
for n,i in zip('AB',o): cv2.imwrite(f'out/cover_{n}.png',i[:,:,::-1])
cv2.imwrite('s.jpg',cv2.resize(np.hstack(o),None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA)[:,:,::-1])
