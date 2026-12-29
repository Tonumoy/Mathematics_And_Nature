"""SC#26 This Built Itself, code look: dots + lines, all of them straight from the simulation.
python3 render2.py png t1,t2 out | sheet t1,.. out | video a b out"""
import render as B
from render import *
from lines import *
HN=Net('fl_19.pkl');FD=np.load('field.npz');FS,FT=FD['S'],FD['St'];RHO=.65125
T1,T2=96,124;NK=('“a letter from the sky”','physicist Ukichiro Nakaya')
NC=np.sort(HN.at[HN.at>=0]);Rmax=HN.R
MONO='/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf'
_m={}
def FM(s,w=500):
    if (s,w) not in _m:
        f=ImageFont.truetype(MONO,s)
        try:f.set_variation_by_axes([w])
        except Exception:pass
        _m[(s,w)]=f
    return _m[(s,w)]
def mono(o,x,y,parts,size,a=1.,w=500,anchor='l'):
    if a<=.01:return
    f=FM(size,w);d=ImageDraw.Draw(o.im);tw=sum(d.textlength(p,font=f) for p,_ in parts);X=x if anchor=='l' else x-tw/2 if anchor=='c' else x-tw
    def fn(d):
        q=X
        for p,c in parts:d.text((q,y),p,font=f,fill=tuple(c)+(int(255*a),),anchor='lm');q+=d.textlength(p,font=f)
    o.lay(fn)
def paper():
    r=np.sqrt(((xx-540)/760)**2+((yy-900)/1000)**2)[...,None];return np.array([3,5,11],'f4')+np.array([5,14,32],'f4')*np.exp(-r**2*1.8)
_p=None
# ---- hex lattice the model runs on (whole screen)
gi,gj=np.mgrid[-52:53,-52:53];gm=(np.abs(gi+gj)<=52);gi,gj=gi[gm],gj[gm]
_x,_y=(gi+gj/2)*4.,gj*4.*math.sqrt(.75);_c,_s=math.cos(math.radians(30)),math.sin(math.radians(30));GX=np.stack([(_x*_c+_y*_s),(-_x*_s+_y*_c)],1)/Rmax
GI=(gi*4+210,gj*4+210);gid={(a,b):k for k,(a,b) in enumerate(zip(gi,gj))};GE=np.array([(k,gid[(a+u,b+v)]) for (a,b),k in gid.items() for u,v in((1,0),(0,1),(1,-1)) if (a+u,b+v) in gid])
def field(A):
    """vapour u at model step A, linear between saved steps"""
    k=np.clip(np.searchsorted(FT,A)-1,0,len(FT)-2);w=cl((A-FT[k])/(FT[k+1]-FT[k]));return FS[k].astype('f4')*(1-w)+FS[k+1].astype('f4')*w
def view(t,D,rot,tilt,az,cx,cy):return (D/2.2,rot,tilt,az,cx,cy)
ZH=.055
def crystal(im,A,V,a=1.,front=1.,gold=None,bright=1.):
    R=V[0];cell=R/Rmax;zk=ZH*min(1.,1/max(cell/2.5,1.))
    m=HN.L<=A
    fade=lambda T:np.clip((A-T)/max(60,HN.T*.004),0,1)
    hot=lambda T,w:np.exp(-np.clip(A-T,0,None)/w)*front if A<HN.T*1.2 else np.zeros_like(T)
    # rings: one line per moment
    bright=bright*cl(cell/2.35,.1,1.)**1.8;c=HN.cP[m]*(np.where(HN.O[m],.95,.46)*a*bright*fade(HN.L[m]))[:,None];w=1.0 if cell<4 else 1.6
    segs(im,proj(HN.P[m],HN.zP[m]*zk,V),proj(HN.Q[m],HN.zQ[m]*zk,V),c.astype('f4'),w)
    # lattice links + dots
    f1=cl((cell-3.6)/3.);f4=1-f1
    for (p,q,hp,hq,T,C,*_),f,ww in((HN.l1,f1,1.0),(HN.l4,f4,1.0)):
        if f<=.02:continue
        k=T<=A;p2=proj(p[k],hp[k]*zk,V);C2=C[k]*(.26*f*a*fade(T[k]))[:,None];segs(im,p2,proj(q[k],hq[k]*zk,V),C2.astype('f4'),ww)
    k=HN.ct<=A;p2=proj(HN.cx[k],HN.ch[k]*zk,V);h=hot(HN.ct[k],HN.T*.012)
    col=(HN.cc[k]*.55+30)*(a*bright*fade(HN.ct[k])*(.16+.84*f1))[:,None]*(.35+.65*HN.ch[k])[:,None]+np.array([255,205,110],'f4')*(h*a*(.35+.65*f1))[:,None]
    dots(im,p2,col.astype('f4'),np.full(len(p2),max(.75,cell*.21),'f4')*(1+.7*h).astype('f4'))
    # node dots of the coarse net
    if f4>.02:
        I,J=HN.l4[6],HN.l4[7];T=HN.at[I,J];k=T<=A;x,y=CX[0][I[k],J[k]],CX[1][I[k],J[k]];p2=proj(np.stack([x,y],1),HN.hh[I[k],J[k]]*zk,V);dots(im,p2,(np.array([225,240,255],'f4')*(f4*a*bright*.75*fade(T[k]))[:,None]).astype('f4'),np.full(len(p2),1.7,'f4'))
    if front>0 and A<HN.T:
        g=HN.front(A)
        if g:
            P,Q,zp,zq=g;c=np.tile(np.array([[255,206,110]],'f4')*.95*a*front,(len(P),1));segs(im,proj(P,zp*zk,V),proj(Q,zq*zk,V),c,2.0 if cell<4 else 3.)
    return im
CX=cart(HN.N,HN.R)
_q=np.random.default_rng(4);FTH=np.linspace(0,2*np.pi,168,endpoint=False)
FPH=_q.uniform(0,1,168)
def vapfield(im,t,A,V,a,lift):
    """the vapour u(x,y) as a wire surface, and the lines it flows along (down the gradient)"""
    if a<=.01:return
    U=field(A);r=max(rad_at(A),.02);u=U[GI]/RHO
    # fine enough mesh around the crystal: resample on a net that scales with it
    res=360;ext=min(1.1,r*3.4);y,x=np.mgrid[0:res,0:res].astype('f4');xy=np.stack([(x-(res-1)/2),(y-(res-1)/2)],-1)*2*ext/(res-1)
    X=(xy[...,0]*_c-xy[...,1]*_s)*Rmax;Y=(xy[...,0]*_s+xy[...,1]*_c)*Rmax;j=Y/math.sqrt(.75);i=X-j/2
    Uc=cv2.GaussianBlur(cv2.remap(U,(j+210).astype('f4'),(i+210).astype('f4'),cv2.INTER_LINEAR),(0,0),2.2)/RHO;at=HN.at.astype('f4');at=np.where(at<0,1e9,at);ice_=(at<=A).astype('f4');M=cv2.remap(ice_,(j+210).astype('f4'),(i+210).astype('f4'),cv2.INTER_LINEAR)
    um=float(np.percentile(Uc,99))+1e-6
    zf=lambda g:(lift*r*1.15*cv2.remap(Uc/um,g[...,0].astype('f4'),g[...,1].astype('f4'),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE))
    # mesh: hex net, clipped to a disc
    n=17;ii,jj=np.mgrid[-n:n+1,-n:n+1];k=np.abs(ii+jj)<=n;ii,jj=ii[k],jj[k];x,y=(ii+jj/2)/n,jj*math.sqrt(.75)/n;G=np.stack([x*_c+y*_s,-x*_s+y*_c],1)*ext*.98;px=G/(2*ext)*(res-1)+(res-1)/2;z=zf(px[:,None].astype('f4'))[:,0]
    id_={(p,q):m for m,(p,q) in enumerate(zip(ii,jj))};E=np.array([(m,id_[(p+u_,q+v_)]) for (p,q),m in id_.items() for u_,v_ in((1,0),(0,1),(1,-1)) if (p+u_,q+v_) in id_])
    ub=z/(lift*r*1.15+1e-6) if lift>0 else np.zeros(len(z));pp=proj(G,z,V);edge=np.clip((1.02-np.hypot(G[:,0],G[:,1])/ext)*4,0,1);mi=np.clip(1.25-np.hypot(G[:,0],G[:,1])/r,0,1)
    C=(np.array([24,90,190],'f4')*(1-ub[:,None])+np.array([70,215,255],'f4')*ub[:,None])*(edge*.55*a*(np.hypot(G[:,0],G[:,1])>r*.9))[:,None]
    segs(im,pp[E[:,0]],pp[E[:,1]],((C[E[:,0]]+C[E[:,1]])/2).astype('f4'),1.1);dots(im,pp,(C*1.5).astype('f4'),np.full(len(pp),2.2,'f4'))
    # flow lines
    s0=(res-1)/2*min(.93,r*2.3/ext);sx,sy=(res-1)/2+s0*np.cos(FTH),(res-1)/2+s0*np.sin(FTH);L,N=flow(Uc.astype('f8'),M.astype('f8'),sx,sy,2.0,150)
    PP,QQ,CC,dp,dc=[],[],[],[],[]
    for k in range(len(N)):
        n=N[k]
        if n<24:continue
        g=L[k,:n:2];w=(g-(res-1)/2)*2*ext/(res-1);p=proj(w,zf(g[:,None].astype('f4'))[:,0],V);s=np.linspace(0,1,len(p));PP.append(p[:-1]);QQ.append(p[1:]);CC.append(np.outer(.10+.34*s[1:]**2,(150,205,255)))
        u=(t*.55+FPH[k])%1;f=u*(len(p)-1.001);b=int(f);dp.append(p[b]+(p[b+1]-p[b])*(f-b));dc.append(np.array([200,232,255])*(1-u)+np.array([255,205,110])*u)
    if PP:
        segs(im,np.concatenate(PP),np.concatenate(QQ),(np.concatenate(CC)*a).astype('f4'),1.);dots(im,np.array(dp,'f4'),(np.array(dc)*a).astype('f4'),np.full(len(dp),3.6,'f4'))
def lattice(im,V,a,A=None):
    if a<=.01:return
    p=proj(GX,0*GX[:,0],V);r=np.hypot(GX[:,0],GX[:,1]);c=np.array([60,120,190],'f4')*(a*np.clip(1.25-r,.0,1))[:,None]
    segs(im,p[GE[:,0]],p[GE[:,1]],((c[GE[:,0]]+c[GE[:,1]])*.10).astype('f4'),1.);dots(im,p,(c*.55).astype('f4'),np.full(len(p),1.5,'f4'))
# ---- water as a graph: nodes and links
def graph(im,t,o):
    sc=lerp(330,128,ss((t-3.5)/2.6))*lerp(1,.16,ss((t-7.2)/1.2)**1.4);cx,cy=540,980;P=[];I=seg(t,3.35,3.7)*(1-seg(t,7.95,8.35))
    for (x,y,k),(rx,ry,ra,rw,rd) in zip(HC,HR):
        u=eio5(cl((t-4.35-math.hypot(x,y)*.13-rd*.5)/.75));fx=x+rx*1.15*(1-u)+.12*math.sin(t*2.1+ra)*(1-u)+.02*math.sin(t*9+ra)*u;fy=y+ry*1.15*(1-u)+.12*math.cos(t*1.7+ra)*(1-u)+.02*math.cos(t*8+ra)*u
        a0=(math.pi/2 if k==0 else -math.pi/2);P.append((cx+fx*sc,cy+fy*sc,lerp(ra+t*rw,a0+round((ra-a0)/(2*math.pi/3))*2*math.pi/3,u),u))
    A=np.array(P);xy=A[:,:2].astype('f4');n=len(A);D=np.hypot(xy[:,None,0]-xy[None,:,0],xy[:,None,1]-xy[None,:,1])/sc
    H0=np.array([(x,y) for x,y,k in HC]);nb=np.abs(np.hypot(H0[:,None,0]-H0[None,:,0],H0[:,None,1]-H0[None,:,1])-1)<.03
    i,j=np.nonzero(np.triu(nb));b=(np.minimum(A[i,3],A[j,3])**3)*I;w=np.array([[80,200,255]],'f4')*(b*.95)[:,None];segs(im,xy[i],xy[j],w.astype('f4'),max(1.2,sc*.022))
    i,j=np.nonzero(np.triu((D<1.35)&~nb,1));c=np.array([[70,130,210]],'f4')*(np.clip(1.35-D[i,j],0,1)*(1-A[i,3])*(1-A[j,3])*.9*I)[:,None];segs(im,xy[i],xy[j],c.astype('f4'),1.)   # passing neighbours
    for q in(-1,1):
        h=xy+np.stack([np.cos(A[:,2]+q*math.radians(52.2)),np.sin(A[:,2]+q*math.radians(52.2))],1)*sc*.27;h=h.astype('f4');segs(im,xy,h,np.tile(np.array([[190,205,230]],'f4')*.6*I,(n,1)).astype('f4'),1.3);dots(im,h,np.tile(np.array([[235,240,255]],'f4')*.85*I,(n,1)).astype('f4'),np.full(n,max(1.,sc*.040),'f4'))
    dots(im,xy,np.tile(np.array([[90,205,255]],'f4')*I,(n,1)).astype('f4'),np.full(n,max(1.4,sc*.085),'f4'))
    h=seg(t,6.0,6.35)*(1-seg(t,7.15,7.45))
    if h>0:
        im*=1-.55*h;c0=np.array([cx+RC[0]*sc,cy+RC[1]*sc]);k=np.argsort(np.abs(np.hypot(*(xy-c0).T)-sc))[:6];r=xy[k];r=r[np.argsort(np.arctan2(r[:,1]-c0[1],r[:,0]-c0[0]))]
        g=np.tile(np.array([[255,206,110]],'f4')*h,(6,1)).astype('f4');segs(im,r,np.roll(r,-1,0),g,5.);segs(im,r,np.tile(c0.astype('f4'),(6,1)),g*.35,1.2);dots(im,r,g,np.full(6,sc*.11,'f4'))
        for m in range(6):   # angles
            p=(r[m]+r[(m+1)%6])/2;q=c0+(p-c0)*.62;mono(o,q[0],q[1],[('60°',GO)],36,h,600,'c')
        mono(o,540,1545,[('6 × 60° = ',WH),('360°',GO)],60,h,500,'c')
SMALL=None
def small():
    global SMALL
    if SMALL is None:SMALL=[Net(f,rings=15,res=360,cells=False,minlen=8,simp=.3) for f in [x for x in sorted(glob.glob('fl_*.pkl')) if x[3:5] not in('19','14','26')]]
    return SMALL
def tiny(im,n,x,y,d,rot,tilt,az,a):
    V=(d/2.2,rot,tilt,az,x,y);c=n.cP*(np.where(n.O,.95,.42)*a)[:,None];segs(im,proj(n.P,n.zP*ZH,V),proj(n.Q,n.zQ*ZH,V),c.astype('f4'),1.)
def hud(o,t,A):
    """live numbers of the run"""
    a=(1-seg(t,2.95,3.2)) if t<4 else seg(t,8.6,9.0)*(1-seg(t,27.1,27.4)) if t<30 else seg(t,DUR-1.1,DUR-.7)
    st=int(cl(A,0,HN.T));n=int(np.searchsorted(NC,min(A,HN.T),side='right'))
    y=1530
    if t<4 or t>30:mono(o,540,y,[('step ',DIM),(f'{st:>6,}',WH),('   ice cells ',DIM),(f'{n:>6,}',GO)],38,a,500,'c')
    else:
        mono(o,540,1395,[('step ',DIM),(f'{st:>6,}',WH),('   ice cells ',DIM),(f'{n:>6,}',GO)],38,a,500,'c')
KW=(255,140,170);NUM=(255,206,110);FN=(120,205,255);OP=(200,212,230)
CODE=[[('u[x] = ',OP),('mean',FN),('(u[x], ',OP),('6',NUM),(' neighbours)',OP)],[('b[x] += u[x]',OP),('  # vapour sticks',(130,150,178))],[('if ',KW),('b[x] >= ',OP),('beta',NUM),(': ice[x] = ',OP),('1',NUM)]]
def code(o,t,A):
    a=seg(t,13.3,13.7)*(1-seg(t,19.15,19.4))
    if a<=.01:return
    n=max(0,int(np.searchsorted(HN.ph,A,side='right'))-1);be=HN.q[n];c=tuple(int(v) for v in PC[n%7]);new=np.exp(-max(0,A-HN.ph[n])/130.)
    y=1452;k=int((t-13.3)*4)%3+1;L=[[('beta',NUM),(' = ',OP),(f'{be:.1f}',c),('   # weather no. ',(130,150,178)),(f'{n+1}',c)]]+CODE
    o.lay(lambda d:d.rounded_rectangle((110,y-34,970,y+4*52-18),18,fill=(8,16,32,int(215*a)),outline=tuple(c)+(int((110+140*new)*a),),width=2+int(3*new)));o.lay(lambda d:d.rounded_rectangle((118,y+k*52-25,962,y+k*52+25),10,fill=(40,90,150,int(120*a))));o.lay(lambda d:d.rounded_rectangle((118,y-25,962,y+25),10,fill=tuple(c)+(int(70*new*a),)))
    for i,l in enumerate(L):mono(o,140,y+i*52,l,36,a*(1 if i in(0,k) else .72))
def sym(o,y,a):
    def fn(d):
        f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf',66);P=[('r(θ + ',WH),('60°',GO),(') = r(θ)',WH)];X=540-sum(d.textlength(p,font=f) for p,_ in P)/2
        for p,c in P:d.text((X,y),p,font=f,fill=c+(int(255*a),),anchor='lm');X+=d.textlength(p,font=f)
    if a>.01:o.lay(fn,False)
def frame(t):
    global _p
    o=O();A=age(t)
    if _p is None:_p=paper()
    im=_p.copy()
    if 3.35<=t<8.4:graph(im,t,o)
    if t<3.45 or t>8.0:
        D,rot,tilt,az,cx,cy=cam(t) if t<27.3 else (0,)*6;op=1. if t<3.4 or t>8.35 else (1-seg(t,3.38,3.45) if t<4 else seg(t,8.0,8.35));z=1.
        ex=.42*seg(t,8.6,10.0)*(1-seg(t,12.5,14.2)) if t<20 else 0
        lat=.9 if t<2.6 else .9*(1-seg(t,2.6,3.2)) if t<4 else 0
        if t>=27.3:
            D0,r0,ti0,az0,_,cy0=cam(27.3);u=eio5(cl((t-27.3)/1.9));v=eio5(cl((t-33.4)/1.9));z=lerp(lerp(1,.36,u),1.,v);t9=t-DUR;D1,r1,ti1,az1,cy1=(1040*(1+.05*math.sin(math.pi*cl(t9/3.4,0,1))),.10*t9,.42+.06*math.sin(t9*1.2),.5+.16*t9,1000);r1+=math.pi/3*round((r0-r1)/(math.pi/3))
            D,rot,tilt,az,cx,cy=[lerp(a,b,v) for a,b in zip((D0,r0+.035*(t-27.3),ti0,az0+.10*(t-27.3)*(1-v),540,cy0),(D1,r1,ti1,az1,540,cy1))];G=small();lat=.9*seg(t,34.6,35.6)
            for i,(x,y,s,r,w,ti,an) in enumerate(SL):
                k=eo((t-27.5-math.hypot(x,y)*.0008)/1.2)*(1-seg(t,34.9,35.3))
                if k<=.01:continue
                X=540+x*z/.36*lerp(1.5,1,k);Y=cy+y*z/.36*lerp(1.5,1,k);d=1090*z*s*.82
                if -d/2<X<W+d/2 and -d/2<Y<H+d/2:tiny(im,G[i%len(G)],X,Y,d,r+w*(t-27),ti,an,k*.95)
            D*=z
        V=view(t,D,rot,tilt+ex,az,cx,cy);lattice(im,V,lat)
        if 8.3<t<DROP:
            va=seg(t,8.6,9.2)*(1-seg(t,19.2,19.7));vapfield(im,t,A,V,va*(1-.45*seg(t,13.2,14.2)),.9*seg(t,8.9,10.2)*(1-seg(t,12.5,14.2)))
        if t>=DROP:lattice(im,V,.7*seg(t,DROP,DROP+.4)*(1-seg(t,27.2,27.8)))
        fr=0 if t<2 else .9 if t<4 else (1. if t<DROP else 1-seg(t,DROP+2.4,DROP+3.2))
        cr=np.zeros_like(im);crystal(cr,A,V,op,fr,bright=(1.+.7*math.exp(-(t-DROP)/.4) if t>=DROP else 1.));g=seg(t,24.0,24.3)*(1-seg(t,27.0,27.35))
        if g>0:
            im+=cr*(1-.62*g);q=cl(t-24.25,0,9)/.42;k=min(6,int(q));e=k+eio5(cl((q-k)*1.25)) if k<6 else 6   # one arm, turned six times
            an=np.arctan2(HN.P[:,1],HN.P[:,0]);d=(an+math.pi/2+math.pi)%(2*math.pi)-math.pi;m=np.abs(d)<math.pi/6;V2=(V[0],V[1]+e*math.pi/3)+V[2:]
            for s in range(k+1 if k<6 else 6):
                V3=(V[0],V[1]+s*math.pi/3)+V[2:];c=np.tile(np.array([[255,196,90]],'f4')*(.30*g),(m.sum(),1))*np.where(HN.O[m],1.6,1)[:,None];segs(im,proj(HN.P[m],HN.zP[m]*ZH,V3),proj(HN.Q[m],HN.zQ[m]*ZH,V3),c.astype('f4'),1.)
            c=np.tile(np.array([[255,214,130]],'f4')*(.75*g),(m.sum(),1))*np.where(HN.O[m],1.5,1)[:,None];segs(im,proj(HN.P[m],HN.zP[m]*ZH,V2),proj(HN.Q[m],HN.zQ[m]*ZH,V2),c.astype('f4'),1.2)
            o.lay(lambda d_:None);sym(o,1500,g);mono(o,540,1600,[('turn ',DIM),(f'{int(round(min(e,6)*60)):>3}°',GO)],42,g,500,'c')
        else:im+=cr
    if 3.35<t<4.3:q=(t-3.35)/.95;rr_=np.hypot(xx-540,yy-980);im+=(np.exp(-((rr_-20-1100*eo(q))/5)**2)+.5*np.exp(-((rr_-20-800*eo(q))/3)**2))[...,None]*np.array([90,190,255],'f4')*(1-q)**1.5*.9
    if DROP<=t<DROP+.5:im+=np.array([90,150,255],'f4')*.20*(1-(t-DROP)/.5)**2
    im=im+cv2.GaussianBlur(im,(0,0),2.2)*.35+cv2.resize(cv2.GaussianBlur(cv2.resize(np.clip(im-30,0,400),(W//4,H//4),interpolation=cv2.INTER_AREA),(0,0),5),(W,H))*.55
    if t<3 or t>8.3 or True:   # quiet band under the words
        c0,h0=(300,190);k=.72 if t>3.4 else .35;k*=1-seg(t,DROP-.25,DROP-.02)*(1-seg(t,DROP+.7,DROP+1.1));im=_p+(im-_p)*(1-(.9 if t>27.5 and t<34 else k)*np.clip(1.4-np.abs(yy-c0)/h0,0,1))[...,None]
    if 27.9<t<34:k=seg(t,28,28.4)*(1-seg(t,33.3,33.7));im=_p+(im-_p)*(1-k*.88*np.clip(1.4-np.abs(yy-1600)/60,0,1))[...,None]
    if 8.5<t<13.3:k=seg(t,8.6,9.0)*(1-seg(t,13.,13.3));im=_p+(im-_p)*(1-k*.8*np.clip(1.4-np.abs(yy-1505)/110,0,1))[...,None]
    v=(1-seg(t,2.7,3.0)) if t<4 else seg(t,DUR-1.1,DUR-.7)
    o.text(240,[('EVERY SNOWFLAKE',WH)],T1,v);o.text(370,[('IS A LETTER',GO)],T2,v,glow=True);o.text(1545,[(NK[0],WH)],46,v,'Reg');o.text(1606,[(NK[1],DIM)],40,v,'Reg')
    head(o,t,3.7,8.1,[('Water locks in ',WH),('sixes',GO)],sub=[('inside one tiny frozen droplet',DIM)])
    head(o,t,8.5,13.2,[('Corners stick out,',WH)],[('so they ',WH),('catch more water',GO)],s1=72,s2=72)
    e=seg(t,9.6,10.0)*(1-seg(t,12.95,13.2))
    if e>0:B.equation(o,1510,e)
    head(o,t,13.4,19.3,[('Every change of weather',WH)],[('leaves a mark',GO)],s1=72,s2=72)
    head(o,t,19.45,DROP+.02,[('Six arms.',WH)],[('Same storm.',GO)],s1=92,s2=92)
    head(o,t,DROP+.9,27.4,[('So they ',WH),('match',GO)],s1=104)
    head(o,t,28.2,33.6,[('A different fall,',WH)],[('a different flake',GO)],s1=80,s2=80)
    if 28.6<t<33.6:n=int(lerp(1,28,eo((t-28.7)/1.8)));mono(o,540,1600,[(f'{n:>2}',GO),(' runs of the code. All different.',WH)],40,seg(t,28.7,29.0)*(1-seg(t,33.3,33.6)),500,'c')
    if 4<t<30:hud(o,t,A)
    code(o,t,A)
    ImageDraw.Draw(o.im).text((1012,92),'SOURCE CODE #26',font=FM(32),fill=(150,190,230,220),anchor='rm')
    mx=im.max(2,keepdims=True);q=np.clip(mx,255,None);im=im*(255/q)+np.clip((mx-330)/900,0,.42)*(255-im*(255/q))
    im=np.clip(im,0,255)+np.random.default_rng(int(t*FPS)%7).normal(0,1.1,(H,W,1)).astype('f4');return o.over(im)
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
