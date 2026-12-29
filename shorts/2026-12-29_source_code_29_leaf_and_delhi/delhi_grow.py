"""Grow the real Delhi streets by the rule. Units: map pixels (7.3 m). Output: birth step of every street pixel."""
import numpy as np,cv2,heapq,pickle
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra,connected_components
from scipy.spatial import cKDTree
G=pickle.load(open('delhi_graph.pkl','rb')); PX,adj,big,st,seen,deg=[G[k] for k in('PX','adj','big','st','seen','deg')]; n=len(PX)
def clean(big,c,mn):                                  # a main road is long; short thick bits are only crowded lanes
    m=big>=c; r=[(i,j) for i in np.flatnonzero(m) for j,_ in adj[i] if m[j]]; r=np.array(r); C=connected_components(coo_matrix((np.ones(len(r)),(r[:,0],r[:,1])),(n,n)))[1]; ct=np.bincount(C); big[m&(ct[C]<mn)]=c-1
def smooth(big,it):
    x=big.astype(float); I=np.repeat(np.arange(n),deg); J=np.array([j for q in adj for j,_ in q]); M=coo_matrix((np.ones(len(I)),(I,J)),(n,n)).tocsr()
    for _ in range(it): x=(x+M@x)/(1+deg)
    return x
x=smooth(big,45); big=np.where(x>2.55,3,np.where(x>1.62,2,1)); clean(big,3,320); clean(big,2,170)
x=smooth(big,25); big=np.where(x>2.5,3,np.where(x>1.5,2,1)); print('class',np.bincount(big))
# squeeze pixels into streets between junctions
node=np.flatnonzero((deg!=2)&seen); isn=np.zeros(n,bool); isn[node]=1; isn[st]=1; node=np.flatnonzero(isn); E=[]; done=set()
for a in node.tolist():
    for j,l in adj[a]:
        p=[a,j]; L=[0.,l]; pr,c=a,j
        while not isn[c]:
            nx=[(k,q) for k,q in adj[c] if k!=pr]
            if not nx: break
            pr,(c,q)=c,nx[0]; p.append(c); L.append(L[-1]+q)
        if not isn[c]: continue
        key=(min(a,c),max(a,c),min(p[1],p[-2]),len(p))
        if key in done: continue
        done.add(key); E.append((a,c,np.array(p),np.array(L)))
print('streets',len(E)); slow=np.array([0,2.0,1.25,1.0]); ew=np.array([L[-1]*slow[big[p]].mean() for a,c,p,L in E]); EA=[[] for _ in range(n)]
for e,(a,c,p,L) in enumerate(E): EA[a].append((c,e)); EA[c].append((a,e))
A=coo_matrix((np.r_[ew,ew],([a for a,*_ in E]+[c for _,c,*_ in E],[c for _,c,*_ in E]+[a for a,*_ in E])),(n,n)).tocsr(); far=dijkstra(A,indices=st)
Rm=1790.; inn=far[node]<Rm; nd=node[inn]; print('inside the clock',inn.mean(), PX[nd].min(0),PX[nd].max(0))
rg=np.random.default_rng(4); dots=[]; taken=np.zeros((0,2)); LV=[(190,0),(95,34),(48,72),(26,112)]
for lv,(sp,lag) in enumerate(LV):
    cand=nd[(big[nd]>=(2,2,1,1)[lv])]; cand=rg.permutation(cand); g={}; 
    def ok(q):
        k=(int(q[0]//sp),int(q[1]//sp)); 
        return all(np.hypot(*(q-z))>sp for i in(-1,0,1) for j in(-1,0,1) for z in g.get((k[0]+i,k[1]+j),()))
    for z in taken: g.setdefault((int(z[0]//sp),int(z[1]//sp)),[]).append(z)
    new=[]
    for c in cand:
        if ok(PX[c]): z=PX[c]; g.setdefault((int(z[0]//sp),int(z[1]//sp)),[]).append(z); new.append(z); dots.append((205*(far[c]/Rm)**.8+lag*min(1,far[c]/500)+rg.exponential(5)-9,c))
    taken=np.r_[taken,np.array(new).reshape(-1,2)]
dots.sort(); print('places',len(dots)); V=11.; nb=np.full(n,np.inf); nb[st]=0; eb=[None]*len(E); S=[]
for t0,c in dots:                                      # nearest road that is already there (by travel time) answers
    if nb[c]<np.inf: continue
    D={c:0.}; pv={}; h=[(0.,c)]; hit=-1; fin=set()
    while h:
        d,i=heapq.heappop(h)
        if i in fin: continue
        fin.add(i)
        if nb[i]<np.inf: hit=i; break
        for j,e in EA[i]:
            q=d+ew[e]
            if q<D.get(j,1e18): D[j]=q; pv[j]=(i,e); heapq.heappush(h,(q,j))
    t=max(t0,nb[hit])+1.; i=hit; sp=V*(1+D[hit]/170)
    while i!=c:
        k,e=pv[i]; a,b,p,L=E[e]; l=L if a==i else L[-1]-L; eb[e]=t+l/sp; t=t+L[-1]/sp; nb[k]=min(nb[k],t); i=k
    S.append((*PX[c],t0,t,*PX[hit]))
for _ in range(60):                                    # what is left: lanes between two roads, reached from the ends
    left=[e for e in range(len(E)) if eb[e] is None and min(nb[E[e][0]],nb[E[e][1]])<np.inf and far[E[e][0]]<Rm and far[E[e][1]]<Rm]
    if not left: break
    for e in left:
        a,b,p,L=E[e]; w=rg.exponential(9)+3; x=np.minimum(nb[a]+L/V,nb[b]+(L[-1]-L)/V)+w; eb[e]=x; nb[a]=min(nb[a],x[0]); nb[b]=min(nb[b],x[-1])
B=np.full(n,np.inf)
for e,(a,b,p,L) in enumerate(E):
    if eb[e] is not None: B[p]=np.minimum(B[p],eb[e])
f=B<np.inf; NS=np.quantile(B[f],.9995); print('steps',NS,'pixels',f.sum(),'km',f.sum()*1.12*7.3/1000); pl=np.array([sum(l for _,l in q)/2 for q in adj]); print('km true',pl[f].sum()*7.3/1000); G['wat'][1715:1920,1310:1445]=0; nn,lb,sta,_=cv2.connectedComponentsWithStats((G['wat']>90).astype('u1')); kp=np.isin(lb,[i for i in range(1,nn) if sta[i,4]>4500]); G['wat'][cv2.dilate(kp.astype('u1'),np.ones((7,7)))==0]=0; k=np.argsort(B[f]); np.savez_compressed('delhi_film.npz',x=PX[f][k].astype('i2'),b=B[f][k].astype('f4'),c=big[f][k].astype('u1'),S=np.array(S),NS=NS,wat=G['wat'],home=PX[st],km=pl[f][k]*7.3/1000)
