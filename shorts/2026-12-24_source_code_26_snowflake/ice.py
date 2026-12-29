"""Ice look for a grown crystal: thickness field -> normals -> two coloured lights + bright edges (dark-field microscope style)."""
import numpy as np,cv2,pickle,math
class Flake:
    def __init__(s,f,res=1100):
        q=pickle.load(open(f,'rb'));s.q=q;s.C=q['N']//2;s.R=q['R'];s.T=q['T'];s.res=res
        Rv=s.R*1.10;y,x=np.mgrid[0:res,0:res].astype('f4');x=(x-res/2+.5)*2*Rv/res;y=(y-res/2+.5)*2*Rv/res;r=math.radians(30);X=x*math.cos(r)-y*math.sin(r);Y=x*math.sin(r)+y*math.cos(r)
        j=Y/math.sqrt(.75);i=X-j/2;mx,my=(j+s.C).astype('f4'),(i+s.C).astype('f4')
        c=q['c'].astype('f4');v=np.percentile(c[q['at']>=0],97);c=np.clip(c/v,0,1.3);at=q['at'].astype('f4');at[at<0]=1e9
        c=cv2.GaussianBlur(c,(0,0),.55);s.h=np.clip(cv2.remap(c,mx,my,cv2.INTER_CUBIC),0,None);s.at=cv2.GaussianBlur(cv2.remap(np.minimum(at,s.T*1.5),mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT,borderValue=float(s.T*1.5)),(0,0),res/750);s.rad=np.hypot(x,y)/s.R
        # precomputed full shading, then masked by growth time
        s.hs=cv2.GaussianBlur(np.clip(s.h,0,1.3),(0,0),res/900)
        gx=cv2.Sobel(s.hs,cv2.CV_32F,1,0,ksize=3);gy=cv2.Sobel(s.hs,cv2.CV_32F,0,1,ksize=3);k=1.5*res/1100;s.nx,s.ny=-gx*k,-gy*k;n=np.sqrt(s.nx**2+s.ny**2+1);s.nx/=n;s.ny/=n;s.nz=1/n
        s.edge=np.clip(np.hypot(gx,gy)*1.1*res/1100,0,1.2)
    def mask(s,t,soft=None):
        soft=soft or s.T*.004;return np.clip((t-s.at)/soft,0,1)
    def shade(s,t=1e9,la=0.,cool=(.35,.72,1.),warm=(1.,.72,.34),front=.0,fw=None):
        """premultiplied RGB (0..~1.5) + alpha. la = light angle, front = glow on ice that has just frozen"""
        m=s.mask(min(t,s.T*1.08));L1=(math.cos(la),math.sin(la));L2=(-math.cos(la+.5),-math.sin(la+.5))
        d1=np.clip(s.nx*L1[0]+s.ny*L1[1],0,1);d2=np.clip(s.nx*L2[0]+s.ny*L2[1],0,1)
        # moving glint across facets
        gl=np.exp(-((s.nx*L1[0]+s.ny*L1[1]-.10)/.07)**2)*np.clip(s.hs*1.2,0,1)*.22
        b=s.hs*.16+.03
        edge=s.edge.copy()
        if t<s.T:   # live rim of the growing crystal
            mm=cv2.GaussianBlur(m,(0,0),1.2);edge=np.maximum(edge*m,np.clip(np.abs(cv2.Laplacian(mm,cv2.CV_32F,ksize=3))*1.6,0,1.)*.8)
        out=np.zeros(s.h.shape+(3,),'f4')
        for k in range(3):out[...,k]=b*(.55,.75,1.)[k]+d1*cool[k]*1.25+d2*warm[k]*1.55+gl+edge*.42*(.80,.92,1.)[k]
        if front>0 and t<s.T*1.2:
            w=fw or s.T*.035;f=np.exp(-np.clip(t-s.at,0,None)/w)*m*front
            for k in range(3):out[...,k]+=f*(1.,.80,.42)[k]*.9
        return out*m[...,None],m
def place(base,rgb,al,cx,cy,D,rot=0.,tilt=0.,az=0.,op=1.,persp=2.6,H=1920,W=1080):
    """3D-tilted additive+alpha composite; D = drawn size of the texture square"""
    n=rgb.shape[0];c,s_=math.cos(rot),math.sin(rot);P=[]
    for u,v in((-1,-1),(1,-1),(1,1),(-1,1)):
        x,y=u*c-v*s_,u*s_+v*c;z=0
        ca,sa=math.cos(az),math.sin(az);x1,y1=x*ca+y*sa,-x*sa+y*ca;y2,z2=y1*math.cos(tilt),y1*math.sin(tilt);x3,y3=x1*ca-y2*sa,x1*sa+y2*ca;k=persp/(persp+z2)
        P.append((cx+x3*k*D/2,cy+y3*k*D/2))
    M=cv2.getPerspectiveTransform(np.float32([[0,0],[n,0],[n,n],[0,n]]),np.float32(P));xs=[p[0] for p in P];ys=[p[1] for p in P]
    x0,x1=max(0,int(min(xs))),min(W,int(max(xs))+1);y0,y1=max(0,int(min(ys))),min(H,int(max(ys))+1)
    if x1<=x0 or y1<=y0:return base
    T=np.float32([[1,0,-x0],[0,1,-y0],[0,0,1]]);fl=cv2.INTER_AREA if D<n*.6 else cv2.INTER_LINEAR
    if D<n*.5:
        f=max(.05,D/n*1.3);rgb=cv2.resize(rgb,None,fx=f,fy=f,interpolation=cv2.INTER_AREA);al=cv2.resize(al,None,fx=f,fy=f,interpolation=cv2.INTER_AREA);M=M@np.diag([n/rgb.shape[1],n/rgb.shape[0],1]);fl=cv2.INTER_LINEAR
    l=cv2.warpPerspective(rgb,(T@M).astype('f4'),(x1-x0,y1-y0),flags=fl);a=cv2.warpPerspective(al,(T@M).astype('f4'),(x1-x0,y1-y0),flags=fl)[...,None]
    q=base[y0:y1,x0:x1];base[y0:y1,x0:x1]=q*(1-a*.55*op)+l*255*op;return base
if __name__=='__main__':
    import sys
    f=Flake(sys.argv[1]);b=np.zeros((1920,1080,3),'f4')+np.array([4,8,20],'f4')
    r,a=f.shade(1e9,.6);b=place(b,r,a,540,900,980,.15,.45,.4);bl=cv2.GaussianBlur(np.clip(b-70,0,None),(0,0),18);b=np.clip(b+bl*.7,0,255);cv2.imwrite('m.jpg',b[300:1500,:,::-1])
