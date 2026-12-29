"""One rule: a 3D leaf (peepal), mango, oak, betel, maple, and the real streets of Delhi. python3 film3.py still t.. idx | video a b out"""
import numpy as np,cv2,math,sys,os,pickle,subprocess
from scipy.spatial import cKDTree,Delaunay
from scipy.interpolate import PchipInterpolator as PC
from PIL import Image,ImageDraw,ImageFont
import grow
W,H,FPS,DUR=1080,1920,30,50.0; cl=lambda v:max(0.,min(1.,v)); S=lambda t,a,b:(lambda u:u*u*(3-2*u))(cl((t-a)/(b-a))); V=lambda *c:np.array(c,'f4')
if not os.path.exists('sims3.pkl'):
    D={}; c,t=grow.leaf_cells(grow.GEN['peepal'],.0085,4,150); D['peepal']=grow.run(c,t,215,300,b2=.0092)
    for n in('mango','betel'): c,t=grow.leaf_cells(grow.GEN[n],.0125,4,120); D[n]=grow.run(c,t,190,150,b2=.017,d2=.0028)
    for n,q in(('oak',grow.OAK),('maple',grow.MAPLE)): c,t=grow.palm_cells(.0125,4,120,**q); D[n]=grow.run(c,t,190,150,b2=.017,d2=.0028)
    pickle.dump(D,open('sims3.pkl','wb'))
SIM=pickle.load(open('sims3.pkl','rb'))
for k,D in SIM.items():
    b=D['born']; D['ed']=np.r_[np.flatnonzero(np.r_[True,np.diff(b)>0]),len(b)]; D['NS']=len(D['hist']); w=grow.width(D['P'],D['par'],b)**(1/3.); big=w>(3.2 if k=='peepal' else 2.6); T=cKDTree(D['P'][big]); D['q']=lambda p,T=T:1-np.exp(-(T.query(p)[0]/.030)**2)
    c=D['cells']; tr=Delaunay(c).simplices; e=max(np.linalg.norm(c[tr[:,i]]-c[tr[:,j]],axis=1) for i,j in((0,1),)) ; ml=np.max([np.linalg.norm(c[tr[:,i]]-c[tr[:,j]],axis=1) for i,j in((0,1),(1,2),(2,0))],0); md=np.median(ml); tr=tr[ml<2.6*md]; D['tri']=tr; D['tt']=D['tj'][tr].max(1); D['qc'],D['qp'],D['qs']=D['q'](c),D['q'](D['P']),D['q'](D['S'][:,:2])
def widths(D,n):
    w=np.ones(n); e=D['ed'][D['ed']<n]; p=D['par']
    for i in range(len(e)-1,0,-1): a,b=e[i],(e[i+1] if i+1<len(e) else n); np.add.at(w,p[a:b],w[a:b])
    return w
def bend(p,q,op,amp=1.,ph=0.):
    """flat sheet -> space. In the bud the two halves are folded along the midrib and the tip is curled in; op 0 -> 1 opens it."""
    x,y=p[:,0],p[:,1]; fo=.98*(1-op)**1.1+.17; cx=-.55*op; r=np.abs(x); a=fo+cx*r; u=np.where(np.abs(cx)<1e-3,r*np.cos(fo),(np.sin(a)-np.sin(fo))/(cx if abs(cx)>1e-3 else 1)); h=np.where(np.abs(cx)<1e-3,r*np.sin(fo),(np.cos(fo)-np.cos(a))/(cx if abs(cx)>1e-3 else 1))
    h=h+amp*op*(.075*np.clip(r/.5,0,1.4)**1.6*np.sin(8.5*y+np.sign(x)*1.1+ph)+.010*q); k=1.0*(1-op)+.38; an=k*(y-.25); Y=np.sin(an)/k; Z=-(1-np.cos(an))/k*1.0
    return np.c_[np.sign(x)*u,Y-h*np.sin(-an)*-1*0+h*np.sin(an),Z+h*np.cos(an)]
def rot(yaw,pit): c,s=math.cos(yaw),math.sin(yaw); a,b=math.cos(pit),math.sin(pit); return np.array([[1,0,0],[0,a,-b],[0,b,a]])@np.array([[c,0,s],[0,1,0],[-s,0,c]])
LIT=np.array([-.45,.62,.64]); LIT/=np.linalg.norm(LIT); HV=LIT+np.array([0,0,1]); HV/=np.linalg.norm(HV)
OLD,YOU,DOT=V(150,222,128),V(232,255,238),V(255,182,66); COLD,CNEW,CDOT=V(255,150,52),V(255,246,224),V(120,220,255)
poly=lambda s,th:(lambda l:(len(s)>0 and cv2.polylines(l,list(s),False,255,th,cv2.LINE_AA,4),l.astype('f4')/255)[1])(np.zeros((H,W),'u1'))
def leaf(D,f,z,cx,cy,op,yaw,pit,sx=540,sy=850,S0=690.,thick=1.,ph=0.):
    n=max(1,int(np.searchsorted(D['born'],f,'left'))); m=int(np.searchsorted(D['tj'],f)); k=S0*z; R=rot(yaw,pit); tgt=bend(np.array([[cx,cy]]),np.zeros(1),op,1,ph)[0]
    def X(p,q): v=(bend(p,q,op,1,ph)-tgt)@R.T; s=1/(1-v[:,2]/3.4); return np.c_[v[:,0]*s*k+sx,-v[:,1]*s*k+sy],v
    Q,VV=X(D['cells'],D['qc']); T3=np.full((H,W,4),(0,0,0,-9),'f4'); tr=D['tri'][D['tt']<=f]
    if len(tr):
        A,B_,C_=VV[tr[:,0]],VV[tr[:,1]],VV[tr[:,2]]; N=np.cross(B_-A,C_-A); vn=np.zeros_like(VV); [np.add.at(vn,tr[:,i],N) for i in(0,1,2)]; N=vn[tr].sum(1); N/=np.linalg.norm(N,axis=1)[:,None]+1e-12; back=N[:,2]<0; dz=(A+B_+C_)[:,2]/3; Nf=np.where(back[:,None],-N,N); df=Nf@LIT; sp=np.clip(Nf@HV,0,1)**26; thru=np.clip(-df,0,1); df=np.clip(df,0,1); g=np.exp(-np.clip(f-D['tt'][D['tt']<=f],0,40)/6.)
        col=V(3,15,12)+V(17,74,34)*df[:,None]**1.7+V(40,70,12)*thru[:,None]*.8+V(90,130,110)*sp[:,None]*.38+V(22,74,56)*g[:,None]; cen=Q[tr].mean(1); o=np.argsort(dz); vis=(cen[:,0]>-40)&(cen[:,0]<W+40)&(cen[:,1]>-40)&(cen[:,1]<H+40); o=o[vis[o]]; pts=np.round(Q[tr]*16).astype('i4'); c4=np.c_[col,dz].astype(float)
        for i in o: cv2.fillConvexPoly(T3,pts[i],c4[i].tolist(),cv2.LINE_8,4)
    zb=T3[...,3]; IM=T3[...,:3].copy(); IM=cv2.GaussianBlur(IM,(0,0),.7)
    def seen(q,v,eps=.022): xi=np.clip(np.round(q[:,0]).astype(int),0,W-1); yi=np.clip(np.round(q[:,1]).astype(int),0,H-1); return v[:,2]>zb[yi,xi]-eps
    q,v=Q[:m],VV[:m]; ok=(q[:,0]>-9)&(q[:,0]<W+9)&(q[:,1]>-9)&(q[:,1]<H+9)&(seen(q,v)); a=np.clip(f-D['tj'][:m],0,30); g=np.exp(-a/5.); col=V(38,98,58)*(1-g[:,None])+V(150,255,220)*g[:,None]
    for (x,y),c,gi in zip(q[ok],col[ok]*(.85 if S0>450 else .55),g[ok]): cv2.circle(IM,(int(x*16),int(y*16)),int((1.0*z**.8+1.5*gi*z**.7)*(16 if S0>450 else 11)),tuple(map(float,c)),-1,cv2.LINE_AA,4)
    L=np.zeros((H,W,3),'f4')
    if n>1:
        q,v=X(D['P'][:n],D['qp'][:n]); pr=D['par'][:n]; age=f-D['born'][:n]; m0=pr>=0; e=q.copy(); tp=(age<1)&m0; e[tp]=q[pr[tp]]+(q[tp]-q[pr[tp]])*np.clip(age[tp],0,1)[:,None]; w=widths(D,n)**(1/3.)*(.36+.16*z)*thick; vis=m0&(e[:,0]>-60)&(e[:,0]<W+60)&(e[:,1]>-60)&(e[:,1]<H+60); sn=seen(q,v); seg=(np.stack([e,q[np.maximum(pr,0)]],1)*16).astype('i4'); y_=np.exp(-np.maximum(0,age-1)/9.)
        for lo,hi,th in((5.2,7.5,11),(7.5,11,15),(11,17,21),(17,99,29)):                       # raised veins: a soft shadow beside them
            mm=vis&sn&(w>=lo)&(w<hi)
            if mm.any(): IM*=1-.55*cv2.GaussianBlur(poly(seg[mm]+np.array([40,56]),th),(0,0),2.5)[...,None]
        for hid in(1,0):
            for yo in(0,1,2):
                my=vis&(sn^bool(hid))&((y_<=.3) if yo==0 else (y_>.3)&(y_<=.75) if yo==1 else (y_>.75)); c=(OLD+(YOU-OLD)*(0,.55,1)[yo])*(.20 if hid else 1)
                for lo,hi,th,al in((0,.9,1,.46),(.9,1.5,1,.80),(1.5,2.4,2,.88),(2.4,3.6,3,.95),(3.6,5.2,4,.95),(5.2,7.5,6,.95),(7.5,11,9,.95),(11,17,13,.95),(17,99,19,.95)):
                    mm=my&(w>=lo)&(w<hi)
                    if mm.any(): 
                        L=np.maximum(L,poly(seg[mm],th)[...,None]*c*al*(.80 if th>=6 else 1))
                        if th>=6 and not hid: L=np.maximum(L,cv2.GaussianBlur(poly(seg[mm]-np.array([th*2.2,th*2.6]).astype('i4'),max(1,th//4)),(0,0),1.)[...,None]*V(240,255,226))
        lp=D['loops'][D['loops'][:,2]<=f]; sq,sv=X(D['S'][:,:2],D['qs'])
        if len(lp): ls=sn[lp[:,0]]; L=np.maximum(L,poly((np.stack([q[lp[ls,0]],sq[lp[ls,1]]],1)*16).astype('i4'),1)[...,None]*OLD*.55)
    s=D['S']; al=(s[:,2]<=f)&(s[:,3]>f); O=np.zeros((H,W,3),'f4')
    if S0>450 and n>1:
        if al.any():
            sp=s[al]; pt=sq[al]; T=cKDTree(D['P'][:n]); K=min(7,n); ds,ix=T.query(sp[:,:2],k=K); ds=ds.reshape(len(sp),-1); ix=ix.reshape(len(sp),-1); nb=D['P'][ix]; dd=np.linalg.norm(nb[:,:,None]-nb[:,None,:],axis=3); use=~(np.maximum(ds[:,:,None],dd)<ds[:,None,:]-1e-12).any(1)
            if f<=215: use[:,1:]=False
            si,vi=np.nonzero(use); O+=poly((np.stack([pt[si],q[ix[si,vi]]],1)*16).astype('i4'),1)[...,None]*DOT*(.34 if z<1.6 else .45)
            for (x,y),rr in zip(pt,np.clip((f-sp[:,2])/2.5,0,1)*(3.0+1.5*(z-1))):
                if -20<x<W+20 and -20<y<H+20: cv2.circle(O,(int(x*16),int(y*16)),int(max(.6,rr)*16),tuple(map(float,DOT)),-1,cv2.LINE_AA,4)
        dt=(s[:,3]<=f)&(s[:,3]>f-4)
        for (x,y),u in zip(sq[dt],(f-s[dt][:,3])/4):
            if -40<x<W+40 and -40<y<H+40: cv2.circle(O,(int(x*16),int(y*16)),int((3+13*u*(.6+.4*z))*16),tuple(map(float,DOT*(1-u)**1.5*.9)),1,cv2.LINE_AA,4)
    return IM*(1-np.clip(L.max(2),0,255)[...,None]/280)+L+O,n,m,int(al.sum())
# ---- Delhi
Z=np.load('delhi_film.npz'); NSC=float(Z['NS'])+12; MH,MW=3500,3060; BM=[]; KM=np.cumsum(Z['km']); CS=Z['S']; HOME=Z['home']
for c,r in((1,3),(2,7),(3,9)):
    a=np.full((MH,MW),60000,'u2'); k=Z['c']==c; x=Z['x'][k]; a[x[:,1],x[:,0]]=np.clip(Z['b'][k]*100,0,59000); BM.append(cv2.erode(a,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(r,r))))
WAT=cv2.GaussianBlur(Z['wat'],(0,0),3); xb=Z['x']; BB=np.quantile(xb,[.001,.999],axis=0); CC=BB.mean(0); CZ=min(1010/(BB[1]-BB[0])[0],1090/(BB[1]-BB[0])[1]); print('city',BB,CZ)
def city(f,s,cx,cy,tilt,sx=540,sy=850):
    st_=np.arange(65536)/100.; ag=f-st_; on=(np.clip(ag,0,1)*(ag>0)); gl=np.exp(-np.clip(ag,0,99)/10.)*on; m=len(np.flatnonzero(Z['b'][:1]))
    P=lambda p:(lambda q:np.c_[q[:,0]/q[:,2],q[:,1]/q[:,2]])(np.c_[p,np.ones(len(p))]@Hm.T)
    c_,s_=math.cos(tilt),math.sin(tilt); d=1150.; Hm=np.array([[1,0,sx],[0,1,sy],[0,0,1.]])@np.array([[s,0,-s*cx],[0,s*c_,-s*c_*cy],[0,-s*s_/d,1+s*s_*cy/d]])
    L=np.zeros((H,W,3),'f4'); sg=.42/s
    q=cv2.perspectiveTransform(np.array([[[0,0],[W,0],[W,H],[0,H]]],float),np.linalg.inv(Hm))[0]; w_=(np.linalg.inv(Hm)@np.array([[0,W,W,0],[0,0,H,H],[1,1,1,1.]]))[2]; bad=(w_<=.05).any(); y0,y1=(0,MH) if bad else (int(max(0,q[:,1].min()-20)),int(min(MH,q[:,1].max()+20))); x0,x1=(0,MW) if bad else (int(max(0,q[:,0].min()-20)),int(min(MW,q[:,0].max()+20)))
    H2=Hm@np.array([[1,0,x0],[0,1,y0],[0,0,1.]])
    wt=cv2.warpPerspective(WAT[y0:y1,x0:x1],H2,(W,H),flags=cv2.INTER_LINEAR).astype('f4')/255; L+=wt[...,None]*V(16,52,92)
    for i,(cl_,ga) in enumerate(((V(214,112,44),min(2.0,.62/s**.75)),(V(255,158,62),1.25),(V(255,206,132),1.25))):
        lu=np.clip((on*.74+gl*.6)*190,0,255).astype('u1'); a=cv2.GaussianBlur(cv2.LUT((BM[i][y0:y1,x0:x1]>>8).astype('u1'),np.zeros(256,'u1')) if 0 else lu[BM[i][y0:y1,x0:x1]],(0,0),sg) if sg>.35 else lu[BM[i][y0:y1,x0:x1]]
        a=cv2.warpPerspective(a,H2,(W,H),flags=cv2.INTER_LINEAR).astype('f4')/190*ga; h=np.clip(a-.8,0,.6)[...,None]; L=np.maximum(L,np.minimum(a,1.)[...,None]*cl_*(1-h)+CNEW*h)
    al=(CS[:,2]<=f)&(CS[:,3]>f); O=np.zeros((H,W,3),'f4'); z=s/CZ; w=lambda p:(Hm@np.c_[p,np.ones(len(p))].T)[2]
    if al.any():
        g=w(CS[al][:,:2])>.2; a,b=P(CS[al][g,:2]),P(CS[al][g,4:6]); O+=poly((np.clip(np.stack([a,b],1),-3000,5000)*16).astype('i4'),1)[...,None]*CDOT*.40
        for (x,y),rr in zip(a,np.clip((f-CS[al][g,2])/3,0,1)*(3.2+1.3*(z-1))):
            if -20<x<W+20 and -20<y<H+20: cv2.circle(O,(int(x*16),int(y*16)),int(max(.6,rr)*16),tuple(map(float,CDOT)),-1,cv2.LINE_AA,4)
    dt=(CS[:,3]<=f)&(CS[:,3]>f-6)
    if dt.any():
        for (x,y),u in zip(P(CS[dt][:,:2]),(f-CS[dt][:,3])/6):
            if -40<x<W+40 and -40<y<H+40: cv2.circle(O,(int(x*16),int(y*16)),int((3+13*u*(.6+.4*z))*16),tuple(map(float,CDOT*(1-u)**1.5*.9)),1,cv2.LINE_AA,4)
    j=int(np.searchsorted(Z['b'],f)); return L+O,(KM[j-1] if j else 0),int((CS[:,2]<=f).sum()),int(al.sum())
yy,xx=np.mgrid[0:H,0:W].astype('f4'); BG=V(3,8,17)+V(6,18,28)*np.exp(-(((xx-540)/620)**2+((yy-860)/820)**2))[...,None]
def bloom(A,x=0.): sm=cv2.resize(A,(W//2,H//2),interpolation=cv2.INTER_AREA); return A+cv2.resize(cv2.GaussianBlur(sm,(0,0),3)*.36+cv2.GaussianBlur(sm,(0,0),14)*(.30+.22*x),(W,H))
G='/usr/share/fonts/truetype/google-fonts/'; MONO='/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf'
from film_eq import EQ
PE=SIM['peepal']; fp=PC((3.0,4.4,9.0,12.6,15.0,17.8,21.0),(1.5,16,70,205,232,330,PE['NS'])); fc=PC((29.4,31.4,35.4,38.6,41.4,45.0),(20.,52,125,225,305,NSC)); PCY=.54
YAW=lambda t:.62*math.sin(2*math.pi*3*t/DUR+.69); OP=lambda t:S(t,5.5,15.5) if t>2.9 else 1-S(t,1.1,2.9)
def path(K,t):
    if t<=K[0][0]: return K[0][1:]
    for a,b in zip(K,K[1:]):
        if t<=b[0]: u=S(t,a[0],b[0]); return (math.exp(math.log(a[1])*(1-u)+math.log(b[1])*u),)+tuple(p*(1-u)+q*u for p,q in zip(a[2:],b[2:]))
    return K[-1][1:]
camleaf=lambda t:path([(1.4,1.02,0,PCY,-.16),(2.55,1.5,0,.30,-.18),(3.1,7.0,0,.06,-.20),(5.2,3.6,0,.14,-.30),(10.8,1.02,0,PCY,-.16),(12.8,1.02,0,PCY,-.16),(15.6,2.7,.16,.42,-.78),(17.6,2.5,.05,.62,-.70),(20.8,1.02,0,PCY,-.16)],t)
camcity=lambda t:path([(29.4,CZ*3.6,*HOME,.0),(32.2,CZ*2.6,*HOME,.0),(36.8,CZ*1.0,*CC,0.),(37.8,CZ*1.0,*CC,0.),(40.4,CZ*2.5,HOME[0]+40,HOME[1]+230,.92),(42.0,CZ*2.3,HOME[0]-40,HOME[1]+60,.85),(45.0,CZ,*CC,0.)],t)
def seam(x0): return np.clip((x0+(900-yy)*.16-xx)/2.+.5,0,1)[...,None]
def seamline(x0): return np.exp(-((x0+(900-yy)*.16-xx)/3.)**2)[...,None]*V(255,240,210)*.8*np.clip(np.minimum(yy-255,1395-yy)/60,0,1)[...,None]
SP=[('mango','MANGO','Mangifera indica',285,505),('oak','OAK','Quercus robur',795,505),('betel','BETEL (PAAN)','Piper betle',285,1140),('maple','MAPLE','Acer',795,1140)]; CEN=dict(mango=.70,oak=.60,betel=.42,maple=.40)
def world(t):
    if t<3.0:
        u=S(t,1.1,2.9); f=PE['NS']+(1.5-PE['NS'])*u; z,cx,cy,pi=camleaf(t); A,n,m,d=leaf(PE,f,z,cx,cy,OP(t),YAW(t),pi); x0=540+900*S(t,.75,1.7)
        if x0<1300: B,*_=city(NSC,CZ,*CC,0.); M=seam(x0); A=A*M+B*(1-M)+seamline(x0)*(1-S(t,1.3,1.7))
        return bloom(A,1-S(t,.6,1.3)),('leaf',f,n,m,d)
    if t<21.7:
        f=float(fp(min(t,21.0))); z,cx,cy,pi=camleaf(t); A,n,m,d=leaf(PE,f,z,cx,cy,OP(t),YAW(t),pi); return bloom(A,S(t,20.5,21.1)),('leaf',f,n,m,d)
    if t<29.4:
        A=np.zeros((H,W,3),'f4')
        for i,(k,nm,la,x,y) in enumerate(SP): D=SIM[k]; u=.10+.90*cl((t-21.7-.12*i)/5.9); f=1.5+(D['NS']-1.5)*(u**1.2); A+=leaf(D,f,1,0,CEN[k],S(u,.12,.85),.62*math.sin(2*math.pi*(t-22)/7.5+i*1.3),-.34,x,y,S0=395.,thick=.8,ph=i*2.)[0]
        return bloom(A),('many',)
    if t<45.6: f=float(fc(np.clip(t,29.6,45.0))); A,*r=city(f,*camcity(t)); return bloom(A,S(t,44.6,45.5)),('city',f,*r)
    A,*r=city(NSC,CZ,*CC,0.); x0=-220+760*S(t,45.6,49.2)
    if x0>-215: z,cx,cy,pi=camleaf(0); B,*_=leaf(PE,PE['NS'],z,cx,cy,1.,YAW(t),pi); M=seam(x0); A=B*M+A*(1-M)+seamline(x0)
    return bloom(A,1.),('city',NSC,*r)
FADE=[(21.2,21.9),(28.9,29.6)]
HD=[(-1,2.8,'One rule.'),(4.5,8.3,'A cell calls.\nThe nearest vein grows to it.'),(8.9,12.6,'Nobody draws the edge.\nThe cells just stop.'),(15.9,19.8,'Vein by vein,\nthe leaf fills with life.'),(22.2,28.8,'Change the numbers.'),(29.9,33.8,'Let each dot be a place.'),(34.7,38.6,'The nearest road answers.'),(39.5,43.4,'The real streets of Delhi.'),(46.0,99,'One rule.')]
NM=[(3.3,21.1,'PEEPAL','Ficus religiosa',(178,232,150)),(29.9,45.4,'DELHI','28.6° N  77.2° E',(255,190,110))]
RS=[(30.4,35.8,'2008: a leaf-like rule makes city-like roads','Barthelemy & Flammini, Phys. Rev. Lett.'),(36.1,41.2,'New Delhi was one of their cities','Indiana University, 2008'),(41.5,46.9,'2026: "From leaf veins to bus lanes"','PNAS, September 2026')]
BL=[(3.4,21.1,'vein rule: Runions et al., SIGGRAPH 2005'),(29.8,46.9,'Real streets © OpenStreetMap. Order is simulated.')]
F_=lambda n,s:ImageFont.truetype(G+n,s)
def two(D2,x,y,a,b,c,s=40):
    f1,f2=F_('Poppins-Medium.ttf',s),F_('Poppins-LightItalic.ttf',s-2); w1,w2=f1.getlength(a),f2.getlength(b); x-=(w1+18+w2)/2; D2.text((x,y),a,font=f1,fill=c,anchor='ls'); D2.text((x+w1+18,y),b,font=f2,fill=tuple(int(v*.78) for v in c),anchor='ls')
def hud(im,t,I):
    l=Image.new('L',(W,H)); D=ImageDraw.Draw(l); v=0
    for a,b,s in HD:
        k=(S(t,a,a+.35) if a>=0 else 1)*(1-S(t,b-.3,b) if b<90 else 1)
        if k>0:
            for i,q in enumerate(s.split('\n')): D.text((540,(200 if '\n' not in s else 168)+i*72),q,font=F_('Poppins-Light.ttf',84 if s=='One rule.' else 53),fill=255,anchor='mm'); v=k
    a=np.asarray(l).astype('f4')/255*v; l2=Image.new('RGB',(W,H)); D2=ImageDraw.Draw(l2); g=(150,170,185); E=np.zeros((H,W),'f4'); l3=Image.new('RGB',(W,H)); D3=ImageDraw.Draw(l3); kn=0
    for p,q,x,y,c in NM:
        k=S(t,p,p+.4)*(1-S(t,q-.3,q))
        if k>0: two(D3,540,332,x,y,c,42); kn=k
    if I[0]!='many':
        lf=I[0]=='leaf' or t>47.4; c1,c2,c3=((178,232,150),(120,235,205),(255,190,90)) if lf else ((255,176,92),(255,214,150),(130,222,255)); m_=ImageFont.truetype(MONO,36)
        if lf: _,f,n,m,d=I if I[0]=='leaf' else (0,0,len(PE['P']),len(PE['cells']),0); T=[('cells ',g),(f'{m:,}'.ljust(7),c2),('veins ',g),(f'{n:,}'.ljust(8),c1),('waiting ',g),(f'{d}'.ljust(3),c3)]
        else: _,f,km,pl,d=I; T=[('places ',g),(f'{pl:,}'.ljust(7),c2),('roads ',g),(f'{km:,.0f} km'.ljust(10),c1),('waiting ',g),(f'{d}'.ljust(3),c3)]
        vk=1. if not 47.0<t<47.8 else abs(cl((t-47.0)/.4)-cl((t-47.4)/.4)*0) if t>47.4 else 1-(t-47.0)/.4
        if 47.4<=t<47.8: vk=(t-47.4)/.4
        x=540-m_.getlength(''.join(s for s,_ in T))/2
        for s,c in T: D2.text((x,1562),s,font=m_,fill=tuple(int(v*vk) for v in c),anchor='ls'); x+=m_.getlength(s)
        ek=1. if t<29 else S(t,47.0,47.8)
        if ek>0: E[1378:1378+EQ.shape[0],:]=EQ[:,:W]*.92*ek
        for a_,b_,q1,q2 in RS:
            kk=S(t,a_,a_+.4)*(1-S(t,b_-.35,b_))
            if kk>0:
                D2.text((540,1428),q1,font=F_('Poppins-Medium.ttf',44),fill=tuple(int(v*kk) for v in (255,244,226)),anchor='mm'); D2.text((540,1488),q2,font=F_('Poppins-LightItalic.ttf',38),fill=tuple(int(v*kk) for v in (190,200,212)),anchor='mm')
        for a_,b_,q in BL:
            kk=S(t,a_,a_+.4)*(1-S(t,b_-.35,b_))
            if kk>0: D2.text((540,1615),q,font=F_('Poppins-Light.ttf',36),fill=tuple(int(v*kk) for v in (165,180,196)),anchor='ms')
        sk=1-S(t,.9,1.4) if t<3 else S(t,48.0,48.8)
        if sk>0: two(D2,540,322,'a leaf','',tuple(int(v*0) for v in (1,1,1)),42) if 0 else (D2.text((330,322),'a leaf',font=F_('Poppins-Medium.ttf',46),fill=tuple(int(v*sk) for v in (178,232,150)),anchor='ms'),D2.text((770,322),'Delhi',font=F_('Poppins-Medium.ttf',46),fill=tuple(int(v*sk) for v in (255,190,110)),anchor='ms'))
    else:
        kn=S(t,22.0,22.5)*(1-S(t,28.7,29.0))
        for k,nm,la,x,y in SP: D3.text((x,y+332),nm,font=F_('Poppins-Medium.ttf',42),fill=(190,240,165),anchor='mm'); D3.text((x,y+380),la,font=F_('Poppins-LightItalic.ttf',38),fill=(140,180,125),anchor='mm')
    b=np.asarray(l2).astype('f4')+np.asarray(l3).astype('f4')*kn; k=np.clip(cv2.GaussianBlur(np.maximum(np.maximum(a,E),b.max(2)/255),(0,0),20)*3.0,0,1)*.93
    return (im*(1-k[...,None])+a[...,None]*250+E[...,None]*V(236,240,246)+b).clip(0,255).astype('u1')
def frame(t):
    A,I=world(t); z=(camleaf(t)[0] if t<21.7 else camcity(t)[0]/CZ) if I[0]!='many' else 1; zk=0. if t<3.05 else .80*cl((z-1.15)/.8) if t<21.7 else .90*S(t,29.4,30.)*(1-S(t,46.6,47.4)); zk=max(zk,.80*S(t,12.6,13.4)*(1-S(t,20.6,21.2))); e=1-zk*np.clip(np.maximum((395-yy)/70,(yy-1330)/70),0,1)[...,None]; fd=1.
    for a,b in FADE: c=(a+b)/2+.1; fd*=1-(S(t,a,c)*(1-S(t,c,b+.25)))
    return hud(BG+A*e*fd,t,I)
if __name__=='__main__':
    print({k:(len(D['cells']),len(D['P']),len(D['S']),D['NS']) for k,D in SIM.items()},'km',KM[-1])
    if sys.argv[1]=='still':
        import time; o=[]
        for t in map(float,sys.argv[2].split(',')): t0=time.time(); o.append(frame(t)); print(t,round(time.time()-t0,2),end=' ')
        cv2.imwrite('full.jpg',np.hstack([o[int(i)] for i in sys.argv[3].split(',')])[...,::-1],[1,90]); n=(len(o)+1)//2; r=[cv2.resize(i,None,fx=.36,fy=.36,interpolation=cv2.INTER_AREA) for i in o]; r+=[r[0]*0]*(2*n-len(r)); cv2.imwrite('sheet.jpg',np.vstack([np.hstack(r[:n]),np.hstack(r[n:])])[...,::-1],[1,91])
    else:
        a,b=int(sys.argv[2]),int(sys.argv[3]); p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-crf','15','-preset','veryfast','-pix_fmt','yuv420p',sys.argv[4]],stdin=subprocess.PIPE)
        for i in range(a,b): p.stdin.write(frame(i/FPS).tobytes())
        p.stdin.close(); p.wait()
