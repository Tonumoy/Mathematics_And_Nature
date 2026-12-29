"""Real full Moon: NASA LRO colour map + normal map on a sphere, lit from (almost) behind the viewer."""
import numpy as np,cv2
_t=None
def tex():
    global _t
    if _t is None:
        a=cv2.imread('img/moon.jpg')[:,:,::-1].astype('f4')/255
        n=cv2.imread('img/moon-normal.png')[:,:,::-1].astype('f4')/255*2-1
        _t=(a,n)
    return _t
def disc(D=1400,sun=(-.035,.03),lon0=0.,contrast=1.):
    """RGBA float D x D, 0..1, neutral grey-white full Moon, north up"""
    a,n=tex();H,W=a.shape[:2]
    y,x=np.mgrid[0:D,0:D].astype('f4');R=D/2-2;X=(x-D/2+.5)/R;Y=-(y-D/2+.5)/R;r2=X*X+Y*Y;Z=np.sqrt(np.clip(1-r2,0,1))
    lat=np.arcsin(np.clip(Y,-1,1));lon=np.arctan2(X,Z)+lon0
    u=((lon/(2*np.pi)+.5)%1*W).astype('f4');v=((.5-lat/np.pi)*H).astype('f4')
    c=cv2.remap(a,u,v,cv2.INTER_CUBIC,borderMode=cv2.BORDER_WRAP);nn=cv2.remap(n,u,v,cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
    # tangent frame
    N=np.stack([X,Y,Z],-1);E=np.stack([Z,0*X,-X],-1);E/=np.linalg.norm(E,axis=-1,keepdims=True)+1e-6;NN=np.cross(N,E)
    k=(.75*np.clip(Z*1.4,0,1))[...,None];P=N*nn[...,2:]+E*nn[...,:1]*k+NN*nn[...,1:2]*k;P/=np.linalg.norm(P,axis=-1,keepdims=True)+1e-6
    L=np.array([sun[0],sun[1],1.]);L/=np.linalg.norm(L)
    mu0=np.clip(P@L,0,1);mu=np.clip(Z,.02,1);ls=mu0/(mu0+mu)*2   # Lommel-Seeliger: flat bright full Moon, no limb darkening
    g=c/np.percentile(c[r2<.9],97);g=np.clip(g,0,1.25)**(1.35*contrast)*.98
    out=np.clip(g*(ls**.9)[...,None]*1.0,0,1.15)
    gr=out.mean(-1,keepdims=True);out=gr+(out-gr)*.55
    al=np.clip((1-np.sqrt(r2))*R+.5,0,1)
    return np.dstack([out,al]).astype('f4')
if __name__=='__main__':
    m=disc(1100);im=np.clip(m[...,:3]*m[...,3:],0,1);cv2.imwrite('m.jpg',(im[:,:,::-1]*255).astype('u1'))
