"""Real atoms. DNA: base pairs cut from crystal structure 1D66, repeated along the average helix of that same crystal. Ribosome: 1JJ2."""
import numpy as np,math
RAD=dict(C=1.70,N=1.55,O=1.52,P=1.80,S=1.8,MG=1.0,ZN=1.2,K=1.4,NA=1.2,CL=1.7,CD=1.4,SR=1.4)
def rd(f):
    A=[]
    for l in open(f):
        if l.startswith(('ATOM','HETATM')):
            e=l[76:78].strip() or l[12:16].strip()[0]; A.append((l[12:16].strip().replace('*',"'"),l[17:20].strip(),l[21],int(l[22:26]),float(l[30:38]),float(l[38:46]),float(l[46:54]),e))
        if l.startswith('ENDMDL'): break
    return A
A=rd('pdb/1d66.pdb'); RES={}
for a in A:
    if a[2] in 'DE' and a[1]!='HOH': RES.setdefault((a[2],a[3]),{})[a[0]]=(np.array(a[4:7]),a[7])
BB=("P","OP1","OP2","O1P","O2P","O5'","C5'","C4'","O4'","C3'","O3'","C2'","C1'")
def frame(i):
    a,b=RES[('D',i)],RES[('E',39-i)]; p,q=a["C1'"][0],b["C1'"][0]; B=np.array([v[0] for r in(a,b) for k,v in r.items() if k not in BB]); c=B.mean(0); n=np.linalg.svd(B-c)[2][2]; y=(p-q)/np.linalg.norm(p-q); d=RES[('D',i+1)]["C1'"][0]+RES[('E',38-i)]["C1'"][0]-p-q if ('D',i+1) in RES else p+q-RES[('D',i-1)]["C1'"][0]-RES[('E',40-i)]["C1'"][0]
    n=n if n@d>0 else -n; n=n-y*(n@y); n/=np.linalg.norm(n); x=np.cross(y,n); return np.stack([x,y,n],1),(p+q)/2
S=[]
for i in range(4,16):
    R1,o1=frame(i); R2,o2=frame(i+1); S.append((R1.T@R2,R1.T@(o2-o1)))
U,_,V=np.linalg.svd(sum(s[0] for s in S)); RM=U@V; TM=sum(s[1] for s in S)/len(S)
ang=math.acos((np.trace(RM)-1)/2); ax=np.array([RM[2,1]-RM[1,2],RM[0,2]-RM[2,0],RM[1,0]-RM[0,1]]); ax/=np.linalg.norm(ax); rise=TM@ax; tp=TM-ax*rise; cen=np.linalg.lstsq(np.eye(3)-RM,tp,rcond=None)[0]; cen-=ax*(cen@ax)      # screw axis in the frame of a base pair
if __name__=='__main__': print('twist',math.degrees(ang),'rise',rise,'axis offset',np.linalg.norm(cen))
W=np.stack([np.cross(ax,[1,0,0])/np.linalg.norm(np.cross(ax,[1,0,0])),np.zeros(3),ax],1); W[:,1]=np.cross(ax,W[:,0])
TPL={}
for t,i in dict(C=9,A=8,G=11,T=12).items():
    R,o=frame(i); L=[]
    for r,s in((RES[('D',i)],0),(RES[('E',39-i)],1)):
        for k,(p,e) in r.items(): L.append((*(W.T@((R.T@(p-o))-cen)),s,1 if k in BB else 0,e))
    TPL[t]=(np.array([l[:5] for l in L]),np.array([RAD.get(l[5],1.6) for l in L]),[l[5] for l in L])
TW,RISE=ang,rise
def dna(seq,twist=TW,rise=RISE,start=0,z=None,th=None):
    """atoms of a double strand along z. returns xyz, radius, strand(0/1), backbone(0/1), base index"""
    X=[];Rr=[];I=[]
    for k,c in enumerate(seq):
        a=(k+start)*twist if th is None else th[k]; zz=(k+start)*rise if z is None else z[k]; P,r,_=TPL[c]; ca,sa=math.cos(a),math.sin(a); q=P[:,:3]@np.array([[ca,sa,0],[-sa,ca,0],[0,0,1]]); q[:,2]+=zz; X.append(np.c_[q,P[:,3:5]]); Rr.append(r); I.append(np.full(len(r),k))
    X=np.concatenate(X); return X[:,:3],np.concatenate(Rr),X[:,3],X[:,4],np.concatenate(I)
_R=None
def ribo():
    global _R
    if _R is None: _R=[a for a in rd('pdb/1jj2.pdb') if a[1] not in('HOH','MG','NA','CL','CD','K','SR')]
    return _R
def chain(c,lo=-1e9,hi=1e9): L=[a for a in ribo() if a[2] in c and lo<=a[3]<=hi]; return np.array([a[4:7] for a in L]),np.array([RAD.get(a[7],1.6) for a in L]),np.array([a[3] for a in L]),[a[0] for a in L]
