"""Kumbh and Jupiter, 1080x1920, 30 fps. Every frame is a function of t. Jupiter and Earth: real positions (sky.npz, astropy)."""
import sys,json,math,numpy as np,cv2
from datetime import datetime
from PIL import Image,ImageDraw,ImageFont
from gl import GL,tone,W,H
OF=json.load(open('off.json'));D,X_,L_,SK=OF['D'],OF['X'],OF['L'],OF['SK'];L3=L_[2];WP=json.load(open('warp.json'));DUR=WP['DUR'];ODUR=61.0;FPS=30;TF=39.55+D
ID='/usr/share/fonts/opentype/inter/';FB=lambda n:ImageFont.truetype(ID+'InterDisplay-ExtraBold.otf',n);FS=lambda n:ImageFont.truetype(ID+'InterDisplay-SemiBold.otf',n);FM=lambda n:ImageFont.truetype(ID+'InterDisplay-Medium.otf',n)
WH=(246,246,244);Y=(255,196,70);R=(255,92,66);G=(214,219,228);C_={}
def font(k,n):
    if (k,n) not in C_: C_[k,n]={'B':FB,'S':FS,'M':FM,'D':lambda q:ImageFont.truetype('tex/deva.ttf',q)}[k](n)
    return C_[k,n]
cl=lambda x,a=0.,b=1.:min(max(x,a),b)
def ss(a,b,t): x=cl((t-a)/(b-a));return x*x*(3-2*x)
def eo(a,b,t): x=cl((t-a)/(b-a));return 1-(1-x)**3
mix=lambda a,b,k:a+(b-a)*k
vm=lambda a,b,k:tuple(mix(p,q,k) for p,q in zip(a,b))
z=np.load('sky.npz');JL,EL=np.unwrap(z['jl']),np.unwrap(z['el'])
def yr(y,m=4,d=14): return y+(datetime(y,m,d)-datetime(y,1,1)).days/365.25
def jup(Yr): a,r=np.interp(Yr,z['yr'],JL),np.interp(Yr,z['yr'],z['jr']);return (r*math.cos(a),r*math.sin(a))
def ear(Yr): a,r=np.interp(Yr,z['yr'],EL),np.interp(Yr,z['yr'],z['er']);return (r*math.cos(a),r*math.sin(a))
EP=ear(yr(2010))
BASE=dict(starK=1.,cityK=1.,eTilt=.56,eLon=79.,hL=(.8,.28,.55),gW=330.,gX=170.,gY=240.,red=0.,gA=0.,eR=0.,hE=(0,-2.62,-3.1),wedA=1.,sunA=1.,orbA=1.,wOut=8.5,pulse=0.,gl=0.,st=[[0,0,0,0]]*4,sR=.42,ep=EP,eRd=.24,jp=(0.,0.),jR=.62,foc=1500.,ro_=(0.,-10.,10.),ta_=(0.,0.,0.),hC=(0.,0.,-5.),hR=0.,T=0.)
g=None
def proj(p,ro,ta,foc):
    F=np.subtract(ta,ro);F=F/np.linalg.norm(F);Rr=np.cross(F,(0,0,1));Rr/=np.linalg.norm(Rr);U=np.cross(Rr,F);q=np.subtract(p,ro);d=q@F;return 540+foc*(q@Rr)/d,960-foc*(q@U)/d
class T:
    def __init__(s,im): s.im=Image.fromarray(im);s.d=ImageDraw.Draw(s.im,'RGBA');s.q=[]
    def t(s,x,y,tx,k='S',n=50,c=WH,a=1.,an='ls',sh=True):
        if a<=.01: return
        if sh: s.q.append((x,y,tx,k,n,c,a,an))
        else: s.d.text((x,y),tx,font=font(k,n),fill=(*c,int(255*a)),anchor=an)
    def done(s):      # soft shadow, sharp letters
        if not s.q: return np.array(s.im)
        m=Image.new('L',(W//2,H//2),0);d=ImageDraw.Draw(m)
        for x,y,tx,k,n,c,a,an in s.q: d.text((x/2,y/2+1),tx,font=font(k,n/2),fill=int(255*a),anchor=an,stroke_width=1,stroke_fill=int(255*a))
        m=np.array(m).astype('f4')/255;v=np.clip(cv2.GaussianBlur(m,(0,0),2.2)*.55+cv2.GaussianBlur(m,(0,0),11)*.75,0,.80);v=cv2.resize(v,(W,H),interpolation=cv2.INTER_LINEAR)[...,None]
        s.im=Image.fromarray((np.array(s.im)*(1-v)).astype('u1'));s.d=ImageDraw.Draw(s.im,'RGBA')
        for x,y,tx,k,n,c,a,an in s.q: s.d.text((x,y),tx,font=font(k,n),fill=(*c,int(255*a)),anchor=an)
        return np.array(s.im)
io=lambda a,b,t,f=.22:ss(a,a+f,t)*(1-ss(b-f,b,t))
# ---------- real pictures
def cover(im,cx,cy,zoom,w=W,h=H):
    ih,iw=im.shape[:2];s=max(w/iw,h/ih)*zoom;vw,vh=w/s,h/s;x=cl(cx*iw-vw/2,0,iw-vw);y=cl(cy*ih-vh/2,0,ih-vh)
    M=np.float32([[s,0,-x*s],[0,s,-y*s]]);return cv2.warpAffine(im,M,(w,h),flags=cv2.INTER_CUBIC if s>1 else cv2.INTER_AREA,borderMode=cv2.BORDER_REFLECT)
PH={}
def pic(n):
    if n not in PH:
        im=cv2.imread('foot/'+n,cv2.IMREAD_COLOR)[:,:,::-1];
        if im.shape[0]>2400: im=cv2.resize(im,None,fx=2400/im.shape[0],fy=2400/im.shape[0],interpolation=cv2.INTER_AREA)
        PH[n]=im.astype('f4')/255
    return PH[n]
SP={}
def sat(k):   # k 0 = usual night, 1 = during the mela. NOAA/CIRA satellite frames, coloured and smoothed by us
    for i in(1,150):
        if i not in SP:
            a=cv2.imread(f'foot/sp_{i:03d}.png',0).astype('f4')/255;a[:215]=a[215:430][::-1];a=cv2.GaussianBlur(a,(0,0),6);SP[i]=np.clip((a-.17)/.83,0,1)
    a=SP[1]*(1-k)+SP[150]*k;c=np.stack([a**.85*1.05,a**.98*.93,a**1.25*.74],-1)*1.05+np.array([.012,.022,.050],'f4');b=cv2.GaussianBlur(np.maximum(c-.6,0),(0,0),36);return np.clip(c+b*.55,0,1)
CITY=[]
def city(t):   # NASA photos from the space station, same camera and lens: ISS072-E-790110 (14 Mar 2025 GMT) and ISS072-E-572432 (27 Jan 2025, Maha Kumbh). Lined up on the roads, north up
    if not CITY:
        J=cv2.imread('foot/iss/J.png')[:,:,::-1].astype('f4')/255;M=cv2.imread('foot/iss/M.png')[:,:,::-1].astype('f4')/255;Hm=np.load('foot/iss/H.npy')
        th=math.radians(39);c,sn=math.cos(th),math.sin(th);R=np.array([[c,sn,0],[-sn,c,0],[0,0,1.]])
        P=np.array([[1,0,550],[0,1,990],[0,0,1.]])@R@np.array([[1,0,-1000],[0,1,-1075],[0,0,1.]])   # Sangam side in the middle
        w=lambda im,G,b=0:cv2.warpPerspective(im,G,(1100,1980),flags=cv2.INTER_AREA,borderMode=cv2.BORDER_CONSTANT)
        for im,G in((M,P@Hm),(J,P)):
            v=cv2.GaussianBlur(cv2.erode(w(np.ones(im.shape[:2],'f4'),G),np.ones((41,41))),(0,0),16)[...,None];x=w(im,G)
            y=np.stack([cv2.bilateralFilter(x[...,i],7,.16,1.6) for i in range(3)],-1);y=np.clip((y-.075)/.925,0,1)*v
            CITY.append(np.clip(y**.82*GN[len(CITY)],0,1))
        yy,xx=np.mgrid[0:1980,0:1100].astype('f4');CITY.append(np.hypot((xx-CX0)*1.25,yy-CY0)+cv2.resize(np.random.RandomState(5).randn(33,19).astype('f4'),(1100,1980),interpolation=cv2.INTER_CUBIC)*22)
        CITY.append(cv2.GaussianBlur(np.clip(CITY[1]-CITY[0],0,1),(0,0),34))
    k=ss(44.75,46.0,t);rad=-60+1150*k;e=CITY[2]-rad;m=1/(1+np.exp(np.clip(e/14,-30,30)));m=m[...,None];im=CITY[0]*(1-m)+CITY[1]*m+CITY[3]*m*(.05+.30*math.exp(-max(t-45.6,0)*2.6)*(t>45))
    q=ss(42.2,48.4,t);w=mix(1010.,830.,q);h=w*H/W;cx,cy=mix(550,585,q),mix(935,860,q);M=np.array([[w/W,0,cx-w/2],[0,h/H,cy-h/2]],'f4')
    return np.clip(cv2.warpAffine(im.astype('f4'),M,(W,H),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REFLECT),0,1)
GN=(.98,.98);CX0,CY0=560.,990.
grain=np.random.RandomState(3).randn(H//2,W//2).astype('f4')
def gate_shot(t):
    # 0..9.8 hero -> gate -> back one year
    k=ss(3.35,4.65,t);s=ss(4.55,5.55,t);b=ss(7.0,8.75,t)
    r0=mix(1.30,1.42,t/4.);C0=(.10,-.36,-3.6);hR=mix(r0,.80,k);zc=mix(-3.6,-5.,k)
    x=mix(.10*1,-.10,k);x=mix(x,-.98,s);y=mix(-.36,.42,k)
    x=mix(x,.62,b);y=mix(y,.30,b)
    red=ss(4.75,5.05,t)*(1-ss(6.9,7.4,t));sh=math.exp(-max(t-5.0,0)*7)*(t>5.0)*8*math.sin(t*70)
    return dict(BASE,mode=0,T=.836+t*.0065+b*-.10,hC=(x,y,zc),hR=hR,gA=ss(3.5,4.5,t),gX=mix(mix(150,232,s),-190,b)+sh,gW=335.,gY=240.,eR=2.05,hE=(0,mix(-4.4,-2.62,k),-3.1),red=red,eLon=79.-t*.5)
def cam(t):
    K=[(9.5,(-.6,-10.2,12.6),(.4,-1.7,0)),(12.8,(1.0,-9.9,10.2),(1.2,-2.2,0)),(16.6,(1.9,-9.4,8.6),(1.75,-2.6,0)),(20.6,(-.2,-11.8,12.0),(.25,-1.5,0)),(23.6,(1.6,-9.3,8.4),(1.7,-2.5,0)),(26.2,(2.0,-7.1,5.2),(2.75,-3.25,0)),(30.2,(2.75,-6.0,3.6),(3.42,-3.02,0)),(32.3,(3.2,-5.4,2.7),(3.72,-2.85,0)),
       (34.2,(1.3,-9.0,5.2),(1.9,-3.7,0)),(37.0,(1.6,-8.9,5.6),(2.3,-3.5,0)),(39.6,(2.3,-10.2,8.2),(2.4,-2.9,0))]
    for a,b in zip(K,K[1:]):
        if t<=b[0]: k=ss(a[0],b[0],t);return vm(a[1],b[1],k),vm(a[2],b[2],k)
    return K[-1][1:]
ST=[(1986,26.28),(1998,27.54),(2010,28.82),(2022,31.55)]
def sim_shot(t):
    ro,ta=cam(t);u=dict(BASE,mode=1,ro_=ro,ta_=ta,T=t*.12,orbA=ss(9.5,10.4,t))
    info=dict(ro=ro,ta=ta)
    if t<16.75:   # the rule: Earth moves until the Sun stands at its mark; year 2010
        y=mix(yr(2010)-.42,yr(2010),ss(9.6,14.1,t));u.update(ep=ear(y),jp=jup(y),wedA=ss(10.9,12.0,t),sunA=ss(12.7,13.3,t),pulse=ss(15.5,15.8,t)*(1-ss(16.0,16.8,t)),gl=ss(15.6,15.9,t)*(1-ss(16.2,16.8,t)),jR=.70);info['yr']=2010
    elif t<25.2:  # one full lap, one picture a year on 14 April
        y=mix(yr(1998),yr(2010),ss(17.0,20.3,t));u.update(jp=jup(y),jR=mix(.70,.40,ss(23.2,25.2,t)));info['yr']=y
    elif t<32.45:
        jr=mix(.40,.150,ss(25.2,27.6,t));st=[]
        for y,a in ST: st.append([*jup(yr(y)),ss(a-.18,a+.05,t),1. if y==2022 else 0.])
        last=None
        for (y0,a0),(y1,a1) in zip([(1980,0)]+ST,ST):
            if t<a1-.05: last=(y0,y1,a0,a1);break
        jp=(0.,0.)
        if last and last[0]>1980:
            s0=mix(last[2],last[3],.12);k=cl((t-s0)/(last[3]-.05-s0));k=k*k*(3-2*k);a=np.array(jup(yr(last[0])));b=np.array(jup(yr(last[1])));q=mix(a,b,k);jp=tuple(q)
        elif t<26.2:
            k=ss(25.2,26.15,t);jp=tuple(mix(np.array(jup(yr(2010))),np.array(jup(yr(1986))),k)) if False else (0.,0.);
            if t<26.1: u['jp']=jup(yr(1986)-mix(1.2,0,ss(25.2,26.1,t)));jp=u['jp']
        u.update(jp=jp,jR=jr,st=st,red=ss(31.5,31.7,t));info['yr']=None
    else:         # 2021: just inside the other edge
        k=ss(34.3,36.1,t);y=mix(yr(2020,9,1),yr(2021),k);a=(0.,0.)
        u.update(jp=jup(y),jR=.30,ep=EP,st=[[*jup(yr(2010)),ss(36.9,37.3,t)*.9,0.],[*jup(yr(2022)),.55*(1-ss(36.2,36.8,t)),1.],[0,0,0,0],[0,0,0,0]],pulse=ss(36.4,36.6,t)*(1-ss(36.7,37.3,t)),gl=ss(36.4,36.6,t)*(1-ss(37.,38.,t)),red=0.);info['yr']=2021
    return u,info
TAB=[('12 Apr  18:00','354.0104°',0),('13 Apr  06:00','354.1235°',0),('13 Apr  12:00','354.1800°',1),('14 Apr  00:00','354.2928°',1),('14 Apr  06:00','354.3491°',2)]
def table(t,im):
    d=T(im);a=ss(32.5,32.75,t);x0,x1=80,1000;y0=520
    d.d.rounded_rectangle((x0-20,y0-150,x1+20,y0+640),30,fill=(8,11,18,int(225*a)),outline=(255,196,70,int(150*a)),width=3)
    d.t(x0+24,y0-62,'NASA / JPL HORIZONS','B',58,Y,a,sh=False);d.t(x0+24,y0+2,'Where Jupiter stands, April 2022 (UTC)','M',44,G,a,sh=False)
    for i,(p,q,k) in enumerate(TAB):
        b=ss(32.6+i*.08,32.85+i*.08,t);yy=y0+100+i*88
        if k==1 and i==2: d.d.line((x0+24,yy-62,x1-24,yy-62),fill=(255,92,66,int(255*b)),width=5);
        d.t(x0+24,yy,p,'S',50,WH if k==0 else (R if k==1 else Y),b,sh=False);d.t(x1-24,yy,q,'S',50,WH if k==0 else (R if k==1 else Y),b,'rs',sh=False)
    b=ss(33.15,33.4,t);d.t(x0+24,y0+560,'gate ends at 354.16° (Lahiri zodiac)','S',44,R,b,sh=False);d.t(x0+24,y0+612,'Sun at its mark: 14 Apr, 03:26 UTC','S',44,Y,b,sh=False)
    return np.array(d.im)
def photo(n,t,a,b,c0,c1,z0,z1,gr=1.):
    k=(t-a)/(b-a);k=k*k*(3-2*k)*.35+k*.65;im=cover(pic(n),mix(c0[0],c1[0],k),mix(c0[1],c1[1],k),mix(z0,z1,k));return np.clip(im*gr,0,1)
# ---------- first part: the sky as a clock. New clock time tn; Jupiter's direction from Earth each 14 April is real
def pol(l,r=5.1): a=math.radians(l-315);return (r*math.sin(a),r*math.cos(a))
LG={};NR=3.62
for y_ in range(1985,2023):
    j_,e_=jup(yr(y_)),ear(yr(y_));LG[y_]=math.degrees(math.atan2(j_[1]-e_[1],j_[0]-e_[0]))%360
TK=[13.62,14.32]+[14.78+i*(16.12-14.78)/9 for i in range(10)]
LAND=[(1986,25.95),(1998,27.32),(2010,28.82),(2022,31.60)]
SHOW={2022:334.6,2021:303.4}     # the two edge cases are drawn a little further from the edge (said in the description and on screen)
def lam(t):
    if t<20.3:
        l=LG[1998]
        for i,a in enumerate(TK):
            n=LG[1999+i];n+=360*math.floor((l-n)/360+1) if n<l else 0
            k=eo(a,a+(.26 if i<2 else .125),t);l=l+(n-l)*k
        return l
    p,tp=LG[2010]+360,20.3
    for i,(y,a) in enumerate(LAND):
        n=SHOW.get(y,LG[y]);laps=2 if i==0 else 1
        n+=360*(math.floor((p-n)/360)+laps)
        if t<a:
            s=max(tp,a-1.25) if i else tp;k=cl((t-s)/(a-s));k=k*k*(3-2*k);return p+(n-p)*k
        p,tp=n,a+.25
    k=ss(33.15,34.25,t);return p-(SHOW[2022]-SHOW[2021])*k
def hero(t):
    k=ss(6.6,7.75,t);u=gate_shot(0.);X,Y0=(540-540)/1500.,0
    x,y=proj((*pol(LG[1998]),.25),CW[0],CW[1],1500.);z=-3.6;tx,ty=(x-540)/1500*3.6,(960-y)/1500*3.6
    u.update(T=.836+t*.0065,hR=mix(mix(1.30,1.42,t/7.),.62/21.*3.6,k),hC=(mix(.10,tx,k),mix(-.36+.02*t,ty,k),z),gA=0.,hE=(0,mix(-4.4,-6.2,ss(6.4,7.8,t)),-3.1),eLon=79.-t*.5);return u
CW=((0.,-6.9,20.),(0.,-.60,0.));CN=((.12,2.9,6.6),(.12,4.55,0.))
def ccam(t):
    k=ss(20.2,22.6,t);k2=ss(35.6,37.1,t);d=mix(1.,.965,ss(8,19,t));a=(CW[0][0],CW[0][1]*d,CW[0][2]*d)
    kk=k*(1-k2);n=mix(1.,.95,ss(22.6,32,t));b=(CN[0][0],CN[0][1],CN[0][2]*n);return vm(a,b,kk),vm(CW[1],CN[1],kk),kk
import zod
import figs
_w,_c=zod.FIG[0][0],zod.FIG[0][1];_s=np.ptp(_c[:,0])/np.ptp(_w[:,0]);_t=_c.mean(0)-_s*_w.mean(0)
GH=.70
def ghosts(al,P,zc,gold,hot6):      # soft pictures behind the stars
    o=np.zeros((H,W,3),'f4');w,h=figs.CW/2,figs.CH/2
    for i in range(12):
        if al[i]<=.01: continue
        t=math.radians(30*i);c=(5.1*math.sin(t),5.1*math.cos(t));Q=[]
        for x,y in((-w,h),(w,h),(w,-h),(-w,-h)):
            X,Y_=c[0]+x,c[1]+y
            if i==0: X,Y_=X*(1-zc)+(_s*X+_t[0])*zc,Y_*(1-zc)+(_s*Y_+_t[1])*zc
            Q.append(P(X,Y_))
        Q=np.float32(Q);x0,y0=np.maximum(np.floor(Q.min(0)),0).astype(int);x1,y1=min(int(Q[:,0].max())+1,W),min(int(Q[:,1].max())+1,H)
        if x1<=x0 or y1<=y0: continue
        sc=(Q[1,0]-Q[0,0])/figs.PX;src=figs.A[i]
        M=cv2.getPerspectiveTransform(np.float32([[0,0],[figs.PX,0],[figs.PX,figs.PY],[0,figs.PY]]),Q-np.float32([x0,y0]))
        if sc<.42: src=SM.setdefault(i,cv2.GaussianBlur(figs.A[i],(0,0),1.45))
        g_=cv2.warpPerspective(src,M,(x1-x0,y1-y0),flags=cv2.INTER_LINEAR);k=gold if i==0 else (hot6 if i==6 else 0.)
        o[y0:y1,x0:x1]+=g_[...,None]*(np.float32((.60,.76,1.))*(1-k)+np.float32((1.,.80,.46))*k)*(al[i]*GH*(1.15 if i==0 else 1.))
    return o
SM={}
def zlay(im,k,info,al,ln,t,zc=0.,gh=None):      # the real stars of the twelve signs, behind Jupiter and the Earth
    ro,ta=info['ro'],info['ta'];P=lambda x,y:proj((x,y,0.),ro,ta,1500.)
    e=1500/np.linalg.norm(np.subtract((0,5.1,0),ro))
    z=ghosts(gh or al,P,zc,min(k['hot'],1.),min(k.get('hot6',0.),1.));z=1-(1-z)*(1-np.clip(zod.draw((H,W),P,al,ln,e,t=t,z=zc,gold=min(k['hot'],1.)),0,1));yy,xx=np.mgrid[0:H,0:W].astype('f4')
    for C,R in (((*k['jp'],k['jR']*.4),k['jR']),((0.,0.,0.),k['eRd'])):
        x,y=proj(C,ro,ta,1500.);d=1500*R/np.linalg.norm(np.subtract(C,ro));z*=np.clip((np.hypot(xx-x,yy-y)-d)/3.,0,1)[...,None]
    return 1-(1-np.clip(im,0,1))*(1-np.clip(z,0,1))
def clock(t):
    ro,ta,k=ccam(t);l=lam(t);red=ss(31.52,31.66,t)*(1-ss(33.1,33.5,t));hot=ss(15.5,16.1,t);pu=sum(ss(a-.02,a+.08,t)*(1-ss(a+.1,a+.8,t)) for a in (16.15,25.95,27.32,28.82,34.25))
    st=[[*pol(LG[y]),ss(a+.35,a+.55,t)*(1-ss(33.2,33.8,t)*.45),0.] for y,a in LAND[:3]]+[[0,0,0,0]]
    jR=mix(.62,.165,k)
    return dict(BASE,mode=2,ro_=ro,ta_=ta,eRd=.95,eLon=79.+(t-14)*.6,dA=ss(7.6,8.3,t),nd=mix(0.,12.01,cl((t-8.75)/(10.6-8.75))),hot=hot*(1+.35*pu),hand=ss(11.05,11.75,t),ghR=.165,pie=0.,pieA=0.,hot6=0.,cur=float(math.floor(((l-315+15)%360)/30)),jp=pol(l),jR=jR,gl=pu,red=red,st=st,T=t*.1),dict(ro=ro,ta=ta,k=k,l=l)
def ctext(d,t,info):
    P=lambda l,r=5.1,z=0.:proj((*pol(l,r),z),info['ro'],info['ta'],1500.)
    # numbers on the clock
    nd=(t-8.75)/(10.6-8.75)*12
    for i in range(12):
        a=ss(i,i+1,nd)*(1-info['k'])*(1-ss(36.3,36.7,t));dl=abs((info['l']-(315+30*i)+180)%360-180);a*=ss(4.,8.,dl)*(1-ss(20.2,21.2,t) if i==0 else 1-ss(20.1,20.45,t))
        x,y=P(315+30*i,NR);d.t(x,y,str(12 if i==0 else i),'B',46,Y if i==0 and t>15.5 else WH,a*.92,'mm')
    a=1-ss(2.95,3.15,t);d.t(70,330,'THIS PLANET','B',124,WH,a);d.t(70,446,'IS A CLOCK','B',124,Y,a)
    a=io(3.35,6.75,t);d.t(70,330,'IN 2021','B',124,WH,a);a=io(5.05,6.75,t);d.t(70,446,'1 YEAR EARLY','B',118,Y,a)
    a=io(8.55,10.95,t);d.t(70,330,'THE SKY','B',124,WH,a);d.t(70,446,'AS A CLOCK','B',124,WH,a)
    a=io(11.05,12.75,t);d.t(70,330,'JUPITER','B',132,Y,a);d.t(70,446,'IS THE HAND','B',118,WH,a)
    if 12.9<t<17.0:
        y=1998+sum(t>=q for q in TK);a=io(12.9,16.95,t);d.t(70,330,str(y),'B',150,WH if y<2010 else Y,a);d.t(70,410,'1 year = 1 slot','S',60,WH,a)
    a=io(17.0,20.0,t);d.t(70,330,'EVERY 12 YEARS','B',112,Y,a);d.t(70,410,'everybody meets','S',60,WH,a)
    a=io(20.15,22.35,t);d.t(70,330,'BUT JUPITER','B',118,WH,a);d.t(70,442,'IS A BIT FAST','B',118,Y,a)
    a=io(22.45,29.6,t);d.t(70,330,'EACH ROUND','B',118,WH,a);d.t(70,442,'A BIT FURTHER','B',112,Y,a)
    a=io(30.05,33.0,t);d.t(70,330,'2022','B',150,R,a);b=io(31.55,33.0,t);d.t(70,442,'ALREADY GONE','B',112,WH,b)
    a=io(33.15,35.45,t);d.t(70,330,'2021','B',150,Y,a);b=io(34.2,35.45,t);d.t(70,442,'INSIDE','B',112,WH,b)
    a=io(35.5,37.2,t);d.t(70,330,'SO THEY CAME','B',112,WH,a);d.t(70,442,'1 YEAR EARLY','B',112,Y,a)
    q=1500*.165/info['ro'][2]
    for (y,a0),(dy,an) in zip(LAND[:3],((-1.45,'ms'),(2.35,'ms'),(-1.45,'ms'))):
        x,yy=P(LG[y],5.1,.06);a=ss(a0-.05,a0+.12,t)*(1-ss(33.2,33.8,t)*.5)*(1-ss(35.5,35.9,t));d.t(x,yy+dy*q,str(y),'B',50,WH,a,an)
    a=io(31.55,35.5,t);d.t(70,1560,'Gap drawn bigger. Jupiter had left 17 hours before.','M',36,(190,196,208),a*.95)
    a=io(13.0,20.0,t);d.t(70,1560,'Real direction of Jupiter, each 14 April. Sizes not to scale.','M',36,(170,176,188),a*.9)
def finish(im,t):
    fr=int(round(t*FPS));gn=np.roll(grain,(fr*97%grain.shape[0],fr*53%grain.shape[1]),(0,1));im=im+cv2.resize(gn,(W,H),interpolation=cv2.INTER_LINEAR)[...,None]*.008
    return (np.clip(im,0,1)*255+.5).astype('u1')
# ---------- inserted parts. S: full round and half round, no names. N: Purna, Ardh, 14 January. H: the sharing screen
def tks(a,b,n): return [a+(b-a)*i/max(n-1,1) for i in range(n)]
S1,S2,S3,S4=tks(.75,2.25,12),tks(4.40,5.30,6),tks(7.35,7.80,6),tks(8.10,9.65,6)
N1,N2=tks(.75,1.80,12),tks(4.55,5.30,6)
step_=lambda ks,u,w:sum(eo(a,a+w,u) for a in ks)
def offS(u):
    if u<3.9: return mix(-11.6,0,ss(.3,.7,u))+30*step_(S1,u,.12)
    if u<7.3: return 30*step_(S2,u,.17)
    if u<8.02: return 180+30*step_(S3,u,.09)
    return mix(0.,169.,step_(S4,u,.2)/6)                   # 14 Jan 2027: really 166, just inside slot 6
def offN(u): return 30*step_(N1,u,.10) if u<4.2 else 30*step_(N2,u,.15)
def shot(u,o,pie,pa,h6,pu,lon):
    d=.965;ro=(0.,CW[0][1]*d,CW[0][2]*d)
    return dict(BASE,mode=2,ro_=ro,ta_=CW[1],eRd=.95,eLon=lon,dA=1.,nd=12.01,hot=1+.35*pu,hand=1.,ghR=.165,cur=float(math.floor(((o+15)%360)/30)),jp=pol(315+o),jR=.62,gl=pu,red=0.,st=[[0,0,0,0]]*4,T=u*.1,pie=pie,pieA=pa,hot6=h6),dict(ro=ro,ta=CW[1],o=o,h6=h6)
bump=lambda u,a:ss(a-.02,a+.08,u)*(1-ss(a+.1,a+.8,u))
def S_shot(u):
    o=offS(u);pie,pa=0.,0.
    if .6<u<3.9: pie,pa=cl(o,0,360),1-ss(3.5,3.9,u)
    elif 3.9<=u<7.4: pie,pa=cl(o,0,180),1-ss(7.0,7.35,u)
    h6=max(ss(S2[-1]-.1,S2[-1]+.15,u)*(1-ss(7.0,7.35,u)),ss(S4[-1]-.1,S4[-1]+.15,u))
    return shot(u,o,pie,pa,h6*(1+.3*(bump(u,S2[-1])+bump(u,S4[-1]))),bump(u,S1[-1]),79.+(X_[0]-14)*.6+u*.6)
def N_shot(u):
    o=offN(u);pie,pa=(cl(o,0,360),1-ss(3.8,4.2,u)) if u<4.2 else (cl(o,0,180),1.)
    return shot(u,o,pie,pa,ss(N2[-1]-.1,N2[-1]+.15,u)*(1+.3*bump(u,N2[-1])),bump(u,N1[-1]),79.+u*.6)
def numbers(d,info,na):
    P=lambda l,r=5.1:proj((*pol(l,r),0.),info['ro'],info['ta'],1500.);h6=info['h6']
    for i in range(12):
        dl=abs((info['o']-30*i+180)%360-180);a=na*ss(4.,8.,dl);x,y=P(315+30*i,NR)
        d.t(x,y,str(12 if i==0 else i),'B',46,Y if i==0 or (i==6 and h6>.3) else WH,a*.92,'mm')
SIGN=[('कुम्भ','AQUARIUS'),('मीन','PISCES'),('मेष','ARIES'),('वृषभ','TAURUS'),('मिथुन','GEMINI'),('कर्क','CANCER'),('सिंह','LEO'),('कन्या','VIRGO'),('तुला','LIBRA'),('वृश्चिक','SCORPIO'),('धनु','SAGITTARIUS'),('मकर','CAPRICORN')]
def signs(d,info,na):      # the twelve names take the place of the numbers
    P=lambda l,r:proj((*pol(l,r),0.),info['ro'],info['ta'],1500.);h6=info['h6']
    for i,(sa,en) in enumerate(SIGN):
        dl=abs((info['o']-30*i+180)%360-180);a=na*ss(7.,13.,dl);x,y=P(315+30*i+{11:-3.5,1:3.5}.get(i,0),{0:3.46,6:3.40,1:3.36,11:3.30,2:3.22,3:3.16,4:3.18,5:3.22,7:3.24,8:3.24,9:3.06,10:2.98}[i])
        g_=i==0 or (i==6 and h6>.3);d.t(x,y+2,sa,'D',37,Y if g_ else (255,240,214),a,'ms');d.t(x,y+29,en,'S',22,Y if g_ else (214,222,236),a*.96,'ms')
yrs=lambda n:f'{n} year'+('s' if n!=1 else '')
def shade(im,k=1.):
    v=np.ones((H,1,1),'f4');yy=np.arange(H);v[:,0,0]=1-k*(.50*np.clip((yy-1150)/500,0,1)+.42*np.clip((420-yy)/420,0,1));return im*v
def partS(u):
    k,info=S_shot(u);im=zlay(tone(g.draw(**k)),k,info,[1.]*12,[(1.,.80)]*12,X_[0]+u)
    if u<.45: a=ss(0,.45,u);im=im*a+(lambda c:zlay(tone(g.draw(**c[0])),c[0],c[1],[1.]*12,[(1.,.80)]*12,X_[0]+u))(clock(X_[0]+u))*(1-a)
    d=T(finish(im.astype('f4'),X_[0]+u));numbers(d,info,ss(.2,.6,u)*(1-ss(L_[0]-.25,L_[0],u)))
    if .3<u<2.9: a=io(.35,2.85,u);d.t(70,330,'1 FULL ROUND','B',112,WH,a);d.t(70,430,yrs(sum(u>=q for q in S1)),'B',92,Y,a)
    a=io(2.88,4.2,u);d.t(70,330,'12 YEARS','B',124,Y,a);d.t(70,410,'the big meeting','S',60,WH,a)
    if 4.2<u<6.8: a=io(4.25,6.75,u);d.t(70,330,'HALF A ROUND','B',112,WH,a);d.t(70,430,yrs(sum(u>=q for q in S2)),'B',92,Y,a)
    a=io(6.8,7.85,u);d.t(70,330,'6 YEARS','B',124,Y,a);d.t(70,410,'they meet again','S',60,WH,a)
    a=io(7.95,L_[0],u);d.t(70,330,'14 JANUARY','B',118,Y,a);d.t(70,430,'2027','B',92,WH,a*(1-ss(10.3,10.42,u)));d.t(70,430,'HALFWAY','B',92,WH,a*ss(10.42,10.55,u))
    d.t(70,1560,'Real position of Jupiter that day: just inside slot 6.','M',36,(170,176,188),io(9.7,L_[0],u)*.9);cap(d,X_[0]+u);return d.done()
def gath(t): return shade(city(46.6+(t-52.6)*.35).astype('f4'),.8)      # the gathering from the space station again
JP=None
def jdisc():         # our Jupiter, cut out as a disc
    global JP
    if JP is None:
        u=gate_shot(0.);u.update(hR=1.2,hC=(0.,0.,-3.6),hE=(0,-60.,-3.1),gA=0.);im=np.clip(tone(g.draw(**u)),0,1).astype('f4');rr=int(1500*1.2/math.sqrt(3.6**2-1.2**2));JP=im[960-rr:960+rr,540-rr:540+rr] if rr<=540 else im[420:1500,:]
    return JP
def addjup(im,tau):  # the planet, then the same planet as you see it: a bright point over the river
    a=ss(86.95,87.25,tau)*(1-ss(89.45,89.8,tau));k=ss(87.75,88.55,tau)
    if a<=0: return im
    r=300*(7/300.)**k;cx,cy=mix(540,300,k),mix(760,640,k);im=im*(1-.45*a*(1-k));yy,xx=np.mgrid[0:H,0:W].astype('f4');q=np.hypot(xx-cx,yy-cy)
    M=np.float32([[r/(jdisc().shape[1]/2),0,cx-r],[0,r/(jdisc().shape[0]/2),cy-r]]);src=jdisc()
    if r<120: s_=max(2,int(2*r*1.5));src=cv2.resize(src,(s_,s_),interpolation=cv2.INTER_AREA);M=np.float32([[2*r/s_,0,cx-r],[0,2*r/s_,cy-r]])
    j=cv2.warpAffine(src,M,(W,H),flags=cv2.INTER_LINEAR);al=(np.clip(r-q,0,1)*a)[...,None];hot=np.float32([1.,.96,.86])
    im=im*(1-al)+(j*(1-k)+hot*k)*al;return im+(a*k**5*(.55*np.exp(-(q/13)**2)+.16*np.exp(-q/42)))[...,None]*hot
def partN(u):
    ph=ss(8.0,8.4,u);t0=X_[1]+L_[0]
    if ph<1: k,info=N_shot(u);im=zlay(tone(g.draw(**k)),k,info,[1.]*12,[(1.,1.)]*12,u)
    if ph>0:
        s_=shade(photo('b_sun.jpg',u,8.0,12.3,(.50,.50),(.50,.47),1.55,1.42));im=s_ if ph==1 else im*(1-ph)+s_*ph
    if u<.4: a=ss(0,.4,u);im=im*a+shade(photo('c_river.jpg',53.05+u,51.25,53.5,(.86,.5),(.76,.5),1.0,1.06))*(1-a)
    e=L_[1]
    if u>e-.4: a=ss(e-.4,e,u);im=im*(1-a)+gath(53.05-(e-u))*a
    d=T(finish(im.astype('f4'),t0+u))
    if ph<1: signs(d,info,(1-ph)*ss(.15,.5,u))
    a=io(.6,1.9,u);d.t(70,330,'1 FULL ROUND','B',112,WH,a);a=io(1.93,4.25,u);d.t(70,330,'PURNA KUMBH','B',86,Y,a);d.t(1010,330,'पूर्ण कुम्भ','D',72,Y,a,'rs');d.t(70,410,'Purna = full. 12 years.','S',60,WH,a*ss(2.8,3.0,u));d.t(70,470,'The lights you just saw: Maha Kumbh 2025','S',46,WH,io(2.0,4.25,u))
    a=io(4.4,5.55,u);d.t(70,330,'HALF A ROUND','B',112,WH,a);a=io(5.6,8.0,u);d.t(70,330,'ARDH KUMBH','B',86,Y,a);d.t(1010,330,'अर्ध कुम्भ','D',72,Y,a,'rs');d.t(70,410,'Ardh = half. About 6 years.','S',60,WH,a*ss(6.4,6.6,u))
    a=io(8.35,e-.1,u);d.t(70,330,'NEXT ARDH KUMBH','B',92,WH,a);b=a*ss(9.4,9.6,u);d.t(70,440,'14 JANUARY','B',118,Y,b);d.t(70,512,'the day of Makar Sankranti','S',52,WH,b);d.t(70,1235,'Haridwar, India','B',72,WH,a*ss(9.75,9.95,u));d.t(70,1305,'Next Purna Kumbh there: expected 2033','S',52,WH,a*ss(9.95,10.15,u));d.t(70,1560,'Photo: Prayagraj 2019, Ninara, CC BY 2.0','M',36,(210,214,222),a*.95)
    cap(d,t0+u);return d.done()
night=lambda tt:photo('a_night.jpg',tt,54.85,59.6+L3,(.56,.5),(.585,.42),1.0,1.10,1.12)
def partH(u):
    t0=X_[2]+L_[0]+L_[1];dk=ss(.1,.6,u);im=shade(night(X_[2]-D+u))*(1-.45*dk);d=T(finish(im.astype('f4'),t0+u));share(d,u);cap(d,t0+u);return d.done()
def share(d,u,al=1.):
    a=ss(.4,.6,u)*(1-ss(1.35,1.5,u))*al;d.t(540,700,'DID YOU','B',150,WH,a,'ms');d.t(540,846,'KNOW THAT?','B',150,Y,a,'ms')
    a=ss(1.5,1.72,u)*al;d.t(540,640,'SEND THIS','B',168,WH,a,'ms');d.t(540,752,'to someone who','S',76,WH,a*ss(1.95,2.15,u),'ms');b=a*ss(2.4,2.6,u);d.t(540,880,"WON'T BELIEVE IT",'B',112,Y,b,'ms')
    if a>.01:       # a plain share arrow of our own, drawn large and smooth
        q=1+.05*math.sin((u-1.5)*5.2);R_=118*q;z_=4;n=int(300*z_);I_=Image.new('RGBA',(n,n),(0,0,0,0));e=ImageDraw.Draw(I_);c=n/2;r=R_*z_;e.ellipse((c-r,c-r,c+r,c+r),fill=(255,196,70,255))
        k=r/118;sh=6*math.sin((u-1.5)*5.2)*k;pt=lambda x,y:(c+x*k+sh,c+y*k)
        B=[((1-w)**2*-58+2*w*(1-w)*-50+w*w*16,(1-w)**2*50+2*w*(1-w)*-22+w*w*-16) for w in np.linspace(0,1,40)];e.line([pt(*p) for p in B],fill=(18,16,12,255),width=int(24*k),joint='curve')
        x,y=pt(*B[0]);e.ellipse((x-12*k,y-12*k,x+12*k,y+12*k),fill=(18,16,12,255));e.polygon([pt(10,-58),pt(66,-16),pt(10,26)],fill=(18,16,12,255))
        I_=I_.resize((300,300),Image.LANCZOS);I_.putalpha(I_.getchannel('A').point(lambda v:int(v*a)));d.im=d.im.convert('RGB');d.im.paste(I_,(540-150,1085-150),I_);d.d=ImageDraw.Draw(d.im,'RGBA')
def frame0(tn):
    global g
    if g is None: g=GL(1.5)
    e=1e-6;b=X_[0]
    if tn>=b-e:
        u=tn-b
        if u<L_[0]-e: return partS(max(u,0))
        u-=L_[0];b=X_[1]-X_[0]
        if u<b-e: return frame_old(X_[0]+u-D,L_[0])
        u-=b
        if u<L_[1]-e: return partN(max(u,0))
        u-=L_[1];b=X_[2]-X_[1]
        if u<b-e: return frame_old(X_[1]+u-D,L_[0]+L_[1])
        u-=b
        if u<L_[2]-e: return partH(max(u,0))
        return frame_old(X_[2]+SK+u-L_[2]-D,sum(L_)-SK)
    if tn<7.6: im=tone(g.draw(**hero(tn)));info=clock(max(tn,0))[1]
    else:
        u,info=clock(tn);im=tone(g.draw(**u));im=zlay(im,u,info,[ss(i,i+1.2,u['nd'])*(1. if i else 1-info['k']) for i in range(12)],[(1.,.80)]*12,tn)
        if tn<7.95: k=ss(7.6,7.95,tn);im=im*k+tone(g.draw(**hero(tn)))*(1-k)
    v=np.exp(-((np.arange(H)-1432)/105.)**2)*.50*info['k'];im=im.astype('f4')*(1-v[:,None,None]).astype('f4');d=T(finish(im,tn));ctext(d,tn,info);cap(d,tn);return d.done()
from scipy.interpolate import PchipInterpolator
PHI=PchipInterpolator([a for a,_ in WP['A']],[b for _,b in WP['A']]);CT=None
def crowd(tau):     # "Millions of people, walking to one river"
    a,b=WP['TM'],WP['TA']+.35;m=a+1.75;im=photo('f_pilgrims.jpg',tau,a,m+.7,(.36,.55),(.74,.55),1.02,1.10,.97)
    if tau>m: k=ss(m,m+.7,tau);im=im*(1-k)+photo('c_river.jpg',tau,m,b+.5,(.55,.5),(.70,.5),1.0,1.07)*k
    return shade(im)
def slot(tau):      # "And that slot in the sky? In Hindi, its name is Kumbh.": the gold slot itself, then back out to the full clock (same picture partN goes on with)
    u=float(PHI(tau))-X_[0]-L_[0]-(X_[1]-X_[0]);k,info=N_shot(u);o=-27*(1-ss(65.75,67.25,tau))
    z=1-ss(68.35,70.0,tau);n=mix(1.,.93,ss(65.2,68.9,tau));RJ=mix(5.1,4.40,z);CL=(.0,2.7,7.6*n);TL=(.0,4.05,0.);ro,ta=vm(k['ro_'],CL,z),vm(k['ta_'],TL,z)
    pu=ss(67.1,67.25,tau)*(1-ss(67.35,68.2,tau))+.8*ss(69.1,69.25,tau)*(1-ss(69.4,70.2,tau))
    k.update(ro_=ro,ta_=ta,jp=pol(315+o,RJ),jR=mix(.62,.24,z),gl=pu,hot=1+.35*pu,cur=float(math.floor(((o+15)%360)/30)));info.update(ro=ro,ta=ta,o=o)
    im=tone(g.draw(**k)).astype('f4');im=zlay(im,k,info,[1.]*12,[(ss(67.45,68.95,tau),1.)]+[(1.,mix(.80,1.,ss(68.6+i*.07,69.2+i*.07,tau))) for i in range(1,12)],u,z,[ss(67.9,68.7,tau)]+[1.]*11).astype('f4');v=np.exp(-((np.arange(H)-1432)/105.)**2)*.50*z;im=im*(1-v[:,None,None]).astype('f4')
    return im,info,z
def frame(tau):
    global CT,g
    if g is None: g=GL(1.5)
    CT=tau;a,b=WP['TM'],65.65;E=70.72
    if a<=tau<E:
        k=ss(a,a+.7,tau)*(1-ss(b-.45,b,tau));sl=tau>b-.45
        if sl: im,info,z=slot(tau);w=1-k
        if k>0:
            c=crowd(tau)
            if sl: im=c*k+im*(1-k)
            elif k<1: CT=-9.;u=frame0(float(PHI(tau))).astype('f4')/255;CT=tau;im=c*k+u*(1-k)
            else: im=c
        d=T(finish(im.astype('f4'),tau))
        if k>0: d.t(70,1560,'Photos: Ninara, Kumbh Mela 2019, CC BY 2.0','M',36,(200,204,212),.9*k);x=ss(a+.5,a+.9,tau)*(1-ss(b-.5,b-.2,tau));d.t(70,330,'MILLIONS OF PEOPLE','B',88,WH,x);d.t(70,404,'Prayagraj, Kumbh Mela 2019','S',50,Y,x)
        if sl:
            signs(d,info,w*(1-ss(.01,.16,z)))
            x=ss(65.7,65.95,tau)*(1-ss(67.35,67.55,tau));d.t(70,330,'THAT SLOT','B',118,WH,x);d.t(70,442,'IN THE SKY','B',118,Y,x)
            x=ss(67.55,67.8,tau)*(1-ss(70.3,70.6,tau));d.t(70,330,'AQUARIUS','B',118,WH,x);ka=x*ss(69.05,69.25,tau);d.t(70,448,'= KUMBH','B',124,Y,ka);d.t(690,448,'कुम्भ','D',128,Y,ka);lx,ly=proj((0.,5.86,0.),info['ro'],info['ta'],1500.);d.t(lx,ly,'कुम्भ  KUMBH','D',int(mix(20,46,z)),(255,232,175),ss(67.55,67.85,tau)*ss(.25,.7,z),'mm');d.t(70,1560,'The 12 slots are the 12 zodiac signs. Real stars.','M',36,(200,206,218),ss(69.2,69.4,tau)*(1-ss(70.45,70.7,tau))*.95)
        cap(d,tau);return d.done()
    return frame0(float(PHI(tau)) if tau>50.6 else tau)
def frame_old(t,SH):
    global g
    if g is None: g=GL(1.5)
    info={}
    if t<9.45: im=tone(g.draw(**gate_shot(t)));mode='gate'
    elif t<39.55:
        u,info=sim_shot(t);im=tone(g.draw(**u));mode='sim'
        if t<9.95: k=ss(9.45,9.95,t);im=im*k+tone(g.draw(**gate_shot(t)))*(1-k)
        if 32.45<=t<34.25: im=im*(1-.62*ss(32.45,32.7,t)*(1-ss(34.0,34.25,t)))
    elif t<42.55:       # fall towards India at night
        k=(t-39.55)/3.;k=k*k*(3-2*k);u=dict(BASE,mode=0,T=.5,hR=0.,hC=(9,9,-5),gA=0.,eR=2.05,hE=(mix(.0,.10,k),mix(-1.9,-.62,k),mix(-5.2,-2.32,k)),eTilt=mix(.45,.02,k),eLon=mix(70.,81.5,k),cityK=mix(1.,1.3,k));im=tone(g.draw(**u));mode='fall'
        if t<40.25: q=ss(39.83,40.25,t);im=im*q+tone(g.draw(**S_shot(L_[0]+t-39.83)[0]))*(1-q)
    else: mode='real';im=None
    if t>=42.25 and t<48.35:
        s=city(t);yy=np.arange(H);s=s*(1-.62*np.clip((640-yy)/330,0,1)-.38*np.exp(-((yy-1432)/95.)**2)).astype('f4')[:,None,None]
        if im is not None: a=ss(42.25,42.75,t);im=im*(1-a)+s*a
        else: im=s
    if t>=48.0:
        P=[('b_sun.jpg',48.0,49.75,(.50,.5),(.52,.5),1.02,1.12,1.),('d.jpg',49.5,51.5,(.80,.5),(.75,.5),1.02,1.10,1.),('c_river.jpg',51.25,53.4,(.86,.5),(.76,.5),1.0,1.06,1.),('f_pilgrims.jpg',53.15,55.1,(.60,.55),(.72,.55),1.05,1.12,.95),('a_night.jpg',54.85,59.6,(.56,.5),(.585,.42),1.0,1.10,1.12)]
        if SH>L_[0]+1: P=[(q[0],52.6,*q[2:]) if q[0]=='f_pilgrims.jpg' else q for q in P if q[0] in('f_pilgrims.jpg','a_night.jpg')]
        for n,a,b,c0,c1,z0,z1,gr in P:
            if a<=t<b+.02:
                s=night(t+(L3 if SH>30-6 and t>58 else 0)) if n=='a_night.jpg' else (gath(t) if n=='f_pilgrims.jpg' and SH>L_[0]+1 else photo(n,t,a,b,c0,c1,z0,z1,gr));w=ss(a,a+.3,t);im=s if im is None else im*(1-w)+s*w
    if t>=59.0:         # up from the river to the planet: the first frame again
        u=gate_shot(0.);k=ss(59.0,ODUR-.03,t);u['hC']=(mix(.10,.10,k),mix(1.9,-.36,k),-3.6);u['T']=.836-.0065*(ODUR-t);u['hE']=(0,-4.4,-3.1);s=tone(g.draw(**u));w=ss(59.0,59.8,t);im=s if im is None else im*(1-w)+s*w
    # shade under the captions
    im=im.astype('f4')
    if 40.2<t<=42.3: im=im*(1-.55*ss(40.2,40.6,t)*np.clip((620-np.arange(H))/260,0,1)[:,None,None].astype('f4'))
    if mode=='real' or t>42.3:
        v=np.ones((H,1,1),'f4');yy=np.arange(H);v[:,0,0]=1-.50*np.clip((yy-1150)/500,0,1)*(1-ss(59,59.6,t))-.42*np.clip((420-yy)/420,0,1)*(1-ss(59,59.6,t));im=im*v
    if t>58: im=im*(1-.45*(1-ss(58.9,59.5,t)))
    LT=SH>L_[0]+1 and CT is not None
    if LT and 86.9<CT<89.85: im=addjup(im,CT)
    fr=int(round((t+D)*FPS));gn=np.roll(grain,(fr*97%grain.shape[0],fr*53%grain.shape[1]),(0,1));im=im+cv2.resize(gn,(W,H),interpolation=cv2.INTER_LINEAR)[...,None]*.008
    im=(np.clip(im,0,1)*255+.5).astype('u1')
    if 32.45<=t<34.25: im=table(t,im)
    d=T(im)
    # ---- titles and labels
    
    if t>59.6: a=ss(60.35,60.75,t);d.t(70,330,'THIS PLANET','B',124,WH,a);d.t(70,446,'IS A CLOCK','B',124,Y,a)
    a=io(4.72,6.95,t);d.t(70,330,'17 HOURS','B',132,R,a);d.t(70,408,'too soon','S',64,WH,a)
    if 7.0<t<9.6:
        y=2022 if t<7.85 else 2021;a=io(7.0,9.6,t);d.t(70,330,'APRIL %d'%y,'B',112,WH if y==2022 else Y,a);d.t(70,408,'one year earlier: just inside','S',52,WH,a*ss(8.6,8.9,t))
    if mode=='sim':
        P=lambda p:proj((*p,0.),info['ro'],info['ta'],1500.)
        if t<16.75:
            u=sim_shot(t)[0];a=io(9.9,16.6,t);x,y=P(u['ep']);d.t(x-34,y+70,'Earth','S',46,G,a*ss(13.0,13.3,t),'rs');x,y=P(u['jp']);d.t(x,y-96,'Jupiter','S',50,WH,a,'ms')
            b=io(11.4,16.6,t);d.t(70,330,'THE GATE','B',124,Y,b);d.t(70,404,'one twelfth of the sky','S',54,WH,b)
            x,y=P((0,0));d.t(x+10,y-78,'Sun at its mark','S',48,(255,226,150),io(13.2,16.6,t),'ls')
        elif t<25.2:
            yv=info['yr'];d.t(70,330,str(int(yv+1e-6)),'B',132,WH,io(16.9,20.9,t));d.t(70,400,'each 14 April','S',50,G,io(16.9,20.9,t))
            a=io(21.5,25.9,t);d.t(70,330,'11.86 YEARS','B',118,Y,a);d.t(70,404,'one lap of Jupiter, not 12','S',52,WH,a)
        elif t<32.45:
            OFF={1986:(-44,30,'rs'),1998:(-42,26,'rs'),2010:(-42,20,'rs'),2022:(52,-40,'ls')}
            for y,a0 in ST:
                x,yy=P(jup(yr(y)));o=OFF[y];a=ss(a0-.1,a0+.12,t)
                if y==2022: d.t(70,330,'2022','B',132,R,a);d.t(70,408,'out of the gate','S',60,WH,a)
                else: u=sim_shot(t)[0];e=np.linalg.norm(np.subtract((*jup(yr(y)),0),info['ro']));d.t(x-1500*u['jR']/e-18,yy+22,str(y),'B',62,Y,a,'rs')
            d.t(70,330,'4° further','B',104,WH,io(25.6,31.4,t));d.t(70,404,'on every visit','S',52,G,io(25.6,31.4,t))
        elif t>=34.25:
            u=sim_shot(t)[0];x,y=P(u['jp']);a=io(36.5,39.5,t);d.t(70,330,'APRIL 2021','B',112,Y,io(34.5,39.5,t));d.t(70,404,'just inside, by 1.5°','S',54,WH,io(36.5,37.4,t));d.t(70,404,'11 years after 2010','S',54,WH,io(37.45,39.5,t));d.t(70,466,'last time: 1927 to 1938','S',46,G,io(38.0,39.5,t))
            x,y=P(jup(yr(2010)));d.t(x-60,y-50,'2010','B',52,G,io(37.1,39.5,t),'rs')
        d.t(70,1560,'Real positions. Planet sizes not to scale.','M',36,(170,176,188),io(10.2,32.3,t)*.9)
    a=io(40.35,42.3,t);d.t(70,330,'WHO ARE','B',124,WH,a);d.t(70,446,'THESE PEOPLE?','B',112,Y,a)
    a=io(42.8,44.7,t);d.t(70,330,'A NORMAL NIGHT','B',112,WH,a);d.t(70,398,'Prayagraj, India. March 2025.','S',46,WH,a);b=io(45.0,48.0,t);d.t(70,330,'THE GATHERING','B',104,Y,b);d.t(70,398,'Same city, January 2025.','S',46,WH,b);d.t(70,454,'Each city has its own slot.','S',46,WH,max(a,b));d.t(70,1560,'Real photos: NASA, from the space station','M',36,(225,228,235),max(a,b))
    a=io(48.2,50.0,t);d.t(70,330,'KUMBH MELA','B',124,WH,a);d.t(70,400,'one of the largest gatherings on Earth','S',46,G,a)
    a=io(51.4,53.03,t);d.t(70,318,'AQUARIUS','B',104,WH,a);b=io(51.95,53.03,t);d.t(70,432,'= KUMBH','B',124,Y,b)
    mk=(t-54.85)/(4.75+L3);d.t(589-81*mk+48,372+48*mk+14,'the Moon','S',44,G,io(55.4,57.75,t)*.9)
    a=io(48.4,57.8,t);
    if not(SH>L_[0]+1): d.t(70,1560,'Photos: Ninara, Kumbh Mela 2019, CC BY 2.0','M',36,(200,204,212),a*.9)
    elif CT is not None:
        d.t(70,1560,'Real photo: NASA, from the space station','M',36,(225,228,235),1-ss(86.1,86.3,CT));d.t(70,1560,'Photo: Ninara, 2019, CC BY 2.0. Jupiter drawn in.','M',36,(200,204,212),ss(86.4,86.6,CT)*(1-ss(89.5,89.8,CT))*.9)
        d.t(330,656,'Jupiter','B',56,Y,ss(88.4,88.65,CT)*(1-ss(89.4,89.7,CT)))
    cap(d,t+D+SH)
    if t>58: share(d,L3,1-ss(58.9,59.15,t))
    return d.done()
WD=json.load(open('words.json'));GR=[]
def groups():
    cur=[]
    for w in WD:
        if cur and sum(len(q['w'])+1 for q in cur)+len(w['w'])>25: GR.append(cur);cur=[]
        cur.append(w)
        if w['w'][-1] in '.?!,': GR.append(cur);cur=[]
    if cur: GR.append(cur)
groups()
def cap(d,t):
    if CT is not None: t=CT
    for i,G_ in enumerate(GR):
        a,b=G_[0]['a']-.06,min(G_[-1]['b']+.35,GR[i+1][0]['a']-.06 if i+1<len(GR) else 99)
        if a<=t<b:
            f=font('S',58);tx=' '.join(w['w'] for w in G_);x=540-f.getlength(tx)/2
            for w in G_:
                on=w['a']-.04<=t;d.t(x,1452,w['w'],'S',58,WH,1. if on else .52);x+=f.getlength(w['w']+' ')
            return
if __name__=='__main__':
    if sys.argv[1]=='s':
        fs=[cv2.resize(frame(float(x)),(540,960),interpolation=cv2.INTER_AREA) for x in sys.argv[3:]];n=6;fs+=[fs[0]*0]*(-len(fs)%n)
        cv2.imwrite(sys.argv[2],np.vstack([np.hstack(fs[i:i+n]) for i in range(0,len(fs),n)])[:,:,::-1])
    else:
        k,n=int(sys.argv[2]),int(sys.argv[3]);import os;os.makedirs('fr',exist_ok=True)
        for i in range(k,int(DUR*FPS),n):
            p=f'fr/{i:05d}.jpg'
            if not os.path.exists(p): cv2.imwrite(p,frame(i/FPS)[:,:,::-1],[1,96])
