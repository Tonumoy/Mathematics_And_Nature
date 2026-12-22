"""Real growth simulation: rod bacteria grow, split in two, and push each other apart (agent model, numba)."""
import numpy as np, numba as nb
@nb.njit(cache=True)
def relax(x,y,th,L,n,it,cs,gn):
    # capsules radius .5, segment length L; 3-circle approx pushes + torque
    for _ in range(it):
        head=-np.ones(gn*gn,nb.int64); nxt=-np.ones(n,nb.int64)
        for i in range(n):
            c=int(x[i]/cs+gn/2)*gn+int(y[i]/cs+gn/2); nxt[i]=head[c]; head[c]=i
        dx=np.zeros(n);dy=np.zeros(n);dt=np.zeros(n)
        for i in range(n):
            ci=int(x[i]/cs+gn/2);cj=int(y[i]/cs+gn/2)
            for a in range(ci-1,ci+2):
                for b in range(cj-1,cj+2):
                    if a<0 or b<0 or a>=gn or b>=gn: continue
                    j=head[a*gn+b]
                    while j>=0:
                        if j>i:
                            for u in (-.5,-.17,.17,.5):
                                px=x[i]+np.cos(th[i])*L[i]*u; py=y[i]+np.sin(th[i])*L[i]*u
                                # closest point on j
                                cx=np.cos(th[j]);cy=np.sin(th[j])
                                s=(px-x[j])*cx+(py-y[j])*cy; h=L[j]/2; s=max(-h,min(h,s))
                                qx=x[j]+cx*s;qy=y[j]+cy*s; ex=px-qx;ey=py-qy; d=np.sqrt(ex*ex+ey*ey)+1e-9
                                if d<1.0:
                                    f=(1.0-d)*.22; ex/=d;ey/=d
                                    dx[i]+=ex*f;dy[i]+=ey*f;dx[j]-=ex*f;dy[j]-=ey*f
                                    rx=np.cos(th[i])*L[i]*u;ry=np.sin(th[i])*L[i]*u
                                    dt[i]+=(rx*ey-ry*ex)*f/(.3+L[i]**2/6)
                                    dt[j]-=(cx*s*ey-cy*s*ex)*f/(.3+L[j]**2/6)
                        j=nxt[j]
        for i in range(n):
            x[i]+=max(-.3,min(.3,dx[i]));y[i]+=max(-.3,min(.3,dy[i]));th[i]+=max(-.2,min(.2,dt[i]))
def run(gens=12,fpg=16,seed=3):
    r=np.random.default_rng(seed);N=2**(gens+1)
    x=np.zeros(N);y=np.zeros(N);th=np.zeros(N);L=np.ones(N)*1.3;g=np.ones(N);idn=np.zeros(N,int)
    th[0]=.6;n=1;out=[];sp=2.6
    for f in range(gens*fpg):
        L[:n]+=1.75/fpg*g[:n]*(1.0)
        for i in range(n):
            if L[i]>=3.1:
                l=L[i];c,s=np.cos(th[i]),np.sin(th[i]);nl=(l-1)/2
                if n<N:
                    x[n]=x[i]+c*(nl/2+.5);y[n]=y[i]+s*(nl/2+.5);x[i]-=c*(nl/2+.5);y[i]-=s*(nl/2+.5)
                    th[n]=th[i]+r.normal(0,.09);th[i]+=r.normal(0,.09);L[n]=L[i]=nl
                    g[n]=r.uniform(.88,1.14);g[i]=r.uniform(.88,1.14);idn[n]=n;n+=1
        gn=int(max(12,2.6*np.sqrt(n)*2.2/4.2));relax(x,y,th,L,n,10 if n<1500 else 14,4.2,gn)
        out.append(np.stack([x[:n],y[:n],th[:n],L[:n]]).astype('f4').copy())
    return out
if __name__=='__main__':
    import time,pickle;t=time.time();o=run();print(time.time()-t,[a.shape[1] for a in o][::16],o[-1].shape,np.abs(o[-1][:2]).max())
    pickle.dump(o,open('colony.pkl','wb'))
