"""Scene 3: the same circle, thinned out and tired. One ant (chosen by us) walks off; every other ant just follows scent."""
from sim import *
import cv2
Z=np.load('march.npz'); P=Z['P'].copy(); F=Z['F'].copy(); S=56; n=560; GAP=1.6; VV=.97; g=np.random.default_rng(3); dt=1/60; sp=3.0
r=np.hypot(P[:,0],P[:,1]); P=P[(r<11)]; c=np.median(P[:,:2],0); print('ring ants',len(P),'centre',c); P0_=P.copy(); F0_=F.copy(); N=0; on=np.ones(N,np.int64); A=[];B=[]; esc=None; path=None
def go(ev,dep6,pre,rec,out=1):
    global P,F,esc
    A=[];B=[]; on=np.ones(N,np.int64); t0=None
    for k in range(int((pre+rec)*60)):
        t=k/60-pre; P0=None
        if t>=0 and esc is None:          # first ant that reaches the lower right heading outwards
            a=np.arctan2(P[:,1],P[:,0]); q=np.abs(np.angle(np.exp(1j*(a+1.15)))); i=int(q.argmin())
            dn=np.hypot(P[:,0]-P[i,0],P[:,1]-P[i,1]); dn[i]=9; bh=(P[:,0]-P[i,0])*np.cos(P[i,2])+(P[:,1]-P[i,1])*np.sin(P[i,2]); lonely=dn.min()>1.0 and (dn[bh<.2].min()>GAP)
            if q[i]<.06 and lonely: esc=i; on[i]=2; P[i,5]=dep6; t0=t; print('leaves at',round(t,2))
        if esc is not None: P0=P[esc].copy()
        P=step(P,F,on,dt,0.,0.,S,sp,.02,2.,4.6,.08,5.,1.1,g,.5)
        if esc is not None:
            h=P0[2]; u=t-t0; tg=-.35+.35*math.sin(u*.55); h+=np.clip(np.angle(np.exp(1j*(tg-h))),-1,1)*1.6*dt; v=sp*VV; P[esc,0]=P0[0]+math.cos(h)*v*dt; P[esc,1]=P0[1]+math.sin(h)*v*dt; P[esc,2]=h; P[esc,3]=P0[3]+v*dt
        F=fade(F,dt,ev if t>-6 else .1,.03)
        if t>=0:
            if k%2==0:A.append(P[:,:4].astype('f4'))
            if k%4==0:B.append(F.astype('f2')[::2,::2])
    return np.array(A),np.array(B),t0

import sys,itertools
def trial(n_,ev,dep,rec,seed,PW=None):
    global P,F,N,esc,g
    g=np.random.default_rng(seed); P=P0_[np.sort(g.permutation(len(P0_))[:n_])].copy(); F=F0_.copy(); N=len(P); esc=None
    A,B,t0=go(ev,dep,10,rec); r=np.hypot(A[...,0],A[...,1]); return A,B,t0,[int((r[int(t*30)]>10).sum()) for t in(4,8,12,16,20,rec-.1)]
if len(sys.argv)<2:
    for a in itertools.product((55,),(.35,.6,.9),(12,40),(24,),(3,5)): print(a,trial(*a)[3],flush=True)
