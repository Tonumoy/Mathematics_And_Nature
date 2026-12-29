import json,math,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import moon as MN
cv2.setNumThreads(1)
W,H,FPS=1080,1920,30
G='/usr/share/fonts/truetype/google-fonts/Poppins-';_f={}
def F(s,w='ExtraBold'):
    w={'ExtraBold':'Bold','SemiBold':'Medium'}.get(w,w);s=int(s)
    if (s,w) not in _f:_f[(s,w)]=ImageFont.truetype(G+w+'.ttf',s)
    return _f[(s,w)]
YE=(255,212,70);CY=(90,225,255);AM=(255,176,70);RD=(255,96,86);WH=(255,255,255);GR=(120,240,150)
L=json.load(open('words_final.json'))
T=lambda l,w=0:L[l][w][1]
E=lambda l,w=-1:L[l][w][2]
def cl(x,a=0.,b=1.): return max(a,min(b,x))
def ss(u): u=cl(u);return u*u*(3-2*u)
def seg(t,a,b): return ss((t-a)/max(b-a,1e-6))
def eo(u): u=cl(u);return 1-(1-u)**3
def back(u): u=cl(u)-1;return 1+2.2*u**3+1.2*u*u
def lerp(a,b,u): return a+(b-a)*u
yy,xx=np.mgrid[0:H,0:W].astype('f4')
def load(n): return cv2.imread(f'img/{n}.png')[:,:,::-1].astype('f4').copy()
# ---------- real Moon, mip-mapped ----------
_M=None
def mips():
    global _M
    if _M is None:
        m=MN.disc(1500);m[...,:3]*=m[...,3:];_M=[m]
        while _M[-1].shape[0]>24:_M.append(cv2.resize(_M[-1],None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA))
    return _M
def moonlayer(cx,cy,D,rot=0.):
    """premultiplied RGBA float layer (only its bounding box): returns x0,y0,patch"""
    P=mips();k=0
    while k<len(P)-1 and P[k+1].shape[0]>=D*1.05:k+=1
    m=P[k];n=m.shape[0];x0=int(math.floor(cx-D/2-3));y0=int(math.floor(cy-D/2-3));S=int(D+8)
    X0=max(0,x0);Y0=max(0,y0);X1=min(W,x0+S);Y1=min(H,y0+S)
    if X1<=X0 or Y1<=Y0:return None
    y,x=np.mgrid[Y0:Y1,X0:X1].astype('f4');x=(x-cx)*n/D;y=(y-cy)*n/D;c,s=math.cos(rot),math.sin(rot)
    p=cv2.remap(m,x*c-y*s+n/2-.5,x*s+y*c+n/2-.5,cv2.INTER_LINEAR if n>D else cv2.INTER_CUBIC,borderMode=cv2.BORDER_CONSTANT)
    return X0,Y0,np.clip(p,0,1.2)
def putmoon(im,cx,cy,D,rot=0.,tint=(1,.98,.93),tint2=None,br=1.,matte=None,op=1.,sky=0.,glow=.5,gr=.6,gcol=None):
    """im float 0-255. tint=top colour, tint2=bottom colour (thick air near the horizon)"""
    gcol=np.array(gcol if gcol is not None else tint,'f4')
    if glow>0:
        d=np.sqrt((xx-cx)**2+(yy-cy)**2)-D/2;g=np.exp(-np.maximum(d,0)/(D*gr))*.55+np.exp(-np.maximum(d,0)/(D*.09+4))*.6
        g=g*glow*op
        if matte is not None:g=g*(.30+.70*matte)
        im=im+(255-im)*(np.clip(g,0,1)[...,None]*gcol*.62)
    r=moonlayer(cx,cy,D,rot)
    if r is None:return im
    x0,y0,p=r;h,w=p.shape[:2];a=p[...,3:]*op
    if matte is not None:a=a*matte[y0:y0+h,x0:x0+w,None]
    u=np.clip((np.arange(y0,y0+h)-(cy-D/2))/D,0,1)[:,None,None];t1=np.array(tint,'f4');t2=np.array(tint2 if tint2 is not None else tint,'f4')
    col=p[...,:3]/np.maximum(p[...,3:],1e-3)*(t1*(1-u)+t2*u)*255*br
    q=im[y0:y0+h,x0:x0+w];im=im.copy() if glow<=0 else im
    im[y0:y0+h,x0:x0+w]=q*(1-a*(1-sky))+col*a;return im
_s=np.random.default_rng(4);ST=[(_s.uniform(0,W),_s.uniform(0,2600),_s.pareto(2.2)*.5+.35,_s.uniform(0,6.28),_s.choice(3)) for _ in range(620)]
def stars(t,dy=0.,a=1.,dens=1.):
    l=np.zeros((H,W,3),'f4')
    for x,y,b,p,c in ST[:int(620*dens)]:
        yq=(y+dy)%2600
        if yq>H:continue
        v=min(1.,b)*(.8+.2*math.sin(t*2.2+p))*255*a;col=((1,.95,.85),(1,1,1),(.8,.9,1))[c]
        cv2.circle(l,(int(x*8),int(yq*8)),int((.9+.7*min(b,1.6))*8),tuple(v*q for q in col),-1,cv2.LINE_AA,3)
    return l
# ---------- overlay ----------
class O:
    def __init__(s): s.im=Image.new('RGBA',(W,H),(0,0,0,0));s.d=ImageDraw.Draw(s.im);s.g=Image.new('RGBA',(W,H),(0,0,0,0));s.gd=ImageDraw.Draw(s.g);s.used=False
    def lay(s,fn,glow=False):
        l=Image.new('RGBA',(W,H),(0,0,0,0));fn(ImageDraw.Draw(l));s.im.alpha_composite(l);s.d=ImageDraw.Draw(s.im)
        if glow:s.g.alpha_composite(l);s.gd=ImageDraw.Draw(s.g);s.used=True
    def rich(s,y,parts,size,a=1.,x=540,glow=False,w='ExtraBold',anchor='c',sh=1.):
        if a<=.01:return
        f=F(size,w);tw=sum(s.d.textlength(p,font=f) for p,_ in parts);X=x-tw/2 if anchor=='c' else x if anchor=='l' else x-tw
        bb=(max(0,int(X)-40),max(0,int(y-size)-30),min(W,int(X+tw)+40),min(H,int(y+size)+30));bw,bh=bb[2]-bb[0],bb[3]-bb[1]
        if bw<=0 or bh<=0:return
        S=Image.new('L',(bw,bh),0);sd=ImageDraw.Draw(S);l=Image.new('RGBA',(bw,bh),(0,0,0,0));ld=ImageDraw.Draw(l);q=X-bb[0]
        for p,c in parts:
            sd.text((q,y+4-bb[1]),p,font=f,fill=int(235*a*sh),anchor='lm');ld.text((q,y-bb[1]),p,font=f,fill=c+(int(255*a),),anchor='lm')
            if glow and c!=WH:s.gd.text((q+bb[0],y),p,font=f,fill=c+(int(150*a),),anchor='lm');s.used=True
            q+=s.d.textlength(p,font=f)
        bk=Image.new('RGBA',S.size,(0,0,0,0));bk.putalpha(S.filter(ImageFilter.GaussianBlur(9)).point(lambda v:min(255,int(v*1.6))));s.im.alpha_composite(bk,bb[:2]);s.im.alpha_composite(l,bb[:2]);s.d=ImageDraw.Draw(s.im)
    def pill(s,x,y,parts,size,a=1.,out=CY,al=205,pad=26):
        if a<=.01:return
        f=F(size,'Bold');tw=sum(s.d.textlength(p,font=f) for p,_ in parts);b=(x-tw/2-pad,y-size*.86,x+tw/2+pad,y+size*.86)
        def fn(d):
            d.rounded_rectangle(b,size*.86,fill=(5,12,24,int(al*a)),outline=out+(int(255*a),),width=3);X=x-tw/2
            for p,c in parts:d.text((X,y+1),p,font=f,fill=c+(int(255*a),),anchor='lm');X+=d.textlength(p,font=f)
        s.lay(fn)
    def dash(s,p,q,col,a=1.,w=5,n=16,gap=14,ph=0.,glow=True):
        if a<=.01:return
        p=np.array(p,'f8');q=np.array(q,'f8');Ln=np.linalg.norm(q-p)
        if Ln<2:return
        v=(q-p)/Ln
        def fn(d):
            k=-(ph%(n+gap))
            while k<Ln:
                i,j=max(0,k),min(Ln,k+n)
                if j>i:d.line([tuple(p+v*i),tuple(p+v*j)],fill=col+(int(255*a),),width=w)
                k+=n+gap
        s.lay(fn,glow)
    def over(s,base):
        b=Image.fromarray(np.clip(base,0,255).astype('u1')).convert('RGBA')
        if s.used:b.alpha_composite(s.g.filter(ImageFilter.GaussianBlur(12)))
        b.alpha_composite(s.im);return b.convert('RGB')
def captions(o,t,y=1500):
    if t<T(0)-.05 or t>E(len(L)-1)+.15:return
    k=max(i for i in range(len(L)) if T(i)-.06<=t);ch=[];cur=[]
    for w in L[k]:
        cur.append(w);n=sum(len(q[0])+1 for q in cur)
        if len(cur)>=4 or n>=19 or w[0][-1] in '.?!,:"':ch.append(cur);cur=[]
    if cur:ch.append(cur)
    c=[q for q in ch if q[0][1]-.06<=t or q is ch[0]][-1];act=max(i for i,q in enumerate(c) if q[1]-.06<=t or i==0)
    f=F(68);tot=sum(o.d.textlength(q[0]+' ',font=f) for q in c)-o.d.textlength(' ',font=f);size=68 if tot<840 else int(68*840/tot)
    o.rich(y,[(q[0]+(' ' if i<len(c)-1 else ''),YE if i==act else WH) for i,q in enumerate(c)],size,x=510)
# ---------- city with a sky matte ----------
_C=None
def city():
    global _C
    if _C is None:
        a=load('city');lum=a@np.array([.3,.55,.15],'f4');h,w=lum.shape
        row=np.percentile(lum,80,axis=1);row=cv2.GaussianBlur(row[:,None].astype('f4'),(1,61),0)[:,0]
        d=row[:,None]-lum;m=1-np.clip((d-14)/30,0,1);m[1722:]=0;m[:1490]=1
        # anything under the first solid building pixel in a column is city
        for x in range(w):
            s=np.nonzero(m[1500:1722,x]<.05)[0]
            run=[i for i in s if i+14<222 and m[1500+i:1500+i+14,x].max()<.25]
            if run:m[1500+run[0]:,x]=0
        m=cv2.GaussianBlur(m,(0,0),1.1)
        n=lum[...,None]/255*np.array([.30,.42,.72],'f4')*255*.55;warm=np.clip((a[...,0]-a[...,2]-55)/60,0,1);warm[:1660]=0;warm[:, :][lum<70]*=.5
        n=n+a*warm[...,None]*.95
        g=np.clip(np.arange(h)/1700,0,1)[:,None,None]**1.6;sky=np.array([5,9,24],'f4')*(1-g)+np.array([26,40,78],'f4')*g
        n=n*(1-m[...,None])+sky*m[...,None];_C=(a,n.astype('f4'),m.astype('f4'))
    return _C
def citycam(z,sx,sky_y,u=0.,x0=720.):
    """z=1 fills the width; image column x0 sits at screen sx; skyline row 1660 sits at screen y sky_y. returns rgb, matte"""
    a,n,m=city();s=1440/(1080*z);X=np.clip((xx-sx)*s+x0,0,1439);Y=np.clip((yy-sky_y)*s+1660,0,2559)
    f=lambda q:cv2.remap(q,X,Y,cv2.INTER_LINEAR if s>=1 else cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    im=f(a) if u<=0 else f(n) if u>=1 else f(a)*(1-u)+f(n)*u
    return np.clip(im,0,255),np.clip(f(m),0,1)
# ---------- hand with pea ----------
_P=None
PEA=(689.,1138.,122.)
def pea():
    global _P
    if _P is None:
        a=load('pea');k=a[...,2]-a[...,0];al=1-np.clip((k-15)/85,0,1);al=cv2.GaussianBlur(cv2.erode(al.astype('f4'),np.ones((3,3))),(0,0),.9)
        lim=np.maximum(a[...,0],a[...,1]*.80);a[...,2]=np.minimum(a[...,2],lim);a[...,1]=np.where(a[...,1]>a[...,0]*1.6,a[...,1],np.minimum(a[...,1],a[...,0]*.92+8))
        _P=np.dstack([a*al[...,None],al*255]).astype('f4')
    return _P
def puthand(im,px,py,s,tone=(1,1,1),rot=0.,rim=None):
    p=pea();c,q=math.cos(rot),math.sin(rot);X=(xx-px)/s;Y=(yy-py)/s
    l=cv2.remap(p,X*c-Y*q+PEA[0],X*q+Y*c+PEA[1],cv2.INTER_CUBIC if s>1 else cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)
    # the arm leaves the frame at the bottom
    a=np.clip(l[...,3:]/255,0,1);return im*(1-a)+np.clip(l[...,:3],0,255)*np.array(tone,'f4')
# ---------- Earth ----------
_E=None
def earth(t,phi,R,cx,cy,e=math.radians(62)):
    """phi: angle of Delhi's meridian from +X (0 = moonrise, pi/2 = facing the Moon). returns full-frame float layer, alpha, pin(x,y,z)"""
    global _E
    if _E is None:
        d=cv2.imread('img/earth.png')[:,:,:3][:,:,::-1].astype('f4');n=cv2.imread('img/earth-night.jpg')[:,:,::-1].astype('f4');c=cv2.imread('img/earth-clouds.png',-1);c=(c[...,-1] if c.ndim==3 else c).astype('f4')/255
        _E=(d,n,c)
    d,n,cc=_E;x0,x1=int(max(0,cx-R*1.2)),int(min(W,cx+R*1.2));y0,y1=int(max(0,cy-R*1.2)),int(min(H,cy+R*1.2))
    X=(xx[y0:y1,x0:x1]-cx)/R;Y=-(yy[y0:y1,x0:x1]-cy)/R;r2=X*X+Y*Y;Z=np.sqrt(np.clip(1-r2,0,1));se,ce=math.sin(e),math.cos(e)
    wx=X;wy=Y*se-Z*ce;wz=Y*ce+Z*se
    lon=np.arctan2(wy,wx)-phi+math.radians(77.2);lat=np.arcsin(np.clip(wz,-1,1))
    u=((lon/(2*np.pi)+.5)%1*4096).astype('f4');v=((.5-lat/np.pi)*2048).astype('f4')
    f=lambda q:cv2.remap(q,u,v,cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
    D=f(d);N=f(n);C=cv2.remap(cc,((u+t*3)%4096).astype('f4'),v,cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
    lit=-.918*wy-.397*wz;day=np.clip((lit+.06)/.30,0,1)[...,None];day=day*day*(3-2*day);dif=np.clip(lit,0,1)[...,None]**.75
    D=D*1.5*(1-C[...,None]*.85)+255*C[...,None]*.92
    im=D*(.10+1.0*dif)*day+(np.clip(N-14,0,None)*3.6*(1-.5*C[...,None])+np.array([5,9,20],'f4')+D*.085)*(1-day)
    fr=(1-Z)[...,None]**3;im=im+np.array([70,140,255],'f4')*fr*(.18+.95*day)
    r=np.sqrt(r2);al=np.clip((1-r)*R+.5,0,1);L0=np.clip(-(Y*se)+.35,0.12,1)
    halo=np.exp(-np.clip(r-1,0,None)*22)*(r>=.995)*L0
    out=np.zeros((H,W,3),'f4');A=np.zeros((H,W),'f4');out[y0:y1,x0:x1]=np.clip(im,0,255)*al[...,None]+np.array([80,150,255],'f4')*(halo*(1-al)*.75)[...,None];A[y0:y1,x0:x1]=al
    la=math.radians(28.6);p=(math.cos(la)*math.cos(phi),math.cos(la)*math.sin(phi),math.sin(la));px=cx+R*p[0];py=cy-R*(p[1]*se+p[2]*ce)
    return out,A,(px,py)
