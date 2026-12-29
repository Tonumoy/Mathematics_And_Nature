"""One rule, no outline. Cells spread out from the midrib until a clock says stop; the edge is only where that happened.
Dots (cells far from any vein / homes far from any road) call; the nearest vein or road grows to them; a reached dot is gone.
After Runions et al. 2005 (veins), Kuchen et al. 2012 + Runions et al. 2017 (shape from growth), Barthelemy & Flammini 2008 (streets)."""
import numpy as np,time
from scipy.spatial import cKDTree
def blue(box,r,seed,rg):                                     # evenly scattered cells
    (x0,x1,y0,y1)=box; n=int((x1-x0)*(y1-y0)/(r*r)*1.6); c=np.c_[rg.uniform(x0,x1,n),rg.uniform(y0,y1,n)]; T=cKDTree(c); keep=np.ones(n,bool)
    for i,nb in enumerate(T.query_ball_point(c,r*.80)):
        if keep[i]:
            for j in nb:
                if j>i: keep[j]=False
    return c[keep]
# the "genes": length, side reach, when the sides switch on / off, tip rush, reach backwards, lobes
GEN=dict(peepal=dict(L=1.34,W=1.0,on=.36,off=1.30,rush=2.7,back=.17,lob=0,k=0),mango=dict(L=1.5,W=.38,on=.60,off=1.0,rush=1.35,back=.05,lob=0,k=0),oak=dict(L=1.35,W=.80,on=.62,off=.60,rush=1.05,back=.05,lob=.34,k=4),round=dict(L=.95,W=1.02,on=.22,off=.50,rush=1.0,back=.42,lob=0,k=0),betel=dict(L=1.16,W=.98,on=.27,off=.98,rush=2.1,back=.36,lob=0,k=0),maple=dict(L=1.15,W=1.15,on=.30,off=.95,rush=1.3,back=.25,lob=.50,k=2.5))
def leaf_cells(g,r,seed,steps):
    rg=np.random.default_rng(seed); s=np.linspace(0,1,260); y=g['L']*(.55*s+.45*s**g['rush']) if g['rush']>1 else g['L']*s; c0=(s+.02)**g['on']*(1-s)**g['off']; R=g['W']*c0/((g['on']/(g['on']+g['off']))**g['on']*(g['off']/(g['on']+g['off']))**g['off'])*.55; R=R*(1-g['lob']+g['lob']*np.cos(2*np.pi*(g['k']*s-.45))) if g['lob'] else R
    b=blue((-1.0,1.0,-.45,g['L']+.05),r,seed,rg); T=np.full(len(b),1e9); jit=1+rg.normal(0,.014,len(b)); vel=R.max()/.62
    for yi,Ri,ti in zip(y,R,s*.80):                          # every piece of the midrib sends its sides out for as long as its clock runs
        dx=b[:,0]; dy=b[:,1]-yi; dy=np.where(dy<0,dy*(1 if yi>.25*g['L'] else 1/np.interp(yi/(.25*g['L']),(0,1),(g['back']/.55,1))),dy*1.25); d=np.hypot(dx,dy)*jit; ok=d<=Ri+r*.55; t=ti+d/vel*.62; T=np.where(ok&(t<T),t,T)
    stem=(b[:,1]<0)&(np.abs(b[:,0])<-.30*b[:,1]+.0); T[stem]=1e9
    k=T<1e8; b,T=b[k],T[k]; o=np.argsort(T); return b[o],(T[o]-T.min())/(T.max()-T.min())*steps
MAPLE=dict(ax=((0,0,1.16,.185),(0,47,1.0,.155),(0,-47,1.0,.155),(0,97,.62,.10),(0,-97,.62,.10)),tip=1.0,teeth=.42,web=.15)
OAK=dict(ax=((0,0,1.28,.105),)+tuple((y,s*a,l,w) for y,a,l,w in((.20,58,.26,.070),(.42,55,.42,.085),(.67,50,.47,.090),(.92,42,.36,.080)) for s in(1,-1)),tip=.34,teeth=0,web=.055)
def palm_cells(r,seed,steps,ax,tip,teeth,web):           # lobed leaves: every lobe has its own midrib with its own clock (start, angle, length, reach)
    rg=np.random.default_rng(seed); b=blue((-1.05,1.05,-.45,1.35),r,seed,rg); T=np.full(len(b),1e9); jit=1+rg.normal(0,.014,len(b))
    for y0,a,Ln,Wd in ax:
        a=np.radians(a); u=np.array([np.sin(a),np.cos(a)]); s=np.linspace(0,1,160); R=Wd*((s+.03)**.5*(1-s)**tip)/((.5/(.5+tip))**.5*(tip/(.5+tip))**tip)*(1+teeth*np.cos(2*np.pi*(3.0*s-.70))*np.clip((s-.2)*3,0,1))+web*(1-s)**2
        for si,Ri in zip(s,R):
            d=np.hypot(b[:,0]-u[0]*si*Ln,b[:,1]-y0-u[1]*si*Ln)*jit; ok=d<=Ri; t=(y0+si*Ln)*.8+d*.62; T=np.where(ok&(t<T),t,T)
    k=T<1e8; b,T=b[k],T[k]; o=np.argsort(T); return b[o],(T[o]-T.min())/(T.max()-T.min())*steps
def city_cells(r,seed,steps):
    rg=np.random.default_rng(seed); b=blue((-.80,.80,-1.1,1.1),r,seed,rg); th=np.arctan2(b[:,1],b[:,0]); d=np.hypot(b[:,0]*1.42,b[:,1]*1.06); w=1+.20*np.sin(3*th+1.)+.14*np.sin(5*th+2.2)+.10*np.sin(9*th); q=d/w; keep=rg.random(len(b))<np.clip(1.25-q*1.55,0,1)**.8; b,q=b[keep],q[keep]; T=q+rg.exponential(.16,len(q)); T=T-T.min(); o=np.argsort(T); return b[o],np.clip(T[o]/np.quantile(T,.97),0,1.25)*steps
def run(cells,tj,n1,n2,seed=3,root=(0.,0.),d1=.0072,far=.075,b1=.034,k1=.060,iner=.55,d2=.0019,b0=.050,b2=.0088,city=False,log=False):
    r=np.random.default_rng(seed); P=np.array([root],float); pr=np.array([-1]); bn=np.array([0]); src=np.zeros((0,2)); ids=np.zeros(0,int); SRC=[]; hist=[]; lp=[]; age={}; nc=0
    for st in range(1,n1+n2+400):
        one=st<=n1; u=min(1,max(0,(st-n1)/n2)); d=d1*(d2/d1)**u; b=b1 if one else b0*(b2/b0)**(u**.8); k=k1 if one else 2.6*d; T=cKDTree(P); m=int(np.searchsorted(tj,st))
        if u<1:
            c=cells[nc:m] if one else cells[r.integers(0,max(1,m),int(1100*(1+6*u)))]+r.normal(0,.004,(int(1100*(1+6*u)),2)); 
            if one: nc=m
            if len(c): c=c[T.query(c)[0]>(far if one else b)]
            for p in c:
                if len(src)==0 or np.min(np.sum((src-p)**2,1))>b*b: src=np.r_[src,[p]]; ids=np.r_[ids,len(SRC)]; SRC.append([p[0],p[1],st,10**6])
        if len(src)==0:
            hist.append((len(P),m,0)); 
            if u>=1: break
            continue
        K=min(14 if (not one or city) else 1,len(P)); ds,ix=T.query(src,k=K); ds=ds.reshape(len(src),-1); ix=ix.reshape(len(src),-1)
        if K==1: use=np.ones_like(ds,bool)
        else: N=P[ix]; dd=np.linalg.norm(N[:,:,None]-N[:,None,:],axis=3); use=~(np.maximum(ds[:,:,None],dd)<ds[:,None,:]-1e-12).any(1)
        si,vi=np.nonzero(use); v=ix[si,vi]; w=src[si]-P[v]; w/=np.linalg.norm(w,axis=1)[:,None]+1e-15; acc=np.zeros_like(P); np.add.at(acc,v,w); g=np.unique(v); a=acc[g]; m_=np.linalg.norm(a,axis=1); ok=m_>.05; g=g[ok]; a=a[ok]/m_[ok][:,None]
        if one: pa=pr[g]; h=np.where(pa[:,None]>=0,P[g]-P[np.maximum(pa,0)],np.array([[0,1.]])); h/=np.linalg.norm(h,axis=1)[:,None]+1e-12; a=a+iner*h; a/=np.linalg.norm(a,axis=1)[:,None]
        new=P[g]+a*d; ok=T.query(new)[0]>d*.45; new,g=new[ok],g[ok]; near=ds[:,0]<k; kill=near&np.where(use,ds<k,True).all(1)
        for i in np.nonzero(near&~kill)[0]: age[ids[i]]=age.get(ids[i],0)+1; kill[i]|=age[ids[i]]>8
        for i in np.nonzero(kill)[0]:
            SRC[ids[i]][3]=st
            if not one or city:
                z=np.unique(ix[i][use[i]&(ds[i]<k*1.9)]); lp+=[(q,ids[i],st) for q in z] if len(z)>1 or city else []
        src,ids=src[~kill],ids[~kill]
        if len(new): P=np.r_[P,new]; pr=np.r_[pr,g]; bn=np.r_[bn,np.full(len(new),st)]
        hist.append((len(P),m,len(src)))
    return dict(P=P,par=pr,born=bn,S=np.array(SRC),loops=np.array(lp).reshape(-1,3).astype(int),hist=np.array(hist),cells=cells,tj=tj)
def width(P,par,b):
    w=np.ones(len(P)); e=np.r_[np.flatnonzero(np.r_[True,np.diff(b)>0]),len(b)]
    for i in range(len(e)-2,0,-1): s=slice(e[i],e[i+1]); np.add.at(w,par[s],w[s])
    return w
if __name__=='__main__':
    import cv2; ims=[]; S=760
    def draw(D,cy,s=S,col=(170,230,150)):
        im=np.zeros((1300,1100,3),'u1'); f=lambda p:((np.c_[p[:,0]*s+550,(cy-p[:,1])*s+650])*16).astype('i4')
        for x,y in f(D['cells']): cv2.circle(im,(int(x),int(y)),20,(70,60,30),-1,cv2.LINE_AA,4)
        q=f(D['P']); w=width(D['P'],D['par'],D['born'])**(1/3.); l=f(D['S'][:,:2])
        cv2.polylines(im,list(np.stack([q[D['loops'][:,0]],l[D['loops'][:,1]]],1)),False,tuple(c*.6 for c in col),1,cv2.LINE_AA,4)
        for lo,hi in((0,1.8),(1.8,3),(3,5),(5,9),(9,99)): m=(w>=lo)&(w<hi)&(D['par']>=0); cv2.polylines(im,list(np.stack([q[m],q[D['par'][m]]],1)),False,col,max(1,int(min(hi,18)*.42)),cv2.LINE_AA,4)
        return im
    for n in('peepal','mango','oak','round','maple'): t0=time.time(); c,t=leaf_cells(GEN[n],.0115,4,120); D=run(c,t,190,200,b2=.013); print(n,len(c),len(D['P']),len(D['S']),'alive',D['hist'][:,2].max(),round(time.time()-t0,1)); ims.append(draw(D,GEN[n]['L']/2-.03))
    c,t=city_cells(.0115,6,260); D=run(c,t,300,160,city=True,far=.045,b1=.040,k1=.020,iner=.15,d1=.0062,b0=.034,b2=.013,d2=.0024); print('city',len(c),len(D['P']),len(D['S']),'alive',D['hist'][:,2].max()); ims.append(draw(D,0,620,(110,190,255)))
    cv2.imwrite('look.jpg',np.vstack([np.hstack(ims[:3]),np.hstack(ims[3:])]))
