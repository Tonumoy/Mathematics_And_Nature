"""FIX CHAIN #11 'Newton vs Einstein': one orbit, redrawn by each fix. Ink on a golden notebook page, light on dark.
python3 render.py png t1,t2 out | sheet t1,.. out | video a b out     (every frame depends on t alone)"""
import sys, math, os, subprocess, numpy as np, cv2
from numba import njit
from PIL import Image, ImageDraw, ImageFont
import notebook as N
from notebook import W, H, noise, wobble, GRAIN, PAGE, INK, RED, SEPIA, BLUE, xx, yy
cv2.setNumThreads(1)
FPS, DUR = 30, 46.0
CX, CY = 540., 940.
BLK = np.array([232,244,250],'f4'); RDI = np.array([110,222,244],'f4'); BLI = np.array([238,196,110],'f4')
CREAM=(244,232,206); CYAN=(120,226,255); GOLD=(255,204,96); ROSE=(255,116,92); DIM=(150,168,196)
CY_=np.array(CYAN,'f4'); GO_=np.array(GOLD,'f4'); RO_=np.array(ROSE,'f4')
cl=lambda v,a=0.,b=1.:max(a,min(b,v))
def seg(t,a,b): v=cl((t-a)/(b-a)); return v*v*(3-2*v)
def eo(v): return 1-(1-cl(v))**3
def eio(v): v=cl(v); return 4*v**3 if v<.5 else 1-(-2*v+2)**3/2
lerp=lambda a,b,u:a+(b-a)*u
# ---------------- the physics ----------------
GM=1.32712440018e20; C=299792458.; AU=1.495978707e11
def gr_turn(M,a,e): return 6*math.pi*GM*M/(C*C*a*(1-e*e))           # extra turn per lap, radians
MERC=gr_turn(1,.38709927*AU,.20563593)
MERC43=math.degrees(MERC)*3600*36525/87.9691                         # 42.98 arcseconds a century
S_E,S_P=.9832,8.68; S_TURN=gr_turn(4.297e6,.083*8277*AU,S_E)        # 2.00 degrees a lap (paper: 2.0)
assert abs(MERC43-42.98)<.02 and abs(math.degrees(S_TURN)-2.0)<.02
def kepler(M,e):
    """true anomaly from mean anomaly"""
    n=math.floor(M/(2*math.pi)+.5); m=M-2*math.pi*n; E=m if e<.8 else math.copysign(math.pi*.8,m) if m else 0.
    for _ in range(60):
        d=(E-e*math.sin(E)-m)/(1-e*math.cos(E)); d=cl(d,-1,1); E-=d
        if abs(d)<1e-10: break
    return 2*math.atan2(math.sqrt(1+e)*math.sin(E/2),math.sqrt(1-e)*math.cos(E/2))+2*math.pi*n
def path(f,e,turn,w0):
    """points of an orbit whose near point turns by 'turn' every lap; size 1 = semi-major axis"""
    f=np.asarray(f,'f8'); r=(1-e*e)/(1+e*np.cos(f)); q=f+w0+turn*f/(2*math.pi)
    return np.stack([r*np.cos(q),r*np.sin(q)],1)
# ---------------- drawing ----------------
@njit(cache=True,fastmath=True)
def _segs(I,P,Q,c,w):
    h,wd=I.shape[0],I.shape[1]
    for k in range(len(P)):
        x0,y0,x1,y1=P[k,0],P[k,1],Q[k,0],Q[k,1]; r=w[k]*.5+.8
        dx,dy=x1-x0,y1-y0; L=dx*dx+dy*dy+1e-9
        a=max(0,int(min(y0,y1)-r)); b=min(h-1,int(max(y0,y1)+r)+1); p=max(0,int(min(x0,x1)-r)); q=min(wd-1,int(max(x0,x1)+r)+1)
        for y in range(a,b+1):
            for x in range(p,q+1):
                u=((x-x0)*dx+(y-y0)*dy)/L
                if u<0. or u>=1.:
                    continue
                ex,ey=x-x0-u*dx,y-y0-u*dy; d=math.sqrt(ex*ex+ey*ey); v=w[k]*.5+.5-d
                if v>0:
                    if v>1: v=1.
                    I[y,x,0]+=c[k,0]*v; I[y,x,1]+=c[k,1]*v; I[y,x,2]+=c[k,2]*v
def poly(I,P,col,w,a=None):
    """joined line; a = strength per segment"""
    P=np.asarray(P,'f4')
    if len(P)<2: return
    c=np.tile(np.asarray(col,'f4'),(len(P)-1,1))
    if a is not None: c=c*np.asarray(a,'f4')[:,None]
    ww=np.full(len(P)-1,w,'f4') if np.isscalar(w) else np.asarray(w,'f4')
    _segs(I,P[:-1],P[1:],c.astype('f4'),ww)
def blob(I,x,y,r,col,k=1.):
    a,b=int(x-r*3-2),int(x+r*3+3); c,d=int(y-r*3-2),int(y+r*3+3); a,b,c,d=max(a,0),min(b,W),max(c,0),min(d,H)
    if a>=b or c>=d: return
    q=np.exp(-((xx[c:d,a:b]-x)**2+(yy[c:d,a:b]-y)**2)/(r*r)); I[c:d,a:b]+=q[...,None]*np.asarray(col,'f4')*k
def disc(I,x,y,r,col):
    a,b,c,d=max(int(x-r-2),0),min(int(x+r+3),W),max(int(y-r-2),0),min(int(y+r+3),H)
    if a>=b or c>=d: return
    m=np.clip(r+.5-np.hypot(xx[c:d,a:b]-x,yy[c:d,a:b]-y),0,1)[...,None]; I[c:d,a:b]=I[c:d,a:b]*(1-m)+m*np.asarray(col,'f4')
_f={}
FILES={'head':'head.ttf','pen':'pen.ttf','gr':'/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf'}
def F(k,s):
    if (k,s) not in _f: _f[(k,s)]=ImageFont.truetype(FILES[k],s)
    return _f[(k,s)]
class Text:
    def __init__(s): s.l=Image.new('RGBA',(W,H),(0,0,0,0))
    def w(s,x,y,parts,size,k='head',u=1.,a=1.,an='c'):
        """parts=(text,colour[,font]); u = how much is written, left to right"""
        if u<=0 or a<=.01: return
        P=[(p[0],p[1],F(p[2] if len(p)>2 else k,int(size*(.78 if len(p)>2 and p[2]=='gr' else 1)))) for p in parts]
        l=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(l); tw=sum(d.textlength(t,font=f) for t,_,f in P)
        X=q=x-tw/2 if an=='c' else x if an=='l' else x-tw
        for t,c,f in P: d.text((q,y),t,font=f,fill=tuple(c)+(int(255*a),),anchor='ls'); q+=d.textlength(t,font=f)
        if u<1:
            m=np.clip((X-20+(tw+60)*u-np.arange(W))/22,0,1)[None]; l.putalpha(Image.fromarray((np.asarray(l.getchannel('A')).astype('f4')*m).astype('u1')))
        s.l.alpha_composite(l)
    def head(s,t,a,b,l1,l2=None,size=94,y=300):
        v=1-seg(t,b-.25,b)
        if t<a or v<=0: return
        s.w(540,y,l1,size,'head',cl((t-a)/.45),v)
        if l2: s.w(540,y+size*1.12,l2,size,'head',cl((t-a-.3)/.45),v)
def ink_out(ink,tx,t):
    k=int(t*6); ink=wobble(ink,k,1.2); ink=ink+cv2.GaussianBlur(ink,(0,0),1.6)*.30
    im=PAGE*np.exp(-np.clip(ink,0,520)/255*GRAIN*1.75); im=np.maximum(im,np.array(INK,'f4')*.8*(1-np.exp(-ink/255)))
    l=wobble(np.asarray(tx.l).astype('f4'),k,.5); g=np.clip(l[...,3:]/255*.94*GRAIN,0,1)
    return im*(1-g)+l[...,:3]*g
_r=np.random.default_rng(7); ST=np.stack([_r.uniform(0,W,420),_r.uniform(0,H,420),_r.uniform(.25,1,420)**3],1)
_bg=None
def dark_bg():
    global _bg
    if _bg is None:
        r=np.hypot((xx-CX)/820,(yy-CY)/1250); g=np.clip(1.05-r,0,1)**1.5
        _bg=np.stack([7+15*g,10+20*g,24+38*g],-1).astype('f4')
        for x,y,s in ST: blob(_bg,x,y,.9+s*.9,(190,205,235),.2+.75*s)
    return _bg.copy()
def dark_out(L,tx,t):
    s=cv2.resize(L,(W//2,H//2),interpolation=cv2.INTER_AREA); b=cv2.GaussianBlur(s,(0,0),4)*.42+cv2.GaussianBlur(s,(0,0),17)*.34
    im=dark_bg()+L+cv2.resize(b,(W,H),interpolation=cv2.INTER_LINEAR); im=255*(1-np.exp(-im/205.))*1.10
    l=np.asarray(tx.l).astype('f4'); g=l[...,3:]/255
    if g.max()>0:
        sh=cv2.GaussianBlur(l[...,3],(0,0),9)[...,None]/255; im=im*(1-.55*np.clip(sh*1.6,0,1))
    return im*(1-g)+l[...,:3]*g
def to(P,s,rot=0.,x=CX,y=CY):
    c,d=math.cos(rot),math.sin(rot); P=np.asarray(P); return np.stack([x+s*(P[:,0]*c-P[:,1]*d),y+s*(P[:,0]*d+P[:,1]*c)],1)
def ink_ball(I,x,y,r,hatch=True,col=BLK):
    """a small shaded globe, in pen"""
    disc(I,x,y,r+1,(0,0,0)); th=np.linspace(0,2*math.pi,60); poly(I,np.stack([x+r*np.cos(th),y+r*np.sin(th)],1),col*1.1,3.)
    if hatch:
        for k in range(1,6):
            q=r*(1-k*.17); g=np.linspace(-.2,1.75,16); poly(I,np.stack([x+q*np.cos(g),y+q*np.sin(g)],1),col*.62,1.6)
def ink_sun(I,x,y,r,t,a=1.):
    disc(I,x,y,r+1,(0,0,0)); th=np.linspace(0,2*math.pi,70); poly(I,np.stack([x+r*np.cos(th),y+r*np.sin(th)],1),BLK*1.1*a,3.4)
    for k in range(16):
        q=k*math.pi/8+t*.12; b=r*(1.55 if k%2 else 1.85); poly(I,np.array([[x+r*1.18*math.cos(q),y+r*1.18*math.sin(q)],[x+b*math.cos(q),y+b*math.sin(q)]]),BLK*a,2.6)
    for k in range(1,4): poly(I,np.stack([x+r*(1-k*.24)*np.cos(th[:26]),y+r*(1-k*.24)*np.sin(th[:26])],1),BLK*.55*a,1.5)
# ---------------- the chain: one small mark per step ----------------
def chain(I,t,ink):
    """five marks joined by a line: tick, !, cross, tick, ?"""
    T=(5.0,9.4,17.7,22.0,40.9); X=[340+100*k for k in range(5)]; y=176; r=21
    a=seg(t,4.2,4.8)*(1-seg(t,44.4,44.8))
    if a<=0: return
    ok,bad,dim=(BLK,RDI*1.25,BLK*.28) if ink else (CY_*.9,RO_*.95,np.array(DIM,'f4')*.35)
    for k in range(5):
        on=eo((t-T[k])/.4); c=(ok if k in(0,3) else bad)*a if on>0 else dim*a; th=np.linspace(0,2*math.pi,40); q=r*(1+.35*math.sin(math.pi*cl((t-T[k])/.4)))
        if k<4: poly(I,[[X[k]+r+6,y],[X[k+1]-r-6,y]],(ok if t>T[k+1] else dim)*a*.8,2.4)
        poly(I,np.stack([X[k]+q*np.cos(th),y+q*np.sin(th)],1),c,3.)
        if on<=0: continue
        x=X[k]
        if k in(0,3): poly(I,[[x-9,y+1],[x-2,y+8],[x+10,y-8]],c,4.)
        elif k==1: poly(I,[[x,y-11],[x,y+3]],c,4.4); poly(I,[[x,y+9],[x,y+12]],c,4.6)
        elif k==2: poly(I,[[x-8,y-8],[x+8,y+8]],c,4.); poly(I,[[x+8,y-8],[x-8,y+8]],c,4.)
        else:
            g=np.linspace(math.pi,2.6*math.pi,14); poly(I,np.concatenate([np.stack([x+6.5*np.cos(g),y-5+6.5*np.sin(g)],1),[[x,y+5]]]),c,3.6); poly(I,[[x,y+9],[x,y+12]],c,4.4)
def tag(tx,ink): tx.w(1000,112,[('FIX CHAIN #11',SEPIA if ink else DIM)],46,'pen',an='r')
# ---------------- frame 0: two answers for one orbit ----------------
E0=.60; A0=286.; PET=12
def split_dark(t,tx,v):
    L=np.zeros((H,W,3),'f4'); s=t if t<20 else t-DUR; rot=.10*s+math.pi
    f=np.linspace(0,2*math.pi*PET,PET*260); P=to(path(f,E0,2*math.pi/PET,0.),A0,rot)
    M=2*math.pi*(3.3+.62*s); fb=kepler(M,E0)
    d=((fb-f)%(2*math.pi*PET))[:-1]; tr=np.exp(-d/2.6)            # bright just behind the planet
    k=(f[:-1]/(2*math.pi)).astype(int)%2; col=np.where(k[:,None]==0,CY_,np.array([96,150,255],'f4'))
    _segs(L,P[:-1].astype('f4'),P[1:].astype('f4'),(col*(.62+1.7*tr)[:,None]).astype('f4'),(3.0+4.4*tr).astype('f4'))
    b=to(path([fb],E0,2*math.pi/PET,0.),A0,rot)[0]; blob(L,CX,CY,34,GO_,2.4); blob(L,CX,CY,80,GO_,.35); disc(L,CX,CY,27,GO_*2.2)
    blob(L,b[0],b[1],19,(255,255,255),2.4); blob(L,b[0],b[1],52,CY_,.7)
    tx.w(1000,1480,[('EINSTEIN',CYAN)],92,a=v,an='r'); tx.w(1000,1566,[('it never closes',CREAM)],74,'pen',a=v,an='r'); tag(tx,False)
    return dark_out(L,tx,t)
def split_ink(t,tx,v):
    I=np.zeros((H,W,3),'f4'); s=t if t<20 else t-DUR
    P=to(path(np.linspace(0,2*math.pi,300),E0,0,0),A0,0.); fb=kepler(2*math.pi*(.36+.50*s),E0)
    poly(I,P,BLK*1.1,5.4);
    c=A0*E0; poly(I,[[CX-A0-c-40,CY],[CX+140,CY]],BLK*.5,1.6); poly(I,[[CX-c,CY-A0*.8-34],[CX-c,CY+A0*.8+34]],BLK*.5,1.6)
    for k in range(1,9):                                             # equal areas in equal times
        g=kepler(2*math.pi*k/9,E0); z=to(path([g],E0,0,0),A0)[0]; poly(I,[[CX,CY],z],BLK*.42,1.5)
    ink_sun(I,CX,CY,27,t); b=to(path([fb],E0,0,0),A0)[0]; ink_ball(I,b[0],b[1],25)
    tx.w(80,330,[('NEWTON',INK)],104,a=v,an='l'); tx.w(84,418,[('the same loop, forever',RED)],66,'pen',a=v,an='l')
    return ink_out(I,tx,t)
def smask(x0,k=.16): return np.clip((xx-(x0-(yy-960)*k))/1.5+.5,0,1)
def cmask(r):
    d=np.hypot(xx-CX,yy-CY)+N.WX[0]*9+N.WX[1]*5; return np.clip((r-d)/3+.5,0,1)
def mix(a,b,m): return a*(1-m[...,None])+b*m[...,None]
def seam(im,m,g=1.):
    e=np.clip(np.abs(cv2.Sobel(m.astype('f4'),cv2.CV_32F,1,0,ksize=3))+np.abs(cv2.Sobel(m.astype('f4'),cv2.CV_32F,0,1,ksize=3)),0,1)
    return im+(cv2.GaussianBlur(e,(0,0),1.6)*1.3+cv2.GaussianBlur(e,(0,0),12)*.9)[...,None]*np.array([255,196,96],'f4')*.8*g
# ---------------- golden page: Newton, Mercury, Vulcan ----------------
EM,AM=.20563593,330.; W0=-.08*math.pi; F0=kepler(-.04*2*math.pi,EM)   # F0: where Newton's planet is when the trouble starts
STEP=math.radians(7.5)                                              # drawn turn per lap: far bigger than the real one, and labelled so
def merc_lap(t): return .75*max(0,t-9.2)                            # laps after the trouble starts
def page_chain(t,tx=None):
    tx=tx or Text(); I=np.zeros((H,W,3),'f4'); u0=eio((t-3.4)/1.0); w0=W0*u0
    e=lerp(E0,EM,u0); A=lerp(A0,AM,u0); L=merc_lap(t); n=int(L)
    # the loop Newton's rule gives, and construction lines
    base=to(path(np.linspace(0,2*math.pi,400),e,0,w0),A)
    fade=lerp(1.,.38,seg(t,9.4,10.4)); poly(I,base,BLK*1.1*fade,5.4)
    if t<20:
        for sgn in(-1,1):
            q=np.array([math.cos(w0),math.sin(w0)])*(A*1.42 if sgn<0 else A*1.05)*sgn; poly(I,[[CX,CY],[CX+q[0],CY+q[1]]],BLK*.45*seg(t,3.6,4.2),1.6)
    M=2*math.pi*(.36+.50*3.4+ (.50*(t-3.4) if t<9.2 else .5*5.8+(L)))
    if t<9.2: fb=kepler(M,e); b=to(path([fb],e,0,w0),A)[0]
    else:                                                            # the real sky: the near point creeps round
        fb=kepler(2*math.pi*(L-.04),EM); turn=STEP
        f=np.linspace(F0,fb,max(2,int((fb-F0)*42))); P=to(path(f,EM,turn,w0),AM)
        age=(fb-f[:-1])/(2*math.pi); poly(I,P,RDI*1.15,np.where(age<1,4.6,2.6),np.clip(1.05-age*.10,.34,1)); b=to(path([fb],EM,turn,w0),AM)[0]
        ww=w0+turn*(L); a=seg(t,10.0,10.6)*(1-seg(t,19.6,20.))
        if a>0:                                                      # how far the near point has moved
            g=np.linspace(w0,ww,40); R=AM*1.33; poly(I,np.stack([CX+R*np.cos(g),CY+R*np.sin(g)],1),RDI*1.4*a,4.)
            for q,c,wd in((w0,BLK*.7,2.),(ww,RDI*1.4,3.4)): poly(I,[[CX,CY],[CX+R*1.05*math.cos(q),CY+R*1.05*math.sin(q)]],c*a,wd)
    # the invented planet
    vu=seg(t,15.6,16.6)
    if vu>0:
        th=np.linspace(-math.pi/2,-math.pi/2+2*math.pi*vu,int(90*vu)+3); r=150.; Q=np.stack([CX+r*np.cos(th),CY+r*np.sin(th)*.96],1).astype('f4')
        _segs(I,Q[:-1][::2],Q[1:][::2],np.tile(BLI*1.2,(len(Q[:-1][::2]),1)).astype('f4'),np.full(len(Q[:-1][::2]),3.4,'f4'))
        g=1.1*(min(t,17.7)-15.6)-.6; vx,vy=CX+r*math.cos(g),CY+r*.96*math.sin(g); gone=seg(t,17.7,18.)
        ink_ball(I,vx,vy,22,gone<.5,BLI*(1-.75*gone))
        if gone>0:                                                   # searched, never found
            z=48*eo((t-17.7)/.3); poly(I,[[vx-z,vy-z],[vx+z,vy+z]],RDI*1.6,8.); poly(I,[[vx+z,vy-z],[vx-z,vy+z]],RDI*1.6,8.)
    ink_sun(I,CX,CY,30,t); ink_ball(I,b[0],b[1],20); chain(I,t,True); tag(tx,True)
    tx.head(t,3.9,9.1,[('Newton: gravity',INK)],[('closes the loop',RED)])
    a=1-seg(t,8.9,9.15); tx.w(540,1500,[('F = G M m / r',INK),('²',INK)],96,'pen',cl((t-4.8)/.8),a); tx.w(540,1590,[('one planet, one Sun: same path every lap',SEPIA)],62,'pen',cl((t-6.2)/.7),a)
    tx.head(t,9.35,15.4,[('But Mercury’s loop',INK)],[('slowly turns',RED)])
    a=1-seg(t,15.2,15.45)
    tx.w(540,1424,[('in 100 years it turns  ',INK),('574',RED),('  arcseconds',INK)],62,'pen',cl((t-10.6)/.8),a)
    tx.w(540,1494,[('other planets explain  ',INK),('531',INK)],62,'pen',cl((t-11.5)/.6),a)
    tx.w(540,1590,[('left over:  ',INK),('43',RED)],98,'pen',cl((t-12.3)/.5),a)
    tx.w(540,1656,[('a coin’s width, 120 m away (drawn bigger)',SEPIA)],50,'pen',cl((t-12.9)/.7),a)
    tx.head(t,15.6,19.8,[('Maybe a hidden planet?',INK)],[('They called it Vulcan',BLUE)],size=88)
    a=1-seg(t,19.6,19.85); tx.w(540,1500,[('Astronomers searched for decades.',INK)],66,'pen',cl((t-16.4)/.8),a); tx.w(540,1590,[('Nothing there.',RED)],96,'pen',cl((t-17.9)/.4),a)
    a=seg(t,19.85,20.1); tx.w(540,340,[('43',RED)],170,'head',a,1.); tx.w(540,1540,[('still missing',INK)],84,'pen',cl((t-20.0)/.4))
    return ink_out(I,tx,t)
# ---------------- dark world: bent space, then the black hole's star ----------------
def bend(r,k): return -k*150/np.sqrt((r/78.)**2+.55)
def proj(P,z,tilt,rot,s=1.,cy=CY):
    c,d=math.cos(rot),math.sin(rot); x=P[:,0]*c-P[:,1]*d; y=P[:,0]*d+P[:,1]*c; Y=y*math.cos(tilt)-z*math.sin(tilt); D=y*math.sin(tilt)+z*math.cos(tilt); q=1500/(1500-D)
    return np.stack([CX+s*x*q,cy+s*Y*q],1).astype('f4')
DROP=21.4; S0=30.0
def laps(t):
    """slow first lap, then the years fly: 180 laps by 39.6 s"""
    u=cl((t-S0)/9.6); return .5+1.25*(t-S0)*(1-u)+180*u**3.1 if t>S0 else .5
NL=int(round(2*math.pi/S_TURN))                                      # 180 laps for one full turn
SF=np.concatenate([np.linspace(-math.pi,math.pi,221)[:-1]])
def lap_pts(k):
    # points spaced evenly along the thin loop (by eccentric anomaly)
    u=np.linspace(-1,1,200); E=math.pi*np.sign(u)*np.abs(u)**1.5; f=2*np.arctan2(math.sqrt(1+S_E)*np.sin(E/2),math.sqrt(1-S_E)*np.cos(E/2)); return f+2*math.pi*k
def flower(L,upto,s,rot,tilt,zf,bright,ink=False,fb=None):
    """every past lap of S301, each turned 2.0 degrees: the real predicted size, nothing exaggerated"""
    n=int(math.ceil(upto+.5)); a0=1.
    for k in range(0,min(n+1,NL+3)):
        f=lap_pts(k); m=f<=fb if fb is not None else np.ones(len(f),bool)
        if m.sum()<2: continue
        f=f[m]; P=path(f,S_E,S_TURN,-math.pi/2)*s; Q=proj(P,bend(np.hypot(P[:,0],P[:,1]),zf),tilt,rot); age=(fb if fb is not None else f[-1])-f[:-1]; age=age/(2*math.pi)
        if ink: poly(L,Q,BLK if k%15 else RDI*1.4,1.3,np.full(len(f)-1,bright))
        else:
            h=k/NL; c=CY_*(1-h)+np.array([255,150,210],'f4')*h if h<.5 else np.array([255,150,210],'f4')*(2-2*h)+GO_*(2*h-1)
            if h<.5: c=CY_*(1-2*h)+np.array([200,140,255],'f4')*2*h
            else: c=np.array([200,140,255],'f4')*(2-2*h)+GO_*(2*h-1)
            poly(L,Q,c,lerp(2.4,1.7,cl(upto/40))+3.0*math.exp(-max(0,upto-k-.5)/1.3),bright*(lerp(.95,.50,cl(upto/40))+1.6*np.exp(-age/.55)))
def bent(t):
    tx=Text(); L=np.zeros((H,W,3),'f4'); go=seg(t,28.9,30.6); k=eo((t-DROP)/.7)*(1+.28*math.exp(-3*(t-DROP))*math.sin(9*(t-DROP)))
    tilt=lerp(lerp(0,1.02,eio((t-DROP)/1.3)),0.,eio((t-29.5)/1.9)); rot=.16*(t-DROP); deep=lerp(1.25,1.9,go); g=1-seg(t,31.8,33.8)
    if g>0:                                                          # space as a grid: rings and spokes sink towards the mass
        for r in np.concatenate([np.linspace(34,130,6),np.linspace(165,760,13)]):
            th=np.linspace(0,2*math.pi,120); P=np.stack([r*np.cos(th),r*np.sin(th)],1); poly(L,proj(P,np.full(120,bend(r,k*deep)),tilt,rot),np.array([74,128,232],'f4'),1.6,np.full(119,g*(.85*math.exp(-(r/560)**2)+.10)))
        for j in range(40):
            r=np.linspace(34,760,44); q=j*math.pi/20; P=np.stack([r*math.cos(q),r*math.sin(q)],1); poly(L,proj(P,bend(r,k*deep),tilt,rot),np.array([74,128,232],'f4'),1.5,g*(.8*np.exp(-(r[1:]/560)**2)+.08))
    a=1-seg(t,29.0,29.9)
    if a>0:                                                          # Mercury rolls round the dent; its loop turns
        Lp=merc_lap(DROP)+.80*(t-DROP); fb=kepler(2*math.pi*(Lp-.04),EM); f=np.linspace(F0,fb,int((fb-F0)*30)); P=path(f,EM,STEP,W0)*AM; Q=proj(P,bend(np.hypot(P[:,0],P[:,1]),k),tilt,rot); ag=(fb-f[:-1])/(2*math.pi)
        poly(L,Q,CY_,2.+3.2*np.exp(-ag/.35),a*(.22+1.6*np.exp(-ag/.35)+.35*np.exp(-ag/5))); b=Q[-1]; blob(L,b[0],b[1],17,(255,255,255),2.2*a); blob(L,b[0],b[1],44,CY_,.7*a)
    z=proj(np.zeros((1,2)),np.array([bend(0,k*deep)*.86]),tilt,rot)[0]; bh=seg(t,29.3,30.2)
    if t<30.2: r=lerp(44,18,bh); blob(L,z[0],z[1],r*1.3,GO_,2.4*(1-bh)); blob(L,z[0],z[1],r*3.6,GO_,.42*(1-bh)); disc(L,z[0],z[1],r,GO_*2.3*(1-bh))
    if t>29.6:                                                       # the star's laps
        n=laps(t); fb=2*math.pi*math.floor(n)+kepler(2*math.pi*(n-math.floor(n)),S_E) if n<NL else 2*math.pi*(NL+.5)
        # laps are counted from far point to far point
        fb=kepler(2*math.pi*(n-1),S_E) if n<NL+1 else 2*math.pi*NL
        s=222.; al=seg(t,30.1,30.7); br=al*lerp(1.,.62,seg(n,5,150)); flower(L,n-1,s,rot-.16*(S0-DROP),tilt,k*deep*g,br,fb=fb)
        P=path([fb],S_E,S_TURN,-math.pi/2)*s; b=proj(P,bend(np.hypot(P[:,0],P[:,1]),k*deep*g),tilt,rot-.16*(S0-DROP))[0]; sp=1-seg(n,12,60); blob(L,b[0],b[1],14,(255,255,255),2.4*al*(.3+.7*sp)); blob(L,b[0],b[1],40,GO_,.8*al*(.3+.7*sp))
    if bh>0:
        zc=z if t<34 else np.array([CX,CY]); th=np.linspace(0,2*math.pi,60); disc(L,zc[0],zc[1],24*bh,(-60,-60,-60)); poly(L,np.stack([zc[0]+22*np.cos(th),zc[1]+22*np.sin(th)],1),GO_*1.8*bh,4.)
    chain(L,t,False); tag(tx,False)
    tx.head(t,DROP+.25,28.9,[('Einstein: ',CYAN),('space',CREAM)],[('itself bends',CREAM)])
    a=1-seg(t,28.7,29.); tx.w(540,1440,[('extra turn = 6',CREAM),('π',CREAM,'gr'),('GM / c²a(1 – e²)',CREAM)],66,'pen',cl((t-23.0)/.9),a)
    v=MERC43*eo((t-24.2)/1.3)
    if t>24.2: tx.w(540,1550,[(f'= {v:.0f}',GOLD)],138,'head',1.,a); tx.w(540,1636,[('arcseconds a century: ',CREAM),('the missing piece!',GOLD)],58,'pen',cl((t-24.4)/1.1),a); tx.w(540,1692,[('(turn drawn bigger)',DIM)],44,'pen',cl((t-25.6)/.4),a)
    tx.head(t,29.5,34.2,[('Now try it at a',CREAM)],[('black hole',GOLD)]); tx.head(t,34.4,40.5,[('Einstein predicts a',CREAM)],[('2° turn every lap',GOLD)])
    a=seg(t,30.2,30.6)*(1-seg(t,33.9,34.2)); tx.w(540,1520,[('star S301: up to ',CREAM),('8%',GOLD),(' of light speed',CREAM)],72,'pen',cl((t-30.3)/.7),a); tx.w(540,1600,[('fastest star known in our galaxy',CREAM)],52,'pen',cl((t-31.2)/.6),a)
    a=seg(t,34.3,34.6)
    if a>0:
        n=min(NL,max(1,int(laps(t)))); tx.w(540,1530,[(f'lap {n}',GOLD)],118,'head',1.,a); tx.w(540,1604,[(f'simulated: {int(round(n*S_P)):,} years',CREAM)],54,'pen',1.,a)
    return dark_out(L,tx,t)
# ---------------- last page: the flower in ink, and the open question ----------------
_fl=None
def page_flower(t):
    global _fl
    tx=Text(); rot=.16*(t-S0)
    I=np.zeros((H,W,3),'f4'); flower(I,NL,222.,rot,0.,0.,.42,ink=True)
    for k,c in((1.04,.9),(1.09,.45)): th=np.linspace(0,2*math.pi,300); poly(I,np.stack([CX+222*(1+S_E)*k*np.cos(th),CY+222*(1+S_E)*k*np.sin(th)],1),BLK*c,2.)
    r=62; disc(I,CX,CY,r,(0,0,0)); disc(I,CX,CY,30,BLK*1.7); a=eo((t-41.0)/.6)   # the hole, and which way it may spin
    for j in range(3):
        q=np.linspace(0,1.45*a,26)+j*2*math.pi/3+t*2.2; P=np.stack([CX+48*np.cos(q),CY+48*np.sin(q)],1); poly(I,P,RDI*1.6,5.)
        if a>.5: x,y=P[-1]; d=q[-1]+math.pi/2; poly(I,[[x+15*math.cos(d+2.5),y+15*math.sin(d+2.5)],[x+4*math.cos(d),y+4*math.sin(d)],[x+15*math.cos(d-2.5),y+15*math.sin(d-2.5)]],RDI*1.6,5.)
    chain(I,t,True); tag(tx,True)
    tx.head(t,40.75,44.8,[('How fast does',INK)],[('the black hole spin?',RED)])
    a=1-seg(t,44.5,44.8); tx.w(540,1546,[('Its spin would shift the flower slightly.',INK)],64,'pen',cl((t-41.5)/.7),a); tx.w(540,1622,[('S301 dives in again: ',INK),('2031',RED)],72,'pen',cl((t-42.5)/.5),a)
    return ink_out(I,tx,t)
def split_x(t):
    s=t if t<20 else t-DUR; x=540+26*math.sin(2*math.pi*s/3.)*(1-seg(abs(s),2.2,3.2)); return x
def split(t):
    s=t if t<20 else t-DUR; v=(1-seg(t,3.0,3.3)) if t<20 else seg(t,45.2,45.6); x0=split_x(t)
    if t<20: x0+=1000*eio((t-3.0)/.8)
    else: x0=lerp(1500,x0,eio((t-44.7)/.8))
    m=smask(x0); d=split_dark(t,Text(),v)
    if t>20:                                                         # the ink flower dries away as Newton's oval returns
        q=seg(t,44.8,45.3); pg=page_flower(t) if q<=0 else split_ink(t,Text(),v) if q>=1 else page_flower(t)*(1-q)+split_ink(t,Text(),v)*q
    else: pg=split_ink(t,Text(),v) if t<3.4 else page_chain(t)
    im=seam(mix(pg,d,m),m)
    if v>.01:                                                        # the 'vs' badge rides on the seam
        y=540; x=x0-(y-960)*.16; b=im.copy(); disc(b,x,y,56,GO_); disc(b,x,y,51,(14,18,40)); tx=Text(); tx.w(x,y+19,[('vs',CREAM)],66); l=np.asarray(tx.l).astype('f4'); g=l[...,3:]/255; b=b*(1-g)+l[...,:3]*g; im=im*(1-v)+b*v
    return im
def frame(t):
    if t<3.8 or t>=44.7: im=split(t)
    elif t<DROP: im=page_chain(t)
    elif t<40.4:
        im=bent(t)
        if t<DROP+.36: m=cmask(1500*eo((t-DROP)/.36)); im=seam(mix(page_chain(DROP-.01),im,m),m)
    else:
        im=page_flower(t)
        if t<41.05: m=smask(lerp(1300,-260,eio((t-40.4)/.65))); im=seam(mix(bent(t),im,m),m)
    im=im+np.random.default_rng(int(t*FPS)%7).normal(0,1.5,(H,W,1))
    return np.clip(im,0,255).astype('u1')
if __name__=='__main__':
    m=sys.argv[1]
    if m in('png','sheet'):
        ts=[float(x) for x in sys.argv[2].split(',')]; I=[Image.fromarray(frame(x)) for x in ts]
        if m=='png': [q.save(f'{sys.argv[3]}_{x:.2f}.jpg',quality=93) for q,x in zip(I,ts)]
        else:
            n=len(I); c=min(6,n); S=Image.new('RGB',(c*330,-(-n//c)*587))
            for k,q in enumerate(I): S.paste(q.resize((324,576),Image.LANCZOS),(k%c*330,k//c*587))
            S.save(sys.argv[3],quality=90)
    else:
        a,b=int(sys.argv[2]),int(sys.argv[3]); p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-crf','15','-preset','fast','-pix_fmt','yuv420p',sys.argv[4]],stdin=subprocess.PIPE)
        for f in range(a,b): p.stdin.write(frame(f/FPS).tobytes())
        p.stdin.close(); sys.exit(p.wait())
