"""Real Delhi roads (OpenStreetMap via OpenFreeMap, 27 Dec 2026 tiles) -> street graph -> grown by the leaf rule.
The streets are real. The ORDER is our rule: a place calls, the nearest road already there reaches it along the real street."""
import numpy as np,cv2,glob,heapq,pickle
from skimage.morphology import skeletonize
from scipy.spatial import cKDTree
R='/tmp/claude-tool-results/34e8ddff-5420-5ce1-a3c4-075ae67c25d9/mcp-claude-in-chrome-blob-'
N=[('664167-1mzavm',0,0),('664167-c4yilq',1,0),('664168-3z6ql1',0,1),('664168-3xutig',1,1),('664169-atr3qy',0,2),('679721-gxnxl9',1,2),('679721-017mdp',0,3),('679721-ec4okf',1,3),('679722-jip8sm',0,4),('679722-jfuhfg',1,4)]
rd=lambda k:cv2.imread(glob.glob(R+'1798528'+k+'*')[0],0)
A=np.zeros((3500,3060),'u1')
for k,i,j in N: A[j*700:j*700+700,i*1530:i*1530+1518]=rd(k)[:700,:1518]
L=rd('737966-j18c98')
for j in range(5): A[j*700:j*700+700,1515:1533]=L[:700,j*80+15:j*80+33]
wat=cv2.resize(L[:700,500:1112],(3060,3500),interpolation=cv2.INTER_CUBIC); wat[1960:1990,1300:1360]=np.where(wat[1960:1990,1300:1360]>0,0,0)
A=A[:,:3044]; B=A>120; cv2.imwrite('delhi_roads.png',A); DT=cv2.distanceTransform(B.astype('u1'),cv2.DIST_L2,5); K=skeletonize(B); H,W=K.shape
k8=np.ones((3,3)); k8[1,1]=0; nb=cv2.filter2D(K.astype('u1'),-1,k8,borderType=cv2.BORDER_CONSTANT)*K; ys,xs=np.nonzero(K); idx=-np.ones(K.shape,int); idx[ys,xs]=np.arange(len(ys)); PX=np.c_[xs,ys].astype(float); n=len(xs); print('skeleton px',n)
# pixel graph; every pixel is a node
adj=[[] for _ in range(n)]
for dx,dy in((1,0),(0,1),(1,1),(-1,1)):
    y2,x2=ys+dy,xs+dx; ok=(y2<H)&(x2<W)&(x2>=0); a=np.nonzero(ok)[0]; b=idx[y2[a],x2[a]]; g=b>=0; a,b=a[g],b[g]
    if dx and dy: s=(idx[ys[a],xs[a]+dx]>=0)|(idx[ys[a]+dy,xs[a]]>=0); a,b=a[~s],b[~s]
    l=1.4142 if dx and dy else 1.
    for i,j in zip(a.tolist(),b.tolist()): adj[i].append((j,l)); adj[j].append((i,l))
deg=np.array([len(q) for q in adj]); wd=DT[ys,xs]
# keep the piece connected to the centre
c0=np.array([1530+(5853.109-5853.05)*588.4,1750+(3415.571-3415.62)*588.4]); T=cKDTree(PX); st=int(T.query(c0)[1]); seen=np.zeros(n,bool); seen[st]=1; q=[st]
while q:
    i=q.pop()
    for j,_ in adj[i]:
        if not seen[j]: seen[j]=1; q.append(j)
print('connected',seen.mean(),'centre',c0,PX[st])
# class from the width of the street on the map, smoothed along it
cl=wd.copy()
for _ in range(12):
    s=np.zeros(n); 
    s=np.array([(cl[i]*2+sum(cl[j] for j,_ in adj[i]))/(2+deg[i]) for i in range(n)]); cl=s
big=np.where(cl>2.9,3,np.where(cl>1.75,2,1)); print('classes',np.bincount(big))
pickle.dump(dict(PX=PX,adj=adj,seen=seen,big=big,st=st,wat=wat,deg=deg),open('delhi_graph.pkl','wb'))
