"""SC#26 This Built Itself, two worlds: light on dark (code) and black ink on an old golden page (notebook).
python3 render3.py png t1,t2 out | sheet t1,.. out | video a b out"""
import render2 as D
from render2 import *
FL='/home/claude/sc26/fonts/' if os.path.isdir('/home/claude/sc26/fonts') else 'fonts/'
_ff={}
def FI(s,k='fell'):
    if (s,k) not in _ff:_ff[(s,k)]=ImageFont.truetype({'fell':FL+'im-fell-english-latin-400-normal.ttf','it':FL+'im-fell-english-latin-400-italic.ttf','pen':FL+'caveat-latin-700-normal.ttf','gr':'/usr/share/fonts/truetype/dejavu/DejaVuSerif-Italic.ttf' if os.path.exists('/usr/share/fonts/truetype/dejavu/DejaVuSerif-Italic.ttf') else '/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf'}[k],s)
    return _ff[(s,k)]
INK=(26,16,10);RED=(128,34,16);SEP=(84,52,24);BLU=(16,58,128)
# ---------- the page ----------
def noise(seed,s,o=1.):
    r=np.random.default_rng(seed);h,w=max(2,int(H/s)+2),max(2,int(W/s)+2);return cv2.resize(r.normal(0,o,(h,w)).astype('f4'),(W,H),interpolation=cv2.INTER_CUBIC)
def page():
    n=noise(1,300)*.45+noise(2,120)*.30+noise(3,42)*.16;fib=cv2.GaussianBlur(np.random.default_rng(5).normal(0,1,(H,W)).astype('f4'),(0,0),sigmaX=7,sigmaY=.7)*3.2+cv2.GaussianBlur(np.random.default_rng(6).normal(0,1,(H,W)).astype('f4'),(0,0),sigmaX=.8,sigmaY=5)*2.2
    r=np.sqrt(((xx-540)/800)**2+((yy-900)/1230)**2);v=np.clip(1.10-.42*r**2.2,0,1.2)+n*.075+fib*.016
    ed=np.minimum(np.minimum(xx,W-xx),np.minimum(yy,H-yy))+noise(8,60)*16+noise(9,22)*6;burn=np.exp(-np.clip(ed,0,None)/34)
    im=np.stack([238*v,190*v**1.12,104*v**1.45],-1);im*=(1-burn[...,None]*np.array([.42,.55,.70],'f4'))
    for x,y,q,a in((860,1700,130,.10),(170,1480,90,.07),(930,420,70,.06)):   # old stains
        d=np.hypot(xx-x,(yy-y))+noise(int(x),40)*8;im*=(1-(a*np.exp(-((d-q)/9)**2)+a*.35*(d<q))[...,None]*np.array([.7,.9,1.1],'f4'))
    g=np.zeros((H,W),'f4')   # notebook squares, drawn faintly
    for x in range(60,W,60):g[:,x:x+1]=1
    for y in range(60,H,60):g[y:y+1,:]=1
    g=cv2.GaussianBlur(g,(0,0),.7)*1.6;im*=(1-g[...,None]*np.array([.13,.17,.20],'f4'))
    b=np.zeros((H,W),'f4');q=lambda m,w:cv2.rectangle(b,(m,m),(W-m,H-m),1.,w,cv2.LINE_AA)
    q(34,4);q(46,1)
    for X,Y in((46,46),(W-46,46),(46,H-46),(W-46,H-46)):
        for rr in(16,30,42):cv2.ellipse(b,(X,Y),(rr,rr),0,0,360,1.,2 if rr==30 else 1,cv2.LINE_AA)
    b=wob(b,0,2.2);return np.clip(im*(1-b[...,None]*.78*(1-np.array(INK,'f4')/np.array([238,190,104],'f4'))),0,255)
WX=[noise(20+i,26)*1.0+noise(40+i,9)*.45 for i in range(4)];WY=[noise(60+i,26)*1.0+noise(80+i,9)*.45 for i in range(4)]
def wob(l,k,a=1.):
    """a hand never draws a perfect line: small shifts, redrawn a few times a second"""
    return cv2.remap(l,xx+WX[k%4]*a,yy+WY[k%4]*a,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
GR_=np.clip(1+noise(99,3)*.10+noise(98,11)*.09,.6,1.25)[...,None]
_pg=None
BLK=np.array([232,244,250],'f4');RDA=np.array([110,222,244],'f4')      # what each ink takes out of the light
ALT=np.stack([BLK*.80,RDA*1.05,BLK*1.,BLK*.62+RDA*.1,RDA*1.05,BLK*.80,BLK*.95]).astype('f4')
class Ink(Net):
    """same geometry, painted as ink (absorption) instead of light"""
    def __init__(s):pass
def inknet(n):
    q=Ink();q.__dict__.update(n.__dict__);k=lambda t:np.clip(np.searchsorted(n.ph,t,side='right')-1,0,None)%7
    q.cP=ALT[k(n.L)]
    if hasattr(n,'cx'):
        q.cc=ALT[k(n.ct)];q.l1=n.l1[:5]+(ALT[k(n.l1[4])],)+n.l1[6:];q.l4=n.l4[:5]+(ALT[k(n.l4[4])],)+n.l4[6:]
    return q
HI=inknet(HN)
def icrystal(b,n,A,V,a=1.,front=1.):
    """rings + stippled cells in ink"""
    cell=V[0]/n.R;m=n.L<=A;fd=lambda T:np.clip((A-T)/max(60,n.T*.004),0,1);k=cl(cell/2.35,.1,1.)**1.2
    c=n.cP[m]*(np.where(n.O[m],1.25,.62)*a*k*fd(n.L[m]))[:,None];segs(b,proj(n.P[m],0*n.zP[m],V),proj(n.Q[m],0*n.zQ[m],V),c.astype('f4'),1.1 if cell<4 else 1.9)
    if hasattr(n,'cx'):
        f1=cl((cell-3.6)/3.)
        for l,f in((n.l1,f1),(n.l4,1-f1)):
            if f<.03:continue
            q=l[4]<=A;segs(b,proj(l[0][q],0*l[2][q],V),proj(l[1][q],0*l[2][q],V),(l[5][q]*(.30*f*a*k*fd(l[4][q]))[:,None]).astype('f4'),1.)
        q=n.ct<=A;p=proj(n.cx[q],0*n.ch[q],V);dots(b,p,(n.cc[q]*(a*k*fd(n.ct[q])*(.10+.62*f1)*(.3+.7*n.ch[q]))[:,None]).astype('f4'),np.full(len(p),max(.75,cell*.20),'f4'))
        if front>0 and A<n.T:
            g=n.front(A)
            if g:segs(b,proj(g[0],0*g[2],V),proj(g[1],0*g[3],V),np.tile(BLK*1.5*a*front,(len(g[0]),1)).astype('f4'),2.4 if cell<4 else 3.6)
def iline(b,p,q,a=1.,w=1.6,c=BLK,dash=0):
    p,q=np.array(p,'f4'),np.array(q,'f4')
    if dash:
        n=max(1,int(np.hypot(*(q-p))/dash));u=np.arange(n)[:,None]/n;P=p+(q-p)*u;Q=p+(q-p)*(u+.55/n)
    else:
        n=max(1,int(np.hypot(*(q-p))/14));u=np.linspace(0,1,n+1)[:,None];X=p+(q-p)*u;P,Q=X[:-1],X[1:]
    segs(b,P.astype('f4'),Q.astype('f4'),np.tile(c*a,(len(P),1)).astype('f4'),w)
def icirc(b,cx,cy,r,a=1.,w=1.6,c=BLK,u=1.,a0=-math.pi/2,dash=False):
    n=max(8,int(r*u*.35));th=a0+np.linspace(0,2*math.pi*u,n+1);P=np.stack([cx+r*np.cos(th),cy+r*np.sin(th)],1).astype('f4');s=slice(None,None,2) if dash else slice(None);segs(b,P[:-1][s],P[1:][s],np.tile(c*a,(len(P[:-1][s]),1)).astype('f4'),w)
class Pen:
    """words: written on from left to right, wet ink first dark then dry"""
    def __init__(s):s.l=Image.new('RGBA',(W,H),(0,0,0,0))
    def w(s,x,y,parts,size,u=1.,a=1.,k='pen',anchor='l'):
        """parts = (text,colour[,font]); u = how much is written"""
        if a<=.01 or u<=0:return
        P=[(p[0],p[1],FI(int(size*(.80 if len(p)>2 and p[2]=='gr' else 1)),p[2] if len(p)>2 else k)) for p in parts];d=ImageDraw.Draw(s.l);tw=sum(d.textlength(q,font=f) for q,_,f in P);X=x if anchor=='l' else x-tw/2 if anchor=='c' else x-tw
        l=Image.new('RGBA',(W,H),(0,0,0,0));e=ImageDraw.Draw(l);q=X
        for tx,c,f in P:e.text((q,y),tx,font=f,fill=tuple(c)+(int(255*a),),anchor='ls');q+=d.textlength(tx,font=f)
        if u<1:
            xe=X-20+(tw+60)*u;m=Image.fromarray((np.clip((xe-np.arange(W))/22,0,1)*255).astype('u1')[None].repeat(H,0));l.putalpha(Image.fromarray((np.asarray(l.getchannel('A')).astype('f4')*np.asarray(m)/255).astype('u1')))
        s.l.alpha_composite(l)
def ihead(p,t,a,b,l1,l2=None,sub=None,y=262,s=92,s2=None,gap=1.12):
    v=1-seg(t,b-.25,b)
    if t<a or v<=0:return
    p.w(540,y,l1,s,cl((t-a)/.45),v,'fell','c')
    if l2:p.w(540,y+(s2 or s)*gap,l2,s2 or s,cl((t-a-.35)/.45),v,'fell','c')
    if sub:p.w(540,y+((s2 or s)*gap if l2 else 0)+76,sub,54,cl((t-a-.7)/.6),v,'pen','c')
def ink_out(b,p,t,k=None,quiet=1.):
    global _pg
    if _pg is None:_pg=page()
    k=int(t*6) if k is None else k
    b=wob(b,k,1.25);b=b+cv2.GaussianBlur(b,(0,0),1.6)*.30
    l=np.asarray(p.l).astype('f4');al=l[...,3]/255;tx=wob(l,k,.55);A=tx[...,3:]/255
    ab=np.clip(b,0,520)/255*GR_;im=_pg*np.exp(-ab*1.75)
    im=np.maximum(im,np.array(INK,'f4')*.8*(1-np.exp(-ab)))
    g=np.clip(A*(.93*GR_),0,1);im=im*(1-g)+tx[...,:3]*g;return im
# ---------- golden page scenes ----------
def flatcam(t):
    """the page lies flat; only the scale of the drawing changes"""
    A=age(t);r=rad_at(A) if t<DROP else 1.;return A,(min(5600.,1040*.70/max(r,.05))/2.2,.30,0.,0.,540,890)
HQ=math.radians
def ipage_mol(t):
    b=np.zeros((H,W,3),'f4');p=Pen();sc=lerp(330,150,ss((t-3.5)/2.4))*lerp(1,.16,ss((t-7.35)/1.0)**1.4);cx,cy=540,960;P=[];I=(1-seg(t,7.95,8.3))
    for (x,y,k),(rx,ry,ra,rw,rd) in zip(HC,HR):
        u=eio5(cl((t-4.35-math.hypot(x,y)*.13-rd*.5)/.75));fx=x+rx*1.15*(1-u)+.12*math.sin(t*2.1+ra)*(1-u);fy=y+ry*1.15*(1-u)+.12*math.cos(t*1.7+ra)*(1-u);a0=(math.pi/2 if k==0 else -math.pi/2);P.append((cx+fx*sc,cy+fy*sc,lerp(ra+t*rw,a0+round((ra-a0)/(2*math.pi/3))*2*math.pi/3,u),u))
    A=np.array(P);xy=A[:,:2].astype('f4');n=len(A);H0=np.array([(x,y) for x,y,k in HC]);nb=np.abs(np.hypot(H0[:,None,0]-H0[None,:,0],H0[:,None,1]-H0[None,:,1])-1)<.03
    clear=np.clip(1.25-np.abs(xy[:,1]-930)/560,0,1)*np.clip(1.6-np.abs(xy[:,0]-540)/420,0,1)   # leave the margins for the notes
    i,j=np.nonzero(np.triu(nb));w=(np.minimum(A[i,3],A[j,3])**3*I*np.minimum(clear[i],clear[j]));segs(b,xy[i],xy[j],(BLK*1.0*w[:,None]).astype('f4'),max(1.2,sc*.016))
    for q in(-1,1):
        h=(xy+np.stack([np.cos(A[:,2]+q*HQ(52.2)),np.sin(A[:,2]+q*HQ(52.2))],1)*sc*.27).astype('f4');segs(b,xy,h,(BLK*.8*I*clear[:,None]).astype('f4'),1.4);dots(b,h,(BLK*1.0*I*clear[:,None]).astype('f4'),np.full(n,max(1.,sc*.034),'f4'))
    r=sc*.085
    if r>4:
        for (x,y),c in zip(xy,clear):
            if c>.05 and -40<x<W+40 and -40<y<H+40:cv2.circle(b,(int(x),int(y)),int(r),(0,0,0),-1,cv2.LINE_AA);cv2.circle(b,(int(x*8),int(y*8)),int(r*8),tuple(float(v) for v in BLK*1.1*c*I),max(2,int(sc*.012)),cv2.LINE_AA,3);segs(b,np.array([[x-r*.5,y+r*.55],[x-r*.05,y+r*.75]],'f4'),np.array([[x+r*.6,y-r*.45],[x+r*.75,y+r*.0]],'f4'),np.tile(BLK*.5*c*I,(2,1)).astype('f4'),1.2)
    else:dots(b,xy,(BLK*I*clear[:,None]).astype('f4'),np.full(n,max(1.4,r),'f4'))
    h=seg(t,5.75,6.15)*(1-seg(t,7.35,7.6))
    if h>0:
        c0=np.array([cx+RC[0]*sc,cy+RC[1]*sc]);k=np.argsort(np.abs(np.hypot(*(xy-c0).T)-sc))[:6];q=xy[k];q=q[np.argsort(np.arctan2(q[:,1]-c0[1],q[:,0]-c0[0]))]
        for m in range(6):
            iline(b,q[m],q[(m+1)%6],h*1.3,5.,RDA);iline(b,q[m],c0,h*.6,1.2,RDA,9);z=(q[m]+q[(m+1)%6])/2;z=c0+(z-c0)*.62;p.w(z[0],z[1]+14,[('60°',RED)],44,1,h,'pen','c')
        icirc(b,c0[0],c0[1],sc*1.22,h*.7,1.4,RDA,cl((t-5.9)/.7),dash=True)
    ihead(p,t,3.75,8.1,[('Water locks in ',INK),('sixes',RED)],sub=[('inside one tiny frozen droplet',SEP)],s=100)
    p.w(540,1600,[('6 × 60° = ',INK),('360°',RED)],92,cl((t-6.2)/.6),1-seg(t,7.7,8.0),'pen','c')
    return ink_out(b,p,t)
AX=[(math.pi/2+k*math.pi/3) for k in range(6)]
def ipage_grow(t):
    """13.2 s to the drop: rings of ice as pen strokes, the run's own numbers in the margin"""
    b=np.zeros((H,W,3),'f4');p=Pen();A,V=flatcam(t);R,rot,_,_,cx,cy=V;hush=seg(t,19.2,19.6);r=rad_at(A)
    # vapour: lines it follows, and curves of equal vapour
    a=.75*seg(t,13.5,14.3)*(1-hush)
    if a>.01:
        U=field(A);res=360;ext=min(1.1,r*2.0);y,x=np.mgrid[0:res,0:res].astype('f4');xy=np.stack([x-(res-1)/2,y-(res-1)/2],-1)*2*ext/(res-1);X=(xy[...,0]*D._c-xy[...,1]*D._s)*Rmax;Y=(xy[...,0]*D._s+xy[...,1]*D._c)*Rmax;j=Y/math.sqrt(.75);i=X-j/2;mj,mi=(j+210).astype('f4'),(i+210).astype('f4')
        Uc=cv2.GaussianBlur(cv2.remap(U,mj,mi,cv2.INTER_LINEAR),(0,0),2.2)/RHO;at=np.where(HN.at<0,1e9,HN.at.astype('f4'));M=cv2.remap((at<=A).astype('f4'),mj,mi,cv2.INTER_LINEAR);s0=(res-1)/2*.92;th=FTH[::2];sx,sy=(res-1)/2+s0*np.cos(th),(res-1)/2+s0*np.sin(th);L,N=flow(Uc.astype('f8'),M.astype('f8'),sx,sy,2.,150);W2=lambda g:proj((g-(res-1)/2)*2*ext/(res-1),0*g[:,0],V)
        for k in range(len(N)):
            if N[k]<12:continue
            q=W2(L[k,:N[k]:2]);s=np.linspace(0,1,len(q))[1:];segs(b,q[:-1],q[1:],(np.outer(.10+.30*s**1.5,BLK)*a).astype('f4'),1.);f=((t*.55+FPH[k])%1)*(len(q)-1.01);m=int(f);dots(b,(q[m]+(q[m+1]-q[m])*(f-m))[None].astype('f4'),(BLK[None]*a).astype('f4'),np.array([3.],'f4'))
        for lv in np.linspace(.12,.9,6)*float(np.percentile(Uc,98)):
            for g in find_contours(cv2.GaussianBlur(Uc,(0,0),2),lv):
                g=g[::3,::-1];m=np.hypot(*(g-(res-1)/2).T)<s0
                if len(g)>6:q=W2(g);mm=m[:-1]&m[1:];segs(b,q[:-1][mm][::2],q[1:][mm][::2],np.tile(RDA*.55*a,(len(q[:-1][mm][::2]),1)).astype('f4'),1.)
    # construction lines
    rp=R*r;c=.8*seg(t,13.4,14.2)
    for k in range(3):
        q=AX[k]+rot;d=np.array([math.cos(q),math.sin(q)]);iline(b,np.array([cx,cy])-d*(rp+70),np.array([cx,cy])+d*(rp+70),c*.55,1.2,BLK,16)
    icirc(b,cx,cy,rp+16,c*.8,1.5,RDA,cl((t-13.5)/.9));icrystal(b,HI,A,V)
    # headings
    ihead(p,t,13.4,19.3,[('Every change of weather',INK)],[('writes a line',RED)],s=88)
    ihead(p,t,19.45,DROP+.2,[('Six arms.',INK)],[('Same storm.',RED)],s=112)
    # margin notes: the code of the run, written by hand
    n=max(0,int(np.searchsorted(HN.ph,A,side='right'))-1);be=HN.q[n];v=1-hush;new=math.exp(-max(0,A-HN.ph[n])/130.)
    X=500;Z=1366
    p.w(X,Z,[('β',INK,'gr'),(' = ',INK),(f'{be:.1f}',RED),(f'   weather no. {n+1}',SEP)],58,cl((t-13.5)/.5),v)
    p.w(X,Z+58,[('u = mean(u, 6 neighbours)',INK)],50,cl((t-13.9)/.6),v);p.w(X,Z+114,[('b = b + u',INK)],50,cl((t-14.4)/.4),v);p.w(X,Z+170,[('if  b ',INK),('≥ ',INK,'gr'),('β',INK,'gr'),(' :  it is ice',INK)],50,cl((t-14.8)/.5),v)
    if new>.05 and t>14:icirc(b,X+118,Z-16,50,new*1.3*v,2.6,RDA,1.)
    # growth curve
    if v>0:
        x0,x1,y0,y1=120,440,1536,1356;u=cl((t-13.6)/.5);iline(b,(x0,y0),(x0+(x1-x0)*u,y0),1.*v,2.2);iline(b,(x0,y0),(x0,y0+(y1-y0)*u),1.*v,2.2);s=np.linspace(0,A,60);yv=np.searchsorted(NC,s)/14000.;P=np.stack([x0+(x1-x0)*s/7600.,y0+(y1-y0)*yv],1).astype('f4')
        segs(b,P[:-1],P[1:],np.tile(RDA*1.4*v*u,(59,1)).astype('f4'),3.4);dots(b,P[-1:],(RDA[None]*1.6*v*u).astype('f4'),np.array([7.],'f4'));p.w(x0,1588,[(f'step {int(A):,}',SEP)],44,u,v);p.w(x0+14,1338,[(f'{int(np.searchsorted(NC,A)):,} cells',RED)],46,u,v)
    if hush>0:p.w(540,1440,[(f'step {int(A):,}   ·   {int(np.searchsorted(NC,A)):,} cells of ice',SEP)],54,cl((t-19.6)/.8),1.,'pen','c')
    return ink_out(b,p,t)
# ---------- a page of figures ----------
FIG=[0,4,8,11,None,15,17,20,22,25,28,2]
_pl=None
def plate():
    global _pl
    if _pl is None:
        L=[];
        for k,i in enumerate(FIG):
            if i is None:L.append(None);continue
            L.append(inknet(Net(f'fl_{i:02d}.pkl',rings=15,res=360,cells=False,minlen=8,simp=.3)))
        _pl=L
    return _pl
GX3=(210,540,870);GY4=(545,815,1085,1355)
def ipage_plate(t):
    b=np.zeros((H,W,3),'f4');p=Pen();G=plate();v=seg(t,33.35,34.5);z=lerp(1.,2.6,eio5(cl((t-33.4)/1.6)))
    for k in range(12):
        x,y=GX3[k%3],GY4[k//3];X,Y=540+(x-540)*z,lerp(815,960,v)+(y-815)*z
        if k==4:continue
        n=G[k];u=cl((t-27.55-.13*((k*5)%11))/2.6);A=n.T*1.03*(u**.8)
        if u<=0 or not(-300<X<W+300 and -300<Y<H+300):continue
        d=246*z;V=(d/2.2,.3,0.,0.,X,Y);icrystal(b,n,A if u<1 else 1e9,V,1.35*(1-seg(t,33.5,34.05)),1.);p.w(X,Y+138*z,[(f'Fig. {k+1}',SEP)],44,cl((u-.05)*3),1-seg(t,33.3,33.6),'it','c')
    d=lerp(1040,258,eio5(cl((t-27.3)/.9)));t9=t-DUR;D1=1040*(1+.05*math.sin(math.pi*cl(t9/3.4,0,1)))
    d=lerp(d,D1,v);y=lerp(lerp(960,815,eio5(cl((t-27.3)/.9))),1000,v);r1=.10*t9+.5+.16*t9
    _,r0,_,_,_,_=cam(27.3);V=(d/2.2,lerp(.3,.10*t9,v),lerp(0,.42+.06*math.sin(t9*1.2),v),.5+.16*t9,540,y);icrystal(b,HI,1e9,V,1.);p.w(540,y+138,[('Fig. 5',SEP)],44,cl((t-28.3)/.4),1-seg(t,33.3,33.6),'it','c')
    ihead(p,t,27.7,30.45,[('A different fall,',INK)],[('a different letter',RED)],s=100)
    ihead(p,t,30.5,33.6,[('Now AI is learning',INK)],[('to read them',BLU)],s=100)
    p.w(540,1590,[('12 runs of the code. ',INK),('All different.',RED)],58,cl((t-29.0)/.6),1-seg(t,30.3,30.5),'pen','c')
    ihead(p,t,33.75,35.95,[('If one lands on you tonight,',INK)],[('look closely',RED)],s=84,s2=100)
    a=seg(t,30.6,30.8)*(1-seg(t,33.3,33.6))
    if a>0:   # the reader: a frame that jumps from flake to flake
        SQ=[0,5,7,2,10,3,8,4,4,4];f=(t-30.7)/.27;k=int(cl(f,0,len(SQ)-1.001));q=eo((f-k)*2.2);c=lambda n:np.array([GX3[SQ[n]%3],GY4[SQ[n]//3]],'f4');X,Y=c(max(0,k-1))+(c(k)-c(max(0,k-1)))*q;g=np.array([225,175,60],'f4');h=126
        for sx in(-1,1):
            for sy in(-1,1):iline(b,(X+sx*h,Y+sy*h),(X+sx*(h-46),Y+sy*h),a*1.5,5.,g);iline(b,(X+sx*h,Y+sy*h),(X+sx*h,Y+sy*(h-46)),a*1.5,5.,g)
        yy_=Y-h+((t*1.9)%1)*2*h;iline(b,(X-h,yy_),(X+h,yy_),a*.9,2.4,g)
        p.w(540,1570,[('from its shape, it estimates',INK)],56,cl((t-30.75)/.5),a,'pen','c');p.w(540,1632,[('the weather it passed through',BLU)],56,cl((t-31.1)/.6),a,'pen','c')
    return ink_out(b,p,t)
# ---------- the same flake in both worlds ----------
def itwin(t,A,V):
    b=np.zeros((H,W,3),'f4');p=Pen();R,rot,tl,az,cx,cy=V;fa=1. if t<30 else seg(t,34.9,35.6)
    for k in range(3):   # construction lines in the same perspective
        d=np.array([[math.cos(AX[k]),math.sin(AX[k])]]);q=proj(np.concatenate([-d*1.12,d*1.12]),np.zeros(2),V);iline(b,q[0],q[1],.55*fa,1.2,BLK,16)
    th=np.linspace(0,2*math.pi,181);q=proj(np.stack([np.cos(th),np.sin(th)],1)*1.03,0*th,V);segs(b,q[:-1],q[1:],np.tile(RDA*.8*fa,(180,1)).astype('f4'),1.5);icrystal(b,HI,A,V,1.,1. if A<1e8 else 0)
    v=(1-seg(t,2.7,3.0)) if t<4 else seg(t,DUR-1.1,DUR-.7)
    if t>30:ihead(p,t,33.75,35.95,[('If one lands on you tonight,',INK)],[('look closely',RED)],s=84,s2=100)
    l=ImageDraw.Draw(p.l)
    for y,tx,f,c in((240,'EVERY SNOWFLAKE',F(D.T1),INK),(370,'IS A LETTER',F(D.T2),RED),(1545,D.NK[0],F(46,'Reg'),INK),(1606,D.NK[1],F(40,'Reg'),SEP)):
        if v>.01:w=l.textlength(tx,font=f);l.text((540-w/2,y),tx,font=f,fill=c+(int(255*v),),anchor='lm')
    return ink_out(b,p,t)
def split(t):
    """x of the divide at mid height: a slow sweep that closes on itself"""
    if t>20:t-=DUR
    return 540+70*math.sin(2*math.pi*t/3.4)*(1-seg(abs(t),2.6,3.4))+(780*eio5(cl((t-2.55)/.82)) if t>0 else 0)
def smask(x0,k=.16):return np.clip((xx-(x0-(yy-960)*k))/1.5+.5,0,1)
def cmask(r,cx=540,cy=980):
    """torn round edge"""
    d=np.hypot(xx-cx,yy-cy);return np.clip((r-d+WX[0]*9+WX[1]*5)/3+.5,0,1)
def mix(a,b,m):return a*(1-m[...,None])+b*m[...,None]
def seam(im,m,g=1.):
    e=np.abs(cv2.Sobel(m.astype('f4'),cv2.CV_32F,1,0,ksize=3))+np.abs(cv2.Sobel(m.astype('f4'),cv2.CV_32F,0,1,ksize=3));e=cv2.GaussianBlur(np.clip(e,0,1),(0,0),1.6)*1.3+cv2.GaussianBlur(np.clip(e,0,1),(0,0),12)*.9;return im+e[...,None]*np.array([255,196,96],'f4')*.8*g
dark=lambda t:np.asarray(D.frame(t)).astype('f4')
def tag(im,m,a=1.):
    """series tag for the golden side"""
    return im
def frame(t):
    big=2400
    if t<3.4 or t>=34.9:   # one flake, two worlds
        A=age(t) if t<4 else 1e9
        if t<4:D0,rot,tl,az,cx,cy=cam(t)
        else:t9=t-DUR;D0,rot,tl,az,cx,cy=1040*(1+.05*math.sin(math.pi*cl(t9/3.4,0,1))),.10*t9,.42+.06*math.sin(t9*1.2),.5+.16*t9,540,1000
        V=view(t,D0,rot,tl,az,cx,cy);x0=split(t)
        if t>30:x0=lerp(-260,x0,eio5(cl((t-34.95)/1.0)))
        m=smask(x0)
        if t>30 and x0<-200:im=itwin(t,A,V)
        else:im=seam(mix(dark(t),itwin(t,A,V),m),m)
    elif t<8.2:
        im=ipage_mol(t)
        if t<4.0:m=cmask(big*eo((t-3.4)/.6)**1.0*.62);im=seam(mix(dark(t),im,m),m,1-seg(t,3.8,4.)) if m.min()<1 else im
    elif t<13.2:
        im=dark(t)
        if t<8.75:m=cmask(1500*eo((t-8.2)/.55));im=seam(mix(ipage_mol(t),im,m),m,1-seg(t,8.5,8.75))
    elif t<DROP:
        im=ipage_grow(t)
        if t<13.85:q=eio5((t-13.2)/.65);m=smask(lerp(1300,-260,q));im=seam(mix(dark(t),im,m),m)
    elif t<27.3:
        im=dark(t)
        if t<DROP+.34:m=cmask(1500*eo((t-DROP)/.34));im=seam(mix(ipage_grow(DROP-.01),im,m),m)
    else:
        im=ipage_plate(t)
        if t<27.95:q=eio5((t-27.3)/.65);m=smask(lerp(1300,-260,q));im=seam(mix(dark(27.29),im,m),m)
    im=np.clip(im,0,255)
    if not(8.75<t<13.2 or DROP+.34<t<27.3):
        l=Image.fromarray(im.astype('u1')).convert('RGBA');P=im[70:115,800:1012].mean();ImageDraw.Draw(l).text((1000,104),'SOURCE CODE #26',font=FM(32),fill=(INK if P>90 else (150,190,230))+(230,),anchor='rm') if P>90 else None;im=np.asarray(l.convert('RGB')).astype('f4')
    return Image.fromarray(np.clip(im+np.random.default_rng(int(t*FPS)%7).normal(0,1.6,(H,W,1)),0,255).astype('u1'))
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
