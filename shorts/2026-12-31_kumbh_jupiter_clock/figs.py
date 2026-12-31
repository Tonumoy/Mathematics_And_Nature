"""Engraved picture behind each constellation, fitted to its own stars. Drawings: one sheet made with AI (GPT Image via ElevenLabs), tex/engr.png; placing by matching points on the drawing to the real stars."""
import json,math,io,numpy as np,cv2,os
U=300;CW,CH=3.0,2.7;PX,PY=int(CW*U),int(CH*U)      # canvas, pixels per clock unit; middle = middle of the slot
I={p:json.load(open(f'deps/node_modules/@iconify-json/{p}/icons.json')) for p in('game-icons','fluent-emoji-high-contrast')} if not os.path.exists('figs.npz') else {}
def icon(p,n,R=900):
    import cairosvg
    from PIL import Image
    J=I[p];i=J['icons'][n];w=i.get('width',J.get('width',512));b=i['body'].replace('currentColor','#fff');a=np.array(Image.open(io.BytesIO(cairosvg.svg2png(bytestring=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {w}">{b}</svg>'.encode(),output_width=R,output_height=R))).convert('RGBA'))[...,3]
    return a
def solid(a,close=9):      # closed shape: outside line filled
    m=cv2.morphologyEx((a>110).astype('u1')*255,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(close*2+1,)*2));c,_=cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE);o=np.zeros_like(m);cv2.drawContours(o,c,-1,255,-1);return o
def P(x,y): return (x+CW/2)*U,(CH/2-y)*U
class C:
    def __init__(s): s.f=np.zeros((PY,PX),'f4');s.d=np.zeros((PY,PX),'f4')
    def ic(s,a,anchor,to,size,rot=0,fx=False,fy=False,close=9,crop=None):      # anchor in the icon (0..1, y down) goes to a point near the stars
        so=solid(a,close);R=a.shape[0];ax,ay=anchor
        if crop: k=np.zeros_like(a);x0,y0,x1,y1=[int(q*R) for q in crop];k[y0:y1,x0:x1]=1;a=a*k;so=so*k
        sx,sy=(-1 if fx else 1),(-1 if fy else 1);sc=size*U/R;t=math.radians(rot);c,n=math.cos(t),math.sin(t);A=np.array([[c,n],[-n,c]])@np.diag([sx*sc,sy*sc]);p=np.array(P(*to));b=p-A@np.array([ax*R,ay*R]);M=np.column_stack([A,b])
        w=lambda q:cv2.warpAffine(q,M,(PX,PY),flags=cv2.INTER_AREA).astype('f4')/255
        s.f=np.maximum(s.f,w(so));s.d=np.maximum(s.d,w(a));return s
    def limb(s,pts,rs,det=1.):      # smooth tapered limb through the points
        pts=np.array(pts,float);n=len(pts);rs=np.interp(np.linspace(0,1,n),np.linspace(0,1,len(rs)),rs);q=np.vstack([2*pts[0]-pts[1],pts,2*pts[-1]-pts[-2]]);T=np.linspace(0,n-1-1e-6,60*(n-1));m=np.zeros((PY*2,PX*2),'u1')
        for t in T:
            i=int(t);u=t-i;a,b,c_,d=q[i],q[i+1],q[i+2],q[i+3];p=.5*((2*b)+(-a+c_)*u+(2*a-5*b+4*c_-d)*u*u+(-a+3*b-3*c_+d)*u**3);x,y=P(*p);cv2.circle(m,(int(x*2),int(y*2)),int(np.interp(t,range(n),rs)*U*2),255,-1,cv2.LINE_AA)
        m=cv2.resize(m,(PX,PY),interpolation=cv2.INTER_AREA).astype('f4')/255;s.f=np.maximum(s.f,m);s.d=np.maximum(s.d,m*det);return s
    def poly(s,pts,det=1.):
        m=np.zeros((PY*2,PX*2),'u1');cv2.fillPoly(m,[np.array([[int(v*2) for v in P(*p)] for p in pts])],255,cv2.LINE_AA);m=cv2.GaussianBlur(m,(0,0),7);m=((np.clip(m.astype('f4')/255,.35,.65)-.35)/.3);m=cv2.resize(m,(PX,PY),interpolation=cv2.INTER_AREA);s.f=np.maximum(s.f,m);s.d=np.maximum(s.d,m*det);return s
    def out(s):
        f=s.f;e=np.clip(f-cv2.erode(f,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(9,9))),0,1);g=cv2.GaussianBlur(f,(0,0),14)
        return np.clip(f*(.50+.28*s.d)+e*.42+g*(1-f)*.16,0,1)
def smask(i):      # stay inside the slot
    y,x=np.mgrid[0:PY,0:PX].astype('f4');t=math.radians(30*i);X=x/U-CW/2+5.1*math.sin(t);Y=CH/2-y/U+5.1*math.cos(t);r_=np.hypot(X,Y);an=(np.arctan2(X,Y)-t+math.pi)%(2*math.pi)-math.pi;d=np.minimum(np.minimum(r_-4.05,6.15-r_),(math.radians(15)-np.abs(an))*r_);return np.clip((d-.05)/.10,0,1)
def fitP(src,dst,flip=False):      # best turn + size + shift (no stretching) from drawing points to star points
    a=np.array(src,float)*[1,-1];
    if flip: a[:,0]*=-1
    b=np.array(dst,float);am,bm=a.mean(0),b.mean(0);A=(a-am)@[1,1j];B=(b-bm)@[1,1j];return (np.conj(A)@B)/(np.conj(A)@A),am,bm
def place(E,cell,src,dst=None,flip=False,at=None,size=None,rot=0.):
    x0,y0,x1,y1=cell;e=np.zeros_like(E);e[y0:y1,x0:x1]=E[y0:y1,x0:x1]
    if at is not None: k,am,bm=np.exp(1j*math.radians(rot))/size,np.array([src[0],-src[1]],float)*([-1,1] if flip else 1),np.array(at,float)
    else: k,am,bm=fitP(src,dst,flip)
    f=-1 if flip else 1;R=np.array([[k.real,-k.imag],[k.imag,k.real]])@np.array([[f,0],[0,-1.]]);t=bm-np.array([[k.real,-k.imag],[k.imag,k.real]])@am      # px -> clock units
    M=np.column_stack([np.diag([U,-U])@R,np.array([CW/2*U,CH/2*U])+np.array([U,-U])*t]);sc=abs(k)*U
    if sc<.95: e=cv2.GaussianBlur(e,(0,0),.42/sc)
    print(round(1/abs(k)),'px per unit, turned',round(math.degrees(np.angle(k))));return cv2.warpAffine(e,M,(PX,PY),flags=cv2.INTER_CUBIC)
def build():
    E=cv2.imread('tex/engr.png',0).astype('f4')/255;E=np.clip((E-.035)/.90,0,1);o=[];c=lambda k,r:(k*512,r*490,(k+1)*512,r*490+490)
    row=[(0,0,512,488),(512,0,1024,488),(1024,0,1540,488),(1540,0,2048,470),(0,488,512,990),(512,488,1024,960),(1024,488,1560,960),(1600,470,2048,1010),(0,1000,512,1536),(512,970,1010,1536),(1005,960,1540,1536),(1540,1010,2048,1536)]
    o.append(place(E,row[0],[(200,230),(475,170),(110,430)],[(-.16,.08),(.84,.14),(-.78,-.56)]))
    p=np.maximum(place(E,(512,256,1024,488),(745,345),at=(.80,-.37),size=470,rot=-3),place(E,(512,60,1024,256),(745,170),at=(-.27,.62),size=520,rot=82))
    q=C();q.limb([(.42,-.27),(.20,-.215),(-.16,-.205),(-.58,-.29),(-.82,-.41)],[.012]);q.limb([(-.31,.24),(-.45,.13),(-.61,-.13),(-.82,-.41)],[.012]);o.append(p)
    o.append(place(E,row[2],(1275,252),at=(.05,-.01),size=258,rot=-3))
    o.append(place(E,row[3],[(1562,88),(1617,50),(1735,165)],[(-.66,.32),(-.51,.65),(.06,.10)]))
    o.append(place(E,row[4],[(200,545),(297,545),(180,955),(325,955)],[(-.66,.28),(-.49,.52),(.28,-.62),(.64,-.17)]))
    o.append(place(E,row[5],(765,735),at=(-.06,-.05),size=318))
    o.append(place(E,row[6],[(1480,650),(1110,740),(1080,905)],[(.76,.36),(-.44,.08),(-.57,-.58)]))
    o.append(place(E,row[7],[(1800,530),(1800,975),(1675,740)],[(.80,.17),(-.98,-.10),(-.11,-.47)],flip=True))
    o.append(place(E,row[8],(256,1230),at=(.03,.04),size=268))
    o.append(place(E,row[9],[(850,1025),(965,1130),(790,1185),(640,1412),(570,1350),(608,1292)],[(.52,.74),(.67,.28),(.23,.30),(-.50,-.72),(-.73,-.53),(-.58,-.38)]))
    o.append(place(E,row[10],(1272,1205),at=(-.02,-.04),size=292))
    o.append(place(E,row[11],(1768,1228),at=(.0,.02),size=252,rot=0))
    r=[]
    for i,a in enumerate(o):
        a=np.clip(a,0,1);b=cv2.GaussianBlur(a,(0,0),7);r.append(np.clip(a*.92+b*.16,0,1)*smask(i))
    return np.stack(r)
if __name__=='__main__' or not os.path.exists('figs.npz'):
    A=build();np.savez_compressed('figs.npz',a=(A*255).astype('u1'))
A=np.load('figs.npz')['a'].astype('f4')/255
if __name__=='__main__':
    import zod
    k=1.0;T=[]
    for i in range(12):
        c=5.1*np.array([math.sin(math.radians(30*i)),math.cos(math.radians(30*i))]);im=np.zeros((PY,PX,3),'f4')+np.float32((.05,.09,.20));im+=A[i][...,None]*np.float32((.62,.76,1.))*.62
        s=zod.draw((PY,PX),lambda x,y:P(x-c[0],y-c[1]),[1. if j==i else 0. for j in range(12)],[(1.,1.)]*12,U*.9);im=np.clip(im+s,0,1)
        for a in(-15,15):
            t=math.radians(30*i+a);cv2.line(im,tuple(int(v) for v in P(4.05*math.sin(t)-c[0],4.05*math.cos(t)-c[1])),tuple(int(v) for v in P(6.15*math.sin(t)-c[0],6.15*math.cos(t)-c[1])),(.5,.5,.5),2,cv2.LINE_AA)
        T.append(cv2.resize(im,(540,486),interpolation=cv2.INTER_AREA))
    cv2.imwrite('f.jpg',(np.vstack([np.hstack(T[r:r+4]) for r in(0,4,8)])*255)[:,:,::-1])
