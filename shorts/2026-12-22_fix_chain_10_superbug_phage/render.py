"""FC#10 How do you kill a superbug?  AI stills/clips (labelled) + own simulation, data and maths layers.
python3 render.py png t1,t2 out | sheet t1,.. out | video a b out"""
import sys,json,math,pickle,subprocess,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import cells
W,H,FPS=1080,1920,30
G='/usr/share/fonts/truetype/google-fonts/Poppins-';_f={}
def F(s,w='ExtraBold'):
    w={'ExtraBold':'Bold','SemiBold':'Medium'}.get(w,w)
    if (s,w) not in _f:_f[(s,w)]=ImageFont.truetype(G+w+'.ttf',s)
    return _f[(s,w)]
YE=(255,212,70);TE=(80,232,205);AM=(255,176,70);RD=(255,86,80);WH=(255,255,255);GR=(120,240,150)
L=json.load(open('words_final.json'))
def T(l,w=0): return L[l][w][1]
def E(l,w=-1): return L[l][w][2]
DUR=E(18)+.75
def cl(x,a=0.,b=1.): return max(a,min(b,x))
def ss(u): u=cl(u);return u*u*(3-2*u)
def seg(t,a,b): return ss((t-a)/max(b-a,1e-6))
def eo(u): u=cl(u);return 1-(1-u)**3
def lerp(a,b,u): return a+(b-a)*u
_im={}
def img(n):
    if n not in _im:
        _im[n]=cv2.cvtColor(cv2.imread(f'img/{n}.png'),cv2.COLOR_BGR2RGB)
        if n=='swarm':_im[n]=seam(_im[n])
    return _im[n]
def clip(d,n,ts,fps=25):
    k=cl(ts*fps+1,1,n);a=int(k);b=min(n,a+1);u=k-a
    x=cv2.imread(f'{d}/{a:03d}.jpg')[:,:,::-1].astype('f4')
    if u>.02 and b!=a: x=x*(1-u)+cv2.imread(f'{d}/{b:03d}.jpg')[:,:,::-1].astype('f4')*u
    return x.astype('u1')
yy,xx=np.mgrid[0:H,0:W].astype('f4')
def cam(src,z,cx,cy,t=0,liq=0.,rot=0.):
    """zoom/pan with sub-pixel sampling; liq = gentle liquid drift in px"""
    h,w=src.shape[:2];s=w/(W*z);X=(xx-W/2)*s;Y=(yy-H/2)*s
    cx=cl(cx*w,W/2*s,w-W/2*s);cy=cl(cy*h,H/2*s,h-H/2*s);X=X+cx;Y=Y+cy
    if liq:
        X=X+liq*np.sin(yy/210+t*1.3)*np.sin(xx/260+t*.7);Y=Y+liq*np.sin(xx/190+t*1.1+1)*np.cos(yy/240-t*.8)
    return cv2.remap(src,X,Y,cv2.INTER_CUBIC if z>1 else cv2.INTER_AREA if False else cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
# ---- drifting particles (3 depth layers) ----
_r=np.random.default_rng(5);PT=[(_r.uniform(0,1),_r.uniform(0,1),_r.choice([1,2,3],p=[.6,.3,.1]),_r.uniform(0,6.28)) for _ in range(90)]
def motes(a,t,col,k=1.):
    lay=np.zeros((H//2,W//2,3),'f4')
    for x,y,d,ph in PT:
        px=((x+.012*d*math.sin(t*.5+ph)+t*.006*d)%1)*W/2;py=((y-t*.012*d)%1)*H/2;r=[1.3,2.2,9][d-1]
        v=[.55,.6,.10][d-1]*(.6+.4*math.sin(t*1.5+ph))
        cv2.circle(lay,(int(px*8),int(py*8)),int(r*8),tuple(float(c)*v for c in col),-1,cv2.LINE_AA,3)
    lay=cv2.GaussianBlur(lay,(0,0),1.3);return np.clip(a.astype('f4')+cv2.resize(lay,(W,H))*k,0,255)
# ---- simulation scenes ----
COL=pickle.load(open('colony.pkl','rb'));NF=len(COL);LAST=COL[-1]
LUCK=int(np.argmin((LAST[0]-1)**2+(LAST[1]-1)**2));LX,LY=float(LAST[0][LUCK]),float(LAST[1][LUCK])
CEN=np.array([[c[0].mean(),c[1].mean()] for c in COL]);EXT=np.array([max(np.abs(c[0]-m[0]).max(),np.abs(c[1]-m[1]).max()*.62)+2 for c,m in zip(COL,CEN)])
EXT=np.maximum.accumulate(EXT);ker=np.ones(15)/15
def sm(a): return np.convolve(np.pad(a,7,'edge'),ker,'valid')
CEN=np.stack([sm(CEN[:,0]),sm(CEN[:,1])],1);EXT=np.exp(sm(np.log(EXT)))
BG=(np.array([7,20,38],'f4')*(.35+.9*np.exp(-(((xx-540)/800)**2+((yy-900)/1000)**2)))[...,None]).astype('f4')
def simbase(a,cx,cy,s,red,life,t):
    im=BG.copy();cells.draw(im,a[0].astype('f8'),a[1].astype('f8'),a[2].astype('f8'),a[3].astype('f8'),red,life,float(cx),float(cy),float(s),t)
    lg=(1.18-.55*(((xx-430)/900)**2+((yy-760)/1150)**2))[...,None];return np.clip(im*np.clip(lg,.35,1.2),0,255)
def sc_grow(t):
    t0,t1=T(6,2)-.25,T(7,0)+.9
    u=cl((t-t0)/(t1-t0));k=u*(NF-1);a=COL[int(k)];
    fi=np.arange(NF);c0=np.interp(k,fi,CEN[:,0]);c1=np.interp(k,fi,CEN[:,1]);s=min(330,500/np.interp(k,fi,EXT))
    v=ss((t-t1+.8)/3.4);s=math.exp(lerp(math.log(s),math.log(78),v));c0=lerp(c0,LX,v);c1=lerp(c1,LY,v)
    n=a.shape[1];red=np.zeros(n)
    tl=T(8,1);w=seg(t,tl-.1,tl+.45)
    life=np.ones(n)
    if t>T(8)-.2:
        red[LUCK]=w;s*=1+1.1*ss((t-T(8)+.2)/2.2)
        td=T(8,5)-.1;x=a[0]-LX;y=a[1]-LY;d=np.hypot(x,y)
        lf=1-np.clip((t-td-d*.045-_J[:n]*.3)/.75,0,1);life=lf*lf*(3-2*lf);life[LUCK]=1
        q=[i for i in range(n) if i!=LUCK]+[LUCK];a=a[:,q];red=red[q];life=life[q]
    return simbase(a,c0,c1,s,red,life,t)
_J=np.random.default_rng(2).uniform(0,1,4096)
SEED=[(-3.5,-5),(4.5,2.5),(-2.5,8.5),(5.5,-9.5),(-7,1.5),(1.5,-1.5),(7,9.5)]
PH=np.random.default_rng(9).normal(0,1,(260,4))
def phage_dots(im,c0,c1,s,t,rad,al,free):
    """small amber phages: tumbling in, then spreading with each clearing"""
    lay=Image.new('RGBA',(W,H),(0,0,0,0));d=ImageDraw.Draw(lay)
    for i,(a,b,c,e) in enumerate(PH):
        sx,sy=SEED[i%7];rr=(rad[i%7]*(.55+.5*abs(c)/1.5) if not free else 7*abs(c)+2);an=a*3+t*(.5+.2*b)*(.6 if free else 1)
        x=sx+math.cos(an)*rr;y=sy+math.sin(an)*rr;px=540+(x-0)*s-(c0)*s;py=960+(y-c1)*s
        r=.13*s*(1+.25*b)
        if -20<px<W+20 and -20<py<H+20 and r>1.5: ball(d,px,py,max(r,4)*1.15,AM,al,an)
    a=np.asarray(lay).astype('f4');A=a[...,3:]/255;g=cv2.GaussianBlur(a[...,:3]*A,(0,0),9)
    return np.clip(im*(1-A)+a[...,:3]*A+g*.8,0,255)
def ball(d,x,y,r,col,al=1.,rot=0.,w=None):
    '''tailless phage (PhiX174 type): faceted shell with short spikes'''
    f=lambda k:tuple(int(min(255,q*k)) for q in col)+(int(255*al),)
    if r<4:d.ellipse((x-r,y-r,x+r,y+r),fill=f(1.1));return
    for k in range(10):
        a=rot+k*math.pi/5;p,q=math.sin(a),-math.cos(a);e=r*.17;d.line([(x+p*r*.8,y+q*r*.8),(x+p*r*1.18,y+q*r*1.18)],fill=f(.75),width=max(2,int(r*.2)));d.ellipse((x+p*r*1.2-e,y+q*r*1.2-e,x+p*r*1.2+e,y+q*r*1.2+e),fill=f(1.))
    for k,(m,o) in enumerate(((1,0),(.84,.08),(.6,.2),(.3,.34))):d.ellipse((x-r*m-r*o,y-r*m-r*o,x+r*m-r*o,y+r*m-r*o),fill=f((.62,.88,1.12,1.5)[k]))
def icon(d,x,y,r,col,al=1.,rot=0.,w=None):
    c,s=math.cos(rot),math.sin(rot);R=lambda u,v:(x+(u*c-v*s)*r,y+(u*s+v*c)*r);f=col+(int(255*al),);w=w or max(1,int(r*.16))
    d.line([R(0,.1),R(0,1.3)],fill=f,width=max(1,int(w*1.6)))
    for q in(-1,1): d.line([R(0,1.25),R(.75*q,.85),R(1.05*q,1.75)],fill=f,width=w)
    P=[R(math.sin(k*math.pi/3)*.8,-.55-math.cos(k*math.pi/3)*.8) for k in range(6)];d.polygon(P,fill=f)
    hi=tuple(min(255,int(q*1.25+30)) for q in col)+(int(255*al),);d.polygon([P[0],P[1],R(0,-.55)],fill=hi)
def sc_dodge(t):  # red colony, phages bounce about, nothing dies
    s=lerp(74,66,seg(t,T(12)-.3,E(12)));n=LAST.shape[1]
    im=simbase(LAST,.3,0,s,np.ones(n)*.96,np.ones(n),t);return phage_dots(im,.3,0,s,t,[1]*7,seg(t,T(12),T(12)+.4),True)
def sc_mix(t):  # AI mix: clearings (plaques) grow until the lawn is gone
    t0=T(15,2)-.15;n=LAST.shape[1];s=lerp(66,58,seg(t,T(15)-.3,E(15)))
    r=max(0,(t-t0))*3.5;x,y=LAST[0],LAST[1];D=np.min([np.hypot(x-a,y-b)-r*(1+.12*((i*37)%5-2)) for i,(a,b) in enumerate(SEED)],0)
    lf=np.clip((D+_J[:n]*1.4+.2)/1.1,0,1)
    if t<=t0: lf=np.ones(n)
    im=simbase(LAST,.3,0,s,np.ones(n)*.96,lf,t);return phage_dots(im,.3,0,s,t,[max(1.7,r)]*7,1.,t<t0-9)
# ---- overlays ----
class O:
    def __init__(s): s.im=Image.new('RGBA',(W,H),(0,0,0,0));s.d=ImageDraw.Draw(s.im);s.g=Image.new('RGBA',(W,H),(0,0,0,0));s.gd=ImageDraw.Draw(s.g);s.used=False
    def rich(s,y,parts,size,a=1.,x=540,glow=False,w='ExtraBold',anchor='c'):
        if a<=.01:return
        f=F(size,w);tw=sum(s.d.textlength(p,font=f) for p,_ in parts);X=x-tw/2 if anchor=='c' else x
        l=Image.new('RGBA',(W,H),(0,0,0,0));ld=ImageDraw.Draw(l);sh=Image.new('L',(W,H),0);sd=ImageDraw.Draw(sh);q=X
        for p,c in parts: sd.text((q,y+4),p,font=f,fill=int(230*a),anchor='lm');q+=s.d.textlength(p,font=f)
        bb=(max(0,int(X)-40),max(0,int(y-size)-30),min(W,int(X+tw)+40),min(H,int(y+size)+30))
        cr=sh.crop(bb).filter(ImageFilter.GaussianBlur(10));bk=Image.new('RGBA',cr.size,(0,0,0,0));bk.putalpha(cr.point(lambda v:min(255,int(v*1.5))));s.im.alpha_composite(bk,bb[:2])
        for p,c in parts:
            ld.text((X,y),p,font=f,fill=c+(int(255*a),),anchor='lm')
            if glow and c!=WH: s.gd.text((X,y),p,font=f,fill=c+(int(150*a),),anchor='lm');s.used=True
            X+=s.d.textlength(p,font=f)
        s.im.alpha_composite(l);s.d=ImageDraw.Draw(s.im)
    def panel(s,b,a=1.,fill=(4,12,22),al=190,out=None,r=34):
        if a<=.01:return
        l=Image.new('RGBA',(W,H),(0,0,0,0));ImageDraw.Draw(l).rounded_rectangle(b,r,fill=fill+(int(al*a),),outline=None if out is None else out+(int(255*a),),width=3);s.im.alpha_composite(l);s.d=ImageDraw.Draw(s.im)
    def over(s,base):
        b=Image.fromarray(base).convert('RGBA')
        if s.used: b.alpha_composite(s.g.filter(ImageFilter.GaussianBlur(14)))
        b.alpha_composite(s.im);return b.convert('RGB')
SRC=lambda o,txt,a,y=1300: o.rich(y,[(txt,(225,235,240))],34,a,w='Medium')
def captions(o,t):
    if t<T(0,4)-.02 or t>E(18)+.12:return
    k=max(i for i in range(19) if T(i)-.06<=t);ws=L[k]
    ch=[];cur=[]
    for w in ws:
        cur.append(w);n=sum(len(q[0])+1 for q in cur)
        if len(cur)>=4 or n>=19 or w[0][-1] in '.?!,': ch.append(cur);cur=[]
    if cur: ch.append(cur)
    c=[q for q in ch if q[0][1]-.06<=t][-1]
    act=max(i for i,q in enumerate(c) if q[1]-.06<=t or i==0)
    f=F(68);tot=sum(o.d.textlength(q[0]+' ',font=f) for q in c)-o.d.textlength(' ',font=f);size=68 if tot<860 else int(68*860/tot)
    pr=[(q[0]+(' ' if i<len(c)-1 else ''),YE if i==act else WH) for i,q in enumerate(c)]
    o.rich(1430,pr,size)
NODES=[(T(2,3),0),(T(3,3),1),(T(4),0),(T(5),1),(T(5,5),0),(T(10),1),(T(12),0),(T(15),1),(T(16,5),2)]
def hud(o,t):
    a=seg(t,T(2,3),T(2,3)+.3)*(1-seg(t,T(17)-.2,T(17)+.1))
    if a<.01:return
    for i,(tn,k) in enumerate(NODES):
        if t<tn:break
        q=eo((t-tn)/.35);x=78+i*92;y=232;c=(RD,GR,YE)[k];r=26*(.4+.6*q);A=int(255*a*q)
        if i:o.d.line((x-92+30,y,x-30,y),fill=(230,240,245,int(130*a*q)),width=4)
        o.d.ellipse((x-r,y-r,x+r,y+r),fill=(6,14,24,int(215*a)),outline=c+(A,),width=5)
        if k==1:o.d.line([(x-11,y+1),(x-3,y+10),(x+12,y-9)],fill=c+(A,),width=6,joint='curve')
        else:o.d.text((x,y+1),'!?'[k//2],font=F(34),fill=c+(A,),anchor='mm')
PEN=json.load(open('pen.json'));PA=np.array([[a[1],a[2]] for a in PEN['at']]);PA-=PA.mean(0);RING=PEN['ring']
def molecule(o,t,cx,cy,sc,a,snap=0.,rot=0.):
    if a<=.01:return
    P=PA*[1,-1];c,s=math.cos(rot),math.sin(rot);P=np.stack([P[:,0]*c-P[:,1]*s,P[:,0]*s+P[:,1]*c],1)
    rs=set(RING);cut=None
    for i,j,b in PEN['bo']:
        sy={PEN['at'][i][0],PEN['at'][j][0]}
        if i in rs and j in rs and sy=={'C','N'}:
            q=i if PEN['at'][i][0]=='C' else j
            if any(PEN['at'][n][0]=='O' and bb==2 and q in(x,y) for x,y,bb in PEN['bo'] for n in(x,y)):cut=(i,j)
    # halves drift apart after the cut
    N=len(P);adj={k:[] for k in range(N)}
    for i,j,b in PEN['bo']:
        if (i,j)!=cut:adj[i].append(j);adj[j].append(i)
    off=np.zeros_like(P)
    for q,sg in((cut[0],1),(cut[1],-1)):
        v=P[q]-(P[cut[0]]+P[cut[1]])/2;v/=np.linalg.norm(v)+1e-9;off[q]+=v*snap*.75
        for m in adj[q]:off[m]+=v*snap*.28
    Q=(P+off)*sc+[cx,cy];lay=Image.new('RGBA',(W,H),(0,0,0,0));d=ImageDraw.Draw(lay)
    for i,j,b in PEN['bo']:
        ring=i in rs and j in rs;col=YE if ring else (225,240,248);A=int(255*a)
        if (i,j)==cut and snap>.02:
            if snap<.9:
                m=(Q[i]+Q[j])/2;rr=12+90*snap;d.ellipse((m[0]-rr,m[1]-rr,m[0]+rr,m[1]+rr),outline=RD+(int(255*a*(1-snap)),),width=8)
            continue
        v=Q[j]-Q[i];n=np.array([-v[1],v[0]])/(np.linalg.norm(v)+1e-9)
        for h in ((0,) if b==1 else (-7,7) if b==2 else (0,)): d.line([tuple(Q[i]+n*h),tuple(Q[j]+n*h)],fill=col+(A,),width=9 if ring else 6)
        if b==1.5:
            C=np.mean([Q[k] for k,x in enumerate(PEN['at']) if any(k in(p,q) and bb==1.5 for p,q,bb in PEN['bo'])],0);m0,m1=Q[i]+(C-Q[i])*.2,Q[j]+(C-Q[j])*.2;d.line([tuple(m0),tuple(m1)],fill=col+(int(A*.6),),width=4)
    if snap>.45:   # water finishes the cut: the open end becomes an acid (OH), the N keeps an H
        q=cut[0] if PEN['at'][cut[0]][0]=='C' else cut[1];n=cut[1] if q==cut[0] else cut[0];v=Q[n]-Q[q];v/=np.linalg.norm(v);A=int(255*a*ss((snap-.45)/.4))
        e=Q[q]+v*sc*.62;d.line([tuple(Q[q]),tuple(e)],fill=(255,120,110,A),width=6);d.text(tuple(e+v*26),'OH',font=F(38,'Bold'),fill=(255,120,110,A),anchor='mm')
    for k,(e,_,_) in enumerate(PEN['at']):
        if e!='C':
            c={'N':(120,190,255),'O':(255,120,110),'S':(255,225,90)}[e];x,y=Q[k];d.ellipse((x-27,y-27,x+27,y+27),fill=(6,16,28,int(245*a)),outline=c+(int(255*a),),width=4);d.text((x,y),e,font=F(34,'Bold'),fill=c+(int(255*a),),anchor='mm')
    o.im.alpha_composite(lay);o.d=ImageDraw.Draw(o.im);o.g.alpha_composite(lay);o.gd=ImageDraw.Draw(o.g);o.used=True
CDC=[('Penicillin',1941,1942),('Vancomycin',1958,1988),('Methicillin',1960,1960),('Cefotaxime',1980,1983),('Azithromycin',1980,2011),('Imipenem',1985,1996),('Ciprofloxacin',1987,2007),('Daptomycin',2003,2004),('Ceftaz.-avibactam',2015,2015)]
def chart(o,t):
    t0=T(5)-.1;a=seg(t,t0,t0+.3)
    o.panel((50,300,1030,1330),a,al=205);o.rich(360,[('YEARS UNTIL ',WH),('RESISTANCE',RD)],52,a)
    X=lambda y:470+(y-1941)/(2016-1941)*500
    for i,(n,y0,y1) in enumerate(CDC):
        q=seg(t,t0+.15+i*.13,t0+.45+i*.13);y=455+i*88
        if q<=0:continue
        o.d.text((84,y),n,font=F(36,'SemiBold'),fill=(230,240,245,int(255*a*q)),anchor='lm')
        g=seg(t,T(5,4)+i*.09,T(5,4)+.45+i*.09);x0,x1=X(y0),X(y0)+(X(y1)-X(y0))*g
        o.d.line((X(1941),y,X(2016),y),fill=(255,255,255,26),width=2)
        if g>0:o.d.line((x0,y,x1,y),fill=RD+(int(235*a),),width=12);o.gd.line((x0,y,x1,y),fill=RD+(150,),width=16);o.used=True
        o.d.ellipse((x0-13,y-13,x0+13,y+13),fill=TE+(int(255*a*q),))
        if g>.9:
            o.d.ellipse((x1-13,y-13,x1+13,y+13),fill=RD+(int(255*a),))
            lab='same year' if y1==y0 else f'{y1-y0} yr';r=x1+22;an='lm'
            if x1>840:r=x0-22;an='rm'
            tw=o.d.textlength(lab,font=F(36,'Bold'));bx=(r-6,y-24,r+tw+6,y+24) if an=='lm' else (r-tw-6,y-24,r+6,y+24);o.d.rectangle(bx,fill=(6,14,22,255));o.d.text((r,y),lab,font=F(36,'Bold'),fill=WH+(int(255*a),),anchor=an)
    o.d.text((X(1941),1245),'1941',font=F(36,'SemiBold'),fill=(190,210,220,int(255*a)),anchor='mm');o.d.text((X(2015),1245),'2015',font=F(36,'SemiBold'),fill=(190,210,220,int(255*a)),anchor='mm')
    o.rich(1296,[('Data: CDC · first resistant germ on its list',(190,210,220))],27,a,w='Medium')
def count(o,t):
    t0,t1=T(6,2)-.25,T(7,0)+.9;t2=T(7,6)-.08;u=cl((t-t0)/(t1-t0))
    n=COL[int(u*(NF-1))].shape[1];lg=math.log2(n)
    if t>t1-.0:lg=lerp(math.log2(COL[-1].shape[1]),30,ss((t-t1)/(t2-t1)))
    N=n if t<=t1 else int(2**lg) if t<t2 else 2**30;hr=lg/3;a=seg(t,t0,t0+.25)*(1-seg(t,T(8)+.1,T(8)+.4))
    h=(22+int(hr))%24;ck=f'{(h-1)%12+1}:{int(hr%1*3+1e-6)*20:02d} '+('PM' if h>=12 else 'AM')
    o.rich(420,[(f'{N:,}',TE if N<1e8 else YE)],116 if N<1e8 else 104,a,glow=True)
    o.rich(520,[(ck,WH),('   ideal growth',(190,215,220))],42,a,w='SemiBold')
    e=seg(t,T(7)+.1,T(7)+.4)*(1-seg(t,T(8)+.1,T(8)+.4))
    if e>0:
        o.panel((250,1190,830,1330),e,al=200);f=F(72);X=300;o.d.text((X,1262),'N = 2',font=f,fill=WH+(int(255*e),),anchor='lm');X+=o.d.textlength('N = 2',font=f)+4;o.d.text((X,1232),'minutes / 20',font=F(40,'Bold'),fill=YE+(int(255*e),),anchor='lm')
_dna=np.random.default_rng(4).choice(list('ACGT'),(60,22))
def dna(o,t,box,a,sp=3.):
    x0,y0,x1,y1=box;l=Image.new('RGBA',(W,H),(0,0,0,0));d=ImageDraw.Draw(l);cw=(x1-x0)/14;rh=cw*1.25;C={'A':TE,'C':AM,'G':WH,'T':(120,190,255)}
    nr=int((y1-y0)/rh)+1;typed=max(0,(t-T(13,4))*sp*14)
    top=max(0,int(typed//14)-nr+2)
    for r in range(nr):
        for c in range(14):
            i=(top+r)*14+c
            if i<typed:d.text((x0+(c+.5)*cw,y0+(r+.5)*rh),_dna[(top+r)%60,c],font=F(max(12,int(cw*.72)),'Bold'),fill=C[_dna[(top+r)%60,c]]+(int(235*a),),anchor='mm')
    m=Image.new('L',(W,H),0);ImageDraw.Draw(m).rectangle(box,fill=255);l.putalpha(Image.composite(l.getchannel('A'),Image.new('L',(W,H),0),m));o.im.alpha_composite(l);o.d=ImageDraw.Draw(o.im);o.g.alpha_composite(l);o.gd=ImageDraw.Draw(o.g);o.used=True
WIN=set(np.random.default_rng(12).choice(285,16,replace=False).tolist())
def grid(o,t):
    t0=T(14)-.05;tw=T(14,5)-.05;lit=0
    for i in range(285):
        r,c=divmod(i,19);x=76+c*49;y=520+r*56;q=eo((t-t0-(r*19+c)*.0042)/.25)
        if q<=0:continue
        w=i in WIN;k=ss((t-tw)/.4)
        if w:
            col=tuple(int(lerp(p,z,k)) for p,z in zip((120,150,165),AM));s=13*q*(1+.55*k);ball(o.d,x,y-6,s,col,1.,0)
            if k>.05:ball(o.gd,x,y-6,s*1.15,AM,.8*k);o.used=True
        else:ball(o.d,x,y-6,12*q,(120,150,165),1-.72*k)
    n=min(285,int(max(0,(t-t0))/1.25*285));k=t>=tw
    o.rich(420,[('16',YE),(' of 285 worked',WH)] if k else [(f'{n}',TE),(' designs built',WH)],76,seg(t,t0,t0+.2),glow=True)
    SRC(o,'King et al., Science, Aug 2026',seg(t,tw,tw+.3),1350)
# ---- shots ----
def V1(t0,z0,z1,sp=1.):
    return lambda t:cam(clip('v1',153,(t-t0)*sp),lerp(z0,z1,ss((t-t0-.35)/3)),.5,.52)
def st(n,a,b,z0,z1,c0,c1,liq=0.):
    def f(t):
        u=cl((t-a)/(b-a),-.2,1.2);u=u*.45+.55*ss(u);return cam(img(n),lerp(z0,z1,u),lerp(c0[0],c1[0],u),lerp(c0[1],c1[1],u),t,liq)
    return f
def seam(x):
    h=x.shape[0];y=np.linspace(0,1,h);m=np.clip((y-.262)/(.40-.262),0,1);m=(m*m*(3-2*m))[:,None,None]
    lum=np.clip((x.max(2,keepdims=True).astype('f4')-70)/60,0,1);m=np.maximum(m,lum)
    return np.clip(x*m+np.array([2,7,18],'f4')*(1-m),0,255).astype('u1')
_B=np.random.default_rng(21);BP=[(_B.uniform(0,6.28),_B.uniform(.45,1.1),_B.uniform(.55,1.25),_B.uniform(-25,25),k%4) for k in range(26)]
def _spr():
    '''phages cut out of the same still, so released ones match the picture'''
    src=cv2.cvtColor(cv2.imread('img/swarm.png'),cv2.COLOR_BGR2RGB);o=[]
    for x0,y0,x1,y1 in ((312,828,392,962),(110,790,172,896),(210,814,268,900),(402,724,494,842)):
        c=src[int(y0*2.5):int(y1*2.5),int(x0*2.5):int(x1*2.5)].astype('f4');h,w=c.shape[:2]
        l=np.clip((c[...,0]-34)/46,0,1);u,v=np.meshgrid(np.linspace(-1,1,w),np.linspace(-1,1,h));l=l*np.clip((1-np.maximum(abs(u),abs(v)))/.12,0,1);l=cv2.GaussianBlur(l.astype('f4'),(0,0),1.2)
        o.append(np.dstack([np.clip(c*1.25,0,255),l*255]).astype('u1'))
    return [Image.fromarray(q) for q in o]
SPR=_spr()
def V2(t):
    x=cam(seam(clip('v2',N2,(t-T(11,4)+.25)*V2SP+V2OFF)),1.03,.5,.5).astype('f4');u=(t-T(11,6)+.05)/.95
    if u>0:      # new phages thrown out by the burst
        e=eo(u);lay=Image.new('RGBA',(W,H),(0,0,0,0));x*=1+.45*max(0,1-u*2.5)
        for an,sp,z,ro,k in sorted(BP,key=lambda q:q[2]):
            q=SPR[k];m=z*(.35+.75*e);q=q.resize((max(2,int(q.width*m)),max(2,int(q.height*m))),Image.LANCZOS).rotate(ro+ro*u,Image.BICUBIC,expand=True)
            if u<.15:q.putalpha(q.getchannel('A').point(lambda v:int(v*u/.15)))
            px,py=int(540+math.cos(an)*sp*640*e-q.width/2),int(960+math.sin(an)*sp*800*e-q.height/2)
            t_=Image.new('RGBA',(W,H),(0,0,0,0));t_.paste(q,(px,py));lay.alpha_composite(t_)
        a=np.asarray(lay).astype('f4');A=a[...,3:]/255;x=x*(1-A)+a[...,:3]*A
    return np.clip(x,0,255).astype('u1')
import os
N2=len(os.listdir('v2')) if os.path.isdir('v2') else 1;V2SP,V2OFF=2.1,1.2
S=[]
def add(a,b,f,m=None,k=1.,g=1.):S.append((a,b,f,m,k,g))
k0=T(0,3)-.1;k1=T(1)-.05;k2=T(2)-.08;k3=T(3)-.1;kb=T(3,5)-.12;k4=T(4)-.08;k5=T(5)-.12;k6=T(6,2)-.3;k9=T(9)-.05;k10=T(10)-.06;k11=T(11)-.08;kB=T(11,4)-.25;k12=T(12)-.1;k13=T(13)-.08;k14=T(14)-.12;k15=T(15)-.1;k16=T(16)-.08;k17=T(17)-.08;k18=T(18,4)-.1
add(0,k0,V1(-.35,1.0,1.07),AM);add(k0,k1,st('knee',k0,k1,1.0,1.15,(.5,.5),(.55,.5)),(180,220,230),.35)
add(k1,k2,st('walk',k1,k2,1.02,1.16,(.5,.5),(.55,.6)),(255,210,140),.6)
add(k2,k3,st('dish',k2,k3,1.02,1.35,(.5,.5),(.5,.52)),(200,220,230),.2)
add(k3,kb,st('burst',k3,kb,1.3,1.12,(.45,.62),(.5,.5),5.),TE,1.,.38);add(kb,k4,st('burst',kb,k4,1.12,1.62,(.5,.5),(.62,.5),5.),TE,1.4)
add(k4,k5,st('red',k4,k5,1.05,1.32,(.5,.5),(.53,.53),4.),RD,.7);add(k5,k6,st('dish',k5,k6,1.35,1.5,(.5,.52),(.5,.55)),None,0,.3)
add(k6,k9,sc_grow,TE,.5)
add(k9,k11,st('swarm',k9,k11,1.0,1.28,(.5,.5),(.5,.56),5.),AM,.7)
add(k11,kB,V1(k11+.1,1.05,1.28,1.25),AM,.5);add(kB,k12,V2,None)
add(k12,k13,sc_dodge,RD,.3);add(k13,k14,st('lab',k13,k14,1.05,2.1,(.5,.5),(.54,.4)),(160,210,230),.25)
add(k14,k15,st('lab',k14,k15,2.1,2.2,(.54,.4),(.54,.4)),None,0,.22);add(k15,k16,sc_mix,AM,.4)
add(k16,k17,st('lab',k16,k17,1.5,1.12,(.5,.72),(.5,.62)),AM,.35);add(k17,k18,st('cold',k17,k18,1.02,1.4,(.5,.5),(.5,.82)),(255,215,160),.3)
add(k18,DUR+1,V1(DUR-.35-1.6,1.0,1.0,1.) if 0 else (lambda t:cam(clip('v1',153,max(.01,.35-(DUR-t)*.18)),lerp(1.07,1.0,ss((t-k18)/(DUR-k18))),.5,.52)),AM)
XF=.30
def shot(i,t):
    a,b,f,m,k,g=S[i];x=f(t);x=x.astype('f4')
    if m is not None:x=motes(x,t,m,k)
    return x*g
def push(x,z):
    if abs(z-1)<.002:return x
    M=np.array([[z,0,(1-z)*W/2],[0,z,(1-z)*H/2]],'f4');return cv2.warpAffine(x,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
def base(t):
    i=max(k for k,s in enumerate(S) if s[0]<=t+1e-6 or k==0);x=None
    if i+1<len(S) and t>S[i][1]-XF/2:j,u=i+1,(t-S[i][1]+XF/2)/XF;p,q=i,j
    elif i>0 and t<S[i][0]+XF/2:p,q=i-1,i;u=(t-S[i][0]+XF/2)/XF
    else:return shot(i,t)
    w=ss(u);A=push(shot(p,t),1+.22*u*u);Bb=push(shot(q,t),1+.14*(1-u)**2);return A*(1-w)+Bb*w
yv=(1-.38*np.clip(((xx-540)/760)**2+((yy-960)/1250)**2,0,1.4)/1.4)[...,None]
scr=np.ones((H,1,1),'f4');yl=np.arange(H);scr[:,0,0]=1-.34*np.exp(-((yl-1440)/150)**2)
scT=np.ones((H,1,1),'f4');scT[:,0,0]=1-.62*np.exp(-(np.maximum(0,yl-430)/150)**2)
GN=[np.random.default_rng(s).normal(0,1.6,(H,W,1)).astype('f4') for s in range(5)]
def frame(t):
    b=base(t);hi=np.clip(b-165,0,None);sm_=cv2.resize(hi,(270,480),interpolation=cv2.INTER_AREA);b=b+cv2.resize(cv2.GaussianBlur(sm_,(0,0),8),(W,H))*.55
    tt=max(seg(t,T(7),T(7)+.6)*(1-seg(t,k9-.1,k9+.1)),seg(t,k12-.1,k12+.1)*(1-seg(t,k13-.1,k13+.1)),seg(t,k15-.1,k15+.1)*(1-seg(t,k16-.1,k16+.1)),seg(t,k17-.1,k17+.1)*(1-seg(t,k18-.1,k18+.1)));b=np.clip(b*yv*scr*(1+(scT-1)*tt)+GN[int(t*30)%5],0,255).astype('u1');o=O()
    # overlays per beat
    hk=1-seg(t,k0-.05,k0+.15)+seg(t,DUR-.5,DUR-.15)
    if hk>0:o.rich(300,[('DOCTORS INJECT',WH)],100,hk);o.rich(424,[('THIS VIRUS',YE)],128,hk,glow=True)
    a=seg(t,k1+.15,k1+.35)*(1-seg(t,k2-.1,k2+.05))
    if a>0:o.panel((250,1290,830,1368),a,al=170,r=38);o.rich(1329,[('1 patient · experimental',WH)],40,a,w='Medium')
    a=seg(t,T(2,3)-.1,T(2,3)+.25)*(1-seg(t,k3-.1,k3+.1))
    if a>0:
        o.rich(400,[('1 in 6',YE),(' infections',WH)],92,a,glow=True);o.rich(505,[('resist antibiotics',WH)],72,a);o.panel((90,1290,990,1362),a,al=185,r=36);o.rich(1326,[('WHO: lab-confirmed bacterial infections, 2023',(230,238,242))],34,a,w='Medium')
    a=seg(t,k3+.05,k3+.4)*(1-seg(t,kb-.05,kb+.15));molecule(o,t,535,880,64,a,0,.05*math.sin(t));o.rich(420,[('1941',YE),('  penicillin',WH)],92,a,glow=True)
    a=seg(t,k4+.05,k4+.3)*(1-seg(t,k5-.1,k5+.1));molecule(o,t,535,655,64,a,eo((t-T(4,6)+.02)/.5),.05*math.sin(t));o.rich(370,[('1942',RD),('  resistance',WH)],92,a,glow=True)
    if k5-.1<t<k6+.1:
        A=1-seg(t,k6-.1,k6+.1)
        if A>.5:chart(o,t)
    if k6<t<T(8)+.5:count(o,t)
    a=seg(t,T(8,3),T(8,3)+.2)*(1-seg(t,T(8,7)-.05,T(8,7)+.12));o.rich(420,[('+ antibiotic',WH)],96,a)
    a=seg(t,T(8,7)+.1,T(8,7)+.4)*(1-seg(t,k9-.1,k9+.1));o.rich(420,[('1 survivor',RD)],104,a,glow=True)
    a=seg(t,T(9,4),T(9,4)+.3)*(1-seg(t,T(10)-.1,T(10)+.1));o.rich(400,[('since ',WH),('1919',YE)],100,a,glow=True)
    a=seg(t,T(10,4)-.08,T(10,4)+.17)*(1-seg(t,k11-.1,k11+.1));o.rich(400,[('PHAGE',AM)],132,a,glow=True)
    a=seg(t,k12+.15,k12+.4)*(1-seg(t,k13-.1,k13+.1));o.rich(400,[('Phages ',AM),('dodged',RD)],96,a,glow=True)
    if k13<t<k14+.1:
        # screen rectangle follows the camera
        u=cl((t-k13)/(k14-k13),-.2,1.2);u=u*.45+.55*ss(u);z=lerp(1.05,2.1,u);cx=lerp(.5,.54,u);cy=lerp(.5,.4,u)
        cx=cl(cx,.5/z,1-.5/z);cy=cl(cy,.5/z,1-.5/z);P=lambda x,y:((x-cx)*W*z+W/2,(y-cy)*H*z+H/2)
        p0,p1=P(.215,.312),P(.875,.462);dna(o,t,(max(50,p0[0]),max(330,p0[1]),min(1030,p1[0]),p1[1]),1-seg(t,k14-.12,k14+.05),4.2)
    if k14-.05<t<k15+.05:grid(o,t) if t<k15 else None
    a=seg(t,k15+.2,k15+.5)*(1-seg(t,k16-.1,k16+.1));o.rich(400,[('AI mix',AM),(' vs dodgers',WH)],92,a,glow=True);SRC(o,'lab result: E. coli · King et al., Science 2026',a,1340)
    a=seg(t,T(16,5)-.1,T(16,5)+.2)*(1-seg(t,k17-.1,k17+.1));o.rich(400,[('STILL OPEN',YE)],112,a,glow=True);o.rich(505,[('not a standard treatment yet',WH)],52,a,w='SemiBold')
    a=seg(t,T(17,5)-.1,T(17,5)+.2)*(1-seg(t,k18-.1,k18+.1));o.rich(400,[('Cold = ',WH),('virus',AM)],104,a,glow=True);o.rich(510,[("antibiotics can't help",WH)],64,a)
    hud(o,t)
    if t<DUR-.3:captions(o,t)
    o.d.text((1010,165),'FIX CHAIN #10',font=F(30,'SemiBold'),fill=(215,232,240,220),anchor='rm')
    lab='simulation: our code' if (k6<t<k9 or k12<t<k13 or k15<t<k16) else 'AI illustration'
    o.d.text((62,1560),lab,font=F(26,'Medium'),fill=(220,230,238,170),anchor='lm')
    return o.over(b)
if __name__=='__main__':
    m=sys.argv[1]
    if m=='png':
        for x in sys.argv[2].split(','):frame(float(x)).save(f'f_{float(x):05.2f}.png')
    elif m=='sheet':
        ts=[float(x) for x in sys.argv[2].split(',')];c=min(8,len(ts));r=math.ceil(len(ts)/c);sh=Image.new('RGB',(c*270,r*480))
        for i,x in enumerate(ts):sh.paste(frame(x).resize((270,480),Image.LANCZOS),(i%c*270,i//c*480))
        sh.save(sys.argv[3],quality=92)
    else:
        a,b=int(sys.argv[2]),int(sys.argv[3]);p=subprocess.Popen(f'ffmpeg -y -v error -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r {FPS} -i - -c:v libx264 -preset veryfast -crf 13 -pix_fmt yuv420p -threads 1 {sys.argv[4]}'.split(),stdin=subprocess.PIPE)
        for n in range(a,b):p.stdin.write(frame(n/FPS).tobytes())
        p.stdin.close();p.wait()
