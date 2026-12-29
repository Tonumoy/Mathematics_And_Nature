"""Ants that only smell. Each ant feels the scent ahead-left, ahead and ahead-right, turns toward the stronger side with
chance (k+R)^n/((k+L)^n+(k+R)^n), keeps a little space from its neighbours, and drops scent as it walks. Scent fades and spreads.
No ant knows where it is going."""
import numpy as np, numba as nb, sys, math
@nb.njit(cache=True)
def bil(F,x,y,ox,oy,s):
    n=F.shape[0]; u=(x-ox)/s*n-.5+n/2; v=(y-oy)/s*n-.5+n/2; i=int(math.floor(u)); j=int(math.floor(v))
    if i<0 or j<0 or i>=n-1 or j>=n-1: return 0.
    a=u-i;b=v-j; return (F[j,i]*(1-a)+F[j,i+1]*a)*(1-b)+(F[j+1,i]*(1-a)+F[j+1,i+1]*a)*b
@nb.njit(cache=True)
def step(P,F,on,dt,ox,oy,s,sp,k,pw,turn,noise,sep,dep,rng,ali):
    N=P.shape[0]; n=F.shape[0]; cell=1.2; G=int(s/cell)+1; head=np.full((G,G),-1,np.int64); nx=np.full(N,-1,np.int64)
    for i in range(N):
        if on[i]==0: continue
        a=int((P[i,0]-ox+s/2)/cell); b=int((P[i,1]-oy+s/2)/cell)
        if 0<=a<G and 0<=b<G: nx[i]=head[b,a]; head[b,a]=i
    Q=P.copy()
    for i in range(N):
        if on[i]!=1: continue
        x,y,h=P[i,0],P[i,1],P[i,2]; d=1.05; A=.55
        l=bil(F,x+d*math.cos(h+A),y+d*math.sin(h+A),ox,oy,s); r=bil(F,x+d*math.cos(h-A),y+d*math.sin(h-A),ox,oy,s); m=bil(F,x+d*math.cos(h),y+d*math.sin(h),ox,oy,s)
        pl=(k+l)**pw/((k+l)**pw+(k+r)**pw); g=(2*pl-1)*turn
        if m>l and m>r: g*=.35
        px=0.;py=0.;ax=0.;ay=0.; block=1.; a=int((x-ox+s/2)/cell); b=int((y-oy+s/2)/cell)
        for bb in range(max(0,b-1),min(G,b+2)):
            for aa in range(max(0,a-1),min(G,a+2)):
                j=head[bb,aa]
                while j>=0:
                    if j!=i:
                        dx=x-P[j,0];dy=y-P[j,1]; ca=math.cos(h);sa=math.sin(h); fw=dx*ca+dy*sa; sd=-dx*sa+dy*ca; q=(fw/1.05)**2+(sd/.58)**2
                        if q<1.: w=(1-q); px+=(-sa)*(1 if sd>0 else -1)*w; py+=ca*(1 if sd>0 else -1)*w
                        if fw<0 and fw>-1.15 and abs(sd)<.3: block=min(block,max(.35,(-fw-.55)/.6))
                        if dx*dx+dy*dy<1.44: ax+=math.cos(P[j,2]);ay+=math.sin(P[j,2])
                    j=nx[j]
        if ax*ax+ay*ay>0: g+=ali*math.sin(math.atan2(ay,ax)-h)
        lat=min(2.2,max(-2.2,(-math.sin(h)*px+math.cos(h)*py)*sep)); h+=(g+lat*.22+noise*rng.normal()/math.sqrt(dt))*dt; v=sp*P[i,4]*block
        Q[i,0]=x+(math.cos(h)*v-math.sin(h)*lat*.6)*dt; Q[i,1]=y+(math.sin(h)*v+math.cos(h)*lat*.6)*dt; mx=Q[i,0]-x; my=Q[i,1]-y; h+=min(1.,6.*dt)*math.sin(math.atan2(my,mx)-h); Q[i,2]=h; Q[i,3]=P[i,3]+v*dt
    for i in range(N):
        if on[i]==0: continue
        u=int((Q[i,0]-ox)/s*n+n/2); w=int((Q[i,1]-oy)/s*n+n/2)
        if 1<=u<n-1 and 1<=w<n-1:
            for a in(-1,0,1):
                for b in(-1,0,1): F[w+b,u+a]+=dep*dt*P[i,5]*(.25 if a==0 and b==0 else (.125 if a==0 or b==0 else .0625))
    return Q
def fade(F,dt,ev,df):
    L=np.roll(F,1,0)+np.roll(F,-1,0)+np.roll(F,1,1)+np.roll(F,-1,1)-4*F; return np.clip(F+df*L-ev*dt*F,0,30.)
