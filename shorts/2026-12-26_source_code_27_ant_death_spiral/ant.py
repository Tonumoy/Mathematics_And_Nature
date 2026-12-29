"""One army ant as a solid mesh. Body = smooth-joined ellipsoids turned into a surface; legs and feelers = tapered tubes.
Part ids: 0 body, 1-6 legs (L1 R1 L2 R2 L3 R3), 7-8 feelers. Length about 1, walking along +x."""
import numpy as np
from skimage import measure
def ell(P,c,r):
    q=(P-np.array(c))/np.array(r); k=np.linalg.norm(q,axis=-1); k2=np.linalg.norm(q/np.array(r),axis=-1)+1e-9; return k*(k-1)/k2
def cap(P,a,b,ra,rb):
    a,b=np.array(a),np.array(b); h=np.clip(((P-a)@(b-a))/((b-a)@(b-a)),0,1); return np.linalg.norm(P-a-h[...,None]*(b-a),axis=-1)-(ra+(rb-ra)*h)
def smin(a,b,k): h=np.clip(.5+.5*(b-a)/k,0,1); return b*(1-h)+a*h-k*h*(1-h)
def body(P):
    y=P.copy(); y[...,1]=np.abs(y[...,1])
    head=smin(ell(P,(.315,0,.185),(.098,.082,.066)),ell(y,(.262,.046,.19),(.062,.048,.055)),.03)
    head=smin(head,ell(P,(.385,0,.165),(.035,.045,.03)),.02)
    jaw=np.minimum(cap(y,(.395,.045,.16),(.455,.052,.15),.016,.012),cap(y,(.455,.052,.15),(.492,.012,.145),.012,.004))
    tho=smin(ell(P,(.12,0,.19),(.085,.056,.06)),ell(P,(.0,0,.172),(.085,.045,.046)),.035); tho=smin(tho,cap(P,(.19,0,.185),(.24,0,.187),.022,.02),.02)
    cox=np.minimum(np.minimum(ell(y,(.135,.045,.145),(.024,.018,.03)),ell(y,(.045,.044,.14),(.023,.018,.029))),ell(y,(-.035,.042,.14),(.024,.018,.029)))
    tho=smin(tho,cox,.03); pet=smin(ell(P,(-.108,0,.168),(.032,.027,.036)),ell(P,(-.168,0,.172),(.032,.033,.038)),.015)
    gas=ell(P,(-.33,0,.18),(.152,.092,.084))
    for x0,a in((-.255,.006),(-.315,.006),(-.375,.006),(-.425,.005)): gas=gas+a*np.exp(-((P[...,0]-x0)/.006)**2)
    d=smin(smin(tho,pet,.018),gas,.018); d=smin(d,head,.012); return np.minimum(d,jaw)
def surf(h):
    x=np.arange(-.52,.54,h);y=np.arange(-.14,.14+h,h);z=np.arange(.06,.29,h); P=np.stack(np.meshgrid(x,y,z,indexing='ij'),-1)
    v,f,_,_=measure.marching_cubes(body(P),0,spacing=(h,)*3); v=v+[x[0],y[0],z[0]]; e=.004
    n=np.stack([body(v+np.eye(3)[i]*e)-body(v-np.eye(3)[i]*e) for i in range(3)],-1); n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-9
    if np.einsum('ij,ij->i',np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]),n[f[:,0]]).mean()<0: f=f[:,::-1]
    return v,n,f
def tube(pts,rad,sides):
    pts=np.array(pts,float); T=np.gradient(pts,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True); up=np.array([0,0,1.]); V=[];N=[];F=[]
    for p,t,r in zip(pts,T,rad):
        a=np.cross(t,up); a/=np.linalg.norm(a)+1e-9; b=np.cross(t,a)
        for k in range(sides): u=2*np.pi*k/sides; d=np.cos(u)*a+np.sin(u)*b; V.append(p+r*d); N.append(d)
    for i in range(len(pts)-1):
        for k in range(sides): q=(k+1)%sides; A,B,C,D=i*sides+k,i*sides+q,(i+1)*sides+k,(i+1)*sides+q; F+=[(A,C,B),(B,C,D)]
    return np.array(V),np.array(N),np.array(F)
def spline(P,n):
    from scipy.interpolate import PchipInterpolator as S
    P=np.array(P,float); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; return S(s,P)(np.linspace(0,s[-1],n))
HIP=[(.135,.05,.135),(.045,.05,.13),(-.035,.048,.13)]
def mesh(h,sides,segs):
    V,N,F=surf(h); part=np.zeros(len(V)); al=np.zeros(len(V)); Vs=[V];Ns=[N];Fs=[F];Ps=[part];As=[al]; off=len(V)
    knee=[(.245,.165,.25),(.055,.215,.255),(-.14,.18,.265)]; ank=[(.345,.27,.055),(.06,.345,.055),(-.315,.30,.055)]; toe=[(.415,.315,.004),(.05,.415,.004),(-.42,.355,.004)]
    def add(v,n,f,p):
        nonlocal off
        Vs.append(v);Ns.append(n);Fs.append(f+off);Ps.append(np.full(len(v),p));As.append((np.zeros(len(v)) if p==9 else np.repeat(np.linspace(0,1,len(v)//sides),sides))); off+=len(v)
    if h<.01:      # fine hairs, only on the close-up ant
        g=np.random.default_rng(2); ix=g.choice(len(V),620,replace=False); lean=np.array([-.55,0,0])
        for j in ix:
            if V[j,2]<.11 or V[j,0]>.40: continue
            d=N[j]+lean*g.uniform(.4,1.2)+g.normal(0,.12,3); d/=np.linalg.norm(d); ln=g.uniform(.018,.042)
            v_,n_,f_=tube([V[j]-N[j]*.002,V[j]+d*ln*.55,V[j]+(d+lean*.35)*ln],[.0011,.0008,.0002],3); add(v_,n_,f_,9)
    for i in range(3):
        for s,sg in((0,1),(1,-1)):
            m=np.array([1,sg,1]); K=[HIP[i],np.array(HIP[i])*.75+np.array(knee[i])*.25+[0,0,.012],knee[i],np.array(knee[i])*.5+np.array(ank[i])*.5+[0,.006,.006],ank[i],toe[i]]
            c=spline(np.array(K)*m,segs); r=np.interp(np.linspace(0,1,segs),[0,.12,.32,.42,.5,.75,.8,1],[.013,.0165,.012,.0085,.0105,.0065,.005,.0035]); add(*tube(c,r,sides),1+2*i+s)
    for s,sg in((0,1),(1,-1)):
        c=spline(np.array([(.355,.04,.215),(.375,.10,.262),(.40,.165,.268),(.47,.175,.20),(.555,.15,.11),(.61,.115,.055)])*[1,sg,1],segs); r=np.interp(np.linspace(0,1,segs),[0,.35,.42,.8,1],[.0068,.0068,.006,.0078,.005]); add(*tube(c,r,sides),7+s)
    return np.concatenate(Vs).astype('f4'),np.concatenate(Ns).astype('f4'),np.concatenate(Fs).astype('i4'),np.concatenate(Ps).astype('f4'),np.concatenate(As).astype('f4')
if __name__=='__main__':
    for n,a in(('hi',(.0065,10,28)),('mid',(.017,6,14)),('lo',(.03,4,8))):
        m=mesh(*a); np.savez(f'ant_{n}.npz',v=m[0],n=m[1],f=m[2],p=m[3],a=m[4]); print(n,len(m[0]),len(m[2]))
