"""v4: ink page + a solid, lit world (solid.py) in place of the wire hologram. Same timing as render3."""
import sys, math, subprocess, numpy as np, cv2
from PIL import Image
import render3 as R3, solid
from render3 import *
AA=2; WARM=np.array([255,190,110],'f4'); COOL=np.array([190,226,255],'f4'); GOLDL=np.array([255,206,128],'f4')
def trail(L,dep,P,z,T,rot,col,w,a,cy=CY):
    """a thread of light lying in the world: hidden where a solid thing is in front of it"""
    Q,D,q=cam(P,z,T,rot,cy); far=np.sqrt((Q[:,0]-CX)**2+(Q[:,1]-cy)**2+FOC**2)/q     # distance from the eye
    x=np.clip(Q[:,0].astype(int),0,W-1); y=np.clip(Q[:,1].astype(int),0,H-1); see=(far<dep[y,x]+7).astype('f4'); f=np.broadcast_to(np.asarray(a,'f4'),(len(Q)-1,))*see[1:]*see[:-1]*np.interp(D[1:],[-460,460],[.55,1.25])
    poly(L,Q,col,np.broadcast_to(np.asarray(w,'f4'),(len(Q)-1,))*q[1:],f)
def out4(w,L,tx,t):
    w=w+(L/255.)**1.6*1.15; s=cv2.resize(w,(W//4,H//4),interpolation=cv2.INTER_AREA); hot=np.clip(s-.55,0,4)
    b=cv2.GaussianBlur(s,(0,0),2.5)*.10+cv2.GaussianBlur(hot,(0,0),8)*.16+cv2.GaussianBlur(hot,(0,0),34)*.12; im=solid.film(w+cv2.resize(b,(W,H),interpolation=cv2.INTER_LINEAR))
    v=np.clip(1.12-((xx-540)/900)**2*.45-((yy-960)/1300)**2*.55,0,1); im=im*v[...,None]
    l=np.asarray(tx.l).astype('f4'); g=l[...,3:]/255
    if g.max()>0: sh=cv2.GaussianBlur(l[...,3],(0,0),10)[...,None]/255; im=im*(1-.6*np.clip(sh*1.6,0,1))
    return im*(1-g)+l[...,:3]*g
def shade_z(P,k): return dent(np.hypot(P[:,0],P[:,1]),k)-8
def bent4(t):
    tx=Text(); L=np.zeros((H,W,3),'f4'); T,rot=view(t); k=eo((t-DROP)/.8)*(1+.30*math.exp(-3*(t-DROP))*math.sin(9*(t-DROP)))
    n=lap3(DROP)+.80*(t-DROP); fb=kepler(2*math.pi*(n-.04),EM); f=np.linspace(F0,fb,int((fb-F0)*30)); P=path(f,EM,STEP,W0)*AM; ag=(fb-f[:-1])/(2*math.pi); z=shade_z(P,k)+4; zt=z+32*np.exp(-(fb-f)/.16)
    w,dep=solid.world(0,T,rot,k,t,sunR=78,sunZ=float(dent(0,k)*.72),pla=(P[-1,0],P[-1,1],float(z[-1])+36),plaR=38,aa=AA)
    trail(L,dep,P,zt,T,rot,COOL,1.8+3.2*np.exp(-ag/.3),.42+1.5*np.exp(-ag/.3)+.3*np.exp(-ag/4))
    chain3(L,t,False); tag(tx,False); tx.head(t,DROP+.35,27.9,[('Space itself',GOLD)],[('is bent',CREAM)],size=108)
    a=1-seg(t,27.6,27.9); tx.w(540,1500,[('extra drift = 6',CREAM),('π',CREAM,'gr'),('GM / c²a(1 – e²)',CREAM)],64,'pen',cl((t-22.6)/.9),a); v=MERC43*eo((t-23.9)/.9)
    if t>23.9: tx.w(540,1622,[('= ',CREAM),(f'{v:.0f}',GOLD)]+([('  exact match',CREAM)] if t>24.9 else [(' arcseconds',CREAM)]),100,'pen',1.,a)
    return out4(w,L,tx,t)
def hole4(t):
    tx=Text(); L=np.zeros((H,W,3),'f4'); T,rot=view(t); k=lerp(1.,1.75,eio((t-HOLE)/1.)); a=seg(t,HOLE,HOLE+.5); w,dep=solid.world(1,T,rot,k,t,bh=lerp(6.,25.,eo((t-HOLE)/.9)),aa=AA)
    n=min(laps3(t),NL+.999); fb=kepler(2*math.pi*(n-1),S_E); u=np.linspace(-1,1,170); E=np.sign(u)*np.abs(u)**1.5*math.pi; base=2*np.arctan2(math.sqrt(1+S_E)*np.sin(E/2),math.sqrt(1-S_E)*np.cos(E/2)); s=246.
    for j in range(int(math.ceil(n))):
        f=base+2*math.pi*j; f=f[f<=fb]
        if len(f)<2: continue
        P=path(f,S_E,S_TURN,-math.pi/2)*s; ag=(fb-f[:-1])/(2*math.pi); h=j/NL; c=COOL*(1-h)+GOLDL*h; far=np.clip((np.hypot(P[1:,0],P[1:,1])-70)/130,0,1)
        trail(L,dep,P,0.,T,rot,c,lerp(2.4,1.25,cl(n/40))+3.6*np.exp(-ag/.35),a*far*(lerp(1.,.50,cl(n/70))+1.6*np.exp(-ag/.5)))
    b=path([fb],S_E,S_TURN,-math.pi/2)*s; p,D,q=cam(b,0.,T,rot); g=a*(1-.6*seg(n,12,60)); blob(L,p[0,0],p[0,1],13,(255,250,240),3.2*g); blob(L,p[0,0],p[0,1],34,GOLDL,.8*g)
    chain3(L,t,False); tag(tx,False); o=1-seg(t,35.7,36.); tx.head(t,HOLE+.25,36.,[('Near a black hole',GOLD)],[('space bends far more',CREAM)],size=92)
    m=min(NL,max(1,int(n))); tx.w(540,1530,[('star S301,  ',CREAM),(f'lap {m}',GOLD)],96,'pen',cl((t-28.8)/.6),o); tx.w(540,1614,[('simulated: Einstein’s 2° shift every lap',CREAM)],58,'pen',cl((t-29.8)/.8),o)
    return out4(w,L,tx,t)
def twin4(t):
    tx=Text(); L=np.zeros((H,W,3),'f4'); end=t>30; s=sec(t); T=1.0; rot=2*math.pi*s/25+math.pi*.98; fin=seg(t,44.0,44.4)*(1-seg(t,48.3,48.7)); A=310.; k=1.
    M=2*math.pi*(3.3+.62*s); fb=kepler(M,E0); f=np.linspace(0,2*math.pi*PET,PET*230); P=path(f,E0,2*math.pi/PET,0.)*A; z=shade_z(P,k)+5; b=path([fb],E0,2*math.pi/PET,0.)*A
    w,dep=solid.world(0,T,rot,k,s+60,sunR=70,sunZ=float(dent(0,k)*.72),pla=(b[0,0],b[0,1],float(shade_z(b,k)[0])+40),plaR=36,aa=AA)
    dd=(fb-f)%(2*math.pi*PET); d=dd[:-1]; trail(L,dep,P,z+35*np.exp(-dd/.16),T,rot,COOL,2.+3.6*np.exp(-d/2.4),.62+1.5*np.exp(-d/2.4))
    if end:
        hq=seg(t,36.5,36.8)*(1-seg(t,43.8,44.)); v=seg(t,49.0,49.4); tx.w(1000,1480,[('EINSTEIN',CYAN)],92,a=max(hq,v),an='r'); tx.w(1000,1566,[('it never closes',CREAM)],74,'pen',a=v,an='r')
        a=1-seg(t,43.8,44.); tick(L,540,1552,1.,COOL*1.3*a,(t-41.5)/.35); tx.w(1000,1570,[('right: extreme gravity',CREAM)],58,'pen',cl((t-41.6)/.6),a,'r')
        if fin>0:
            tx.w(540,330,[('One tiny error',GOLD)],108,'head',cl((t-44.5)/.6),fin); tx.w(540,440,[('showed us that',CREAM)],92,'head',cl((t-45.6)/.6),fin); tx.w(540,552,[('space bends',CYAN)],108,'head',cl((t-46.4)/.5),fin)
            tx.w(540,1590,[('Mercury’s extra ',CREAM),('43',GOLD),(' arcseconds',CREAM)],68,'pen',cl((t-46.4)/.7),fin)
    else: v=1-seg(t,3.0,3.3); tx.w(1000,1480,[('EINSTEIN',CYAN)],92,a=v,an='r'); tx.w(1000,1566,[('it never closes',CREAM)],74,'pen',a=v,an='r')
    tag(tx,False); return out4(w,L,tx,t)
R3.bent3,R3.hole,R3.twin_holo=bent4,hole4,twin4; frame=R3.frame
if __name__=='__main__':
    m=sys.argv[1]
    if m=='png': [Image.fromarray(frame(float(x))).save(f'{sys.argv[3]}_{float(x):.2f}.jpg',quality=93) for x in sys.argv[2].split(',')]
    else:
        a,b=int(sys.argv[2]),int(sys.argv[3]); p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-crf','15','-preset','fast','-pix_fmt','yuv420p',sys.argv[4]],stdin=subprocess.PIPE)
        for f in range(a,b): p.stdin.write(frame(f/FPS).tobytes())
        p.stdin.close(); sys.exit(p.wait())
