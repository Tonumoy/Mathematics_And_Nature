"""glowing dots and lines: everything is a point or a segment from the simulation"""
import numpy as np,math,pickle
from numba import njit
from skimage.measure import find_contours
import cv2
@njit(cache=True,fastmath=True)
def segs(im,P,Q,C,wd):
    H,W,_=im.shape
    for n in range(P.shape[0]):
        x0,y0=P[n,0],P[n,1];x1,y1=Q[n,0],Q[n,1];cr,cg,cb=C[n,0],C[n,1],C[n,2]
        if cr+cg+cb<.8:continue
        if max(x0,x1)<1 or min(x0,x1)>W-2 or max(y0,y1)<1 or min(y0,y1)>H-2:continue
        dx,dy=x1-x0,y1-y0;L=max(abs(dx),abs(dy))
        if L>3000 or L!=L:continue
        m=max(1,int(L+.999));f=L/m;f=max(f,.35)
        for k in range(m):
            x=x0+dx*(k+.5)/m;y=y0+dy*(k+.5)/m
            if abs(dx)>=abs(dy):
                xi=int(x+.5)
                if xi<0 or xi>=W:continue
                a=int(math.floor(y-wd))
                for yy in range(a,a+int(2*wd)+3):
                    w=min(1.,wd*.5+.5-abs(yy-y)+.0)*f
                    if w>0 and 0<=yy<H:im[yy,xi,0]+=cr*w;im[yy,xi,1]+=cg*w;im[yy,xi,2]+=cb*w
            else:
                yi=int(y+.5)
                if yi<0 or yi>=H:continue
                a=int(math.floor(x-wd))
                for xx in range(a,a+int(2*wd)+3):
                    w=min(1.,wd*.5+.5-abs(xx-x))*f
                    if w>0 and 0<=xx<W:im[yi,xx,0]+=cr*w;im[yi,xx,1]+=cg*w;im[yi,xx,2]+=cb*w
@njit(cache=True,fastmath=True)
def dots(im,P,C,rr):
    H,W,_=im.shape
    for n in range(P.shape[0]):
        x,y,r=P[n,0],P[n,1],rr[n]
        if not(-r<x<W+r and -r<y<H+r) or C[n,0]+C[n,1]+C[n,2]<.8:continue
        q=1. if r>=.8 else r/.8;R=max(r,.8)
        for yy in range(max(0,int(y-R-1)),min(H,int(y+R+2))):
            for xx in range(max(0,int(x-R-1)),min(W,int(x+R+2))):
                w=min(1.,R+.5-math.sqrt((xx-x)**2+(yy-y)**2))*q
                if w>0:im[yy,xx,0]+=C[n,0]*w;im[yy,xx,1]+=C[n,1]*w;im[yy,xx,2]+=C[n,2]*w
@njit(cache=True,fastmath=True)
def bil(F,x,y):
    n=F.shape[0];i=int(x);j=int(y)
    if i<0 or j<0 or i>=n-1 or j>=n-1:return 0.
    a=x-i;b=y-j;return (F[j,i]*(1-a)+F[j,i+1]*a)*(1-b)+(F[j+1,i]*(1-a)+F[j+1,i+1]*a)*b
@njit(cache=True,fastmath=True)
def flow(U,M,sx,sy,step,nmax):
    """follow the vapour gradient from each seed until it meets ice; grid px"""
    n=len(sx);X=np.full((n,nmax,2),np.nan);N=np.zeros(n,np.int64)
    for k in range(n):
        x,y=sx[k],sy[k]
        for m in range(nmax):
            X[k,m,0]=x;X[k,m,1]=y;N[k]=m+1
            if bil(M,x,y)>.5:break
            gx=bil(U,x+1,y)-bil(U,x-1,y);gy=bil(U,x,y+1)-bil(U,x,y-1);g=math.sqrt(gx*gx+gy*gy)
            if g<1e-7:break
            x-=gx/g*step;y-=gy/g*step
    return X,N
PC=np.array([(70,190,255),(255,196,84),(110,255,214),(186,140,255),(255,120,130),(90,200,255),(255,214,120)],'f4')
def cart(N,R):
    C=N//2;i,j=np.mgrid[0:N,0:N].astype('f4');X=(i-C)+(j-C)/2;Y=(j-C)*math.sqrt(.75);c,s=math.cos(math.radians(30)),math.sin(math.radians(30))
    return (X*c+Y*s)/R,(-X*s+Y*c)/R
def tocart(a,N,R,res,ext,fill,interp=cv2.INTER_LINEAR):
    C=N//2;y,x=np.mgrid[0:res,0:res].astype('f4');x=(x-(res-1)/2)*2*ext*R/(res-1);y=(y-(res-1)/2)*2*ext*R/(res-1);c,s=math.cos(math.radians(30)),math.sin(math.radians(30));X=x*c-y*s;Y=x*s+y*c;j=Y/math.sqrt(.75);i=X-j/2
    return cv2.remap(a.astype('f4'),j+C,i+C,interp,borderMode=cv2.BORDER_CONSTANT,borderValue=float(fill))
class Net:
    """one flake as geometry: lattice cells (dots), links, and growth rings (lines of equal freezing time)"""
    def __init__(s,f,rings=64,res=1100,cells=True,minlen=10,simp=.35):
        q=pickle.load(open(f,'rb'));s.N,s.R,s.T=q['N'],q['R'],q['T'];s.at=q['at'];s.ph=[p for p,_ in q['ph'] if p<s.T];s.q=[v[0] for p,v in q['ph'] if p<s.T];s.res=res;s.ext=1.1
        c=q['c'].astype('f4');v=np.percentile(c[s.at>=0],97);s.hh=np.clip(c/v,0,1.3)
        at=s.at.astype('f4');at[at<0]=s.T*1.5;s.A=cv2.GaussianBlur(tocart(at,s.N,s.R,res,1.1,s.T*1.5),(0,0),res/1100*.8)
        s.Hm=cv2.GaussianBlur(tocart(s.hh,s.N,s.R,res,1.1,0),(0,0),res/600)
        rad=np.hypot(*cart(s.N,s.R));o=np.argsort(s.at[s.at>=0]);tt=s.at[s.at>=0][o];rr=np.maximum.accumulate(rad[s.at>=0][o])
        lv=[float(tt[min(len(tt)-1,np.searchsorted(rr,x))]) for x in np.linspace(.03,.985,rings)];lv=sorted(set(lv))+[s.T*1.02]
        P,Q,L,O=[],[],[],[]
        for k,l in enumerate(lv):
            for g in find_contours(s.A,l):
                if len(g)<minlen:continue
                if simp:
                    from skimage.measure import approximate_polygon
                    g=approximate_polygon(g,simp)
                P.append(g[:-1,::-1]);Q.append(g[1:,::-1]);L.append(np.full(len(g)-1,l));O.append(np.full(len(g)-1,k==len(lv)-1))
        s.P,s.Q=np.concatenate(P),np.concatenate(Q);s.L=np.concatenate(L).astype('f4');s.O=np.concatenate(O);s.zP,s.zQ=s.z(s.P),s.z(s.Q);s.P,s.Q=s.u(s.P),s.u(s.Q);s.cP=s.col(s.L)
        if cells:
            i,j=np.nonzero(s.at>=0);x,y=cart(s.N,s.R);s.cx=np.stack([x[i,j],y[i,j]],1);s.ct=s.at[i,j].astype('f4');s.ch=s.hh[i,j];s.cc=s.col(s.ct)
            def link(st):
                a,b=[],[]
                m=(i%st==0)&(j%st==0);I,J=i[m],j[m]
                for dx,dy in((1,0),(0,1),(1,-1)):
                    ok=np.ones(len(I),bool)
                    for k in range(1,st+1):
                        x2,y2=np.clip(I+dx*k,0,s.N-1),np.clip(J+dy*k,0,s.N-1);ok&=s.at[x2,y2]>=0
                    a.append(np.stack([I[ok],J[ok]],1));b.append(np.stack([I[ok]+dx*st,J[ok]+dy*st],1))
                a,b=np.concatenate(a),np.concatenate(b);g=lambda e:np.stack([x[e[:,0],e[:,1]],y[e[:,0],e[:,1]]],1);t=np.maximum(s.at[a[:,0],a[:,1]],s.at[b[:,0],b[:,1]]).astype('f4');return g(a),g(b),s.hh[a[:,0],a[:,1]],s.hh[b[:,0],b[:,1]],t,s.col(t),I,J
            s.l1=link(1);s.l4=link(4)
    def u(s,p):return (p-(s.res-1)/2)*2*s.ext/(s.res-1)
    def z(s,p):
        i=np.clip(np.round(p).astype(int),0,s.res-1);return s.Hm[i[:,1],i[:,0]]
    def col(s,t):
        k=np.clip(np.searchsorted(s.ph,t,side='right')-1,0,None)%7;return PC[k]
    def front(s,A):
        P,Q=[],[];st=2;a=s.A[::st,::st]
        for g in find_contours(a,A):
            if len(g)>8:P.append(g[:-1,::-1]*st);Q.append(g[1:,::-1]*st)
        if not P:return None
        P,Q=np.concatenate(P),np.concatenate(Q);return s.u(P),s.u(Q),s.z(P),s.z(Q)
def proj(xy,z,V):
    """V=(Rpx,rot,tilt,az,cx,cy) ; same camera for everything. z up in crystal radii"""
    R,rot,tilt,az,cx,cy=V;cr,sr=math.cos(rot),math.sin(rot);x=xy[...,0]*cr-xy[...,1]*sr;y=xy[...,0]*sr+xy[...,1]*cr;ca,sa=math.cos(az),math.sin(az);x1=x*ca+y*sa;y1=-x*sa+y*ca
    ct,st=math.cos(tilt),math.sin(tilt);y2=y1*ct-z*st;z2=y1*st+z*ct;x3=x1*ca-y2*sa;y3=x1*sa+y2*ca;k=2.9/np.maximum(.3,2.9-z2*V[0]/470*.0-z2*min(1.,V[0]/470));return np.stack([cx+x3*k*R,cy+y3*k*R],-1).astype('f4')
