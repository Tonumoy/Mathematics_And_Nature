from sim import *
import time
def run(N=600,r0=2.,r1=10.5,warm=30,rec=30,S=44,seed=4):
    rng=np.random.default_rng(seed); n=440; r=np.sqrt(rng.uniform(r0**2,r1**2,N)); r=r0+(r1-r0)*((r-r0)/(r1-r0))**1.15; t=rng.uniform(0,2*np.pi,N)
    P=np.stack([r*np.cos(t),r*np.sin(t),t+np.pi/2+rng.normal(0,.15,N),rng.uniform(0,9,N),rng.uniform(.88,1.12,N),np.ones(N)],1); on=np.ones(N,np.int64)
    yy,xx=np.mgrid[0:n,0:n]; R=np.hypot(xx-n/2,yy-n/2)*S/n; F=.9*np.exp(-((R-8)/5.)**2); dt=1/60; A=[];B=[]; g=np.random.default_rng(seed)
    for k in range(int((warm+rec)*60)):
        P=step(P,F,on,dt,0.,0.,S,3.0,.02,2.,3.5,.10,6.,.9,g,.8); F=fade(F,dt,.10,.045)
        if k>=warm*60:
            if k%2==0: A.append(P[:,:4].astype('f4'))
            if k%4==0: B.append((F/1.6).clip(0,1).astype("f2")[::2,::2])
    return np.array(A),np.array(B)
t=time.time(); A,B=run(); np.savez('mill.npz',A=A,B=B); print(time.time()-t,A.shape,B.shape)
r=np.hypot(A[...,0],A[...,1]); print('r pct',np.percentile(r[0],[0,5,50,95,100]),np.percentile(r[-1],[0,5,50,95,100])); th=np.arctan2(A[...,1],A[...,0]); print('order',np.mean(np.sin(A[-1,:,2]-th[-1])),'scent max',B.max(),B.mean())
