"""The eight-letter word, third build: path traced. python3 film3.py plan | render a b | still t.."""
import sys,os,math,time,json,numpy as np
from bl import *; import mol,scenes; from scenes import fast,rotv,RG; import lab
FPS=30; WH=(608,1080); OUT='fr'
S5=lambda t,a,b:(lambda u:u**3*(u*(6*u-15)+10))(max(0,min(1,(t-a)/(b-a)))); S=lambda t,a,b:(lambda u:u*u*(3-2*u))(max(0,min(1,(t-a)/(b-a)))); mx=lambda a,b,u:np.asarray(a,float)*(1-u)+np.asarray(b,float)*u
def look(c,P,T,f=None,fs=None,roll=0.):
    aim(c,tuple(P),tuple(T),roll)
    if f is not None: c.data.dof.use_dof=True; c.data.dof.focus_distance=float(np.linalg.norm(np.array(P,float)-np.array(f,float))); c.data.dof.aperture_fstop=fs
IV=np.array([.50,.40,.27]); TE=np.array([.10,.33,.42]); BL=np.array([.16,.23,.42]); RD=np.array([.85,.012,.006]); GO=np.array([.95,.45,.03])
# ---- A / H : the virus ----
class Phage:
    spp=6
    def build(s): s.s=scenes.phage_scene(6,WH); s.c=cam((235,-265,250),(0,0,150),50,1.)
    def at(s,t):
        q=t if t<20 else t-43.6; u=S5(q,-3.2,4.4); a=-.845+.10*q/3+ .0; D=mx(405,235,u); T=mx((6,0,158),(18,-8,184),u); P=T+D*np.array([math.cos(a)*.93,math.sin(a)*.93,.30+.02*q/3]); look(s.c,P,T,(28,-15,188),.0026)
# ---- B : one sentence written on real DNA ----
W1='THEFATCATATETHERAT'
class Words:
    spp=8
    def build(s):
        s.s=reset(*WH); fast(s.s,8); m=mat('atoms',rough=.36,attr='col',eattr='emi',coat=.25); s.rng=RG(4); s.bs=s.rng.choice(list('ACGT'),60); X,R,*_=mol.dna(s.bs[:42]); s.o=None; s.m=m; g=RG(9)
        for k in range(6): Q=(X-(0,0,68))@rotv((1,0,0),g.uniform(-1.3,1.3))@rotv((0,0,1),g.uniform(0,3))+np.array([g.uniform(-50,60),120+45*k,g.uniform(-80,80)]); cloud('b%d'%k,Q,R,m,np.tile(BL*.55,(len(Q),1)),np.zeros((len(Q),3)))
        world((.008,.014,.028),1.); area((70,-80,60),(0,0,0),55,1.9e5,(1,.92,.82)); area((-80,40,30),(0,0,0),55,3.4e5,(.30,.58,1.)); area((-20,-70,-80),(0,0,0),40,4e4,(.6,.75,1.)); s.c=cam((0,-120,0),(0,0,0),60,1.)
    def state(s,t):
        """list of base pairs: (letter id, height index, colour group, how far it is pushed in)"""
        x1,x2,x3=S5(t,6.72,7.15),S5(t,9.02,9.3),S5(t,9.34,9.62); n=x1+x2+x3; L=[]
        for i in range(-9,30): L.append((i,i if i<3 else i+n,0))
        ins=[(100+k,3+k,v) for k,v in enumerate((x1,x2,x3)) if t>(6.35,8.7,9.05)[k]]; return L,ins,n
    def at(s,t):
        L,ins,n=s.state(t); bad=S(t,6.95,7.3)*(1-S(t,9.55,9.85)); X=[];R=[];C=[];E=[]
        def add(i,h,off=0.,force=None,glow=0.):
            c=s.bs[i%60]; q,r,st,bb,_=mol.dna([c],z=[-(h-9)*mol.RISE],th=[-(h)*mol.TW]); k=int(math.floor(i/3)) if i<100 else 0; inw=0<=i<18; base=(TE if k%2 else IV)*(1. if inw else .45); 
            if i>=3 and i<18: base=mx(base,RD,bad*.95)
            if force is not None: base=force
            rd=math.exp(-((t-(4.42+k*.26))/.14)**2) if inw else 0; q=q+np.array([off,-abs(off)*.35,0]); X.append(q); R.append(r); C.append(np.where(bb[:,None]>0,BL*(1. if inw or i>=100 else .5),base)); E.append(np.where(bb[:,None]>0,0.,base*(.55*rd+glow+(.22*bad if 3<=i<18 else 0))))
        for i,h,_ in L: add(i,h)
        for i,h,v in ins: add(i,h,46*(1-v)**2,force=RD if bad>.4 or t<9.5 else mx(RD,GO,S(t,9.55,9.85)),glow=.45)
        X=np.concatenate(X); D=(X,np.concatenate(R),np.concatenate(C),np.concatenate(E))
        if s.o: bpy.data.objects.remove(s.o)
        s.o=cloud('w',*D[:2],s.m,D[2],D[3]); a=-.42+.055*(t-3.6); H=mx(-1.5,-5.5,S(t,6.7,9.7)); P=np.array([112*math.sin(a),-112*math.cos(a),H+9]); T=np.array([9.5,0,H]); look(s.c,P,T,(2,-9,H),.0085)
# ---- C / G : Cambridge, 1961 ----
class Lab:
    spp=10
    def __init__(s,liquid=True): s.l=liquid
    def build(s): s.s=reset(*WH); fast(s.s,10); lab.room(s.s,liquid=s.l); lab.dish((-1.2,-.5,0)); (None if s.l else (area((10,30,16),(7.5,18.5,6),9,2600,(.55,.75,1.)),area((0,4,14),(7.5,18.5,6),7,900,(1,.80,.55)))); s.c=cam((0,-20,10),(0,0,0),38,1.); s.s.view_settings.look='AgX - Medium High Contrast'
    def at(s,t):
        if t<15.1: u=S5(t,10.4,15.6); look(s.c,mx((-8.2,-25.,17.6),(-5.0,-15.5,11.2),u),mx((2.2,6.2,3.8),(.2,2.2,1.4),u),(-1.2,-.5,.5),1.1)
        elif t<19.0: u=(t-15.1)/3.9; look(s.c,mx((-4.4,-9.6,7.6),(-2.2,-7.6,7.0),u),mx((-1.0,-.2,.2),(-.7,.2,.2),u),(-1.1,-.6,.5),.75)
        elif t<30: u=(t-19.)/3.1; look(s.c,mx((8.2,-10.8,20.4),(9.6,-7.6,16.6),u),mx((9.7,2.3,0),(9.8,1.2,0),u),(9.9,1.,.4),1.2)
        else: u=(t-36.05)/1.8; look(s.c,mx((1.6,-5.0,11.5),(3.6,-1.5,10.4),u),(7.2,18.5,5.0),(6.8,18.0,7),.9)
# ---- D : the AI reads ----
class Screen:
    spp=8
    def build(s):
        s.s=reset(*WH); fast(s.s,8); s.m=lab.scr(s.s,0); s.c=cam((0,-40,20),(0,0,20),42,1.); s.s.view_settings.look='AgX - Medium High Contrast'; s.i=[bpy.data.images.load('/home/claude/real/screen%d.png'%k,check_existing=True) for k in(0,10)]; s.n=next(n for n in s.m.node_tree.nodes if n.type=='TEX_IMAGE')
    def at(s,t):
        s.n.image=s.i[int(t>24.95)]; u=S5(t,21.6,26.6); y=36-19.5*36/40+2; tz=2+36-(19.5)*.9; P=mx((-15,-41,27),(-1.6,-13.5,tz+1.2),u); T=mx((0,0,17),(-.0,0,tz),u); look(s.c,P,T,mx((-2,0,22),(0,0,tz),u),mx(1.0,.55,u))
# ---- E : the message, and the part with two arms ----
class Arms:
    spp=6
    def build(s):
        s.s=reset(*WH); fast(s.s,6); s.m=mat('atoms',rough=.36,attr='col',eattr='emi',coat=.25); g=RG(6); s.bs=g.choice(list('ACGT'),80); s.N=np.arange(-40,40); X,R,I,N=mol.chain('9'); c=X.mean(0); V=np.linalg.svd(X-c,full_matrices=False)[2]; Y=(X-c)@V.T; V[2]*=np.sign(np.linalg.det(V)); Y=(X-c)@V.T
        s.Y=np.c_[Y[:,0]+8,Y[:,2],Y[:,1]]; s.R=R; s.I=I; bb=np.array([n in mol.BB or n in("O2'",) for n in N]); s.C=np.where(bb[:,None],[[.24,.10,.50]],[[.62,.48,.60]]); s.Y*=.60; s.R=s.R*.60; f1=s.Y[(I>=35)&(I<=41)].mean(0); f2=s.Y[(I>=86)&(I<=91)].mean(0); s.f=(f1,f2); d=f2-f1; s.yaw=[y for y in np.linspace(0,3.14,400) if abs(abs((d@rotv((0,0,1),y))[0])-47)<.4]; print('feet',f1.round(),f2.round(),'yaw',s.yaw[:1],s.yaw[-1:]); s.yaw=s.yaw[0]; s.r=None; s.a=None
        X0,R0,I0,N0=mol.chain('0',600,1100)                                              # soft shapes far behind: real ribosome RNA
        for k in range(3): Q=(X0-X0.mean(0))@rotv((0,0,1),k*1.9)*1.2+np.array([(-130,150,10)[k],260+60*k,(70,-40,150)[k]]); cloud('bg%d'%k,Q,R0*1.2,s.m,np.tile([.10,.17,.32],(len(Q),1)),np.zeros((len(Q),3)))
        world((.008,.014,.028),1.); area((90,-110,120),(0,0,10),70,4.2e5,(1,.92,.82)); area((-120,60,60),(0,0,10),80,7.5e5,(.30,.58,1.)); area((0,-60,-110),(0,0,0),60,8e4,(.6,.75,1.)); s.c=cam((0,-150,20),(0,0,0),55,1.)
    def at(s,t):
        e=S5(t,26.9,27.6); gold=S(t,34.40,34.62); sn=math.exp(-(t-34.42)*4) if t>=34.42 else 0; X=[];R=[];C=[];E=[]
        for k in s.N:
            q,r,st,bb,_=mol.dna([s.bs[k]],z=[0],th=[0]); w=st==0; q=q[w]; r=r[w]; b=bb[w]; q=q-q[b>0].mean(0); a=.16*math.sin(k*.5); dv=q[b==0].mean(0); q=q@rotv((0,0,1),math.atan2(dv[1],dv[0])-math.pi+a)          # one strand, laid out flat, letters standing up
            q=np.c_[q[:,2]*1.0,q[:,1],-q[:,0]]; x=k+.5; gap=0 if -4<=k<4 else (2.0 if k>=4 else -2.0)*e+(.0); g=(k//3 if k<-4 else (k-4)//3)
            q=q+np.array([x*6.35+gap,1.6*math.sin(k*.33),-13+1.3*math.sin(k*.45)]); red=-4<=k<4; g=((k-4)//3 if k>=4 else (k+4)//3-1); col=(TE if g%2 else IV); fl=math.exp(-((t-(26.35+(g+9)*.05))/.10)**2)*.8
            if red: col=mx(mx(col,RD,S(t,26.95,27.25)),GO,gold); em=col*(.55*S(t,26.95,27.25)+1.6*sn)
            else: em=col*fl
            X.append(q);R.append(r);C.append(np.where(b[:,None]>0,BL,col));E.append(np.where(b[:,None]>0,0.,em))
        X,R,C,E=map(np.concatenate,(X,R,C,E))
        if s.r: bpy.data.objects.remove(s.r)
        s.r=cloud('r',X,R,s.m,C,E)
        if t>29.2:
            u=S5(t,29.2,31.2); v=S5(t,32.5,34.42); z=mx(95,24,u); z=mx(z,LAND,v)+1.2*math.sin(t*1.6)*(1-v); yaw=s.yaw; K=rotv((0,0,1),yaw); m0=(s.f[0]+s.f[1])/2@K; Y=s.Y@K; roll=math.atan2((s.f[1]@K)[2]-(s.f[0]@K)[2],(s.f[1]@K)[0]-(s.f[0]@K)[0]); roll=(roll+math.pi/2)%math.pi-math.pi/2; Kr=rotv((0,1,0),-roll); Kr=Kr if abs(((s.f[1]-s.f[0])@K@Kr)[2])<abs(((s.f[1]-s.f[0])@K@Kr.T)[2]) else Kr.T; Y=Y@Kr; F1=(s.I>=33)&(s.I<=43); F2=(s.I>=84)&(s.I<=93); lo=lambda A,m:A[m][np.argsort(A[m][:,2])[:25]].mean(0); s.x=getattr(s,'x',None) or min(np.linspace(-.9,.9,181),key=lambda q:abs((lo(Y@rotv((0,1,0),q),F1)-lo(Y@rotv((0,1,0),q),F2))[2])+.02*abs(q)); Kx=rotv((0,1,0),s.x); Y=Y@Kx; l1,l2=lo(Y,F1),lo(Y,F2); dd=(l2-l1)*np.sign((l2-l1)[0]); th=math.atan2(dd[1],dd[0]); Kz=rotv((0,0,1),th); Kz=Kz if abs((dd@Kz)[1])<1e-3 else Kz.T; ty=.45*(1-v)+.6*(1-u); Y=Y@Kz; qq=rotv((0,1,0),.065); qq=qq if (np.array([1.,0,0])@qq)[2]>0 else qq.T; Y=Y@qq@rotv((0,0,1),ty); l1,l2=lo(Y,F1),lo(Y,F2); m0=(l1+l2)/2; 0 and print('feet',l1.round(1),l2.round(1),'tilt',round(s.x,2)); Y=Y+np.array([-m0[0],-m0[1]+1.5,z-m0[2]]); foot=((s.I>=33)&(s.I<=43))|((s.I>=84)&(s.I<=93)); ce=np.where(foot[:,None],GO*.9*(gold*.30+.7*sn),0.)
            if s.a: bpy.data.objects.remove(s.a)
            s.a=cloud('a',Y,s.R,s.m,s.C,ce)
        a=-.10+.05*(t-26); D=mx(74,152,S5(t,26.7,28.6)); D=mx(D,196,S5(t,29.3,31.8)); D=mx(D,172,S5(t,32.4,34.6)); zt=mx(-9,16,S5(t,29.3,31.8)); zt=mx(zt,8,S5(t,32.4,34.6)); P=np.array([D*math.sin(a),-D*math.cos(a),zt+D*.20]); look(s.c,P,(0,0,zt),(0,-4,mx(-8,2,S5(t,30,32))),.0075)
# ---- F : read in threes ----
class Threes:
    spp=8
    def build(s):
        s.s=reset(*WH); fast(s.s,8); s.m=mat('atoms',rough=.36,attr='col',eattr='emi',coat=.25); g=RG(12); s.bs=g.choice(list('ACGT'),66); s.X,s.R,s.st,s.bb,s.ix=mol.dna(s.bs,start=-33); s.o=None
        for k in range(5): Q=s.X@rotv((1,0,0),g.uniform(-1.2,1.2))@rotv((0,1,0),g.uniform(0,3))+np.array([-90-45*k,g.uniform(-70,70),g.uniform(-90,90)]); cloud('b%d'%k,Q,s.R,s.m,np.tile(BL*.5,(len(Q),1)),np.zeros((len(Q),3)))
        world((.008,.014,.028),1.); area((60,-70,60),(0,0,0),60,2.0e5,(1,.92,.82)); area((-60,60,20),(0,0,0),50,3.6e5,(.30,.58,1.)); area((-30,-50,-70),(0,0,0),40,5e4,(.6,.75,1.)); s.c=cam((78,-20,-14),(0,2,1.5),62,1.)
    def at(s,t):
        g=s.ix//3; w=-1+(t-38.0)*5.2+7; b=(TE[None]*(g%2)[:,None]+IV[None]*(1-g%2)[:,None]); on=np.exp(-((g-w)/.75)**2)+.42*(g<w)*(g%2); C=np.where(s.bb[:,None]>0,BL,b); E=np.where(s.bb[:,None]>0,0.,np.array([.03,.40,.55])*.85*on[:,None])
        if s.o: bpy.data.objects.remove(s.o)
        s.o=cloud('d',s.X,s.R*1.02,s.m,C,E); a=-.26+.10*(t-38); look(s.c,(92*math.cos(a),92*math.sin(a),-12+2.4*(t-38)),(0,2,1.5),(12,-3,1),.0075,.42)
LAND=float(os.environ.get('LAND','-2.6'))
SH=[(0,110,Phage,4),(110,326,Words,4),(326,664,Lab,6),(664,785,Screen,4),(785,1082,Arms,4),(1082,1136,lambda:Lab(False),6),(1136,1228,Threes,4),(1228,1308,Phage,4)]
def frames(a,b,st):
    F=set(range(a,b,st))|{b-1}
    if (a,b)==(110,326): F|=set(range(196,220))|set(range(266,292))
    if (a,b)==(785,1082): F|=set(range(1028,1044,2))
    if (a,b)==(664,785): F|={748,749}
    if (a,b)==(326,664): F|={452,453,569,570}
    return sorted(f for f in F if a<=f<b)
if __name__=='__main__':
    m=sys.argv[1]; os.makedirs(OUT,exist_ok=True)
    if m=='plan': print(sum(len(frames(a,b,s)) for a,b,_,s in SH),[(a,b,len(frames(a,b,s))) for a,b,_,s in SH])
    else:
        T=[float(x) for x in sys.argv[2].split(',')] if m=='still' else None
        for i,(a,b,K,st) in enumerate(SH):
            if T is None and len(sys.argv)>2 and str(i) not in sys.argv[2]: continue
            fs=frames(a,b,st) if T is None else [int(x*30) for x in T if a<=int(x*30)<b]; fs=[f for f in fs if T is not None or not os.path.exists(f'{OUT}/{f:04d}.png')]
            if not fs: continue
            k=K(); k.build()
            for f in fs: t0=time.time(); k.at(f/FPS); shoot(os.path.abspath(f'{OUT}/tmp.png') if T is None else os.path.abspath(f'st_{f:04d}.png')); T is None and os.replace(f'{OUT}/tmp.png',f'{OUT}/{f:04d}.png'); print('F',f,round(time.time()-t0,1),flush=True)
