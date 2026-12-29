"""Renderer: thousands of solid ants on real-looking ground. Low sun with a shadow map, soft contact shadows, glowing scent trail,
depth of field, bloom, film grade. Units: 1 = one ant."""
import numpy as np, moderngl, cv2, math
W,H=1080,1920
NOISE='''
float h21(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h21(i),h21(i+vec2(1,0)),f.x),mix(h21(i+vec2(0,1)),h21(i+vec2(1,1)),f.x),f.y);}
float gh(vec2 p){return .55*(vn(p*.11)-.5)+.22*(vn(p*.37+7.)-.5);}
'''
AV='''#version 330
in vec3 v;in vec3 n;in float p;in float a; in vec4 ip; in vec4 ic; // x,y,heading,phase | tint,glow,scale,lift
uniform mat4 VP;uniform mat4 SM;uniform vec3 cam; out vec3 wp;out vec3 wn;out vec4 sp;out float al;flat out vec4 kc;out vec3 lo;flat out float prt;
'''+NOISE+'''
vec3 rot(vec3 q,vec3 h,float yaw,float roll){q-=h; float c=cos(roll),s=sin(roll); q=vec3(q.x,c*q.y-s*q.z,s*q.y+c*q.z); c=cos(yaw);s=sin(yaw); q=vec3(c*q.x-s*q.y,s*q.x+c*q.y,q.z); return q+h;}
void main(){ vec3 q=v,m=n; int k=int(p+.5); prt=p;
 if(k>=1&&k<=6){ int i=(k-1)/2; float sd=((k-1)%2==0)?1.:-1.; vec3 h=vec3(i==0?.135:(i==1?.045:-.035),sd*.049,.13);
   float ph=ip.w+(((i+((k-1)%2))%2==0)?0.:3.14159); float yaw=.36*cos(ph)*sd*(i==2?.8:1.); float lf=max(0.,sin(ph)); q=rot(q,h,-yaw,sd*.22*lf); m=rot(m,vec3(0),-yaw,sd*.22*lf); }
 if(k==7||k==8){ float sd=k==7?1.:-1.; vec3 h=vec3(.355,sd*.04,.215); float y=.28*sin(ip.w*.43+sd*1.3+ic.x*9.)*sd; float r=sd*.10*sin(ip.w*.61+sd); q=rot(q,h,y,r); m=rot(m,vec3(0),y,r); }
 if(k==0||k==9){ q.z+=.006*sin(ip.w*2.); if(q.x<-.19){float b=.05*sin(ip.w)*(-.19-q.x);q.y+=b;} if(q.x>.22) q.y+=.05*sin(ip.w+.6)*(q.x-.22);}
 lo=q; float s=ic.z; q*=s; float c=cos(ip.z),z=sin(ip.z); vec3 w=vec3(c*q.x-z*q.y+ip.x,z*q.x+c*q.y+ip.y,q.z);
 float e=.35; vec2 gx=vec2(gh(ip.xy+vec2(e,0))-gh(ip.xy-vec2(e,0)),gh(ip.xy+vec2(0,e))-gh(ip.xy-vec2(0,e)))/(2.*e); w.z+=gh(ip.xy)+dot(gx,w.xy-ip.xy)+ic.w;
 wn=vec3(c*m.x-z*m.y,z*m.x+c*m.y,m.z); wn=normalize(wn-vec3(gx*wn.z,0)*.8); wp=w; al=a; kc=ic; sp=SM*vec4(w,1); gl_Position=VP*vec4(w,1);}'''
LIGHT='''
uniform vec3 sun;uniform vec3 cam;uniform vec3 fogc;uniform float fogd;uniform sampler2DShadow shm; uniform vec4 spot;
float pool(vec2 p){return mix(spot.w,1.,exp(-pow(length(p-spot.xy)/spot.z,3.)));}
float shadow(vec4 s,float b){vec3 c=s.xyz/s.w*.5+.5; if(c.x<0.||c.x>1.||c.y<0.||c.y>1.) return 1.; float r=0.; for(int i=-1;i<2;i++)for(int j=-1;j<2;j++) r+=texture(shm,vec3(c.xy+vec2(i,j)*1.3/3072.,c.z-b)); return r/9.;}
vec3 env(vec3 d){ float u=d.z*.5+.5; vec3 c=mix(vec3(.10,.065,.04),vec3(.34,.42,.55),smoothstep(.45,1.,u)); c+=vec3(1.9,1.55,1.15)*smoothstep(.80,.96,dot(d,normalize(vec3(sun.xy*.8,.9))));c+=vec3(.5,.7,1.)*.8*smoothstep(.86,.97,dot(d,normalize(vec3(-sun.y,sun.x,.7)))); return c;}
vec3 fog(vec3 c,vec3 w){float d=length(w-cam); return mix(c,fogc,1.-exp(-pow(d*fogd,2.)));}
'''
AF='''#version 330
in vec3 wp;in vec3 wn;in vec4 sp;in float al;flat in vec4 kc;in vec3 lo;flat in float prt;out vec4 o;'''+LIGHT+NOISE+'''
void main(){ vec3 N=normalize(wn),V=normalize(cam-wp); if(length(cam-wp)<9.){vec3 q=lo*170.; N=normalize(N+.16*(vec3(vn(q.xy+q.z),vn(q.yz+3.+q.x),vn(q.zx+5.+q.y))-.5));} if(dot(N,V)<0.) N=normalize(N-V*dot(N,V)*1.02);
 vec3 bc=mix(vec3(.105,.026,.010),vec3(.040,.012,.008),smoothstep(.0,1.,kc.x)); if(prt<.5){ bc=mix(bc,bc*vec3(.42,.38,.40),smoothstep(-.17,-.24,lo.x)); bc*=.86+.28*vn(lo.xy*150.)*1.; float g=0.; for(int i=0;i<4;i++) g+=exp(-pow((lo.x+.255+.06*float(i))/.007,2.)); bc=mix(bc,vec3(.23,.10,.035),g*.55*step(lo.x,-.2)); }
 else if(prt<6.5) bc=mix(bc*1.15,vec3(.20,.075,.028),smoothstep(.45,1.,al)); else if(prt<8.5) bc*=1.25; else bc=vec3(.34,.19,.08);
 if(prt<.5){ vec3 e=vec3(lo.x-.318,abs(lo.y)-.078,lo.z-.205); bc=mix(vec3(.006),bc,smoothstep(.0085,.0115,length(e))); bc*=mix(1.,.72,smoothstep(.20,.30,lo.x)); bc*=.80+.4*vn(vec2(lo.x*60.,lo.z*240.+lo.y*240.));}
 float sh=shadow(sp,.0012); float nl=max(dot(N,sun),0.); vec3 R=reflect(-V,N); float F=.055+.75*pow(1.-max(dot(N,V),0.),4.6); float hs=pow(max(dot(N,normalize(sun+V)),0.),90.); float ao=mix(.35,1.,smoothstep(.02,.24,wp.z-gh(wp.xy)));
 vec3 c=bc*(vec3(3.5,2.75,1.95)*nl*sh*1.15+mix(vec3(.30,.20,.12),vec3(.42,.52,.70),N.z*.5+.5)*ao); c+=bc*vec3(3.,1.2,.45)*pow(max(dot(-V,sun),0.)*.5+.5,3.)*.5*sh; // light through the shell
 c+=env(R)*F*ao*(.45+.55*sh)+vec3(1.6,1.35,1.)*hs*1.1*sh;
 vec3 gc=vec3(1.,.36,.04); c=mix(c,gc*(vec3(3.5,2.75,1.95)*nl*sh*.42+.20*ao+.10)+vec3(1.6,1.35,1.)*hs*.5*sh+env(R)*F*.5,min(1.,kc.y*1.7)); c+=gc*pow(1.-max(dot(N,V),0.),2.5)*.7*kc.y;
 c*=mix(pool(wp.xy),1.,kc.y); o=vec4(fog(c,wp),1.);}'''
GV='''#version 330
in vec2 v;uniform mat4 VP;uniform mat4 SM;uniform vec2 org;out vec3 wp;out vec4 sp;'''+NOISE+'''
void main(){vec2 q=v+org; wp=vec3(q,gh(q)); sp=SM*vec4(wp,1); gl_Position=VP*vec4(wp,1);}'''
GF='''#version 330
in vec3 wp;in vec4 sp;out vec4 o;uniform sampler2D gt;uniform sampler2D ph;uniform sampler2D ct;uniform vec4 pb;uniform vec4 cb;uniform float glow;uniform float dark;uniform float T;'''+LIGHT+NOISE+'''
vec3 tx(vec2 p){vec3 c=pow(texture(gt,p/17.).rgb,vec3(2.2)); float l=dot(c,vec3(.33)); return mix(vec3(l),c,.72);}
void main(){ vec2 p=wp.xy; vec2 w=p; float m=smoothstep(.35,.65,vn(p*.07+3.)); vec3 a=mix(tx(w),tx(mat2(.8,-.6,.6,.8)*w*1.13+4.7),m);
 float e=.045; float l0=dot(tx(w),vec3(.33)),lx=dot(tx(w+vec2(e,0)),vec3(.33)),ly=dot(tx(w+vec2(0,e)),vec3(.33)); float dd=length(wp-cam); float k=1.7*exp(-dd*.035);
 vec2 g=vec2(gh(p+vec2(.1,0))-gh(p-vec2(.1,0)),gh(p+vec2(0,.1))-gh(p-vec2(0,.1)))/.2; vec3 N=normalize(vec3(-g*2.-vec2(lx-l0,ly-l0)*k/e*.09,1.));
 float nr=exp(-pow(length(wp-cam)/7.,2.)); a=mix(vec3(.30,.19,.095),a,.62-.30*nr); a*=mix(1.,.55+1.5*dot(tx(p*4.7+2.),vec3(.33))/.33*.5,nr)*mix(.55,1.1,vn(p*.09))*.62; float sh=shadow(sp,.0009); float ao=1.-.62*texture(ct,(p-cb.xy)/cb.zw+.5).r; 
 vec3 c=a*(vec3(3.5,2.75,1.95)*max(dot(N,sun),0.)*sh+vec3(.36,.42,.52)*(.6+.4*N.z))*ao; c*=dark;
 float s=texture(ph,(p-pb.xy)/pb.zw+.5).r; float nr2=exp(-pow(length(wp-cam)/7.,2.)); float gr=mix(.6+.8*l0/.5,.85,nr2*.8); vec3 gc=mix(vec3(.02,.42,.50),vec3(.35,1.,.86),smoothstep(.2,1.,s)); float puff=.82+.18*vn(p*1.7-vec2(0,T*.6)); c=mix(c,c*vec3(.5,.7,.75),min(1.,s*glow)*.55)+gc*s*glow*1.25*gr*puff*(1.-.62*nr)*mix(1.,.7+.6*vn(p*vec2(1.1)+T*.25),nr)*mix(.55,1.,sh);
 o=vec4(fog(c,wp),1.);}'''
QV='#version 330\nin vec2 v;out vec2 uv;void main(){uv=v*.5+.5;gl_Position=vec4(v,0,1);}'
def look(e,t,up=(0,0,1)):
    e,t=np.array(e,float),np.array(t,float); f=t-e; f/=np.linalg.norm(f); s=np.cross(f,up); s/=np.linalg.norm(s); u=np.cross(s,f); M=np.eye(4); M[0,:3]=s;M[1,:3]=u;M[2,:3]=-f; M[:3,3]=-M[:3,:3]@e; return M
def persp(fy,a,n,f): t=1/math.tan(math.radians(fy)/2); return np.array([[t/a,0,0,0],[0,t,0,0],[0,0,(f+n)/(n-f),2*f*n/(n-f)],[0,0,-1,0]])
def ortho(r,n,f): return np.array([[1/r,0,0,0],[0,1/r,0,0],[0,0,-2/(f-n),-(f+n)/(f-n)],[0,0,0,1]])
class R:
    def __init__(s,scale=1.,ground='ground.png'):
        s.c=c=moderngl.create_context(standalone=True,backend='egl'); s.w,s.h=int(W*scale)//2*2,int(H*scale)//2*2; s.sc=scale
        s.pa=c.program(vertex_shader=AV,fragment_shader=AF); s.pg=c.program(vertex_shader=GV,fragment_shader=GF)
        s.ps=c.program(vertex_shader=AV,fragment_shader='#version 330\nin vec3 wp;void main(){}')
        s.sh=c.depth_texture((3072,3072)); s.sh.compare_func='<='; s.fs=c.framebuffer(depth_attachment=s.sh)
        s.ms=c.framebuffer([c.renderbuffer((s.w,s.h),4,samples=4,dtype='f2')],c.depth_renderbuffer((s.w,s.h),samples=4)); s.col=c.texture((s.w,s.h),4,dtype='f2'); s.dep=c.depth_texture((s.w,s.h)); s.fb=c.framebuffer([s.col],s.dep)
        s.L={}
        for n in('hi','mid','lo'):
            d=np.load(f'ant_{n}.npz'); vb=c.buffer(np.concatenate([d['v'],d['n'],d['p'][:,None],d['a'][:,None]],1).astype('f4').tobytes()); ib=c.buffer(d['f'].astype('i4').tobytes()); it=c.buffer(reserve=8000*32)
            s.L[n]=(c.vertex_array(s.pa,[(vb,'3f 3f 1f 1f','v','n','p','a'),(it,'4f 4f/i','ip','ic')],ib),c.vertex_array(s.ps,[(vb,'3f 12x 1f 4x','v','p'),(it,'4f 4f/i','ip','ic')],ib),it)
        g=cv2.cvtColor(cv2.imread(ground),cv2.COLOR_BGR2RGB); g=cv2.resize(g,(2048,2048),interpolation=cv2.INTER_AREA); s.gt=c.texture((2048,2048),3,g.tobytes()); s.gt.build_mipmaps(); s.gt.anisotropy=8; s.gt.repeat_x=s.gt.repeat_y=True
        import warnings; warnings.simplefilter('ignore')
        a=np.sign(np.linspace(-1,1,420))*np.abs(np.linspace(-1,1,420))**2.2*150; X,Y=np.meshgrid(a,a); i=np.arange(419*420).reshape(419,420)[:,:-1].ravel(); s.gv=c.vertex_array(s.pg,[(c.buffer(np.stack([X,Y],-1).astype('f4').tobytes()),'2f','v')],c.buffer(np.stack([i,i+1,i+420,i+1,i+421,i+420],1).astype('i4').tobytes()))
        s.ph=c.texture((512,512),1,dtype='f4'); s.ct=c.texture((1024,1024),1,dtype='f1')
        for t in(s.ph,s.ct): t.filter=(moderngl.LINEAR,)*2; t.repeat_x=t.repeat_y=False
    def draw(s,ants,cam,tgt,fov=38,scent=None,sbox=(0,0,60,60),glow=0.,sun=(-.62,.45,.50),dark=1.,fog=((.035,.028,.024),.014),focus=None,ap=0.,T=0.,shr=None,up=(0,0,1),expo=1.,vig=.5,seed=0,spot=(0,0,30,.12)):
        """ants: N x 8 (x,y,heading,phase,tint,glow,scale,lift)"""
        c=s.c; ants=np.asarray(ants,'f4').reshape(-1,8); cam=np.array(cam,float); tgt=np.array(tgt,float); sun=np.array(sun,float); sun/=np.linalg.norm(sun)
        V=look(cam,tgt,up); P=persp(fov,W/H,.12,400); VP=P@V; D=np.linalg.norm(cam-tgt); r=shr or min(48,max(3.5,D*.85)); f=(tgt-cam)/D; cen=np.array([tgt[0],tgt[1],0.])
        SM=ortho(r,1,220)@look(cen+sun*110,cen,(0,0,1)); q=np.c_[ants[:,:2],np.full(len(ants),.15),np.ones(len(ants))]@VP.T; w=np.maximum(q[:,3],.05); vis=(np.abs(q[:,0])<w*1.1+1.6)&(np.abs(q[:,1])<w*1.1+1.6)&(q[:,3]>-.8)
        o_=np.argsort(w); ants=ants[o_]; w=w[o_]; vis=vis[o_]
        near=np.abs(ants[:,:2]-cen[:2]).max(1)<r*1.4; px=s.h/2/math.tan(math.radians(fov)/2)/w; lod=np.where(px>190,0,np.where(px>46,1,2)); S={}; K_={}
        for k,n in enumerate(('hi','mid','lo')):
            a=ants[(vis|near)&(lod==k)]; b=ants[vis&(lod==k)]; m=np.concatenate([b,ants[~vis&near&(lod==k)]]); S[n]=(len(b),len(m)); K_['_'+n]=m.astype('f4'); 
            if len(m): s.L[n][2].write(m.astype('f4').tobytes())
        S={'hi':S['hi'],'lo':S['lo'],'mid':S['mid']}; N_=list(S); S.update(K_)
        for p in(s.pa,s.pg,s.ps):
            for n,v in(('VP',VP.T),('SM',SM.T),('cam',cam),('sun',sun),('spot',spot),('fogc',fog[0]),('fogd',fog[1])):
                if n in p: p[n].write(np.asarray(v,'f4').tobytes())
        s.ps['VP'].write(SM.T.astype('f4').tobytes())
        # soft contact shadows under each ant, drawn as a texture around the target
        cs=max(12.,min(120.,D*2.6)); ct=np.zeros((512,512),'f4'); u=((ants[:,:2]-cen[:2])/cs+.5)*512; pr=512/cs; ok=(u>-9).all(1)&(u<521).all(1)
        if pr>2:
            for (x,y),h,sc in zip(u[ok],ants[ok,2],ants[ok,6]): cv2.ellipse(ct,((float(x-.05*pr*math.cos(h)),float(y-.05*pr*math.sin(h))),(float(.86*pr*sc),float(.30*pr*sc)),math.degrees(h)),1.,-1)
            ct=cv2.GaussianBlur(ct,(0,0),max(.8,.13*pr))
        else: np.add.at(ct,(u[ok,1].astype(int).clip(0,511),u[ok,0].astype(int).clip(0,511)),.35); ct=cv2.GaussianBlur(ct,(0,0),.9)
        s.ct.write((cv2.resize(ct.clip(0,1),(1024,1024))*255).astype('u1').tobytes())
        if scent is not None: s.ph.write(cv2.resize(scent.astype('f4'),(512,512)).tobytes())
        c.enable(moderngl.DEPTH_TEST); s.fs.use(); s.fs.clear(depth=1.); c.viewport=(0,0,3072,3072)
        for n in N_:
            if S[n][1]:
                if n=='mid': s.L['lo'][2].write(S['_mid'].tobytes()); s.L['lo'][1].render(instances=S[n][1]); (s.L['lo'][2].write(S['_lo'].tobytes()) if len(S['_lo']) else None)
                else: s.L[n][1].render(instances=S[n][1])
        s.ms.use(); c.viewport=(0,0,s.w,s.h); s.ms.clear(*fog[0],1.,depth=1.); s.sh.use(0); s.gt.use(1); s.ph.use(2); s.ct.use(3)
        s.pg['shm']=0; s.pa['shm']=0; s.pg['gt']=1; s.pg['ph']=2; s.pg['ct']=3; s.pg['pb']=tuple(map(float,sbox)); s.pg['cb']=(cen[0],cen[1],cs,cs); s.pg['glow']=float(glow); s.pg['dark']=float(dark); s.pg['T']=float(T); s.pg['org']=(float(cen[0]),float(cen[1])); 
        for n in ('hi','mid','lo'):
            if S[n][0]: s.L[n][0].render(instances=S[n][0])
        s.gv.render()
        c.copy_framebuffer(s.fb,s.ms); im=np.clip(np.nan_to_num(np.frombuffer(s.col.read(),'f2').reshape(s.h,s.w,4)[::-1,:,:3].astype('f4'),nan=.05,posinf=8.),0,8); s.VP=VP
        if ap>0:
            z=np.frombuffer(s.dep.read(),'f4').reshape(s.h,s.w)[::-1]; z=2*.12*400/(400.12-(2*z-1)*399.88); fo=focus or D; coc=np.clip(ap*np.abs(1/fo-1/z)*fo*s.h/1920*(1.),0,22*s.sc); coc=cv2.GaussianBlur(coc,(0,0),3*s.sc)
            lv=[im]+[cv2.GaussianBlur(im,(0,0),q*s.sc) for q in(2.2,5,11)]; th=[0,2.2*s.sc,5*s.sc,11*s.sc]; o=lv[3].copy()
            for k in(2,1,0): m=np.clip((coc-th[k])/(th[k+1]-th[k]),0,1)[...,None]; o=lv[k]*(1-m)+o*m if k==2 else np.where((coc<th[k+1])[...,None],lv[k]*(1-m)+lv[k+1]*m,o)
            im=o
        im=im*expo; q=cv2.resize(np.maximum(im-.95,0),(s.w//4,s.h//4),interpolation=cv2.INTER_AREA); bl=sum(cv2.GaussianBlur(q,(0,0),g*s.sc)*k for g,k in((3,.5),(9,.4),(26,.35))); im=im+cv2.resize(bl,(s.w,s.h))
        x=im*.72; im=(x*(2.51*x+.03))/(x*(2.43*x+.59)+.14); im=np.clip(im,0,1)**(1/2.2); L=im@np.array([.3,.59,.11],'f4'); im=L[...,None]+(im-L[...,None])*1.10
        yy,xx=np.mgrid[0:s.h,0:s.w].astype('f4'); r2=((xx/s.w-.5)*1.15)**2+((yy/s.h-.5)*1.)**2; im*=(1-vig*np.clip(r2*2.1,0,1)**1.1)[...,None]
        im+=np.random.default_rng(seed).normal(0,.008,(s.h,s.w,1)).astype('f4'); return (np.clip(im,0,1)*255).astype('u1')
    def proj(s,p):
        q=s.VP@np.r_[p,1.]; return (q[0]/q[3]*.5+.5)*W,(.5-q[1]/q[3]*.5)*H,q[3]
