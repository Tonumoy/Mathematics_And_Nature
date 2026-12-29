"""Textures drawn by code: wood, notebook page, screen full of letters"""
import numpy as np,cv2; from PIL import Image,ImageDraw,ImageFont
r=np.random.default_rng(7)
def nz(h,w,s,seed): return cv2.resize(np.random.default_rng(seed).normal(0,1,(max(2,int(h/s))+2,max(2,int(w/s))+2)).astype('f4'),(w,h),interpolation=cv2.INTER_CUBIC)
def wood(n=2048):
    y,x=np.mgrid[0:n,0:n].astype('f4'); w=nz(n,n,420,1)*46+nz(n,n,120,2)*9; g=(y+w)/26; ring=.5+.5*np.sin(g+1.6*np.sin(g*.37)); fib=cv2.resize(r.normal(0,1,(n,n//40)).astype('f4'),(n,n),interpolation=cv2.INTER_LINEAR); v=.50+.20*ring+.09*fib+.06*nz(n,n,300,4); pl=(y//512).astype(int); v*=np.array([1.,.86,1.08,.93])[pl%4]; v*=1-.75*np.exp(-((y%512-3)/3.)**2); sc=np.zeros((n,n),'f4')
    for _ in range(90): a=r.integers(0,n,2); b=a+r.integers(-260,260,2); cv2.line(sc,tuple(map(int,a)),tuple(map(int,b)),float(r.uniform(.1,.5)),1,cv2.LINE_AA)
    v=v*(1-.25*sc); im=np.stack([v*.40,v*.215,v*.105],-1); cv2.imwrite('wood.png',(np.clip(im[...,::-1],0,1)**(1/2.2)*255).astype('u1')); cv2.imwrite('wood_b.png',(np.clip(.45+.25*fib+.2*ring-.8*sc,0,1)*255).astype('u1'))
def page(w=1500,h=2000):
    p=np.stack([.90+nz(h,w,300,5)*.018,.845+nz(h,w,300,5)*.022,.70+nz(h,w,300,5)*.03],-1)+nz(h,w,2,6)[...,None]*.008; im=Image.fromarray((np.clip(p,0,1)*255).astype('u1')); d=ImageDraw.Draw(im)
    for y in range(190,h-80,62): d.line((60,y,w-60,y),fill=(150,165,185),width=2)
    d.line((190,0,190,h),fill=(190,110,105),width=3); f=lambda s:ImageFont.truetype('pen.ttf',s); ink=(28,34,72)
    d.text((230,60),'Cambridge, 1961',font=f(120),fill=ink); 
    for i,(s,t,c) in enumerate((('+','fails',(150,30,25)),('+ +','fails',(150,30,25)),('+ + +','WORKS !',(20,95,45)))): y=330+i*215; d.text((250,y),s,font=f(170),fill=ink); d.text((760,y+18),t,font=f(150),fill=c)
    d.ellipse((205,740,1290,985),outline=(150,30,25),width=8); d.text((240,1080),'so it is read in',font=f(140),fill=ink); d.text((350,1230),'THREES',font=f(270),fill=ink); d.line((345,1500,1130,1485),fill=ink,width=10)
    for k,t in enumerate(('CAT','GGA','TTC')): x=240+k*400; d.text((x,1590),t,font=f(190),fill=ink); d.line((x,1800,x+270,1796),fill=(150,30,25),width=9)
    im.save('page.png')
def screen(w=1440,h=1920,hot=1.):
    cols,rows=36,40; cw,ch=w/cols,h/rows; g=np.random.default_rng(3); im=Image.new('RGB',(w,h),(2,6,10)); d=ImageDraw.Draw(im); f=ImageFont.truetype('/usr/share/texmf/fonts/opentype/public/lm/lmmono10-regular.otf',int(ch*.92)); hr,hc=19,14
    for j in range(rows):
        for i in range(cols):
            red=j==hr and hc<=i<hc+8; c='?' if red and hot>.5 else g.choice(list('ACGT')); b=g.uniform(.45,1); col=(int(60*b),int(205*b),int(215*b))
            if red: col=tuple(int(a*(1-hot)+b_*hot) for a,b_ in zip(col,(255,46,34)))
            elif hot>.5: col=tuple(int(v*.55) for v in col)
            d.text(((i+.5)*cw,(j+.5)*ch),c,font=f,fill=col,anchor='mm')
    im.save('screen%d.png'%int(hot*10))
def lawn(n=2048):
    q=np.random.default_rng(3); y,x=np.mgrid[0:n,0:n].astype('f4'); a=.80+.07*nz(n,n,90,11)+.05*nz(n,n,9,12)+.05*nz(n,n,3,13); P=[]
    while len(P)<38:
        t=q.uniform(0,6.283); s=np.sqrt(q.uniform(0,1))*.41*n; c=(n/2+s*np.cos(t),n/2+s*np.sin(t)); d=q.uniform(.013,.034)*n
        if all(np.hypot(c[0]-o[0],c[1]-o[1])>d+o[2]+.012*n for o in P): P.append((*c,d))
    w=nz(n,n,26,14)*3.
    for cx,cy,d in P: r_=np.hypot(x-cx,y-cy)+w; a*=.06+.94/(1+np.exp(-(r_-d)/(.0022*n))); a+=.10*np.exp(-((r_-d*1.16)/(.004*n))**2)
    cv2.imwrite('lawn_a.png',(np.clip(a,0,1)*255).astype('u1')); cv2.imwrite('lawn_b.png',(np.clip(.4+.3*a+.08*nz(n,n,5,15),0,1)*255).astype('u1'))
if __name__=='__main__': lawn(); wood(); page(); screen(hot=0.); screen(hot=1.)
