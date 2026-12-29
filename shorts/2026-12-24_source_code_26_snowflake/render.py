"""SC#26 This Built Itself: one snow crystal, grown by a real growth model.
python3 render.py png t1,t2 out | sheet t1,.. out | video a b out"""
import sys,subprocess,glob,pickle,math,os
import numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import ice
cv2.setNumThreads(1)
W,H,FPS=1080,1920,30;DROP=21.58;DUR=37.0
_f={}
def F(s,k='Bold'):
    if (s,k) not in _f:
        p='/usr/share/fonts/truetype/google-fonts/'
        f=ImageFont.truetype(p+('Lora-Variable.ttf' if k in('Bold','Reg') else 'Poppins-Medium.ttf'),s)
        if k=='Bold':f.set_variation_by_axes([700])
        elif k=='Reg':f.set_variation_by_axes([500])
        _f[(s,k)]=f
    return _f[(s,k)]
GO=(255,206,110);WH=(248,250,255);IC=(140,214,255);DIM=(186,204,226)
cl=lambda x,a=0.,b=1.:max(a,min(b,x));ss=lambda u:(lambda c:c*c*(3-2*c))(cl(u));seg=lambda t,a,b:ss((t-a)/(b-a));lerp=lambda a,b,u:a+(b-a)*u
eo=lambda u:1-(1-cl(u))**3;eio5=lambda u:(16*u**5 if u<.5 else 1-(-2*u+2)**5/2)
yy,xx=np.mgrid[0:H,0:W].astype('f4')
HERO=ice.Flake(os.environ.get('HERO','fl_19.pkl'),1500);PH=[t for t,_ in HERO.q['ph'] if t<HERO.T];Th=HERO.T
_bg=None
def bg():
    global _bg
    if _bg is None:
        v=np.clip(yy/H,0,1)[...,None];r=np.sqrt(((xx-540)/760)**2+((yy-900)/1050)**2)[...,None]
        _bg=np.array([4,9,24],'f4')*(1-v)+np.array([7,13,34],'f4')*v;_bg=_bg+np.array([10,26,58],'f4')*np.exp(-r**2*1.6)
    return _bg.copy()
_r=np.random.default_rng(3);SN=[(_r.uniform(0,1),_r.uniform(0,1),_r.choice([0,1,2],p=[.62,.28,.10]),_r.uniform(0,6.28),_r.uniform(.6,1.3)) for _ in range(150)]
def snowfall(im,t,a=1.,v=1.,push=0.):
    """out-of-focus snow at three depths; loops over the film length"""
    l=np.zeros((H//2,W//2,3),'f4')
    for x,y,d,p,s in SN:
        n=[1,2,3][d];px=((x+.02*(d+1)*math.sin(2*math.pi*t/DUR*2+p))%1)*W/2;py=((y+t/DUR*n*v)%1)*H/2
        if push:
            dx,dy=px-W/4,py-H*.235;q=1+push*(.5+.6*d);px,py=W/4+dx*q,H*.235+dy*q
        r=[1.1,2.4,9][d]*s;k=[.75,.5,.12][d]*a;cv2.circle(l,(int(px*8),int(py*8)),int(r*8),(150*k,195*k,255*k),-1,cv2.LINE_AA,3)
    l=cv2.GaussianBlur(l,(0,0),1.1);return im+cv2.resize(l,(W,H))
class O:
    def __init__(s):s.im=Image.new('RGBA',(W,H),(0,0,0,0));s.g=Image.new('RGBA',(W,H),(0,0,0,0));s.used=False
    def lay(s,fn,glow=False):
        l=Image.new('RGBA',(W,H),(0,0,0,0));fn(ImageDraw.Draw(l));s.im.alpha_composite(l)
        if glow:s.g.alpha_composite(l);s.used=True
    def text(s,y,parts,size,a=1.,k='Bold',x=540,anchor='c',glow=False,rise=0.):
        if a<=.01:return
        f=F(size,k);d=ImageDraw.Draw(s.im);tw=sum(d.textlength(p,font=f) for p,_ in parts);X=x-tw/2 if anchor=='c' else x;y=y+rise*(1-a)
        def sh(d):
            q=X
            for p,c in parts:d.text((q,y+3),p,font=f,fill=(2,5,14,int(200*a)),anchor='lm');q+=d.textlength(p,font=f)
        l=Image.new('RGBA',(W,H),(0,0,0,0));sh(ImageDraw.Draw(l));bb=(max(0,int(X)-40),max(0,int(y-size)-20),min(W,int(X+tw)+40),min(H,int(y+size)+20));s.im.alpha_composite(l.crop(bb).filter(ImageFilter.GaussianBlur(9)),bb[:2])
        def fn(d):
            q=X
            for p,c in parts:d.text((q,y),p,font=f,fill=c+(int(255*a),),anchor='lm');q+=d.textlength(p,font=f)
        s.lay(fn)
        if glow:
            l=Image.new('RGBA',(W,H),(0,0,0,0));d=ImageDraw.Draw(l);q=X
            for p,c in parts:
                if c!=WH:d.text((q,y),p,font=f,fill=c+(int(130*a),),anchor='lm')
                q+=d.textlength(p,font=f)
            s.g.alpha_composite(l);s.used=True
    def over(s,b):
        b=Image.fromarray(np.clip(b,0,255).astype('u1')).convert('RGBA')
        if s.used:b.alpha_composite(s.g.filter(ImageFilter.GaussianBlur(11)))
        b.alpha_composite(s.im);return b.convert('RGB')
def bloom(im,k=.75):
    s=cv2.resize(np.clip(im-95,0,None),(W//4,H//4),interpolation=cv2.INTER_AREA);return im+cv2.resize(cv2.GaussianBlur(s,(0,0),4)*.6+cv2.GaussianBlur(s,(0,0),16)*.6,(W,H))*k
# ---------- film time -> age of the crystal ----------
T0=lambda i:PH[i] if i<len(PH) else Th
K_AGE=[]
def age(t):
    """seconds of film -> model steps"""
    if t<2.0:return 1e9
    if t<3.4:return Th*(1-eio5((t-2.0)/1.4))**1.0
    pts=[(8.2,PLATE*.10),(12.9,PLATE),(19.2,PAUSE),(DROP,PAUSE*1.01),(DROP+2.3,Th*1.03)]
    if t<=pts[0][0]:return PLATE*.10
    for (a,u),(b,v) in zip(pts,pts[1:]):
        if t<b:
            q=(t-a)/(b-a)
            if a==DROP:q=1-(1-q)**2.2
            return lerp(u,v,q)
    return 1e9
PLATE=T0(1)*.96;PAUSE=Th*.47
def radius(A):
    m=HERO.at[HERO.at<min(A,Th*1.02)*1.0];return float(HERO.rad[HERO.at<=min(A,Th)].max()) if A>0 and m.size else .01
_rk=None
def rad_at(A):
    global _rk
    if _rk is None:
        q=np.linspace(0,Th,220);_rk=(q,np.array([radius(max(x,1)) for x in q]))
    return float(np.interp(min(A,Th),*_rk))
# ---------- water molecules ----------
def mol(im,x,y,s,ang,a,z=1.):
    """oxygen + two hydrogens, soft-lit balls"""
    def ball(cx,cy,r,col):
        x0,x1,y0,y1=int(max(0,cx-r-2)),int(min(W,cx+r+3)),int(max(0,cy-r-2)),int(min(H,cy+r+3))
        if x1<=x0 or y1<=y0:return
        X=(xx[y0:y1,x0:x1]-cx)/r;Y=(yy[y0:y1,x0:x1]-cy)/r;q=X*X+Y*Y;Z=np.sqrt(np.clip(1-q,0,1));A=np.clip((1-np.sqrt(q))*r+.5,0,1)*a
        d=np.clip(-.45*X-.6*Y+.66*Z,0,1);sp=np.clip(-.3*X-.42*Y+.86*Z,0,1)**38;rim=(1-Z)**3
        c=np.stack([col[k]*(.16+.95*d)+255*sp*.75+(60,130,255)[k]*rim*.55 for k in range(3)],-1);im[y0:y1,x0:x1]=im[y0:y1,x0:x1]*(1-A[...,None])+c*A[...,None]
    for q in(-1,1):
        t=ang+q*math.radians(52.2);ball(x+math.cos(t)*s*.92,y+math.sin(t)*s*.92,s*.50,(232,240,250))
    ball(x,y,s*.86,(74,150,240))
HC=[]
for i in range(-7,8):
    for j in range(-9,10):
        for k in(0,1):
            x=math.sqrt(3)*(i+j/2);y=1.5*j+(k*1.0);HC.append((x,y,k))
HC=[(x,y-.5,k) for x,y,k in HC if abs(x)<7.2 and abs(y)<12.5]   # honeycomb, seen along the crystal axis
_h=np.random.default_rng(8);HR=[(_h.normal(0,1),_h.normal(0,1),_h.uniform(0,6.28),_h.uniform(-2,2),_h.uniform(0,.55)) for _ in HC]
HC=[(x-math.sqrt(3)/2*0,y,k) for x,y,k in HC]
def molecules(t,o):
    """8 s: free water locks into the six-sided ice lattice"""
    im=bg();sc=lerp(330,128,ss((t-3.5)/2.6))*lerp(1,.16,ss((t-7.2)/1.2)**1.4);cx,cy=540,980;P=[]
    lock0=4.35
    for (x,y,k),(rx,ry,ra,rw,rd) in zip(HC,HR):
        r=math.hypot(x,y);u=eio5(cl((t-lock0-r*.13-rd*.5)/.75));fx=x+rx*1.15*(1-u)+.12*math.sin(t*2.1+ra)*(1-u)+.020*math.sin(t*9+ra)*u;fy=y+ry*1.15*(1-u)+.12*math.cos(t*1.7+ra)*(1-u)+.020*math.cos(t*8+ra)*u
        a0=(math.pi/2 if k==0 else -math.pi/2);P.append((cx+fx*sc,cy+fy*sc,lerp(ra+t*rw,a0+(round((ra-a0)/(2*math.pi/3))*2*math.pi/3),u),u,k))
    # bonds
    A=1-seg(t,7.95,8.35);l=np.zeros((H,W,3),'f4')
    for i,((x,y,k),p) in enumerate(zip(HC,P)):
        if k:continue
        for j,((X,Y,q),p2) in enumerate(zip(HC,P)):
            if q and abs((x-X)**2+(y-Y)**2-1)<.06:
                b=min(p[3],p2[3])**3
                if b>.02 and -50<p[1]<H+50:cv2.line(l,(int(p[0]*8),int(p[1]*8)),(int(p2[0]*8),int(p2[1]*8)),(70*b,170*b,255*b),max(1,int(sc*.045)),cv2.LINE_AA,3)
    im=im+l*.9*A
    for x,y,an,u,k in P:
        if -80<x<W+80 and -80<y<H+80:mol(im,x,y,sc*.25,an,seg(t,3.35,3.7)*A)
    h=seg(t,6.0,6.35)*(1-seg(t,7.1,7.4))
    if h>0:   # one ring of six
        ring=sorted([p for (x,y,k),p in zip(HC,P)],key=lambda p:abs(math.hypot(p[0]-(cx+RC[0]*sc),p[1]-(cy+RC[1]*sc))-sc))[:6];c0=(cx+RC[0]*sc,cy+RC[1]*sc);ring.sort(key=lambda p:math.atan2(p[1]-c0[1],p[0]-c0[0]))
        o.lay(lambda d:d.line([(p[0],p[1]) for p in ring+ring[:2]],fill=GO+(int(255*h),),width=11,joint='curve'),True)
        o.text(c0[1],[('6',GO)],int(96),h,x=c0[0],glow=True)
    return im
RC=(0.,-1.5)
# ---------- drifting vapour that lands on the tips ----------
_v=np.random.default_rng(5);VP=[(_v.uniform(0,2*math.pi),_v.uniform(0,1),_v.uniform(1.6,2.9),_v.uniform(0,6.28),_v.uniform(-.5,.5)) for _ in range(230)]
def vapour(im,t,A,cx,cy,Rpx,a,tilt,rot,az):
    """water vapour drifting in; more of it ends on the corners, as in the model"""
    if a<=.01:return im
    l=np.zeros((H,W,3),'f4');rr=rad_at(A);cr,sr=math.cos(rot),math.sin(rot);ca,sa=math.cos(az),math.sin(az);ct,st=math.cos(tilt),math.sin(tilt)
    def proj(X,Y):   # same rotation, tilt and perspective as ice.place
        x,y=X*cr-Y*sr,X*sr+Y*cr;x1,y1=x*ca+y*sa,-x*sa+y*ca;y2,z2=y1*ct,y1*st;k=2.6/(2.6+z2/(Rpx*1.10));return cx+(x1*ca-y2*sa)*k,cy+(x1*sa+y2*ca)*k
    for th,p,s,q,w in VP:
        u=((t*.42+p)%1);tip=(round((th-math.pi/2)/(math.pi/3))*math.pi/3+math.pi/2);an=lerp(th,tip,ss(u)*.97)+.10*math.sin(t*1.3+q)*(1-u);r=lerp(s*Rpx*max(rr,.25)+120,Rpx*rr*.97,ss(u)**.8)
        x,y=proj(math.cos(an)*r,math.sin(an)*r);k=min(1,u*5)*a*(.55+.45*u)
        cv2.circle(l,(int(x*8),int(y*8)),int((2.2+1.6*u)*8),(120*k,195*k,255*k),-1,cv2.LINE_AA,3)
        if u>.9:cv2.circle(l,(int(x*8),int(y*8)),int(3.4*8),(255*k,190*k,70*k),-1,cv2.LINE_AA,3)
    return im+l
def cam(t):
    """D (texture size), rot, tilt, az, cx, cy : one continuous camera"""
    A=age(t);D0=1040
    if t<3.4:return D0*(1+.05*math.sin(math.pi*t/3.4)),.10*t,.42+.06*math.sin(t*1.2),.5+.16*t,540,1000
    r=rad_at(A) if 8.2<=t<DROP+2.3 else 1.
    fit=lambda r:min(5600.,D0*.66/max(r,.05))
    if t<DROP:D=fit(r)
    else:D=lerp(fit(rad_at(PAUSE*1.01)),D0,eo((t-DROP)/2.0))
    q=t-8.2;return D,.30+.035*q+.25*seg(t,DROP,DROP+4),.30+.18*seg(t,9,14)+.16*math.sin((t-DROP)*.5)*seg(t,DROP,DROP+2),.4+.13*q,540,960
def panel(o,t,A):
    """the crystal's own life line: coloured bands = weather changes in the model run"""
    a=seg(t,13.2,13.6)*(1-seg(t,DROP-.25,DROP-.05))
    if a<=.01:return
    x0,x1,y=130,950,1560;cols=[(120,205,255),(255,190,90),(150,235,190),(200,160,255),(255,140,130),(120,205,255),(255,214,120)]
    def fn(d):
        for i,s in enumerate(PH):
            e=PH[i+1] if i+1<len(PH) else Th;xa,xb=x0+(x1-x0)*s/Th,x0+(x1-x0)*min(e,Th)/Th;on=A>=s
            d.rectangle((xa+2,y-9,max(xa+2,min(xb-2,x0+(x1-x0)*min(A,Th)/Th)) if on and A<e else xb-2,y+9),fill=cols[i%7]+(int((255 if on else 46)*a),))
            if on and A<e and xb-2>x0+(x1-x0)*A/Th:d.rectangle((max(xa+2,x0+(x1-x0)*A/Th),y-9,xb-2,y+9),fill=cols[i%7]+(int(46*a),))
        px=x0+(x1-x0)*min(A,Th)/Th;d.ellipse((px-15,y-15,px+15,y+15),fill=WH+(int(255*a),))
    o.lay(fn,True);n=sum(A>=s for s in PH)-1
    o.text(1495,[('weather changes: ',DIM),(str(max(0,n)),GO)],40,a,'Sans')
def head(o,t,a,b,l1,l2=None,sub=None,y=250,s1=78,s2=78):
    v=seg(t,a,a+.35)*(1-seg(t,b-.25,b))
    if v<=.01:return
    o.text(y,l1,s1,v,rise=18,glow=True)
    if l2:o.text(y+s2*1.18,l2,s2,seg(t,a+.12,a+.47)*(1-seg(t,b-.25,b)),rise=18,glow=True)
    if sub:o.text(y+(s2*1.18 if l2 else 0)+84,sub,40,seg(t,a+.3,a+.65)*(1-seg(t,b-.25,b)),'Sans')
GR=None
def grid_flakes():
    global GR
    if GR is None:
        GR=[]
        for f in [x for x in sorted(glob.glob('fl_*.pkl')) if x[3:5] not in('19','14','26')]:
            q=ice.Flake(f,420);r,a=q.shade(1e9,.7,cool=((.35,.72,1.),(.45,.60,1.),(.30,.85,.95))[len(GR)%3]);GR.append((r*1.5,a))
    return GR
_g=np.random.default_rng(12)
SL=[]
for ring,(n,R) in enumerate(((6,400),(11,735),(12,1050))):
    for i in range(n):SL.append((R*math.cos(2*math.pi*i/n+ring*.26+math.pi/6),R*1.12*math.sin(2*math.pi*i/n+ring*.26+math.pi/6),_g.uniform(.78,1.12),_g.uniform(0,6.28),_g.uniform(-.25,.25),_g.uniform(.1,.6),_g.uniform(0,6.28)))
def frame(t):
    o=O();A=age(t)
    if 3.4<=t<8.35:im=molecules(t,o)
    else:im=bg()
    push=.55*math.exp(-(t-DROP)/.55) if t>=DROP else 0
    im=snowfall(im,t,(.35 if 3.4<t<8.2 else 1)*(1-.6*seg(t,19.3,19.8)*(1-seg(t,DROP-.05,DROP))),1.,push)
    if t<3.45 or t>8.0:
        D,rot,tilt,az,cx,cy=cam(t) if t<27.3 else (0,)*6
        op=1. if t<3.4 or t>8.35 else (1-seg(t,3.38,3.45) if t<4 else seg(t,8.0,8.35))
        z=1.
        if t>=27.3:   # pull back: one of many, then dive into it again
            D0,r0,ti0,az0,_,cy0=cam(27.3);u=eio5(cl((t-27.3)/1.9));v=eio5(cl((t-33.4)/1.9));z=lerp(1,.36,u);z=lerp(z,1.,v)
            t9=t-DUR;D1,r1,ti1,az1,_,cy1=(1040*(1+.05*math.sin(math.pi*cl(t9/3.4,0,1))),.10*t9,.42+.06*math.sin(t9*1.2),.5+.16*t9,540,1000)
            r1+=math.pi/3*round((r0-r1)/(math.pi/3));D,rot,tilt,az,cx,cy=[lerp(a,b,v) for a,b in zip((D0,r0+.035*(t-27.3),ti0,az0+.10*(t-27.3)*(1-v),540,cy0),(D1,r1,ti1,az1,540,cy1))];G=grid_flakes()
            for i,(x,y,s,r,w,ti,an) in enumerate(SL):
                k=eo((t-27.5-math.hypot(x,y)*.0008)/1.2)*(1-seg(t,34.9,35.3))
                if k<=.01:continue
                rg,al=G[i%len(G)];X=540+x*z/.36*lerp(1.5,1,k);Y=cy+y*z/.36*lerp(1.5,1,k);d=1090*z*s*.82
                if -d/2<X<W+d/2 and -d/2<Y<H+d/2:im=ice.place(im,rg,al,X,Y,d,r+w*(t-27),ti,an,op=k*.92)
            D*=z
        fr=0 if t<8 else (1.15 if t<DROP else 1.5*(1-seg(t,DROP+2.4,DROP+3.2)))
        la=.6+.22*t if t<27.3 else lerp(.6+.22*t,.6+.22*(t-DUR)+2*math.pi*round((.22*DUR)/(2*math.pi)),seg(t,33.4,35.3))
        r,a=HERO.shade(A if A<1e8 else 1e9,la,front=(.8 if t<3.4 and A<1e8 else fr),fw=min(Th*(.016 if t<DROP else .05),max(A,1)*.10))
        im=ice.place(im,r*(1.45+.45*math.exp(-(t-DROP)/.35) if t>=DROP else 1.45 if t<3.4 else 1.22),a,cx,cy,D,rot,tilt,az,op)
        if 8.3<t<DROP:im=vapour(im,t,A,cx,cy,D/2/1.10,seg(t,8.7,9.3)*(1-seg(t,19.2,19.6)),tilt,rot,az)
        if t<3.45:
            k=seg(t,2.9,3.3)
            if k>0:g=np.exp(-((xx-540)**2+(yy-cy)**2)/(2*(26)**2));im=im+g[...,None]*np.array([170,215,255],'f4')*k
    if 3.35<t<4.1:g=np.exp(-((xx-540)**2+(yy-980)**2)/(2*(30+900*(t-3.35))**2));im=im+g[...,None]*np.array([150,200,255],'f4')*(1-seg(t,3.4,4.05))*.9
    if DROP<=t<DROP+.5:im=im+np.array([120,170,255],'f4')*.26*(1-(t-DROP)/.5)**2
    im=bloom(im,.8)
    if 3.4<t<8.3 or 27.9<t<34:
        k=seg(t,3.6,4)*(1-seg(t,7.9,8.2)) if t<9 else seg(t,28,28.4)*(1-seg(t,33.3,33.7));im=im*(1-k*np.clip((.80 if t>9 else .82)*np.clip((1.45-np.abs(yy-(290 if t>9 else 210))/(160 if t>9 else 215)),0,1)+(.7*np.clip(1.3-np.abs(yy-1600)/70,0,1) if t>9 else 0),0,1)[...,None])
    # words
    v=(1-seg(t,2.7,3.0)) if t<4 else seg(t,DUR-1.1,DUR-.7)
    o.text(240,[('THIS BUILT',WH)],118,v);o.text(378,[('ITSELF',GO)],140,v,glow=True)
    head(o,t,3.7,8.1,[('Water locks in ',WH),('sixes',GO)],sub=[('inside one tiny frozen droplet',DIM)])
    head(o,t,8.5,13.2,[('Corners stick out,',WH)],[('so they ',WH),('catch more water',GO)],s1=72,s2=72)
    e=seg(t,9.6,10.0)*(1-seg(t,12.95,13.2))
    if e>0:equation(o,1545,e)
    head(o,t,13.4,19.3,[('Every change of weather',WH)],[('leaves a mark',GO)],s1=72,s2=72)
    head(o,t,19.45,DROP+.02,[('Six arms.',WH)],[('Same storm.',GO)],s1=92,s2=92)
    head(o,t,DROP+.9,27.4,[('So they ',WH),('match',GO)],s1=104)
    head(o,t,28.2,33.6,[('A different fall,',WH)],[('a different flake',GO)],s1=80,s2=80)
    if 28.6<t<33.6:
        n=int(lerp(1,28,eo((t-28.7)/1.8)));o.text(1600,[(f'{n}',GO),(' grown this way. All different.',WH)],48,seg(t,28.7,29.0)*(1-seg(t,33.3,33.6)),'Sans')
    panel(o,t,A)
    s=seg(t,8.6,9.0)*(1-seg(t,27.2,27.5))
    o.text(1690,[('Grown with the Gravner-Griffeath snow crystal model',(150,170,198))],28,s,'Sans')
    ImageDraw.Draw(o.im).text((1012,92),'SOURCE CODE #26',font=F(30,'Sans'),fill=(200,216,236,190),anchor='rm')
    im=np.clip(im,0,255)+np.random.default_rng(int(t*FPS)%7).normal(0,1.3,(H,W,1)).astype('f4');return o.over(im)
def equation(o,y,a):
    """du/dt = D lap u : how water vapour spreads through the air"""
    def fn(d):
        f=F(64,'Reg');s=F(46,'Reg');A=int(255*a);x=392
        d.text((x+34,y-34),'∂u',font=s,fill=IC+(A,),anchor='mm');d.line((x,y,x+68,y),fill=WH+(A,),width=4);d.text((x+34,y+32),'∂t',font=s,fill=WH+(A,),anchor='mm')
        d.text((x+98,y),'=  D',font=f,fill=WH+(A,),anchor='lm');X=x+98+d.textlength('=  D',font=f)+16;d.polygon([(X,y-20),(X+42,y-20),(X+21,y+20)],outline=GO+(A,),width=5);d.text((X+50,y-20),'2',font=F(34,'Reg'),fill=GO+(A,),anchor='lm');d.text((X+76,y),'u',font=f,fill=IC+(A,),anchor='lm')
        d.text((X+140,y),'water in',font=F(34,'Sans'),fill=DIM+(A,),anchor='lm') if False else None
    o.lay(fn);o.text(y+82,[('how water vapour spreads',DIM)],36,a,'Sans')
if __name__=='__main__':
    m=sys.argv[1]
    if m in('png','sheet'):
        ts=[float(x) for x in sys.argv[2].split(',')];I=[frame(x) for x in ts]
        if m=='png':[q.save(f'{sys.argv[3]}_{x:.2f}.jpg',quality=93) for q,x in zip(I,ts)]
        else:
            n=len(I);c=min(6,n);S=Image.new('RGB',(c*330,-(-n//c)*587))
            for k,q in enumerate(I):S.paste(q.resize((324,576),Image.LANCZOS),(k%c*330,k//c*587))
            S.save(sys.argv[3],quality=90)
    else:
        a,b=int(sys.argv[2]),int(sys.argv[3]);p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-crf','15','-preset','fast','-pix_fmt','yuv420p',sys.argv[4]],stdin=subprocess.PIPE,stderr=subprocess.DEVNULL)
        for f in range(a,b):p.stdin.write(np.asarray(frame(f/FPS)).tobytes())
        p.stdin.close();p.wait()
