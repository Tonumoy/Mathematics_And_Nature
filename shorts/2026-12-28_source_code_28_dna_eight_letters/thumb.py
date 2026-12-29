"""Cover: a frame of the film with its own title."""
import comp as c,numpy as np,cv2
from PIL import Image,ImageDraw
im=c.pic(60); yy=c.yy; im=im*(1-.6*np.exp(-((yy-270)/230)**4))[...,None]*1.06; l=Image.new('RGBA',(1080,1920),(0,0,0,0)); d=ImageDraw.Draw(l)
c.line(d,540,280,[('8 STRANGE',c.RE)],146); c.line(d,540,425,[('LETTERS',c.WH)],146); c.line(d,1022,118,[],36); d.text((1022,118),'SOURCE CODE #28',font=c.F(c.SB,36),fill=(255,255,255,220),anchor='rs')
s='found by an AI'; f=c.F(c.SB,68); w=d.textlength(s,font=f)/2+48; d.rounded_rectangle((540-w,1400,540+w,1524),62,fill=(130,226,240,255)); d.text((540,1462),s,font=f,fill=(6,18,26,255),anchor='mm')
A=np.asarray(l).astype('f4'); a=A[...,3:]/255; s=np.clip(cv2.GaussianBlur(a[...,0],(0,0),16)*1.7,0,1)[...,None]*.6; o=np.clip(im*(1-s)*(1-a)+A[...,:3]*a,0,255).astype('u1'); cv2.imwrite('thumbnail.jpg',cv2.cvtColor(o,cv2.COLOR_RGB2BGR),[1,95]); cv2.imwrite('t.jpg',cv2.resize(cv2.cvtColor(o,cv2.COLOR_RGB2BGR),None,fx=.4,fy=.4,interpolation=cv2.INTER_AREA))
