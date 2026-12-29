"""FIX CHAIN #12: Earth will be late. python3 film.py still t1,t2 out.jpg [scale] | video a b out.mp4"""
import sys,math,json,subprocess,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
import world as WD, notebook as NB
from cap import CAP,DUR
W,H,FPS=1080,1920,30
cl=lambda v,a=0.,b=1.:max(a,min(b,v)); ss=lambda u:(lambda u:u*u*(3-2*u))(cl(u)); s5=lambda u:(lambda u:u**3*(u*(6*u-15)+10))(cl(u)); seg=lambda t,a,b:cl((t-a)/(b-a)); mix=lambda a,b,u:a*(1-u)+b*u; eo=lambda u:1-(1-cl(u))**3
V=lambda *a:np.array(a,float); PI2=2*math.pi
def P(a,r=100.,z=0.): return V(r*math.cos(a),r*math.sin(a),z)
BOOK1,ROME,BOOK2,END=16.22,37.25,41.95,44.32
SP0=.95
GAP=.2422/365.2422*PI2
# ---------- space ----------
def cyl(a,b,u): return a*(1-u)+b*u
def front(t):
    """frame 0 and the last frame: Earth runs at us, the finish gate stands before it. t is 0 at the loop point"""
    e=-.104+.0085*t; return dict(ro=P(.150-.004*t,103.6,8.6-.1*t),ta=P(-.045,100.1,5.3),E=P(e,100,5.2),ER=4.95,spin=SP0+.10*t,foc=1400.,hw=3.9,frac=1+e/PI2-.0004,gateA=1.,gateH=11.,sunR=9.)
def lap(t):       # day of the year shown by the running Earth, 3.55 .. 8.75 s
    u=seg(t,3.55,8.75); return 365*(u*.8+.2*ss(u))
def orbit(t):
    f0=front(min(t,2.4)); u=s5((t-2.2)/1.7); rew=s5((t-2.3)/1.25); d=mix(f0['frac']*365.2422,0,rew) if t<3.55 else lap(t); e=d/365.2422*PI2
    t0=min(t,2.4); a=mix(.150-.004*t0,-1.25+.05*(t-4),u); r=mix(103.6,205,u); z=mix(8.6-.1*t0,262,u**1.5); ta=mix(1.,0.,u)*f0['ta']+u*V(4,-22,0); er=mix(4.95,7.,u)
    k=dict(ro=P(a,r,z),ta=ta,E=P(e,100,mix(5.2,5.,u)),ER=er,spin=f0['spin']+(e-f0['frac']*PI2)*4,foc=mix(1400,1560,u),hw=mix(3.9,5.2,u),frac=d/365.2422,gateA=1.,gateH=mix(11,34,u),sunR=mix(9,15,u)); return k
def close(t):     # at the last tile, almost there
    v=t-9.; return dict(ro=V(102.05-.10*v,-.50+.045*v,.52+.03*v),ta=V(100,-.215+.015*v,.15),E=V(100,-.418,.155),ER=.112,spin=3.5+.12*v,foc=1500.,hw=.30,frac=365/365.2422-1e-6,gateA=.8,gateH=.62,sunR=9.,sunP=V(0,14,-6.5),gapA=ss((t-9.25)/.5))
def dive(t):
    A=orbit(8.8); B=close(t); u=s5((t-8.72)/1.0)
    if u>=1: return B
    k=dict(B); T_=B['ta']; da=A['ro']-A['ta']; db=B['ro']-B['ta']; la,lb=np.linalg.norm(da),np.linalg.norm(db); L=math.exp(mix(math.log(la),math.log(lb),u)); w=(L-lb)/(la-lb); q=mix(da/la,db/lb,ss(u*1.0)); q/=np.linalg.norm(q)
    k['ta']=mix(T_,A['ta'],w); k['ro']=k['ta']+q*L; g=lambda n:math.exp(mix(math.log(B[n]),math.log(A[n]),w**.5))
    for n in('ER','hw','gateH','sunR'): k[n]=g(n)
    k['E']=mix(B['E'],P(-GAP,100,5.),w**.5); k['foc']=mix(B['foc'],A['foc'],w); k['sunP']=mix(B['sunP'],V(0,0,0),w); return k
KM0=6371.; GKM=.2422*86400*29.78
MK=384400/GKM
def km(t):       # ride from Earth to the finish: linger at Earth, linger at the Moon
    return GKM*float(np.interp(1,[0,1],[0,1]))*(.010*seg(t,11.6,13.2)+(MK-.010-.008)*s5((t-12.95)/1.45)+.016*seg(t,14.0,15.4)+(1-MK-.008)*s5((t-15.2)/.9))
def true_scale(t): # Earth radii: Earth, Moon and the finish at their real distances and sizes
    y=lambda k:-GKM/KM0+k/KM0; k=km(t); yy=y(k); m=math.exp(-((k-384400)/30000)**2); g=s5((t-15.1)/.9); off=mix(mix(1.4,.28,m),0.,g)
    c=V(105.2-3.75*m+1.8*g,yy-1.9+1.35*m-2.6*g,1.2-.85*m+1.0*g); return dict(ro=c,ta=V(100,yy+.35*(1-m)+.02,-.30*(1-m)*(1-g)-.03*m+1.1*g),E=V(100,y(0),0),ER=1.,spin=3.6,foc=1450.,hw=2.2,gateA=.9,gateH=7.,ringA=0.,sunP=V(500,-520,190),sunR=0.,moonP=V(100-.05,y(384400),.04),moonR=.2727,cityA=.6)
def geo(lon,lat,spin):
    lo,la=math.radians(lon),math.radians(lat); m=V(math.cos(la)*math.cos(lo),math.cos(la)*math.sin(lo),math.sin(la)); c,s=math.cos(spin),math.sin(spin); q=V(c*m[0]-s*m[1],s*m[0]+c*m[1],m[2]); a=math.radians(23.44); return V(q[0]*math.cos(a)+q[2]*math.sin(a),q[1],-q[0]*math.sin(a)+q[2]*math.cos(a))
def rome(t):
    v=t-ROME; sp=0.; n=geo(15-1.2*v,30,sp); up=geo(0,90,sp); D=3.05-.10*v; ls=12.5-mix(62,312,(lambda u:.45*u+.55*s5(u))(seg(t,ROME-.2,42.2))); return dict(ro=n*D,ta=geo(12.5,39,sp)*.62,E=V(0,0,0),ER=1.,spin=sp,upv=up,foc=1330.,ringA=0.,gateA=0.,sunP=geo(ls,-4,sp)*900,sunR=0.,cityA=0.,expo=1.15+.75*math.exp(-((t-39.6)/1.2)**2))
def finale(t):
    f=front(t-DUR); u=s5((t-END)/(DUR-END-.2)); a=mix(-.40,.150-.004*(t-DUR),u); r=103.6+17*math.sin(math.pi*cl(u))+mix(2,0,u); z=mix(6.5,8.6-.1*(t-DUR),u)+5*math.sin(math.pi*u); E=f['E']; w=ss((u-.42)/.55); f=dict(f); f['ro']=P(a,r,z); f['ta']=mix(E+V(0,1.2,1.4),f['ta'],w); return f
def space(r,t):
    if t<2.2: k=front(t)
    elif t<8.72: k=orbit(t)
    elif t<11.6: k=dive(t)
    elif t<BOOK1+.7: k=true_scale(t)
    elif t<BOOK2+.7: k=rome(t)
    else: k=finale(t)
    k=dict(k); k.setdefault('ringA',1.); k['T']=t%DUR; L=r.draw(**k)
    if 12.6<t<BOOK1: # dust going by: streaks as long as the camera's own speed
        sp=(km(t+.02)-km(t-.02))/.04/600000
        if sp>.05:
            q=np.zeros((H,W),'f4'); g=np.random.default_rng(5); k_=km(t)/600000
            for i in range(110):
                z=g.uniform(.25,1.)**1.5; Y=g.uniform(420,1180); X=(g.uniform(0,1)*2600-k_*9000*z)%2600-700; ln=sp*900*z; cv2.line(q,(int(X),int(Y+(Y-800)*z*.1)),(int(X+ln),int(Y+(Y-800)*z*.1)),float(.05+.35*z*g.uniform(.3,1)),1+int(2.4*z),cv2.LINE_AA)
            L=L+(cv2.GaussianBlur(q,(0,0),1.2)*cl((sp-.05)*4))[...,None]*np.array([.75,.88,1.],'f4')
    return WD.grade(L)
# ---------- notebook ----------
K_,R_=NB.BLACK_INK,NB.RED_INK; INK,RED,SEP=NB.INK,NB.RED,NB.SEPIA; LM='/usr/share/texmf/fonts/opentype/public/lm/lmroman12-bold.otf'
FN={'pen':'pen.ttf','head':'head.ttf','px':'px.ttf'}; _f={}
def F(p,s): return _f.setdefault((p,s),ImageFont.truetype(FN.get(p,p),s))
def note(d,x,y,s,size,col,u=1.,font='pen',an='ms',a=1.):
    if u<=0 or a<=0: return
    if font=='head' and s[-4:].isdigit():
        f1,f2=F('head',size),F(LM,int(size*.80)); w1=f1.getlength(s[:-4]); w2=f2.getlength(s[-4:]); x0=x-(w1+w2)/2; k=w1/(w1+w2); note(d,x0,y,s[:-4]+'\u200a',size,col,min(1,u/k),'head','ls',a); return note(d,x0+w1,y,s[-4:],int(size*.80),col,cl((u-k)/(1-k)),LM,'ls',a)
    f=F(font,size); l=Image.new('RGBA',(W,H),(0,0,0,0)); e=ImageDraw.Draw(l); e.text((x,y),s,font=f,fill=col+(255,),anchor=an); m=np.asarray(l.getchannel('A')).astype('f4')*a
    if u<1: b=e.textbbox((x,y),s,font=f,anchor=an); m=m*np.clip((b[0]-20+(b[2]-b[0]+60)*u-np.arange(W))/22,0,1)[None]
    l.putalpha(Image.fromarray(m.astype('u1'))); d.alpha_composite(l)
def pl(ink,Q,c,w,u=1.):
    if u>0: NB.stroke(ink,np.asarray(Q,float),c,w,u)
def arc(x,y,r,a0,a1,n=160): g=np.linspace(a0,a1,n); return np.stack([x+r*np.sin(g),y-r*np.cos(g)],1)
def fillp(ink,Q,c): m=np.zeros((H,W),'u1'); cv2.fillPoly(m,[np.round(np.asarray(Q)*16).astype('i4')],255,cv2.LINE_AA,4); np.maximum(ink,(m.astype('f4')/255)[...,None]*c,out=ink)
def pie(ink,x,y,r,a0,a1,c,w=5): Q=np.vstack([[x,y],arc(x,y,r,a0,a1,60),[x,y]]); fillp(ink,Q,c*.55); pl(ink,Q,c,w)
def rect(x,y,w,h): return [(x,y),(x+w,y),(x+w,y+h),(x,y+h),(x,y)]
EQ=np.array(json.load(open('equinox.json')))
def fixtag(d,s,t,t0,a): note(d,150,175,s,64,RED,seg(t,t0,t0+.35),an='ls',a=a)
def fig_caesar(ink,d,t):
    a=1-seg(t,19.85,20.05); note(d,540,300,'Julius Caesar’s fix',110,INK,seg(t,16.7,17.4),'head',a=a); fixtag(d,'Fix 1',t,16.6,a)
    if a<=0: return
    j=s5((t-18.35)/.8)
    for i in range(4):
        x=180+i*240; u=seg(t,16.55+i*.28,17.15+i*.28); pl(ink,arc(x,620,92,.0,PI2*u),K_*a,5); 
        if u>0: q=V(x+92*math.sin(PI2*u),620-92*math.cos(PI2*u)); fillp(ink,arc(q[0],q[1],15,0,PI2,30),K_*a); fillp(ink,arc(x,620,17,0,PI2,30),R_*.9*a)
        note(d,x,770,f'year {i+1}',56,SEP,seg(t,16.7+i*.28,17.1+i*.28),a=a)
        if u>=1:
            k=ss((t-17.15-i*.28)/.25); a0=i*math.pi/2; X=mix(x,540,j); Y=mix(890,1080,j); R=mix(74,185,j)*k; g=mix(0,a0,j) if j>0 else 0.; pie(ink,X,Y,R,g,g+math.pi/2,R_*a); note(d,x,1015,'¼ day',62,RED,1.,a=a*(1-ss(j*3))*k)
    note(d,540,1345,'= 1 leap day',112,RED,seg(t,18.95,19.4),'pen',a=a)
def fig_eleven(ink,d,t):
    a=seg(t,19.95,20.15)*(1-seg(t,23.45,23.65)); 
    if a<=0: return
    note(d,540,300,'Eleven minutes too long',86,INK,seg(t,20.0,20.6),'head',a=a); x,y,R=540,800,290; pl(ink,arc(x,y,R,0,PI2),K_*a,8,seg(t,19.95,20.5)); pl(ink,arc(x,y,R+22,0,PI2),K_*a*.8,3,seg(t,20.05,20.6))
    for k in range(60):
        g=k*PI2/60; q=.90 if k%5 else .83
        if t>20.2+k*.004: pl(ink,[(x+R*q*math.sin(g),y-R*q*math.cos(g)),(x+R*.96*math.sin(g),y-R*.96*math.cos(g))],K_*a,3 if k%5 else 6)
    m=11.06*s5((t-21.0)/1.2); g=m/60*PI2
    if m>.05: pie(ink,x,y,R*.80,0,g,R_*a,4)
    pl(ink,[(x,y),(x+R*.80*math.sin(g),y-R*.80*math.cos(g))],K_*a,9); fillp(ink,arc(x,y,16,0,PI2,30),K_*a)
    note(d,300,1200,'calendar year',58,SEP,seg(t,20.5,20.9),a=a); note(d,300,1285,'365.25 days',84,INK,seg(t,20.6,21.0),a=a); note(d,790,1200,'Earth’s year',58,SEP,seg(t,21.1,21.5),a=a); note(d,790,1285,'365.2422 days',84,RED,seg(t,21.2,21.7),a=a)
def fig_slide(ink,d,t):
    a=seg(t,23.5,23.75)*(1-seg(t,27.0,27.2))
    if a<=0: return
    note(d,540,300,'Spring slides away',110,INK,seg(t,23.5,24.1),'head',a=a); X=lambda y:150+(y-325)/(1582-325)*760; Y=lambda dd:560+(22.-dd)*56
    pl(ink,[(150,520),(150,1290),(950,1290)],K_*a,6,seg(t,23.5,24.0)); 
    for x in range(150,930,36): pl(ink,[(x,Y(21)),(x+20,Y(21))],K_*.8*a,4)
    note(d,930,Y(21)-22,'21 March',66,INK,1,an='rs',a=a); u=s5((t-23.85)/2.2); n=max(2,int(len(EQ)*u)); Q=np.stack([X(EQ[:n,0]),Y(EQ[:n,1])],1); pl(ink,Q,R_*a,4); q=Q[-1]; fillp(ink,arc(q[0],q[1],17,0,PI2,30),R_*a)
    note(d,165,1355,'year 325',60,SEP,1,an='ls',a=a); note(d,935,1355,f'{int(EQ[n-1,0])}',72,RED,1,an='rs',a=a); v=seg(t,25.75,26.15)
    if v>0: x=X(1582); pl(ink,[(x,Y(21)+10),(x,Y(11.03)-24)],K_*a,6,v); pl(ink,[(x-18,Y(21)+32),(x,Y(21)+8),(x+18,Y(21)+32)],K_*a,6,v); pl(ink,[(x-18,Y(11.03)-46),(x,Y(11.03)-22),(x+18,Y(11.03)-46)],K_*a,6,v); note(d,x-34,900,'10 days',112,RED,v,an='rs',a=a); note(d,x-60,Y(11.03)+16,'11 March',66,RED,v,an='rs',a=a)
    note(d,205,1255,'real first day of spring, computed',46,SEP,seg(t,24.3,25.0),an='ls',a=a)
def fig_lilio(ink,d,t):
    a=seg(t,27.05,27.25)*(1-seg(t,32.75,32.95))
    if a<=0: return
    fixtag(d,'Fix 2',t,27.15,a); note(d,540,300,'Luigi Lilio, doctor',110,INK,seg(t,27.2,28.2),'head',a=a); note(d,540,395,'southern Italy, 1500s',62,SEP,seg(t,28.1,28.9),a=a)
    for i,y in enumerate((1600,1700,1800,1900,2000)):
        x=112+(i%3)*300 if i<3 else 262+(i-3)*300; yy=500+(i//3)*400; t0=28.3+i*.16; v=ss((t-t0)/.3)
        if v<=0: continue
        yy-=(1-v)*40; C=K_*a*v; pl(ink,rect(x,yy,256,330),C,6); fillp(ink,rect(x+4,yy+4,248,66),R_*a*v*.75); [pl(ink,arc(x+70+k*116,yy-4,16,-1.9,1.9,20),C,5) for k in range(2)]
        note(d,x+128,yy+54,'FEB',54,(250,226,170),1,'px',a=a*v); keep=y%400==0; note(d,x+128,yy+210,'29',160,INK,1,'pen',a=a*v); note(d,x+128,yy+300,str(y),72,SEP,1,a=a*v); c0=31.0+(i-1)*.28
        if not keep and t>c0: pl(ink,[(x-4,yy+338),(x+262,yy+60)],R_*1.1*a,13,seg(t,c0,c0+.18)); pl(ink,[(x-4,yy+60),(x+262,yy+338)],R_*1.1*a,13,seg(t,c0+.12,c0+.3))
    note(d,540,1385,'3 skipped in 400 years',84,RED,seg(t,31.7,32.3),a=a)
def fig_candle(ink,d,t):
    a=seg(t,32.8,33.0)*(1-seg(t,34.65,34.85))
    if a<=0: return
    x=540; out=t>33.95; pl(ink,[(x-60,1180),(x-60,760),(x-30,742),(x,752),(x+34,738),(x+60,764),(x+60,1180)],K_*a,7); pl(ink,[(x-60,790),(x-48,900),(x-38,905),(x-34,800)],K_*a,4); fillp(ink,rect(x-150,1180,300,26),K_*a); pl(ink,arc(x+190,1165,48,0,PI2,50),K_*a,8); pl(ink,[(x,750),(x+3,706)],K_*a,7)
    if not out:
        f=.5+.5*math.sin(t*17)*math.sin(t*7.3); h=150+16*f; s=9*math.sin(t*9); g=np.linspace(0,1,40); wd=44*np.sin(np.pi*g**.62); Lx=np.stack([x-wd+s*g**2,712-h*g],1); Rx=np.stack([x+wd+s*g**2,712-h*g],1); fillp(ink,np.vstack([Lx,Rx[::-1]]),R_*.55*a); pl(ink,np.vstack([Lx,Rx[::-1]]),R_*a,5)
        for k in range(14): b=(k+.5)/14*PI2; pl(ink,[(x+170*math.sin(b),640-170*math.cos(b)),(x+(205+12*f)*math.sin(b),640-(205+12*f)*math.cos(b))],K_*.55*a,4) if abs(math.sin(b/2))<.93 else None
    else:
        v=eo((t-33.95)/.8); g=np.linspace(0,1,80); 
        for s in(0,1): pl(ink,np.stack([x+s*12+(18+46*g)*np.sin(g*7+t*2.2+s*.7)*g,700-g*330*v],1),K_*.6*a,5-2*s)
    note(d,540,300,'He died about 1576',110,INK,seg(t,32.85,33.5),'head',a=a); note(d,540,1370,'the new calendar began in 1582',72,RED,seg(t,33.6,34.3),a=a)
CW,CH,CX0,CY0=130,140,85,620
def fig_october(ink,d,t,second):
    a=1. if second else seg(t,34.7,34.9); note(d,540,300,'October 1582',118,INK,1 if second else seg(t,34.85,35.4),'head',a=a); 
    if not second: fixtag(d,'Fix 3',t,34.95,a)
    for i,s in enumerate('MTWTFSS'): note(d,CX0+CW*(i+.5),CY0-34,s,64,SEP,1,a=a)
    pl(ink,[(CX0,CY0-12),(CX0+7*CW,CY0-12)],K_*a,6); tt=t-BOOK2; fall=lambda n:cl((tt-.32-.035*(n-5))/.55); sl=s5((tt-.75)/.45) if second else 0.
    for n in range(1,32):
        i=n-1; x,y=CX0+CW*(i%7),CY0+CH*(i//7); hot=5<=n<=14; A=a; rot=0.
        if second:
            if hot: v=fall(n); y+=v*v*900+(-30*math.sin(v*math.pi)); x+=v*((n*37)%60-30); A=1-ss((v-.25)/.35)
            elif n>14: j=n-1-10; X2,Y2=CX0+CW*(j%7),CY0+CH*(j//7); A=abs(1-2*sl); x,y=(X2,Y2) if sl>=.5 else (x,y)
        if A<=0: continue
        if hot and (second or t>35.7): fillp(ink,rect(x+7,y+7,CW-14,CH-14),R_*.30*A*(1 if second else ss((t-35.7-.03*(n-5))/.2)))
        new=second and n==15 and sl>.9; note(d,x+CW/2,y+100,str(n),100,RED if second and n in(4,15) else INK,1,'pen',a=A)
    if not second:
        v=seg(t,36.1,36.9); q=[(CX0+4*CW,CY0+4),(CX0+7*CW,CY0+4),(CX0+7*CW,CY0+2*CH-2),(CX0,CY0+2*CH-2),(CX0,CY0+CH),(CX0+4*CW,CY0+CH),(CX0+4*CW,CY0+4)]; Z=np.vstack([np.linspace(q[i],q[i+1],40) for i in range(6)]); pl(ink,Z,R_*1.1*a,9,v); note(d,540,1405,'10 days too many',92,RED,seg(t,36.3,36.9),a=a)
    else:
        v=seg(tt,1.15,1.4); x=CX0+3*CW; pl(ink,arc(x+CW/2,CY0+68,66,0,PI2),R_*1.1,8,v); pl(ink,arc(x+CW*1.5,CY0+68,66,0,PI2),R_*1.1,8,seg(tt,1.3,1.55)); note(d,540,1290,'iPhone Calendar app:',66,SEP,seg(tt,.9,1.3)); note(d,540,1380,'scroll back to October 1582',80,RED,seg(tt,1.1,1.7))
def page(t):
    ink=np.zeros((H,W,3),'f4'); d=Image.new('RGBA',(W,H),(0,0,0,0))
    if t>=ROME+.7: fig_october(ink,d,t,True)
    else:
        for f in(fig_caesar,fig_eleven,fig_slide,fig_lilio,fig_candle):
            f(ink,d,t)
        if t>34.7: fig_october(ink,d,t,False)
    return NB.compose(ink,d,t).astype('f4')
# ---------- words on top ----------
AMB=(255,196,64); WH=(255,255,255); CY=(120,232,250)
def parts(d,cx,y,Q,size,a=1.,font='px'):
    f=F(font,size); w=sum(d.textlength(s,font=f) for s,_ in Q); x=cx-w/2
    for s,c in Q: d.text((x,y),s,font=f,fill=tuple(c)+(int(255*cl(a)),),anchor='ls'); x+=d.textlength(s,font=f)
def pill(d,x,y,s,c,a,size=46):
    f=F('px',size); w=d.textlength(s,font=f)/2+28; h=size*.82; d.rounded_rectangle((x-w,y-h,x+w,y+h),h,fill=c+(int(245*a),)); d.text((x,y),s,font=f,fill=(12,14,20,int(255*a)),anchor='mm')
DAYS=[31,28,31,30,31,30,31,31,30,31,30,31]; MN='JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC'.split()
def date(n):
    n=int(cl(n,1,365)); 
    for m,q in zip(MN,DAYS):
        if n<=q: return f'{n} {m}'
        n-=q
def over(im,t,r):
    l=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(l); book=BOOK1+.35<t<ROME+.35 or BOOK2+.35<t<END+.25
    def head(a,b,Ls,y=300,s=104,fi=.22,fo=.22):
        if a<=t<b:
            v=(ss((t-a)/fi) if a>0 else 1.)*(1-ss((t-b+fo)/fo) if b<DUR else 1.)
            for i,q in enumerate(Ls): parts(d,540,y+i*s*1.12+(1-v)*14,q,s,v)
    HK=[[('EARTH WILL',WH)],[('BE ',WH),('LATE',AMB)]]; head(0,2.35,HK,s=128,y=290)
    if 3.4<t<8.95:
        v=ss((t-3.4)/.3)*(1-ss((t-8.7)/.25)); n=lap(t); parts(d,540,300,[(date(n),WH)],128,v); parts(d,540,400,[('day ',(190,215,230)),(str(int(n)),CY)],66,v); parts(d,540,1400,[('not to scale',(170,190,205))],38,v)
    if 9.3<t<11.75: v=ss((t-9.3)/.25)*(1-ss((t-11.5)/.25)); parts(d,540,290,[('MIDNIGHT, 31 DEC',WH)],84,v); parts(d,540,415,[('5 h 49 min',AMB),(' to go',WH)],92,v*ss((t-9.9)/.25))
    if 9.4<t<11.38:
        v=ss((t-9.6)/.3)*(1-ss((t-11.12)/.22)); x,y,_=r.proj((100,0,0.)); pill(d,cl(x,150,900),y+175,'FINISH',AMB,v,40)
    if 11.75<t<BOOK1+.3:
        v=ss((t-11.75)/.25)*(1-ss((t-BOOK1)/.25)); parts(d,540,290,[('STILL ',WH),('600,000 km',AMB)],92,v); parts(d,540,392,[('SHORT',WH)],92,v); k=km(t); X0,X1,Y=130,950,1330; q=lambda z:X0+(X1-X0)*z/GKM; c=lambda C,a=1.:C+(int(255*v*a),)
        d.line((X0,Y,X1,Y),fill=c((150,170,190),.55),width=5); d.line((X0,Y,q(k),Y),fill=c(AMB),width=9); d.ellipse((X0-20,Y-20,X0+20,Y+20),fill=c((90,170,255))); d.ellipse((q(384400)-13,Y-13,q(384400)+13,Y+13),fill=c((225,225,225))); d.line((X1,Y-34,X1,Y+34),fill=c(AMB),width=9)
        for z,s in((X0,'Earth'),(q(384400),'Moon'),(X1-20,'finish')): d.text((z,Y+76),s,font=F('px',42),fill=c(WH),anchor='ms')
        parts(d,540,Y-64,[(f'{int(k/1000):,},000 km',WH)],72,v); d.text((540,1245-40-20),'true scale',font=F('px',38),fill=c((180,200,215),.0),anchor='ms')
    if ROME+.2<t<BOOK2+.2:
        w=ss((t-40.95)/.25); v=ss((t-ROME-.2)/.3)*(1-ss((t-BOOK2+.05)/.2)); y0=290
        for s,a_,dy in(('4 OCTOBER',1-cl(2*w),-40*w),('15 OCTOBER',cl(2*w-1),40*(1-w))): a_>0 and parts(d,540,y0+dy,[(s,WH if s[0]=='4' else AMB)],116,v*a_)
        parts(d,540,390,[('1582',(200,215,230))],76,v); x,y,_=r.proj(geo(12.5,41.9,0.)); y_=y; d.ellipse((x-20,y-20,x+20,y+20),outline=AMB+(int(255*v),),width=6); d.line((x+16,y-16,x+88,y-88),fill=AMB+(int(255*v),),width=5); pill(d,x+150,y-120,'ROME',AMB,v,44)
    head(44.6,46.15,[[('WHY IS',WH)],[('EARTH ',WH),('LATE?',AMB)]],s=116)
    if 46.2<t<49.2: v=1-ss((t-48.95)/.22); parts(d,540,290,[('1 YEAR =',WH)],84,v*ss((t-46.2)/.2)); parts(d,540,410,[('365 DAYS',CY)],122,v*ss((t-46.9)/.2)); parts(d,540,525,[('+ 5 h 49 min',AMB)],100,v*ss((t-48.2)/.2))
    if 49.25<t<52.12: v=1-ss((t-51.9)/.2); parts(d,540,290,[('ADD A DAY.',CY)],104,v*ss((t-49.25)/.2)); parts(d,540,408,[('SKIP A FEW.',AMB)],104,v*ss((t-50.15)/.2)); parts(d,540,526,[('STAY ON TIME.',WH)],104,v*ss((t-51.0)/.2))
    if t>52.12: v=ss((t-52.12)/.3); [parts(d,540,290+i*128*1.12,q,128,v) for i,q in enumerate(HK)]
    for c in CAP:
        if c['a']<=t<c['b']:
            y=1500 if len(c['L'])>1 else 1540
            for i,Ln in enumerate(c['L']): parts(d,540,y+i*76,[(w+' ',AMB if a<=t<b else WH) for w,a,b in Ln],60 if not book else 56)
            break
    A=np.asarray(l).astype('f4'); al=A[...,3:]/255; q=np.clip(cv2.GaussianBlur(al[...,0],(0,0),20 if book else 13)*(2.9 if book else 1.9),0,1)[...,None]*(.90 if book else .62); im=im*(1-q)+(np.array([26,16,10],'f4')*q if book else 0); return (im*(1-al)+A[...,:3]*al).clip(0,255).astype('u1')
yy,xx=np.mgrid[0:H,0:W].astype('f4'); TOR=cv2.resize(np.random.default_rng(2).normal(0,1,(48,27)).astype('f4'),(W,H),interpolation=cv2.INTER_CUBIC)*18+cv2.resize(np.random.default_rng(3).normal(0,1,(192,108)).astype('f4'),(W,H),interpolation=cv2.INTER_CUBIC)*6
def torn(a,b,u,c=(540,960)):
    d=np.hypot(xx-c[0],yy-c[1])+TOR; e=u*1250-60; m=np.clip((e-d)/3,0,1)[...,None]; rim=np.exp(-((d-e)/18)**2)[...,None]*(0<u<1); return a*(1-m)+b*m+rim*np.array([255,180,80],'f4')*.8
CUT=[(11.6,.4),(ROME+.7,0),(BOOK2+.7,0)]
def frame(r,t):
    im=None
    for c,g in((BOOK1,'in'),(ROME,'out'),(BOOK2,'in'),(END,'out')):
        if c<=t<c+.55:
            u=ss((t-c)/.55); S=space(r,t if g=='in' or c!=END else max(t,BOOK2+.71)); B=page(t if c in(BOOK1,BOOK2) else t); im=torn(S,B,u) if g=='in' else torn(B,S,u)
    if im is None: im=page(t) if BOOK1<=t<ROME or BOOK2<=t<END else space(r,t)
    if abs(t-11.6)<.2:
        o=space(r,11.6+1e-3 if t<11.6 else 11.6-1e-3); k=ss((t-11.4)/.4); im=im*(1-k)+o*k if t<11.6 else o*(1-k)+im*k
    return over(im,t,r)
if __name__=='__main__':
    r=WD.World(2)
    if sys.argv[1]=='still':
        sc=float(sys.argv[4]) if len(sys.argv)>4 else .35; o=[]
        for t in map(float,sys.argv[2].split(',')): o.append(cv2.resize(frame(r,t),None,fx=sc,fy=sc,interpolation=cv2.INTER_AREA))
        n=6; o+= [np.zeros_like(o[0])]*((-len(o))%n if len(o)>n else 0); rows=[np.hstack(o[i:i+n]) for i in range(0,len(o),n)]; Image.fromarray(np.vstack(rows)).save(sys.argv[3],quality=92)
    else:
        a,b=int(sys.argv[2]),int(sys.argv[3]); p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-crf','12','-preset','fast','-pix_fmt','yuv420p',sys.argv[4]],stdin=subprocess.PIPE)
        for i in range(a,b): p.stdin.write(frame(r,i/FPS).tobytes())
        p.stdin.close(); sys.exit(p.wait())
