import os,sys;os.environ['SN']='421'
import numpy as np,snow,pickle
K={'facet':(2.0,.08,.0025,.003,.07,.00005,0),'fern':(1.4,.1,.005,.001,.08,.00005,0),'stel':(1.3,.08,.025,.003,.07,.00005,0),'sect':(1.3,.02,.01,.05,.015,.0001,0),'mixA':(1.09,.02,.05,.01,.04,.00005,0),'mixB':(1.9,.1,.004,.001,.07,.00005,0),'b26':(2.4,.006,.005,.05,.015,.0001,0),'w':(1.75,.2,.026,.0001,.0005,.0001,0)}
k0,k1=int(sys.argv[1]),int(sys.argv[2])
for s in range(k0,k1,2):
    r=np.random.default_rng(100+s);rho=float(r.uniform(.46,.66));t=0;ph=[]
    names=['facet','b26','facet','mixB'] if s%3 else ['w','sect','facet','b26'];last=None
    n=names[int(r.integers(4))];ph.append((0,K[n]));tag=[n];t=int(r.uniform(700,3200))
    for _ in range(6):
        n=[x for x in K if x!=last][int(r.integers(len(K)-1))];last=n;ph.append((t,K[n]));tag.append(n);t+=int(r.uniform(500,2600))
    a,c,at,S,St,T,R=snow.grow(rho,ph,steps=22000,Rmax=188)
    pickle.dump(dict(c=c,at=at,T=T,R=R,rho=rho,ph=ph,tag=tag,N=snow.N),open(f'fl_{s:02d}.pkl','wb'));print(s,T,R,tag,flush=True)
