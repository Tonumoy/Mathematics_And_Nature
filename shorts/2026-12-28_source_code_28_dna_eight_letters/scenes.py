import numpy as np,math,time,sys
from bl import *; import mol
RG=lambda s:np.random.default_rng(s)
def fast(s,spp=6): c=s.cycles; c.samples=spp; c.use_adaptive_sampling=False; c.denoising_quality='BALANCED'; c.denoising_prefilter='ACCURATE'; c.diffuse_bounces=2; c.glossy_bounces=2; c.max_bounces=4; c.transmission_bounces=4; s.view_settings.look='AgX - High Contrast'
def rotv(ax,a): return np.array(Matrix.Rotation(a,3,Vector(ax)))
def ico():
    p=(1+5**.5)/2; V=np.array([(0,s1,s2*p) for s1 in(1,-1) for s2 in(1,-1)]+[(s1,s2*p,0) for s1 in(1,-1) for s2 in(1,-1)]+[(s2*p,0,s1) for s1 in(1,-1) for s2 in(1,-1)],float); V/=np.linalg.norm(V[0]); F=[(i,j,k) for i in range(12) for j in range(i) for k in range(j) if all(np.linalg.norm(V[a]-V[b])<1.06 for a,b in((i,j),(j,k),(i,k)))]
    q=Vector(V[0]).rotation_difference(Vector((0,0,1))); return V@np.array(q.to_matrix()).T,F
def capsid(R=46,f=7,stretch=1.18):
    V,F=ico(); P=[];N=[]
    for a,b,c in F:
        n=np.cross(V[b]-V[a],V[c]-V[a]); n/=np.linalg.norm(n); n*=np.sign(n@V[a])
        for i in range(f+1):
            for j in range(f+1-i): P.append((V[a]*i+V[b]*j+V[c]*(f-i-j))/f); N.append(n)
    P=np.array(P);N=np.array(N); _,u=np.unique(np.round(P,3),axis=0,return_index=True); P,N=P[u],N[u]; P=P*R; X=[];r=[];g=[]
    for p,n in zip(P,N):
        t=np.cross(n,(0,0,1.)) if abs(n[2])<.95 else np.cross(n,(1.,0,0)); t/=np.linalg.norm(t); b=np.cross(n,t)
        for k in range(6): a=k*math.pi/3; X.append(p+(t*math.cos(a)+b*math.sin(a))*2.15+n*.4); r.append(1.55); g.append(0)
        X.append(p+n*1.3); r.append(1.35); g.append(1)
    X=np.array(X); X[:,2]*=stretch; return X,np.array(r),np.array(g)
def phage(open_dir=(1,-.55,.12),open_ang=.80):
    """returns list of (xyz, radius, colour) parts, head centre at origin, tail along -z"""
    X,r,g=capsid(); d=np.array(open_dir,float); d/=np.linalg.norm(d); u=X/np.linalg.norm(X,axis=1)[:,None]; nz=.07*np.sin(X[:,0]*.5)+.07*np.cos(X[:,2]*.41+X[:,1]*.3); k=np.arccos(np.clip(u@d,-1,1))>open_ang+nz; pr=RG(2).normal(0,.03,(len(X),1)); C=np.where(g[:,None]>0,[[.50,.62,.74]],[[.20,.32,.50]])+pr; out=[(X[k],r[k],C[k])]; inn=X*.945; k2=k; out.append((inn[k2],np.full(k2.sum(),2.3),np.tile([.16,.20,.30],(k2.sum(),1))))
    T=[];Tr=[];Tc=[]
    for ring in range(25):
        z=-58-ring*3.9
        for j in range(6):
            a=j*math.pi/3+ring*.30
            for rr,dz,da,s in((8.2,0,0,2.7),(10.2,-1.0,.22,2.1),(6.6,1.2,-.25,2.2)): T.append((rr*math.cos(a+da),rr*math.sin(a+da),z+dz)); Tr.append(s); Tc.append((.55,.60,.70) if rr>9 else (.40,.46,.60))
    for j in range(26): a=j*2*math.pi/26; T.append((12.*math.cos(a),12.*math.sin(a),-54.5)); Tr.append(2.0); Tc.append((.62,.66,.74))
    for rr,n,zz,s in((6,10,-157,3.),(11,16,-159,3.),(16,22,-161,2.8),(20,26,-162.5,2.3)):
        for j in range(n): a=j*2*math.pi/n; q=rr*(1+.10*math.cos(6*a)); T.append((q*math.cos(a),q*math.sin(a),zz)); Tr.append(s); Tc.append((.50,.52,.62))
    out.append((np.array(T),np.array(Tr),np.array(Tc))); L=[]
    for j in range(6):
        a=j*math.pi/3+.26; e=np.array((math.cos(a),math.sin(a),0)); p0=e*18+(0,0,-160); kn=e*74+(0,0,-104); ft=e*118+(0,0,-184)
        for A,B,n in((p0,kn,52),(kn,ft,66)):
            for q in range(n): v=q/n; w=1.35+.35*math.sin(q*1.9); L.append((*(A*(1-v)+B*v+e*0),w))
        L.append((*kn,2.6)); L.append((*ft,2.4))
    L=np.array(L); out.append((L[:,:3],L[:,3],np.tile([.58,.62,.72],(len(L),1)))); return out
def spool(n=5200,seed=1):
    """DNA packed inside the head: one long thread wound in layers"""
    P=[]; 
    for lay,R in enumerate((38.,33.5,29.,24.5,20.)):
        m=int(1500*R/38); th=np.linspace(0,2*math.pi*R*2/4.6,m); z=np.linspace(-1,1,m)*(1 if lay%2 else -1); c=np.sqrt(np.maximum(1-z**2*.93,.02)); P.append(np.c_[R*c*np.cos(th),R*c*np.sin(th),R*z*1.12])
    return P
def phage_scene(spp=6,wh=(608,1080)):
    s=reset(*wh); fast(s,spp); g=RG(5); m=mat('p',rough=.42,attr='col',coat=.15,sheen=.2); H=np.array([0,0,185.])
    for i,(X,r,c) in enumerate(phage()): cloud('ph%d'%i,X+H,r,m,np.clip(c,0,1))
    md=mat('dna',(.72,.66,.52),rough=.35,coat=.3); mr=mat('red',(.85,.010,.005),rough=.35,emit=(1.,.012,.004),ek=.75); L=spool(); curve('sp',[(p+H,1.) for p in L],1.18,md,1); d=np.array((1,-.55,.12)); d/=np.linalg.norm(d); p=L[0]; k=int(np.argmax(p@d)); curve('spr',[(p[k-13:k+14]*1.004+H,1.)],1.45,mr,3)
    l=bpy.data.lights.new('r','POINT'); l.energy=1.6e4; l.color=(1,.08,.03); l.shadow_soft_size=4; o=link(bpy.data.objects.new('r',l)); o.location=tuple(p[k]*1.12+H)
    n=230; xs,ys=np.meshgrid(np.arange(-n,n),np.arange(-n,n)); x=(xs+.5*(ys%2)).ravel()*3.6; y=ys.ravel()*3.12; q=np.hypot(x-40,y+20)<620; x,y=x[q],y[q]; h=lambda x,y:-(x*x*.00045+y*y*.0002)+7*np.sin(x*.031+1)*np.cos(y*.027)+4*np.sin(x*.07+y*.05); z=h(x,y)+g.normal(0,.7,len(x)); r=g.uniform(1.7,2.5,len(x)); c=np.array([[.21,.085,.045]])*g.uniform(.7,1.35,(len(x),1)); cloud('mem',np.c_[x,y,z],r,mat('mem',rough=.5,attr='col',coat=.2),c)
    B=[];BR=[];BC=[]                                                  # proteins standing in the skin of the bacterium
    for _ in range(330):
        a,b=g.uniform(-420,420,2); R=g.uniform(4,9); e=g.normal(0,1,(26,3)); e/=np.linalg.norm(e,axis=1)[:,None]; B.append(np.array([a,b,h(a,b)+R*.4])+e*R*g.uniform(.6,1,(26,1))*[1,1,.8]); BR.append(g.uniform(2.,3.3,26)); BC.append(np.tile(np.array([.42,.18,.06])*g.uniform(.7,1.3),(26,1)))
    cloud('prot',np.concatenate(B),np.concatenate(BR),bpy.data.materials['mem'],np.concatenate(BC))
    F=g.uniform([-420,-60,40],[380,620,520],(120,3)); cloud('fl',F,g.uniform(.8,3.2,120),mat('fl',(.5,.6,.75),rough=.6))
    world((.012,.022,.040),1.); area((260,-260,460),(0,0,150),190,2.7e6,(1,.90,.74)); area((-320,200,260),(0,0,160),180,3.6e6,(.30,.58,1.)); area((60,330,120),(0,0,130),150,1.7e6,(.35,.75,1.))
    return s
if __name__=='__main__':
    t=time.time(); s=phage_scene(); c=cam((235,-265,250),(0,0,150),50,None); d=np.linalg.norm(np.array((235,-265,250))-np.array((25,-14,190))); c.data.dof.use_dof=True; c.data.dof.focus_distance=d; c.data.dof.aperture_fstop=.0024; shoot('phage.png'); t2=time.time(); shoot('phage.png'); print('TIME',t2-t,time.time()-t2)
