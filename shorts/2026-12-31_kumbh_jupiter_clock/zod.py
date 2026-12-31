"""The twelve zodiac figures, drawn from real stars (Hipparcos catalogue via d3-celestial, BSD): true positions, brightness and colour. Classic simple shapes, north up, east left, each fitted into its slot."""
import json,math,numpy as np
D='deps/node_modules/d3-celestial/data/'
ST={f['id']:(f['geometry']['coordinates'][0]%360,f['geometry']['coordinates'][1],f['properties']['mag'],float(f['properties']['bv'] or .6)) for f in json.load(open(D+'stars.6.json'))['features']}
NM=json.load(open(D+'starnames.json'))
# lines exactly as on the constellation charts of the International Astronomical Union / Sky & Telescope
SHAPE=[('Aqr','ε β α π ζ1 η|ζ1 γ α|β ι|α θ λ φ ψ2 b1|λ τ2 δ ψ2 c2'),('Psc','γ θ ι λ κ γ|ι ω δ ε ν α ο η φ υ τ φ'),('Ari','γ1 β α c'),('Tau','ζ α θ2 γ δ ε β|γ λ ξ ν|10 ο'),
 ('Gem','α τ ε μ η 1|ε ν|β υ δ ζ γ|δ λ ξ|τ θ|τ ι υ κ'),('Cnc','ι γ δ α|δ β'),('Leo','ε μ κ λ ε η α|η γ1 ζ μ|η θ β δ γ1|δ θ ι σ'),('Vir','ν β η γ θ α|ν ο η|γ δ ε|γ ζ τ 109|ζ ι μ'),('Lib','σ α2 β γ υ τ|α2 γ'),
 ('Sco','ν β1 δ π ρ|δ σ α τ ε μ1 ζ2 η θ ι1 κ υ λ G'),('Sgr','γ2 δ ε γ2|δ λ φ δ|φ σ τ ζ φ|ζ ε η|λ μ|ξ2 ο π ξ2|π ρ1'),('Cap','α2 β ψ ω ζ ε δ γ θ α2')]
def tan(ra,de,r0,d0):
    a,d,a0,q=map(math.radians,(ra,de,r0,d0));c=math.sin(q)*math.sin(d)+math.cos(q)*math.cos(d)*math.cos(a-a0)
    return -math.cos(d)*math.sin(a-a0)/c,(math.cos(q)*math.sin(d)-math.sin(q)*math.cos(d)*math.cos(a-a0))/c
R0,R1=4.05,6.15
def fit(P,i,lo,hi,mg,cap):      # biggest size and best place inside the slot, equal space all round
    th=math.radians(30*i);best=None;P=P-(P.min(0)+P.max(0))/2;e=np.ptp(P,axis=0);u=np.array([math.sin(th),math.cos(th)]);w=np.array([u[1],-u[0]])
    def room(s,c):
        q=P*s+c;r=np.hypot(q[:,0],q[:,1]);an=np.abs((np.arctan2(q[:,0],q[:,1])-th+math.pi)%(2*math.pi)-math.pi);return min((r-lo).min(),(hi-r).min(),((math.radians(15)-an)*r).min()-mg)
    C=[u*r+w*v for r in np.linspace(lo+.3,hi-.3,25) for v in np.linspace(-.35,.35,15)]
    a,b=.01,cap/e.max()
    for _ in range(22):
        m=(a+b)/2;k=max(room(m,c) for c in C)
        if k>=0: a=m
        else: b=m
    s=a*.93;ok=[c for c in C if room(s,c)>=0];c=min(ok,key=lambda c:np.hypot(*(c-u*((lo+hi)/2+.04))));return P*s+c
FIG=[]
for i,(cn,sh) in enumerate(SHAPE):
    T={}
    for k,n in NM.items():
        if n.get('c')==cn and int(k) in ST and n['desig']: T.setdefault(n['desig'],int(k))
    names=[];ed=[]
    for part in sh.split('|'):
        q=part.split()
        for a in q:
            if a not in names: names.append(a)
        ed+=[(names.index(a),names.index(b)) for a,b in zip(q,q[1:])]
    S=[ST[T[a]] for a in names];v=np.mean([(math.cos(math.radians(d))*math.cos(math.radians(r)),math.cos(math.radians(d))*math.sin(math.radians(r)),math.sin(math.radians(d))) for r,d,_,_ in S],0)
    r0,d0=math.degrees(math.atan2(v[1],v[0])),math.degrees(math.asin(v[2]/np.linalg.norm(v)));P=np.array([tan(s[0],s[1],r0,d0) for s in S])
    wide=fit(P,i,R0+(.30 if i else .40),R1-(.27 if i else .36),.24 if i else .15,1.95 if i else 1.80);close=fit(P,i,4.80,5.62,.24,1.95) if i==0 else wide
    bv=np.array([s[3] for s in S]);w=np.clip((bv-.0)/1.6,0,1)[:,None];col=(1-w)*np.array([.86,.93,1.])+w*np.array([1.,.80,.56])
    FIG.append((wide,close,ed,np.array([s[2] for s in S]),col.astype('f4')))
def draw(shape,P,al,ln,px,t=0.,z=0.,gold=1.):
    """P(x,y)->screen; al[i] strength of the figure, ln[i] (how much of the lines is drawn, their strength); px = pixels per clock unit; z = 1 close view of Aquarius"""
    H,W=shape[:2];im=np.zeros((H,W,3),'f4');k=(px/77.)**.62
    def box(x0,y0,x1,y1): return max(int(x0),0),max(int(y0),0),min(int(x1)+1,W),min(int(y1)+1,H)
    for i,(wd,cl,ed,mg,col) in enumerate(FIG):
        if al[i]<=.01: continue
        Q=np.array([P(*q) for q in (wd+(cl-wd)*z)]);dn=np.hypot(Q[:,None,0]-Q[None,:,0],Q[:,None,1]-Q[None,:,1])+np.eye(len(Q))*1e9;r=np.maximum(np.minimum(np.clip(5.4-.80*mg,2.1,5.0)*k,dn.min(1)*.40),1.7*k);lw=1.75*k;g0=gold if i==0 else 0.;c=np.float32((.58,.74,1.))*(1-g0)+np.float32((1.,.84,.52))*g0
        f,st=ln[i];n=len(ed)*f
        if f>.005:
            x0,y0=Q.min(0)-20;x1,y1=Q.max(0)+20;X0,Y0,X1,Y1=box(x0,y0,x1,y1)
            if X1>X0 and Y1>Y0:
                yy,xx=np.mgrid[Y0:Y1,X0:X1].astype('f4');m=np.zeros(xx.shape,'f4');gl=np.zeros(xx.shape,'f4')
                for j,(a,b) in enumerate(ed):
                    g=min(max(n-j,0),1);gp=min(2.6*k,max(np.hypot(*(Q[b]-Q[a]))-r[a]-r[b],0)*.16)
                    if g<=0: break
                    A,B=Q[a],Q[b];L=np.hypot(*(B-A));u=(B-A)/L;A2=A+u*(r[a]+gp);B2=B-u*(r[b]+gp)      # the same small gap at every star
                    if (B2-A2)@u<=0: continue
                    B2=A2+(B2-A2)*g;d=B2-A2;h=np.clip(((xx-A2[0])*d[0]+(yy-A2[1])*d[1])/max(d@d,1e-6),0,1);s=np.hypot(xx-A2[0]-h*d[0],yy-A2[1]-h*d[1])
                    m=np.maximum(m,np.clip(lw/2+.5-s,0,1));gl=np.maximum(gl,np.exp(-(s/(4.*k))**2))
                im[Y0:Y1,X0:X1]+=((m*.92+gl*.13)*al[i]*st)[...,None]*c
        for j,(x,y) in enumerate(Q):
            R=r[j]*4+3;X0,Y0,X1,Y1=box(x-R,y-R,x+R,y+R)
            if X1<=X0 or Y1<=Y0: continue
            yy,xx=np.mgrid[Y0:Y1,X0:X1].astype('f4');d=np.hypot(xx-x,yy-y);tw=1+.10*math.sin(t*1.9+j*2.4+i);disc=np.clip(r[j]+.5-d,0,1)
            v=im[Y0:Y1,X0:X1];core=np.float32((1.,1.,1.))*.45+col[j]*.55
            v*=(1-disc*al[i])[...,None];v+=(disc*al[i])[...,None]*core+(np.exp(-(d/(r[j]*1.75))**2)*(1-disc)*.34*tw*al[i])[...,None]*col[j]
    return im
if __name__=='__main__':
    import cv2
    k=2.0;P=lambda x,y:(1000+77*k*x,1000-77*k*y);im=draw((2000,2000),P,[1]*12,[(1,1)]*12,77*k);im=np.clip(im+np.float32((.03,.05,.11)),0,1)
    for i in range(12):
        a=math.radians(30*i+15);cv2.line(im,tuple(int(v) for v in P(R0*math.sin(a),R0*math.cos(a))),tuple(int(v) for v in P(R1*math.sin(a),R1*math.cos(a))),(.35,.42,.6),2,cv2.LINE_AA)
    for r in(R0,R1): cv2.circle(im,(1000,1000),int(77*k*r),(.35,.42,.6),2,cv2.LINE_AA)
    cv2.imwrite('z.jpg',(im*255).astype('u1')[:,:,::-1])
