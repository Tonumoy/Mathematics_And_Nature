"""SOURCE CODE #27: the ants that cannot stop. python3 film.py still t1,t2,.. out.jpg | video a b out.mp4"""
import sys,math,subprocess,numpy as np,cv2
from gl3 import *
import notebook as NB
from PIL import Image,ImageDraw,ImageFont
FPS=30; DUR=48.0
T=dict(dive=4.2,march=10.2,meet=17.9,book=22.0,esc=31.2,end=39.9,step=44.2)
Z=np.load('mill.npz'); MA,MB=Z['A'],Z['B'].astype('f4'); Z=np.load('march.npz'); CA,CB=Z['A'],Z['B'].astype('f4'); Z=np.load('escape.npz'); EA,EB,EI=Z['A'],Z['B'].astype('f4'),int(Z['esc'])
r=np.hypot(CA[-1,:,0],CA[-1,:,1]); keep=np.abs(r-7)<3.2; keep[0]=True; CA=CA[:,keep]
RS=np.load('ringscent.npy')
G=np.random.default_rng(1); PROP={k:(G.uniform(0,1,n)**1.3,G.uniform(.88,1.10,n)) for k,n in(('m',MA.shape[1]),('c',CA.shape[1]),('e',EA.shape[1]))}
cl=lambda v,a=0.,b=1.:max(a,min(b,v)); ss=lambda u:(lambda u:u*u*(3-2*u))(cl(u)); s5=lambda u:(lambda u:u**3*(u*(6*u-15)+10))(cl(u)); seg=lambda t,a,b:cl((t-a)/(b-a)); mix=lambda a,b,u:np.asarray(a,float)*(1-u)+np.asarray(b,float)*u
def at(A,s,fps=30):
    x=cl(s*fps,0,len(A)-1.001); i=int(x); u=x-i; a,b=A[i],A[i+1]; q=a*(1-u)+b*u; d=np.angle(np.exp(1j*(b[:,2]-a[:,2]))); q[:,2]=a[:,2]+d*u; return q
def sc_(B,s,fps=15): x=cl(s*fps,0,len(B)-1.001); i=int(x); return B[i]*(1-x+i)+B[i+1]*(x-i)
def pack(A,k,glow=None):
    n=len(A); t,s=PROP[k]; return np.c_[A[:,:3],A[:,3]*6.0,t,np.zeros(n) if glow is None else glow,s,np.zeros(n)]
MR=1.5
ms=lambda t:(t-T['end'])*MR if t>=T['end'] else (DUR-T['end']+t)*MR      # the end of the film runs into its own first frame
# the ant the camera rides with: on the rim, nearest the lens when the dive starts
def _pick(s,ang,R0=(7.6,9.6)):
    a=at(MA,s); rr=np.hypot(a[:,0],a[:,1]); th=np.arctan2(a[:,1],a[:,0]); q=np.abs(np.angle(np.exp(1j*(th-ang))))+3*(rr<R0[0])+3*(rr>R0[1]); return int(q.argmin())
FJ=_pick(ms(5.6),-1.75,(8.0,9.6)); SJ=_pick(ms(T['step']),-1.62,(8.0,9.6))
_a=at(MA,ms(T['step'])); _h=_a[SJ,2]; _d=_a[:,:2]-_a[SJ,:2]; _b=-(_d[:,0]*math.cos(_h)+_d[:,1]*math.sin(_h)); _l=np.abs(-_d[:,0]*math.sin(_h)+_d[:,1]*math.cos(_h)); FOL=[]
for _g in (1.35,2.5,3.6,4.7,5.8,6.9,8.0,9.1,10.2,11.3):          # the ants already behind it, one body length apart
    _c=np.hypot(_b-_g,_l*1.2); _c[[SJ]+[j for j,_ in FOL]]=99; FOL.append((int(_c.argmin()),_g))
def smo(j,s,w=.5): P=np.array([at(MA,s+q)[j] for q in np.linspace(-w,w,7)]); return P[:,:2].mean(0)
WIDE0=((0,-13.4,17.2),(0,-.35,0),40.)
def wide(t):          # slow swing used at both ends of the film; same value at t=0 and t=DUR
    if t>=T['end']: k=1+1.45*(1-s5((t-46.0)/2.0)); a=.10*(DUR-t)/8
    else: k=1-.05*ss(t/4.2); a=-.10*t/8
    q=(k-1)/1.45; return np.array([13.4*k*math.sin(a),-13.4*k*math.cos(a),17.2*k]),np.array([0,-.35+1.2*max(0,q),0.]),40.
SUN=(-.62,.45,.50)
def orb(L,off,az0,el0,D0,HT,D1,u):
    D=math.exp(math.log(D0)*(1-u)+math.log(D1)*u); w=(D-D0)/(D1-D0); el=math.radians(el0*(1-u)+86*u); az=math.radians(az0*(1-u)-90*u); tg=mix(np.r_[L+off,.12],HT,w); return tg+D*np.array([math.cos(el)*math.cos(az),math.cos(el)*math.sin(az),math.sin(el)]),tg,w
OV=np.array([-.15,1.0,0.])
STEP=(0,0)
def shot(r,t):
    global STEP
    """returns the picture without words"""
    if t<T['march'] or t>=T['end']:
        s=ms(t); A=at(MA,s); g=np.zeros(len(A)); cam,tg,fov=wide(t); u=0; gl=0.; ap=3.; foc=None
        if t<T['march']:
            u=s5((t-T['dive']+.3)/2.0); p=smo(FJ,s); th=math.atan2(p[1],p[0]); ra=np.array([math.cos(th),math.sin(th)]); ta=np.array([-ra[1],ra[0]]); v=seg(t,6.3,T['march']); gz=.0
            c2=np.r_[p+ra*(2.35-.35*v)+ta*(1.5-.7*v),1.35-.40*v]; t2=np.r_[p+-ra*.15+ta*(-.12+.1*v),.12]; cam=mix(cam,c2,u); tg=mix(tg,t2,u); fov=mix(40,36,u); gl=1.05*ss((t-6.2)/1.2); ap=3+5*u
        spot=(0,0,30-18*u,.12) if u<.02 else (float(tg[0]*u),float(tg[1]*u),30-18*u,.12)
        A2=pack(A,'m',g); lost=t-T['step']
        if t>=T['step']-.6:
            w=ss((lost+.6)/.6); A2[SJ,5]=w*(.8-.4*ss((t-46)/1.5)); A2[SJ,4]=.2; A2[SJ,6]=1.+.45*w
            if lost>0:                                     # the ones that step out are drawn by hand: the first, then a few behind it
                q0=at(MA,ms(T['step'])); past=[at(MA,ms(T['step'])-k*.1)[SJ,:3] for k in range(30,0,-1)]; q=q0[SJ]; h=math.remainder(q[2],2*math.pi); x,y=q[0],q[1]; PT=[tuple(p) for p in past]+[(x,y,h)]
                for i in range(260): h-=.03*ss(i*.05/1.5)*(1 if h>-.62 else 0); x+=math.cos(h)*.05; y+=math.sin(h)*.05; PT.append((x,y,h))
                PT=np.array(PT); PT[:,2]=np.unwrap(PT[:,2]); cs=np.r_[0,np.cumsum(np.hypot(*np.diff(PT[:,:2],axis=0).T))]; c0=cs[30]
                pos=lambda D:np.array([np.interp(D,cs,PT[:,k]) for k in range(3)])
                A2[SJ,:3]=pos(c0+4.5*lost); A2[SJ,3]=(q[3]+4.5*lost)*6.
                for k,(jj,gap) in enumerate(FOL):
                    w=s5((lost-.12*k)/.7); D=c0+4.5*lost-gap; p=pos(D)
                    if D>0.2: A2[jj,:2]=A2[jj,:2]*(1-w)+p[:2]*w; A2[jj,2]+=float(np.angle(np.exp(1j*(p[2]-A2[jj,2]))))*w; A2[jj,3]=(q0[jj,3]+4.5*lost)*6.
            STEP=tuple(A2[SJ,:2])
        im=r.draw(A2,cam,tg,fov,(sc_(MB,s)/.16).clip(0,1),(0,0,44,44),gl,sun=SUN,ap=ap,focus=foc,T=t,spot=spot,seed=int(t*30),dark=1-.28*ss((t-6.2)/1.2) if t<T['march'] else 1.,shr=None if u<.5 else 6.,expo=1.36-.28*u)
        return im
    if t<T['book']+.6:
        s=1+(t-T['march'])*(21.1/(T['meet']-T['march'])) if t<T['meet'] else 22.1+(t-T['meet'])*3.3
        A=at(CA,s); L=np.array([at(CA,s+q)[0,:2] for q in np.linspace(-.6,.6,7)]).mean(0); h=float(at(CA,s)[0,2]); u=s5((t-12.2)/3.3); cam,tg,w=orb(L,np.array([-.45,.0]),-44-6*(t-10.2),17,3.9,OV,52.,u); fov=mix(38,40,u)
        gl=mix(.95,1.25,seg(t,T['meet'],T['book'])); dk=mix(.85,.62,s5((t-T['meet'])/1.2)); return r.draw(pack(A,'c'),cam,tg,fov,(sc_(CB,s)/.19).clip(0,1.3),(0,0,56,56),float(gl),sun=SUN,ap=float(8*(1-u)),T=t,spot=(float(tg[0]),float(tg[1]),float(mix(11,34,w)),.10),seed=int(t*30),dark=float(dk),fog=((.035,.028,.024),float(mix(.040,.014,w**.5))),shr=float(mix(7,24,w)))
    s=max(0.,t-T['esc']-.45)*2.2; A=at(EA,s); g=np.zeros(len(A)); g[EI]=.5*ss((t-T['esc']-.2)/.6); L=np.array([at(EA,s+q)[EI,:2] for q in np.linspace(-.5,.5,7)]).mean(0)
    a=s5((t-T['esc']-.3)/1.9); b=s5((t-33.95)/1.7); off=np.array([-.25,.1]); az=-42-7*(t-T['esc'])
    if b<=0: cam,tg,w=orb(L,off,az,20,4.6,OV,52.,1-a)
    else: cam,tg,w=orb(L,off,az,20,4.6,OV+np.array([2.2*ss((t-35)/3),-.6*ss((t-35)/3),0]),52.,b)
    return r.draw(pack(A,'e',g),cam,tg,float(mix(38,40,w)),(sc_(EB,s)/.13).clip(0,1.2),(0,0,56,56),1.05,sun=SUN,ap=float(8*(1-w)**2),T=t,spot=(float(tg[0]),float(tg[1]),float(mix(11,34,w)),.10),seed=int(t*30),dark=.72,fog=((.035,.028,.024),float(mix(.040,.014,w**.5))),shr=float(mix(8,26,w)))
# ---------- the notebook page ----------
CX,CY,CR=540,1008,378
def bend(s,u):
    """a circle that opens into a straight line. s 0..1 along the path, u 0 circle .. 1 line. returns points and directions"""
    Ltot=2*math.pi*CR; L=Ltot*(1-u)+900*u; k=2*math.pi*(1-u)/L; x=(s-.5)*L
    if k<1e-6: return np.stack([CX+x,np.full_like(x,CY-60*u)],-1),np.zeros_like(x)
    R_=1/k; th=x*k; return np.stack([CX+R_*np.sin(th),CY-60*u+(CR*(1-u)+0*u)+R_*(np.cos(th)-1)],-1),-th
def inkant(ink,p,a,z,c,ph):
    ca,sa=math.cos(a),math.sin(a); M=np.array([[ca,-sa],[sa,ca]]); q=lambda v:(np.array(v,float)*z)@M.T+p
    m=np.zeros((H,W),'u1') if False else None; x0,y0=int(p[0]-z*1.1),int(p[1]-z*1.1); n=int(z*2.2)+2; 
    if x0<0 or y0<0 or x0+n>=W or y0+n>=H: return
    m=np.zeros((n,n),'u1'); o=np.array([x0,y0]); f=lambda v:tuple(int(k) for k in np.round((q(v)-o)*16))
    for x,rx,ry in((.30,.12,.10),(.06,.13,.065),(-.30,.19,.12)): cv2.ellipse(m,f((x,0)),(int(rx*z*16),int(ry*z*16)),math.degrees(a),0,360,255,-1,cv2.LINE_AA,4)
    for i,(hx,fx) in enumerate(((.12,.36),(.05,.05),(-.03,-.34))):
        for s in(1,-1): w=.09*math.sin(ph+(i%2)*math.pi+(0 if s>0 else math.pi)); cv2.polylines(m,[np.array([f((hx,.04*s)),f(((hx+fx)/2+w*.5,.26*s)),f((fx+w,.44*s))],'i4')],False,255,max(1,int(z*.045)),cv2.LINE_AA,4)
    for s in(1,-1): cv2.polylines(m,[np.array([f((.38,.05*s)),f((.50,.20*s)),f((.66,.13*s))],'i4')],False,255,max(1,int(z*.04)),cv2.LINE_AA,4)
    ink[y0:y0+n,x0:x0+n]=np.maximum(ink[y0:y0+n,x0:x0+n],(m.astype('f4')/255)[...,None]*c*1.15)
def pline(ink,P,c,w,u=1.): NB.stroke(ink,np.asarray(P,float),c,w,u)
def note(d,x,y,s,size,col,u,font='pen',an='ms'):
    if u<=0: return
    f=ImageFont.truetype({'pen':'pen.ttf','head':'head.ttf'}[font],size); l=Image.new('RGBA',(W,H),(0,0,0,0)); e=ImageDraw.Draw(l); e.text((x,y),s,font=f,fill=col+(255,),anchor=an)
    if u<1: b=e.textbbox((x,y),s,font=f,anchor=an); cut=np.clip((b[0]-20+(b[2]-b[0]+60)*u-np.arange(W))/22,0,1); l.putalpha(Image.fromarray((np.asarray(l.getchannel('A')).astype('f4')*cut[None]).astype('u1')))
    d.alpha_composite(l)
def bookpage(t):
    q=t-T['book']; ink=np.zeros((H,W,3),'f4'); d=Image.new('RGBA',(W,H),(0,0,0,0)); K,Rk=NB.BLACK_INK,NB.RED_INK; u=s5((t-25.7)/1.0)*(1-s5((t-28.4)/1.0)); S=np.linspace(0,1,400)
    P,_=bend(S,u); pline(ink,P,K*.42,2); 
    n=44; off=(t*.045)%(1/n) if False else 0; ph=t*16; sp=(t-T['book'])*.055
    for i in range(n):
        s=((i+.5)/n+sp)%1.; p,a=bend(np.array([s]),u); red=i==0 and t>28.6; inkant(ink,p[0],float(a[0]),62-22*u,Rk*1.1 if red else K,ph+i*1.7)
    # headings
    a1=(1-seg(t,25.45,25.75)); a2=seg(t,25.9,26.3)*(1-seg(t,28.3,28.6)); a3=seg(t,28.7,29.1)
    if a1>0: note(d,540,270,'A giant circle',118,NB.INK,seg(t,22.35,23.0) if a1>=1 else a1,'head'); note(d,540,1000,'William Beebe',78,NB.SEPIA,seg(t,23.2,23.8) if a1>=1 else a1); note(d,540,1085,'“Edge of the Jungle”, 1921',58,NB.SEPIA,seg(t,23.7,24.5) if a1>=1 else a1)
    if a2>0:
        U=seg(t,25.95,26.5) if t<28.3 else a2; note(d,540,270,'366 metres around',112,NB.INK,U,'head'); W1=900/(366/105); x0=90
        for k in range(4):
            v=seg(t,26.3+k*.22,26.9+k*.22)*(1 if t<28.3 else a2); w=W1 if k<3 else 900-3*W1; y0=1045; h=W1*68/105
            if v<=0: continue
            c=K*(.95 if k<3 else .5)*(1 if t<28.3 else a2); x=x0+k*W1; pline(ink,[(x,y0),(x+w,y0)]+([(x+w,y0+h),(x,y0+h),(x,y0)] if k<3 else [(x+w,y0+h),(x,y0+h)]),c,4,1); 
            if k<3 and v>.4: pline(ink,[(x+w/2,y0),(x+w/2,y0+h)],c*.8,2); g=np.linspace(0,2*math.pi,60); pline(ink,np.stack([x+w/2+W1*.087*np.cos(g),y0+h/2+W1*.087*np.sin(g)],1),c*.8,2); [pline(ink,[(X,y0+h*.2),(X+s*W1*.157,y0+h*.2),(X+s*W1*.157,y0+h*.8),(X,y0+h*.8)],c*.8,2) for X,s in((x,1),(x+w,-1))]
        note(d,540,1315,'3½ football pitches, end to end',66,NB.RED,seg(t,27.0,27.7) if t<28.3 else a2)
    if a3>0:
        lap=s5((t-29.0)/1.9); note(d,540,270,'One lap',118,NB.INK,a3,'head'); g=np.linspace(0,2*math.pi,200)-math.pi/2; R_=205; pline(ink,np.stack([CX+R_*np.cos(g),CY+R_*np.sin(g)],1),K,5,seg(t,28.7,29.2))
        for k in range(12): A=k*math.pi/6; pline(ink,[(CX+R_*.86*math.sin(A),CY-R_*.86*math.cos(A)),(CX+R_*.96*math.sin(A),CY-R_*.96*math.cos(A))],K,5 if k%3==0 else 3) if t>28.9 else None
        mn=150*lap
        for L,A,w in((.52,2*math.pi*mn/720,11),(.78,2*math.pi*mn/60,6)): pline(ink,[(CX,CY),(CX+R_*L*math.sin(A),CY-R_*L*math.cos(A))],Rk*1.1 if w<8 else K*1.1,w) if t>29.0 else None
        note(d,540,460,f'{int(mn//60)} h {int(mn%60):02d} min',104,NB.RED,a3)
    return NB.compose(ink,d,t)
# ---------- words on top ----------
PB='px.ttf'; PS='/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf'; LM='/usr/share/texmf/fonts/opentype/public/lm/lmroman12-bold.otf'; LI='/usr/share/texmf/fonts/opentype/public/lm/lmroman10-bolditalic.otf'
_f={}
def F(p,s): return _f.setdefault((p,s),ImageFont.truetype(p,s))
AMB=(255,190,60)
def parts(d,cx,y,P,size,a=1.,font=PB):
    f=F(font,size); w=sum(d.textlength(s,font=f) for s,_ in P); x=cx-w/2
    for s,c in P: d.text((x,y),s,font=f,fill=tuple(c)+(int(255*a),),anchor='ls'); x+=d.textlength(s,font=f)
def over(im,l,sh=.75,blur=14):
    A=np.asarray(l).astype('f4'); a=A[...,3:]/255; s=np.clip(cv2.GaussianBlur(a[...,0],(0,0),blur)*1.9,0,1)[...,None]*sh; o=im.astype('f4')*(1-s); return (o*(1-a)+A[...,:3]*a).clip(0,255).astype('u1')
import json,os
CAP=json.load(open('cap.json')) if os.path.exists('cap.json') else []
WH=(255,255,255)
def hud(im,t,r):
    l=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(l); book=T['book']+.3<t<T['esc']+.3
    if not book: d.text((1010,150),'SOURCE CODE #27',font=F(PS,36),fill=(255,255,255,205),anchor='rs')
    def head(a,b,L,y=300,s=104,fin=.25):
        v=ss((t-a)/fin) if a>0 else 1.; v*=1-ss((t-b+.25)/.25)
        if a<=t<b and v>0:
            for i,p in enumerate(L): parts(d,540,y+i*s*1.12+(1-v)*18,p,s,v)
    head(0,4.1,[[('WHY CAN’T',WH)],[('THEY ',WH),('STOP?',AMB)]],s=124)
    head(6.7,10.0,[[('THEY FOLLOW',WH)],[('A ',WH),('SMELL',(110,245,225))]],s=108)
    head(40.1,44.1,[[('EVERYONE FOLLOWS.',WH)],[('NOBODY CHECKS.',AMB)]],s=92)
    head(44.6,47.8,[[('ONE STEP OUT',AMB)],[('CAN BREAK THE CIRCLE',WH)]],s=80)
    if T['meet']+.4<t<T['book']+.1:
        v=ss((t-T['meet']-.4)/.35)*(1-ss((t-T['book']+.15)/.25)); parts(d,540,285,[('MORE SMELL = MORE FOLLOWERS',WH)],54,v)
        x=205; y=420; c=(255,255,255,int(255*v)); d.text((110,y),'chance to turn left  =',font=F(LM,46),fill=c,anchor='lm'); X=775
        d.text((X,y-34),'L²',font=F(LI,64),fill=(110,245,225,int(255*v)),anchor='mm'); d.line((X-110,y+4,X+110,y+4),fill=c,width=4); d.text((X,y+44),'L² + R²',font=F(LI,60),fill=c,anchor='mm'); parts(d,540,552,[('L, R = smell on each side',(200,235,230))],40,v,PS)
        k=RS[int(min(len(RS)-1,(22.1+(t-T['meet'])*3.3)*15))]/RS[int(22.1*15)]; parts(d,540,990,[('smell on the path',WH)],50,v); parts(d,540,1160,[('in our simulation',(200,235,230))],40,v,PS); parts(d,540,1100,[(f'× {k:.1f}',(110,245,225))],104,v)
    if 15.1<t<T['meet']+.3:
        s=1+(t-T['march'])*(21.1/(T['meet']-T['march'])) if t<T['meet'] else 22.1+(t-T['meet'])*3.3; A=at(CA,s); v=ss((t-15.1)/.3)*(1-ss((t-T['meet']+.5)/.25))
        for i,s_,c,dy in((0,'FRONT',AMB,-1),(CA.shape[1]-1,'BACK',(110,245,225),1)):
            x,y,_=r.proj((A[i,0],A[i,1],.1))
            if -200<x<W+200:
                dy=-1; X=cl(x+(230 if i else -130),150,930); Y=y+dy*(150 if i else 150); d.line((x,y+dy*24,X,Y-dy*36),fill=c+(int(255*v),),width=5); d.ellipse((x-26,y-26,x+26,y+26),outline=c+(int(255*v),),width=5); f=F(PB,50); w=d.textlength(s_,font=f)/2+26; d.rounded_rectangle((X-w,Y-40,X+w,Y+40),40,fill=c+(int(250*v),)); d.text((X,Y),s_,font=f,fill=(15,12,10,int(255*v)),anchor='mm')
    if t>=T['step']-.1:                                      # ring the one that steps out
        s=ms(t); v=ss((t-T['step']+.1)/.3)*(1-ss((t-46.2)/.4)); x,y,_=r.proj((*STEP,.1)); R_=46; d.ellipse((x-R_,y-R_,x+R_,y+R_),outline=AMB+(int(255*v),),width=6)
    for c in CAP[:-1]:
        if c['a']<=t<c['b']:
            y=1500 if len(c['L'])>1 else 1535
            for i,Ln in enumerate(c['L']): parts(d,540,y+i*76,[(w+' ',AMB if a<=t<b else WH) for w,a,b in Ln],60 if not book else 56,1.)
            break
    return over(im,l,.8 if not book else .0) if not book else bookcap(im,l)
def bookcap(im,l):
    A=np.asarray(l).copy(); a=A[...,3:].astype('f4')/255; s=np.clip(cv2.GaussianBlur(a[...,0],(0,0),16)*2.2,0,1)[...,None]*.80; o=im.astype('f4')*(1-s)+np.array([26,16,10],'f4')*s; return (o*(1-a)+A[...,:3]*a).clip(0,255).astype('u1')
xx,yy=np.meshgrid(np.arange(W,dtype='f4'),np.arange(H,dtype='f4')); TOR=cv2.resize(np.random.default_rng(2).normal(0,1,(48,27)).astype('f4'),(W,H),interpolation=cv2.INTER_CUBIC)*16+cv2.resize(np.random.default_rng(3).normal(0,1,(192,108)).astype('f4'),(W,H),interpolation=cv2.INTER_CUBIC)*6
def torn(a,b,u,grow=True):
    """b tears open from the ring both ways"""
    d=np.abs(np.hypot(xx-CX,yy-CY)-CR)+TOR; e=u*1050-70; m=np.clip((e-d)/3,0,1)[...,None]; rim=np.exp(-((d-e)/16)**2)[...,None]*(0<u<1); return (a*(1-m)+b*m+rim*np.array([255,190,90],'f4')*.8).clip(0,255).astype('u1')
def frame(r,t):
    if t<T['book'] or t>=T['esc']+.6: im=shot(r,t)
    elif t<T['book']+.6: im=torn(shot(r,t).astype('f4'),bookpage(t).astype('f4'),ss((t-T['book'])/.6))
    elif t<T['esc']: im=bookpage(t)
    else: im=torn(bookpage(t).astype('f4'),shot(r,t).astype('f4'),ss((t-T['esc'])/.6))
    for c,w in((T['march'],.32),(T['end'],.5)):                       # soft dissolves
        if c-w/2<=t<c+w/2:
            o=shot(r,c-1e-3 if t>=c else c+1e-3); k=ss((t-c+w/2)/w); a,b=(im,o) if t<c else (o,im); im=(a.astype('f4')*(1-k)+b.astype('f4')*k).astype('u1'); shot(r,t) if c==0 else None
    return hud(im,t,r)
if __name__=='__main__':
    r=R(1.)
    if sys.argv[1]=='still':
        import time; o=[]
        for t in map(float,sys.argv[2].split(',')): t0=time.time(); o.append(frame(r,t)); print(t,round(time.time()-t0,2),flush=True)
        cv2.imwrite(sys.argv[3],cv2.cvtColor(np.hstack([cv2.resize(i,None,fx=float(sys.argv[4]) if len(sys.argv)>4 else .4,fy=float(sys.argv[4]) if len(sys.argv)>4 else .4,interpolation=cv2.INTER_AREA) for i in o]),cv2.COLOR_RGB2BGR),[1,92])
    else:
        a,b=int(sys.argv[2]),int(sys.argv[3]); p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-crf','12','-preset','fast','-pix_fmt','yuv420p',sys.argv[4]],stdin=subprocess.PIPE)
        for i in range(a,b): p.stdin.write(frame(r,i/FPS).tobytes())
        p.stdin.close(); sys.exit(p.wait())
