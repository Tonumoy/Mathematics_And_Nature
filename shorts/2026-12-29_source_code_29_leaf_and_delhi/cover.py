import sys; sys.argv=['x','n']; import film3 as F,numpy as np,cv2
from PIL import Image,ImageDraw
z,cx,cy,pi=F.camleaf(0); t=0.; A,*_=F.leaf(F.PE,F.PE['NS'],1.12,0,F.PCY,1.,.30,pi,sy=930); B,*_=F.city(F.NSC,F.CZ*1.10,*F.CC,0.,sy=930); M=F.seam(520); im=F.bloom(A*M+B*(1-M),1.)+F.seamline(520); im=(F.BG+im*1.08).clip(0,255); yy=F.yy
im*=(1-.72*np.exp(-((yy-250)/210)**4))[...,None]; l=Image.new('RGBA',(1080,1920),(0,0,0,0)); d=ImageDraw.Draw(l); f=lambda n,s:F.F_('Poppins-'+n+'.ttf',s)
def ln(y,parts,s):
    w=sum(d.textlength(p,font=f('Bold',s)) for p,_ in parts); x=540-w/2
    for p,c in parts: d.text((x,y),p,font=f('Bold',s),fill=c,anchor='ls'); x+=d.textlength(p,font=f('Bold',s))
ln(285,[('SAME ',(255,255,255,255)),('RULE',(255,214,64,255))],168); d.text((1022,112),'SOURCE CODE #29',font=f('Medium',36),fill=(255,255,255,220),anchor='rs')
s='a leaf  +  Delhi'; w=d.textlength(s,font=f('Medium',66))/2+48; d.rounded_rectangle((540-w,1470,540+w,1590),60,fill=(130,226,240,255)); d.text((540,1530),s,font=f('Medium',66),fill=(6,18,26,255),anchor='mm')
a=np.asarray(l).astype('f4'); k=a[...,3:]/255; s=np.clip(cv2.GaussianBlur(k[...,0],(0,0),16)*1.7,0,1)[...,None]*.6; o=np.clip(im*(1-s)*(1-k)+a[...,:3]*k,0,255).astype('u1')[...,::-1]; cv2.imwrite('thumbnail.jpg',o,[1,95]); cv2.imwrite('t.jpg',cv2.resize(o,None,fx=.42,fy=.42,interpolation=cv2.INTER_AREA))
