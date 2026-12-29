"""Snow crystal growth: Gravner & Griffeath 2008 lattice model (diffusing vapour, freezing, attachment, melting), hex lattice in axial coords."""
import numpy as np,sys,pickle
from numba import njit
import os
N=int(os.environ.get("SN","641"));C=N//2
@njit(cache=True)
def run(steps,rho0,P,times,seed,every,nsnap,Rmax,noise):
    np.random.seed(seed)
    a=np.zeros((N,N),np.uint8);b=np.zeros((N,N),np.float32);c=np.zeros((N,N),np.float32);d=np.full((N,N),rho0,np.float32);d2=d.copy()
    at=np.full((N,N),-1,np.int32)
    dx=np.array([1,-1,0,0,1,-1]);dy=np.array([0,0,1,-1,-1,1])
    for i in range(-2,3):
        for j in range(-2,3):
            if abs(i+j)<=2: a[C+i,C+j]=1;c[C+i,C+j]=1.;d[C+i,C+j]=0;at[C+i,C+j]=0
    R=4;S=np.zeros((nsnap,N,N),np.float32);St=np.zeros(nsnap,np.int32);k=0;L=C-3
    for t in range(steps):
        q=0
        while q<len(times)-1 and t>=times[q+1]:q+=1
        be,al,th,ka,mu,ga,sg=P[q]
        W=min(L,R*2+60) if R*2+60<L else L
        for i in range(C-W,C+W+1):
            for j in range(C-W,C+W+1):
                if abs(i-C+j-C)>W or a[i,j]:continue
                s=d[i,j]
                for m in range(6):
                    x=i+dx[m];y=j+dy[m];s+=d[i,j] if a[x,y] else d[x,y]
                d2[i,j]=s/7
        for i in range(C-W,C+W+1):
            for j in range(C-W,C+W+1):
                if abs(i-C+j-C)>W or a[i,j]:continue
                d[i,j]=d2[i,j]
                if W==L and max(abs(i-C),abs(j-C),abs(i-C+j-C))>=L-1:d[i,j]=rho0
        r2=min(R+3,L-2)
        new=[(0,0)];new.pop()
        for i in range(C-r2,C+r2+1):
            for j in range(C-r2,C+r2+1):
                if a[i,j] or abs(i-C+j-C)>r2:continue
                n=0;sd=d[i,j]
                for m in range(6):
                    x=i+dx[m];y=j+dy[m]
                    if a[x,y]:n+=1
                    else:sd+=d[x,y]
                if n==0:continue
                b[i,j]+=(1-ka)*d[i,j];c[i,j]+=ka*d[i,j];d[i,j]=0
                ok=False
                if n<=2:ok=b[i,j]>=be
                elif n==3:ok=b[i,j]>=1 or (sd<th and b[i,j]>=al)
                else:ok=True
                if ok:new.append((i,j))
                else:
                    d[i,j]+=mu*b[i,j]+ga*c[i,j];b[i,j]*=1-mu;c[i,j]*=1-ga
        for i,j in new:
            a[i,j]=1;c[i,j]+=b[i,j];b[i,j]=0;at[i,j]=t
            h=max(abs(i-C),abs(j-C),abs(i-C+j-C))
            if h>R:R=h
        if sg!=0:
            for i in range(C-W,C+W+1):
                for j in range(C-W,C+W+1):
                    if not a[i,j]:d[i,j]*=(1+sg)
        if t%every==0 and k<nsnap:
            for i in range(N):
                for j in range(N):S[k,i,j]=c[i,j] if a[i,j] else 0
            St[k]=R;k+=1
        if R>=Rmax:break
    return a,c,at,S[:k],St[:k],t,R
def grow(rho,phases,seed=1,steps=60000,Rmax=280,every=10**9,nsnap=1):
    P=np.array([p[1] for p in phases],np.float32);T=np.array([p[0] for p in phases],np.int64)
    return run(steps,rho,P,T,seed,every,nsnap,Rmax,0.)
def toimg(c,S=700,rot=30,Rv=290,cx=None):
    """axial -> cartesian image"""
    import cv2
    y,x=np.mgrid[0:S,0:S].astype('f4');x=(x-S/2+.5)*2*Rv/S;y=(y-S/2+.5)*2*Rv/S;r=np.radians(rot);X=x*np.cos(r)-y*np.sin(r);Y=x*np.sin(r)+y*np.cos(r)
    j=Y/np.sqrt(.75);i=X-j/2
    return cv2.remap(c.astype('f4'),(j+C).astype('f4'),(i+C).astype('f4'),cv2.INTER_LINEAR)
if __name__=='__main__':
    import cv2,time
    V=[('dend',.58,[(0,(2.0,.08,.0025,.003,.07,.00005,0))]),('fern',.5,[(0,(1.4,.1,.005,.001,.08,.00005,0))]),('stel',.5,[(0,(1.3,.08,.025,.003,.07,.00005,0))]),('sect',.4,[(0,(1.3,.02,.01,.05,.015,.0001,0))]),
       ('plate',.36,[(0,(1.09,.01,.0745,.0001,.14,.00001,0))]),('mix',.45,[(0,(1.09,.02,.05,.01,.04,.00005,0)),(3500,(1.9,.1,.004,.001,.07,.00005,0)),(8000,(1.2,.03,.02,.02,.03,.00005,0))]),('b26',.8,[(0,(2.6,.006,.005,.05,.015,.0001,0))]),('w',.65,[(0,(1.75,.2,.026,.0001,.0005,.0001,0))])]
    T=[]
    for n,r,p in V:
        t0=time.time();a,c,at,S,St,t,R=grow(r,p,steps=30000);print(n,t,R,round(time.time()-t0,1),c.max(),flush=True)
        im=toimg(c,480);T.append(np.clip(im/np.percentile(c[a>0],98)*230,0,255))
    cv2.imwrite('v.jpg',np.vstack([np.hstack(T[:4]),np.hstack(T[4:])]))
