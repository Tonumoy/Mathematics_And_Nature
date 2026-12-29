"""FIX CHAIN #11 v3: ink stays flat on the page; everything glowing is a 3D hologram. Cut to the music: hits at 4, 12, 20, 28, 36, 44 s.
python3 render3.py png t1,t2 out | sheet t1,.. out | video a b out"""
import sys, math, subprocess, numpy as np, cv2
from PIL import Image
import render as R
from render import *
DUR=50.; DROP=20.; HOLE=28.; ANSWER=36.; LAST=44.
sec=lambda t:t if t<30 else t-DUR                                   # time that runs through the loop point
# ---------------- 3D camera and hologram parts ----------------
FOC=1250.
def cam(P,z,T,rot,cy=CY,s=1.):
    """plane point (x,y) + height z -> screen, depth (near = +) and size factor"""
    P=np.asarray(P,'f8'); z=np.broadcast_to(np.asarray(z,'f8'),(len(P),)); c,d=math.cos(rot),math.sin(rot)
    x=(P[:,0]*c-P[:,1]*d)*s; y=(P[:,0]*d+P[:,1]*c)*s; z=z*s; D=y*math.sin(T)+z*math.cos(T); q=FOC/(FOC-D)
    return np.stack([CX+x*q,cy+(y*math.cos(T)-z*math.sin(T))*q],1).astype('f4'),D,q
fog=lambda D:np.interp(D,[-460,0,460],[.30,.85,1.55])               # far things are dimmer: this is what makes it read as solid
def line3(L,P,z,T,rot,col,w,a=1.,cy=CY,s=1.):
    Q,D,q=cam(P,z,T,rot,cy,s); f=(fog(D)[1:]*np.broadcast_to(a,(len(Q)-1,))); poly(L,Q,col,np.broadcast_to(np.asarray(w,'f4'),(len(Q)-1,))*q[1:]*.95,f); return Q,D,q
TEAL=np.array([40,170,235],'f4'); ICE=np.array([150,235,255],'f4'); BLU3=np.array([52,110,235],'f4'); AMB=np.array([255,176,70],'f4')
def circ(r,n=140,a0=0.,a1=2*math.pi): th=np.linspace(a0,a1,n); return np.stack([r*np.cos(th),r*np.sin(th)],1)
def projector(L,t,T,rot,a=1.,z=-250.,cy=CY,s=1.):
    """the base that throws the hologram: turning rings, teeth, and a faint cone of light"""
    if a<=0: return
    for r,w,k in((90,2.2,.7),(150,1.6,.5),(300,3.,.9),(318,1.4,.6),(420,1.6,.45)): line3(L,circ(r),z,T,rot,TEAL,w,.62*a*k,cy,s)
    for r0,r1,m,sp,k in((322,344,72,.22,.6),(392,414,48,-.16,.55),(96,112,24,.5,.6)):
        for j in range(m):
            if (j*7)%m<m*.72: q=j*2*math.pi/m+sp*t; line3(L,[[r0*math.cos(q),r0*math.sin(q)],[r1*math.cos(q),r1*math.sin(q)]],z,T,rot,ICE,2.,.55*a*k,cy,s)
    for q0,ln,r,sp in((0,1.1,366,.45),(2.2,.6,366,.45),(4.1,1.4,366,.45),(1,.9,250,-.6),(3.6,1.6,250,-.6)): line3(L,circ(r,40,q0+sp*t,q0+ln+sp*t),z,T,rot,TEAL,5.,.55*a,cy,s)
    for j in range(44):                                              # rays going up
        q=j*2*math.pi/44+.05*t; u=np.linspace(0,1,7); P=np.stack([(300+70*u)*math.cos(q),(300+70*u)*math.sin(q)],1); line3(L,P,z+230*u,T,rot,TEAL,2.4,a*.20*(1-u[1:])*(1+.6*math.sin(j*2.4+t*2.3)),cy,s)
def globe(L,c,cz,r,col,t,T,rot,a=1.,cy=CY,s=1.,spin=.9,nl=10,core=True):
    """a turning wire globe with a bright rim"""
    p,D,q=cam([c],cz,T,rot,cy,s); X,Y=p[0]; k=float(q[0]*s); f=float(fog(D)[0])*a; R_=r*k
    if core: m=((xx-X)**2+(yy-Y)**2)/(R_*R_); 
    a0,b0,c0,d0=max(int(X-R_-3),0),min(int(X+R_+4),W),max(int(Y-R_-3),0),min(int(Y+R_+4),H)
    if core and a0<b0 and c0<d0:
        m=((xx[c0:d0,a0:b0]-X)**2+(yy[c0:d0,a0:b0]-Y)**2)/(R_*R_); g=np.where(m<1,.10+.75*np.clip(m,0,1)**4,0)[...,None]; L[c0:d0,a0:b0]=L[c0:d0,a0:b0]*(1-.75*(m<1)[...,None]*a)+g*col*f
    th=np.linspace(0,2*math.pi,46); V=[]
    for j in range(nl//2): b=j*math.pi/(nl//2)+spin*t; V.append(np.stack([np.cos(th)*math.cos(b),np.cos(th)*math.sin(b),np.sin(th)],1))
    for lat in(-.95,-.5,0,.5,.95): V.append(np.stack([math.cos(lat)*np.cos(th),math.cos(lat)*np.sin(th),np.full(46,math.sin(lat))],1))
    cr,sr=math.cos(rot),math.sin(rot); cT,sT=math.cos(T),math.sin(T)
    for v in V:
        x=v[:,0]*cr-v[:,1]*sr; y=v[:,0]*sr+v[:,1]*cr; z=v[:,2]; Q=np.stack([X+R_*x,Y+R_*(y*cT-z*sT)],1); dn=y*sT+z*cT; poly(L,Q,col,max(1.3,1.7*k),f*np.where(dn[1:]>0,.85,.16))
    poly(L,np.stack([X+R_*np.cos(th),Y+R_*np.sin(th)],1),col,2.4*k,np.full(45,1.1*f)); return X,Y,R_
_q=np.random.default_rng(11); DU=np.stack([_q.uniform(-520,520,230),_q.uniform(-520,520,230),_q.uniform(-240,330,230),_q.uniform(.3,1,230),_q.uniform(0,6.28,230)],1)
def dust(L,t,T,rot,a=1.,cy=CY,s=1.):
    z=-240+(DU[:,2]+240+14*t)%570; p,D,q=cam(DU[:,:2],z,T,rot,cy,s); f=fog(D)*DU[:,3]*(.55+.45*np.sin(t*2+DU[:,4]))*a
    for (x,y),k,w in zip(p,f,q): blob(L,x,y,1.7*w,ICE,.75*k)
def curtain(L,P,z,T,rot,col,a,drop,cy=CY,s=1.):
    """light falling from the track to the floor below it, so the eye can read its height"""
    Q,D,_=cam(P,z,T,rot,cy,s); B,_,_=cam(P,np.asarray(z)-drop,T,rot,cy,s); M=(Q+B)/2; c=np.asarray(col,'f4')*(fog(D)*a)[:,None]; w=np.full(len(Q),2.,'f4'); R._segs(L,Q,M,(c*.62).astype('f4'),w); R._segs(L,M,B,(c*.24).astype('f4'),w)
_hb=None
def holo_bg():
    global _hb
    if _hb is None:
        r=np.hypot((xx-CX)/760,(yy-CY-60)/980); g=np.clip(1.02-r,0,1)**1.7; _hb=np.stack([2+7*g,7+30*g,15+56*g],-1).astype('f4')
        gr=np.zeros((H,W),'f4'); gr[:,30::90]=1; gr[30::90,:]=1; _hb+=(cv2.GaussianBlur(gr,(0,0),.6)*g*9)[...,None]*np.array([.25,.8,1.],'f4')
    return _hb.copy()
def holo_out(L,tx,t,glitch=0.):
    flick=1+.035*math.sin(t*37)+.03*math.sin(t*23.7); S=L*flick*1.38
    S=S*(1-.20*(.5+.5*np.cos(yy*2*math.pi/5)))[...,None]                             # scan lines
    y0=(t*430)%2500-250; S=S*(1+.55*np.exp(-((yy-y0)/46)**2))[...,None]               # a sweep of light
    f=2+int(9*glitch); S[...,0]=np.roll(S[...,0],-f,1); S[...,2]=np.roll(S[...,2],f,1)    # colour fringe
    if glitch>.02:
        g=np.random.default_rng(int(t*30)); 
        for _ in range(9): a=int(g.integers(0,H-140)); b=a+int(g.integers(20,130)); S[a:b]=np.roll(S[a:b],int(g.normal(0,70*glitch)),1)
    s=cv2.resize(S,(W//4,H//4),interpolation=cv2.INTER_AREA); hot=np.clip(s-120,0,900)
    b=cv2.GaussianBlur(s,(0,0),2.2)*.55+cv2.GaussianBlur(s,(0,0),9)*.45+cv2.GaussianBlur(hot,(0,0),sigmaX=46,sigmaY=.9)*np.array([.18,.42,.75],'f4')   # last term: the wide lens streak
    im=holo_bg()+S+cv2.resize(b,(W,H),interpolation=cv2.INTER_LINEAR); im=255*(1-np.exp(-im/200.))*1.12
    l=np.asarray(tx.l).astype('f4'); g=l[...,3:]/255
    if g.max()>0: sh=cv2.GaussianBlur(l[...,3],(0,0),10)[...,None]/255; im=im*(1-.62*np.clip(sh*1.6,0,1)); gl=cv2.GaussianBlur(l[...,:3]*g,(0,0),7); im=im+gl*.38
    return im*(1-g)+l[...,:3]*g
# ---------------- chain marks ----------------
CT=(4.6,7.8,15.9,24.6,41.4)
def chain3(I,t,ink):
    X=[340+100*k for k in range(5)]; y=176; r=21; a=seg(t,4.2,4.8)*(1-seg(t,35.6,36.))
    if a<=0: return
    ok,bad,dim=(BLK,RDI*1.25,BLK*.28) if ink else (ICE*.9,RO_*.95,np.array(DIM,'f4')*.35)
    for k in range(5):
        on=eo((t-CT[k])/.4); c=(ok if k in(0,3,4) else bad)*a if on>0 else dim*a; th=np.linspace(0,2*math.pi,40); q=r*(1+.35*math.sin(math.pi*cl((t-CT[k])/.4))); x=X[k]
        if k<4: poly(I,[[x+r+6,y],[X[k+1]-r-6,y]],(ok if t>CT[k+1] else dim)*a*.8,2.4)
        poly(I,np.stack([x+q*np.cos(th),y+q*np.sin(th)],1),c,3.)
        if on<=0: continue
        if k in(0,3,4): poly(I,[[x-9,y+1],[x-2,y+8],[x+10,y-8]],c,4.)
        elif k==1: poly(I,[[x,y-11],[x,y+3]],c,4.4); poly(I,[[x,y+9],[x,y+12]],c,4.6)
        else: poly(I,[[x-8,y-8],[x+8,y+8]],c,4.); poly(I,[[x+8,y-8],[x-8,y+8]],c,4.)
def tick(I,x,y,k,col,u):
    P=np.array([[-20,2],[-5,18],[24,-20]],'f4')*k+[x,y]; n=np.concatenate([np.linspace(P[0],P[1],12),np.linspace(P[1],P[2],20)]); m=max(2,int(len(n)*cl(u))); poly(I,n[:m],col,9.*k) if u>0 else None
# ---------------- the two answers: page on the left, hologram on the right ----------------
A3=298.
def holo_flower(t,L,cy=CY,a=1.):
    s=sec(t); T=.98+.05*math.sin(2*math.pi*s/12.5); rot=2*math.pi*s/25+math.pi*.98; projector(L,s,T,rot*.4,a,cy=cy); dust(L,s+40,T,rot,a,cy)
    f=np.linspace(0,2*math.pi*PET,PET*230); P=path(f,E0,2*math.pi/PET,0.)*A3; h=26*np.sin(f/PET*3)*0
    M=2*math.pi*(3.3+.62*s); fb=kepler(M,E0); d=((fb-f)%(2*math.pi*PET))[:-1]; tr=np.exp(-d/2.6); k=(f[:-1]/(2*math.pi)).astype(int)%2
    Q,D,q=cam(P,h,T,rot,cy); fg=fog(D)[1:]; col=np.where(k[:,None]==0,ICE,BLU3*1.25)
    R._segs(L,Q[:-1],Q[1:],(col*((.70+1.6*tr)*fg*a)[:,None]).astype('f4'),((2.+4.6*tr)*q[1:]).astype('f4'))
    R._segs(L,Q[:-1]+[0,7],Q[1:]+[0,7],(TEAL*((.16+.5*tr)*fg*a)[:,None]).astype('f4'),np.full(len(d),1.4,'f4'))     # a second, lower edge: the track has thickness
    g=np.linspace(fb-3.6,fb,46); G=path(g,E0,2*math.pi/PET,0.)*A3; curtain(L,G,0.,T,rot,TEAL,np.linspace(0,.9,46)*a,110,cy)
    c=cam([[0,0]],0,T,rot,cy)[0][0]; blob(L,c[0],c[1],84,AMB,.45*a); X,Y,r=globe(L,(0,0),0.,58,AMB,s,T,rot,1.25*a,cy,spin=.6,nl=14); blob(L,X,Y,16,(255,235,200),1.*a)
    b=path([fb],E0,2*math.pi/PET,0.)[0]*A3; X,Y,r=globe(L,b,0.,34,ICE,s,T,rot,1.3*a,cy,spin=1.6); blob(L,X,Y,54,TEAL,.5*a)
def rocket(I,x,y,q,t):
    c,d=math.cos(q),math.sin(q); f=lambda P:np.stack([x+P[:,0]*c-P[:,1]*d,y+P[:,0]*d+P[:,1]*c],1); u=np.linspace(0,math.pi,16)
    B=np.concatenate([np.stack([44*np.sin(u/2)**1.0*0+np.linspace(-26,40,16),-13*np.sin(np.linspace(.75,math.pi,16))],1),np.stack([np.linspace(40,-26,16),13*np.sin(np.linspace(math.pi,.75,16))],1)]); B=np.concatenate([B,B[:1]])
    m=np.zeros((H,W),'u1'); cv2.fillPoly(m,[f(B).astype('i4')],1); I[m>0]=0; poly(I,f(B),BLK*1.2,3.2)
    for s in(-1,1): poly(I,f(np.array([[-10,12*s],[-32,26*s],[-26,9*s]],'f4')),BLK*1.2,3.2)
    disc_=np.stack([14+5*np.cos(np.linspace(0,6.3,18)),5*np.sin(np.linspace(0,6.3,18))],1); poly(I,f(disc_),BLK,2.4)
    for s,l in((-6,26),(0,40),(6,26)): poly(I,f(np.array([[-29,s],[-32-l*(1+.25*math.sin(t*31+s)),s*1.3]],'f4')),RDI*1.4,3.2)
def twin_ink(t):
    I=np.zeros((H,W,3),'f4'); tx=Text(); s=sec(t); end=t>30
    poly(I,to(path(np.linspace(0,2*math.pi,300),E0,0,0),A0),BLK*1.1,5.4); c=A0*E0; poly(I,[[CX-A0-c-40,CY],[CX+140,CY]],BLK*.5,1.6); poly(I,[[CX-c,CY-A0*.8-34],[CX-c,CY+A0*.8+34]],BLK*.5,1.6)
    for k in range(1,9): poly(I,[[CX,CY],to(path([kepler(2*math.pi*k/9,E0)],E0,0,0),A0)[0]],BLK*.42,1.5)
    ink_sun(I,CX,CY,27,t); fb=kepler(2*math.pi*(.36+.50*s),E0); b,b2=to(path([fb,fb+.02],E0,0,0),A0)
    if end and 37.9<t<48.9: rocket(I,b[0],b[1],math.atan2(b2[1]-b[1],b2[0]-b[0]),t)
    else: ink_ball(I,b[0],b[1],25)
    if end:
        hq=seg(t,36.5,36.8)*(1-seg(t,48.6,48.9)); v=seg(t,49.0,49.4); tx.w(80,330,[('NEWTON',INK)],104,a=max(hq,v),an='l'); tx.w(84,418,[('the same loop, forever',RED)],66,'pen',a=v,an='l')
        a=1-seg(t,48.6,48.9); tick(I,112,430,1.15,BLK*1.3*a,(t-38.2)/.35); tx.w(156,448,[('right: almost always',INK)],58,'pen',cl((t-38.3)/.6),a,'l'); tx.w(156,512,[('even for rockets',RED)],58,'pen',cl((t-39.9)/.5),a,'l')
    else: v=1-seg(t,3.0,3.3); tx.w(80,330,[('NEWTON',INK)],104,a=v,an='l'); tx.w(84,418,[('the same loop, forever',RED)],66,'pen',a=v,an='l')
    if t<3.4: tag(tx,True)
    return ink_out(I,tx,t)
def twin_holo(t):
    L=np.zeros((H,W,3),'f4'); tx=Text(); end=t>30; holo_flower(t,L); fin=seg(t,44.0,44.4)*(1-seg(t,48.3,48.7))
    if end:
        hq=seg(t,36.5,36.8)*(1-seg(t,43.8,44.)); v=seg(t,49.0,49.4); tx.w(1000,1480,[('EINSTEIN',CYAN)],92,a=max(hq,v),an='r'); tx.w(1000,1566,[('it never closes',CREAM)],74,'pen',a=v,an='r')
        a=1-seg(t,43.8,44.); tick(L,540,1552,1.,ICE*1.3*a,(t-41.5)/.35); tx.w(1000,1570,[('right: extreme gravity',CREAM)],58,'pen',cl((t-41.6)/.6),a,'r')
        if fin>0:                                                    # the takeaway, alone on screen
            tx.w(540,330,[('One tiny error',GOLD)],108,'head',cl((t-44.5)/.6),fin); tx.w(540,440,[('showed us that',CREAM)],92,'head',cl((t-45.6)/.6),fin); tx.w(540,552,[('space bends',CYAN)],108,'head',cl((t-46.4)/.5),fin)
            tx.w(540,1590,[('Mercury’s extra ',CREAM),('43',GOLD),(' arcseconds',CREAM)],68,'pen',cl((t-46.4)/.7),fin)
    else: v=1-seg(t,3.0,3.3); tx.w(1000,1480,[('EINSTEIN',CYAN)],92,a=v,an='r'); tx.w(1000,1566,[('it never closes',CREAM)],74,'pen',a=v,an='r')
    tag(tx,False); return holo_out(L,tx,t,.9*max(0,1-abs(t-44.12)/.22))
def seam_x(t):
    s=sec(t); x=540+26*math.sin(2*math.pi*s/3.)*(1-seg(abs(s),2.2,3.2))
    if t<30: return x+1000*eio((t-3.)/.8)
    if t<LAST: return lerp(-330,x,eio((t-ANSWER)/.75))
    return lerp(lerp(x,-330,eo((t-LAST)/.5)),x,eio((t-48.4)/.9))
def badge(im,x0,v):
    if v<=.01: return im
    y=540; x=x0-(y-960)*.16; b=im.copy(); disc(b,x,y,56,GO_); disc(b,x,y,51,(14,18,40)); tx=Text(); tx.w(x,y+19,[('vs',CREAM)],66); l=np.asarray(tx.l).astype('f4'); g=l[...,3:]/255; b=b*(1-g)+l[...,:3]*g; return im*(1-v)+b*v
def twin(t):
    x0=seam_x(t); m=smask(x0); v=1-seg(t,3.,3.3) if t<30 else seg(t,49.0,49.4)
    if t>30 and t<ANSWER+.75: q=seg(t,ANSWER,ANSWER+.6); h=hole(t)*(1-q)+twin_holo(t)*q     # the black hole melts into the two answers
    elif m.max()>0: h=twin_holo(t)
    if m.min()>=1: return h
    pg=page3(t) if 3.4<=t<30 else twin_ink(t)
    if m.max()<=0: return pg
    im=seam(mix(pg,h,m),m); im=badge(im,x0,v)
    if t>30:                                                         # the question, right on the seam
        a=seg(t,36.5,36.7)*(1-seg(t,37.8,38.1))
        if a>0:
            tx=Text(); tx.w(540,1240,[('So who was right?',CREAM)],112,'head',cl((t-36.45)/.45),a); l=np.asarray(tx.l).astype('f4'); g=l[...,3:]/255; sh=np.clip(cv2.GaussianBlur(l[...,3],(0,0),16)[...,None]/255*2.2,0,1); im=im*(1-.80*sh); im=im*(1-g)+l[...,:3]*g
    return im
# ---------------- golden page ----------------
def lap3(t): return .75*max(0,t-7.2)
def page3(t):
    tx=Text(); I=np.zeros((H,W,3),'f4'); u0=eio((t-3.4)/1.0); w0=W0*u0; e=lerp(E0,EM,u0); A=lerp(A0,AM,u0); L=lap3(t)
    poly(I,to(path(np.linspace(0,2*math.pi,400),e,0,w0),A),BLK*1.1*lerp(1.,.38,seg(t,7.4,8.4)),5.4)
    for g in(-1,1): q=np.array([math.cos(w0),math.sin(w0)])*(A*1.42 if g<0 else A*1.05)*g; poly(I,[[CX,CY],[CX+q[0],CY+q[1]]],BLK*.45*seg(t,3.6,4.2),1.6)
    if t<7.2: fb=kepler(2*math.pi*(.36+.50*t),e); b=to(path([fb],e,0,w0),A)[0]
    else:
        fb=kepler(2*math.pi*(L-.04),EM); f=np.linspace(F0,fb,max(2,int((fb-F0)*42))); P=to(path(f,EM,STEP,w0),AM); age=(fb-f[:-1])/(2*math.pi)
        poly(I,P,RDI*1.15,np.where(age<1,4.6,2.6),np.clip(1.05-age*.10,.34,1)); b=to(path([fb],EM,STEP,w0),AM)[0]; ww=w0+STEP*L; a=seg(t,8.2,8.8)*(1-seg(t,16.9,17.3))
        if a>0:
            g=np.linspace(w0,ww,40); r=AM*1.33; poly(I,np.stack([CX+r*np.cos(g),CY+r*np.sin(g)],1),RDI*1.4*a,4.)
            for q,c,wd in((w0,BLK*.7,2.),(ww,RDI*1.4,3.4)): poly(I,[[CX,CY],[CX+r*1.05*math.cos(q),CY+r*1.05*math.sin(q)]],c*a,wd)
    vu=seg(t,12.3,13.2)*(1-.75*seg(t,17.0,17.6))
    if vu>0:
        th=np.linspace(-math.pi/2,-math.pi/2+2*math.pi*(seg(t,12.3,13.2)),93); r=150.; Q=np.stack([CX+r*np.cos(th),CY+r*np.sin(th)*.96],1).astype('f4'); R._segs(I,Q[:-1][::2],Q[1:][::2],np.tile(BLI*1.2*(vu if t>17 else 1),(46,1)).astype('f4'),np.full(46,3.4,'f4'))
        g=1.0*(min(t,15.9)-12.3)-.6; vx,vy=CX+r*math.cos(g),CY+r*.96*math.sin(g); gone=seg(t,15.9,16.2); ink_ball(I,vx,vy,22,gone<.5,BLI*(1-.75*gone))
        if gone>0: z=48*eo((t-15.9)/.3); poly(I,[[vx-z,vy-z],[vx+z,vy+z]],RDI*1.6,8.); poly(I,[[vx+z,vy-z],[vx-z,vy+z]],RDI*1.6,8.)
    ink_sun(I,CX,CY,30,t); ink_ball(I,b[0],b[1],20); chain3(I,t,True); tag(tx,True)
    tx.head(t,3.9,7.2,[('Newton: gravity',INK)],[('closes the loop',RED)]); a=1-seg(t,6.95,7.2); tx.w(540,1520,[('F = G M m / r',INK),('²',INK)],100,'pen',cl((t-4.7)/.8),a)
    tx.head(t,7.35,12.1,[('But Mercury drifts',INK)],[('too far',RED)]); a=1-seg(t,11.85,12.1)
    tx.w(540,1464,[('extra drift in 100 years:',INK)],72,'pen',cl((t-8.6)/.6),a); tx.w(540,1552,[('a coin’s width, from 120 m away',RED)],76,'pen',cl((t-9.3)/.8),a); tx.w(540,1630,[('43 arcseconds (drawn bigger here)',SEPIA)],54,'pen',cl((t-10.1)/.7),a)
    tx.head(t,12.3,17.2,[('Maybe a hidden planet?',INK)],[('They called it Vulcan',BLUE)],size=88); a=1-seg(t,16.95,17.2); tx.w(540,1500,[('Astronomers searched for decades.',INK)],66,'pen',cl((t-14.1)/.8),a); tx.w(540,1590,[('Never there.',RED)],100,'pen',cl((t-16.0)/.4),a)
    tx.head(t,17.4,30,[('Einstein had',INK)],[('a stranger idea',RED)],size=100); tx.w(540,1540,[('43 arcseconds, still unexplained',INK)],70,'pen',cl((t-18.2)/.6))
    return ink_out(I,tx,t)
# ---------------- hologram: bent space ----------------
def dent(r,k): return -k*165/np.sqrt((r/84.)**2+.55)
def space_grid(L,k,T,rot,a,dz=0.,cy=CY,s=1.):
    for r in np.concatenate([np.linspace(40,150,6),np.linspace(190,640,10)]): P=circ(r,130); line3(L,P,dent(r,k)+dz,T,rot,BLU3,1.7,a*(.95*math.exp(-(r/470)**2)+.06),cy,s)
    for j in range(36): r=np.linspace(40,640,40); q=j*math.pi/18; line3(L,np.stack([r*math.cos(q),r*math.sin(q)],1),dent(r,k)+dz,T,rot,BLU3,1.5,a*(.85*np.exp(-(r[1:]/470)**2)+.05),cy,s)
def view(t):
    """one camera from the page tearing open to the answer"""
    T=lerp(0.,1.06,eio((t-DROP)/1.2)); T=lerp(T,.86,eio((t-HOLE)/2.)); rot=.17*(t-DROP); return T,rot
def bent3(t):
    L=np.zeros((H,W,3),'f4'); tx=Text(); T,rot=view(t); k=eo((t-DROP)/.8)*(1+.30*math.exp(-3*(t-DROP))*math.sin(9*(t-DROP))); out=1-seg(t,HOLE,HOLE+.5); up=seg(t,DROP+.2,DROP+1.4)
    projector(L,t,T,rot*.5,up*.8,z=-330); dust(L,t,T,rot,up); space_grid(L,k,T,rot,1.)
    n=lap3(DROP)+.80*(t-DROP); fb=kepler(2*math.pi*(n-.04),EM); f=np.linspace(F0,fb,int((fb-F0)*30)); P=path(f,EM,STEP,W0)*AM; z=dent(np.hypot(P[:,0],P[:,1]),k)+6; ag=(fb-f[:-1])/(2*math.pi)
    line3(L,P,z,T,rot,ICE,2.+4.4*np.exp(-ag/.3),out*(.24+1.7*np.exp(-ag/.3)+.4*np.exp(-ag/5))); m=slice(-34,None); curtain(L,P[m],z[m]+0,T,rot,TEAL,np.linspace(0,1.,34)*out*up,120)
    X,Y,r=globe(L,(0,0),dent(0,k)*.80,74,AMB,t,T,rot,1.25,spin=.6,nl=14); blob(L,X,Y,20,(255,235,200),1.1); blob(L,X,Y,120,AMB,.34)
    X,Y,r=globe(L,P[-1],z[-1]+24,37,ICE,t,T,rot,1.3*out,spin=1.6); blob(L,X,Y,58,TEAL,.5*out)
    chain3(L,t,False); tag(tx,False); tx.head(t,DROP+.35,27.9,[('Space itself',CYAN)],[('is bent',CREAM)],size=108)
    a=1-seg(t,27.6,27.9); tx.w(540,1500,[('extra drift = 6',CREAM),('π',CREAM,'gr'),('GM / c²a(1 – e²)',CREAM)],64,'pen',cl((t-22.6)/.9),a); v=MERC43*eo((t-23.9)/.9)
    if t>23.9: tx.w(540,1622,[('= ',CREAM),(f'{v:.0f}',GOLD)]+([('  exact match',CREAM)] if t>24.9 else [(' arcseconds',CREAM)]),100,'pen',1.,a)
    return holo_out(L,tx,t,max(0,1-(t-DROP)/.45))
# ---------------- hologram: the black hole and its flower ----------------
def laps3(t): u=cl((t-HOLE-.4)/6.9); return .5+1.35*max(0,t-HOLE-.4)*(1-u)+NL*u**2.7
SF=232.
def black_hole(L,t,T,rot,a,cy):
    c,D,q=cam([[0,0]],0,T,rot,cy); X,Y=c[0]; g=2.6*t
    for r in np.linspace(38,84,13):                                  # glowing gas; the side coming towards us is brighter
        P=circ(r,90); th=np.linspace(0,2*math.pi,90)[1:]; sd=np.cos(th+rot); line3(L,P,0,T,rot,AMB if r>50 else np.array([255,226,170],'f4'),2.6,a*(1-(r-38)/62)*(.55+.45*sd)*(.75+.25*np.sin(th*7-g*60/r)),cy)
    disc(L,X,Y,29*a,(-40,-40,-40)); th=np.linspace(0,2*math.pi,80); poly(L,np.stack([X+31*a*np.cos(th),Y+31*a*np.sin(th)],1),(255,236,196),4.4,np.full(79,1.6*a)); u=np.linspace(math.pi*1.05,math.pi*1.95,50); poly(L,np.stack([X+44*np.cos(u),Y+40*np.sin(u)],1),AMB,5.,np.full(49,.8*a))
    P=circ(56,40,.0-rot,math.pi-rot); line3(L,P,0,T,rot,np.array([255,226,170],'f4'),5.,.9*a,cy)     # near edge passes in front
def hole(t):
    L=np.zeros((H,W,3),'f4'); tx=Text(); T,rot=view(t); a=seg(t,HOLE,HOLE+.6); k=lerp(1.,1.75,eio((t-HOLE)/1.)); cy=CY
    projector(L,t,T,rot*.5,.8,z=-330,cy=cy); dust(L,t,T,rot,1.,cy); space_grid(L,k,T,rot,lerp(1.,.42,seg(t,29.4,31.5)),dz=-8,cy=cy)
    n=min(laps3(t),NL+.999); fb=kepler(2*math.pi*(n-1),S_E); E=np.sign(np.linspace(-1,1,170))*np.abs(np.linspace(-1,1,170))**1.5*math.pi; base=2*np.arctan2(math.sqrt(1+S_E)*np.sin(E/2),math.sqrt(1-S_E)*np.cos(E/2))
    for j in range(int(math.ceil(n))):
        f=base+2*math.pi*j; f=f[f<=fb]
        if len(f)<2: continue
        P=path(f,S_E,S_TURN,-math.pi/2)*SF; h=j/NL; c=ICE*(1-2*h)+np.array([170,120,255],'f4')*2*h if h<.5 else np.array([170,120,255],'f4')*(2-2*h)+AMB*(2*h-1); ag=(fb-f[:-1])/(2*math.pi); line3(L,P,0.,T,rot,c,lerp(2.6,1.5,cl(n/40))+4.*np.exp(-ag/.35),a*(lerp(1.,.40,cl(n/70))+1.7*np.exp(-ag/.5)),cy)
    f=np.linspace(max(-math.pi,fb-2.2),fb,40); P=path(f,S_E,S_TURN,-math.pi/2)*SF; curtain(L,P,0.,T,rot,AMB,np.linspace(0,.8,40)*seg(t,28.9,29.6)*(1-seg(n,8,40)),150,cy); black_hole(L,t,T,rot,a,cy)
    b=path([fb],S_E,S_TURN,-math.pi/2)*SF; p,D,q=cam(b,0.,T,rot,cy); g=a*(1-.65*seg(n,12,60)); blob(L,p[0,0],p[0,1],17,(255,244,220),2.6*g); blob(L,p[0,0],p[0,1],52,AMB,.8*g)
    chain3(L,t,False); tag(tx,False); o=1-seg(t,35.7,36.); tx.head(t,HOLE+.25,36.,[('At a black hole',GOLD)],[('space bends far more',CREAM)],size=92)
    m=min(NL,max(1,int(n))); tx.w(540,1530,[('star S301,  ',CREAM),(f'lap {m}',GOLD)],96,'pen',cl((t-28.8)/.6),o); tx.w(540,1614,[('simulated: Einstein’s 2° shift every lap',CREAM)],58,'pen',cl((t-29.8)/.8),o)
    return holo_out(L,tx,t,.8*max(0,1-abs(t-HOLE-.1)/.25))
def frame(t):
    if t<3.8 or t>=ANSWER: im=twin(t)
    elif t<DROP: im=page3(t)
    elif t<HOLE:
        im=bent3(t)
        if t<DROP+.36: m=cmask(1500*eo((t-DROP)/.36)); im=seam(mix(page3(DROP-.01),im,m),m)
    else:
        im=hole(t)
        if t<HOLE+.4: q=seg(t,HOLE,HOLE+.4); im=bent3(t)*(1-q)+im*q
    im=im+np.random.default_rng(int(t*FPS)%7).normal(0,1.5,(H,W,1)); return np.clip(im,0,255).astype('u1')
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
