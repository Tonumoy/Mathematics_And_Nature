"""Earth, Sun and the ring of 365 days. One fragment shader, light in linear units. Units: ring radius = 100.
Earth on the ring is drawn far bigger than true size (said in the description)."""
import numpy as np, moderngl, cv2, math
from PIL import Image
W,H=1080,1920
FS='''#version 330
out vec4 o; uniform vec2 res,jit; uniform vec3 ro,ta,upv,E,sunP; uniform float foc,ER,spin,T,sunR,ringA,frac,gapA,glowA,tilesN,leap,leapH,starA,cityA,haze,expo; uniform float hw,gateA,gateH; uniform vec3 moonP; uniform float moonR;
uniform sampler2D day,night,cloud,spec,moon;
const float PI=3.14159265;
float h1(vec3 p){p=fract(p*.3183099+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
float n3(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(mix(mix(h1(i),h1(i+vec3(1,0,0)),f.x),mix(h1(i+vec3(0,1,0)),h1(i+vec3(1,1,0)),f.x),f.y),mix(mix(h1(i+vec3(0,0,1)),h1(i+vec3(1,0,1)),f.x),mix(h1(i+vec3(0,1,1)),h1(i+vec3(1,1,1)),f.x),f.y),f.z);}
float fbm(vec3 p){float a=.5,s=0.;for(int i=0;i<5;i++){s+=a*n3(p);p=p*2.03+7.1;a*=.5;}return s;}
float sph(vec3 r,vec3 d,vec3 c,float R){vec3 q=r-c;float b=dot(q,d),h=b*b-dot(q,q)+R*R;return h<0.?-1.:-b-sqrt(h);}
vec2 uvS(vec3 n){return vec2(atan(n.y,n.x)/(2.*PI)+.5,.5-asin(clamp(n.z,-1.,1.))/PI);}
vec4 tx(sampler2D s,vec2 u,float l){return textureLod(s,u,l);}
vec3 lin(vec3 c){return pow(c,vec3(2.2));}
vec3 stars(vec3 d){vec3 c=vec3(0);for(int i=0;i<3;i++){vec3 p=d*(70.+75.*float(i));vec3 f=floor(p);float h=h1(f+float(i)*9.);if(h>.984){vec3 q=fract(p)-.5-.25*(vec3(h1(f+1.),h1(f+2.),h1(f+3.))-.5);float b=pow((h-.984)/.016,5.);c+=mix(vec3(1.,.82,.65),vec3(.7,.84,1.),h1(f+4.))*smoothstep(.16,0.,length(q))*(.10+1.3*b);}}
 float m=fbm(d*3.+2.);float band=exp(-pow(dot(d,normalize(vec3(.35,-.5,.8)))*3.2,2.));c+=band*vec3(.012,.013,.020)*smoothstep(.3,.75,m)*1.6;return c;}
vec3 tilt(vec3 n){float a=radians(-23.44);n=vec3(n.x*cos(a)+n.z*sin(a),n.y,-n.x*sin(a)+n.z*cos(a));float c=cos(spin),s=sin(spin);return vec3(c*n.x+s*n.y,-s*n.x+c*n.y,n.z);}
vec3 earth(vec3 p,vec3 rd,float lod){vec3 n=(p-E)/ER,V=-rd,l=normalize(sunP-E);vec3 m=tilt(n);vec2 u=uvS(m);
 vec3 dc=lin(tx(day,u,lod).rgb);float sp=tx(spec,u,lod).r;float cl=tx(cloud,uvS(tilt(n)+vec3(0)) ,lod).r;float cs=tx(cloud,u+vec2(.0022,.0012),lod).r;
 float nl=dot(n,l);float d=smoothstep(-.06,.30,nl)*max(nl+.05,0.);float tw=exp(-pow((nl-.02)/.10,2.));
 float g=dot(dc,vec3(.33));dc=mix(vec3(g),dc,1.25);
 vec3 c=dc*(1.-.45*cs)*2.5*d; vec3 h=normalize(l+V);c+=(1.-sp)*0.+sp*pow(max(dot(n,h),0.),110.)*vec3(1.,.88,.7)*.45*step(0.,nl)*(1.-cl);
 c=mix(c,vec3(1.,.98,.95)*(2.1*d)+vec3(1.,.50,.26)*tw*.15,smoothstep(.10,.95,cl)*.9); c+=vec3(1.,.40,.16)*tw*.025;
 vec3 nt=lin(tx(night,u,lod).rgb);float ci=max(nt.r*1.15-nt.b*.75,0.);float nk=smoothstep(.06,-.16,nl);
 c+=nk*(vec3(1.,.62,.26)*pow(ci,.85)*7.*cityA*(1.-.65*cl)+mix(vec3(g),dc,.45)*vec3(.055,.080,.135)*.95+vec3(.010,.015,.028)*cl*1.5);
 float fr=pow(1.-max(dot(n,V),0.),3.2);c+=fr*mix(vec3(.02,.05,.12),vec3(.25,.55,1.25),smoothstep(-.25,.35,nl))*1.0;return c;}
vec3 sunc(vec3 n,vec3 V){float m=max(dot(n,V),0.);vec3 p=n*3.2+vec3(0,0,T*.08);float a=fbm(p+1.7*fbm(p*1.6+T*.06));float b=fbm(n*13.+T*.12);float f=a*.75+b*.45;vec3 c=mix(vec3(.9,.13,.01),vec3(1.,.48,.08),smoothstep(.34,.66,f));c=mix(c,vec3(1.,.90,.6),smoothstep(.6,.9,f));return c*(.45+1.*pow(m,.6))*2.6;}
// the ring: one tile per day, dark metal, thin lit edges. angle 0 = lap complete; tile k covers k/365.2422 .. (k+1)/365.2422
vec4 ring(vec3 p,vec3 rd,float dist){float r=length(p.xy);float q=(r-100.)/hw;if(abs(q)>1.3||ringA<=0.)return vec4(0);
 float a=fract(atan(p.y,p.x)/(2.*PI));float d=a*365.2422;float px=dist/foc*1.1;float k=floor(d);float f=fract(d);float tw=2.*PI*r/365.2422;bool gap=d>=365.;
 float e=min(min(f,(gap?.2422:1.)-f)*tw,(1.-abs(q))*hw);float cov=1.-smoothstep(1.-px/hw,1.+px/hw,abs(q));
 float body=smoothstep(.02,.02+px*1.5,e-.03);float edge=body*exp(-max(e-.05,0.)/max(.055,px*.9));float thin=clamp(tw/(px*9.),0.,1.);
 float mon=mod(floor(k/30.44),2.);vec3 l=normalize(sunP+vec3(0,0,6.)-p),V=-rd;vec3 n=normalize(vec3((h1(vec3(k,1.,2.))-.5)*.05,(h1(vec3(k,5.,2.))-.5)*.05,1.));
 float br=.6+.4*n3(vec3(r*7.,a*900.,k));float sp=pow(max(dot(normalize(l+V),n),0.),26.);float fr=pow(1.-max(dot(V,n),0.),4.);
 vec3 c=vec3(.016,.020,.028)*(1.+.5*mon)*br+vec3(1.,.62,.30)*sp*.55*br+vec3(.05,.09,.16)*fr*.8;
 float run=smoothstep(frac+.0001,frac-.0001,a);float head=exp(-max(frac-a,0.)*55.);
 vec3 tc=vec3(.10,.62,.78);c+=run*glowA*tc*((.07+.55*head)*body+edge*thin*(.55+1.6*head)+(1.-thin)*.22);c+=(1.-run)*edge*thin*vec3(.35,.42,.52)*.22;
 float al=cov*ringA*mix(1.,body,thin);
 if(gap){c=mix(vec3(1.,.13,.03),vec3(1.,.60,.18),leap)*(.55+edge*1.6+.2*sin(T*5.))*gapA;al=cov*body*ringA*step(.001,gapA);}
 return vec4(c,al);}
vec3 gateL(vec3 ro,vec3 rd,float dep){if(gateA<=0.||abs(rd.y)<1e-5)return vec3(0);float t=-ro.y/rd.y;if(t<0.||t>dep)return vec3(0);vec3 p=ro+rd*t;float x=(p.x-100.)/hw;float px=t/foc/hw;if(p.x<0.||p.z<0.)return vec3(0);float w=max(.012,px);
 float post=exp(-pow((abs(x)-1.)/w,2.))*exp(-p.z/(gateH*.9))+exp(-pow((abs(x)-1.)/.09,2.))*.16*exp(-p.z/gateH);float sheet=step(abs(x),1.)*(.20*exp(-p.z/(gateH*.10))+.030*exp(-p.z/(gateH*.7)))*(.75+.5*n3(vec3(x*14.,p.z*1.1-T*1.6,3.)));float ln=step(abs(x),1.)*exp(-p.z/max(.05,px*hw*1.4))*1.5;
 return vec3(1.,.60,.20)*(post*2.2+sheet+ln)*gateA;}
void main(){vec2 f=(vec2(gl_FragCoord.x,res.y-gl_FragCoord.y)+jit)/res*vec2(1080.,1920.);vec3 F=normalize(ta-ro),R=normalize(cross(F,upv)),U=cross(R,F);vec3 rd=normalize(F*foc+R*(f.x-540.)+U*(960.-f.y));
 vec3 c=stars(rd)*starA;float dep=1e6;
 float ts=sph(ro,rd,sunP,sunR);if(ts>0.){vec3 n=normalize(ro+rd*ts-sunP);c=sunc(n,-rd);dep=ts;}
 vec3 os=sunP-ro;float bs=dot(os,rd);float ds=length(os-rd*bs);if(bs>0.){float x=max(ds-sunR,0.)/sunR;c+=vec3(1.,.52,.18)*(.55*exp(-x*3.2)+.13*exp(-x*.75));}
 float te=ER>0.?sph(ro,rd,E,ER):-1.;float tm=moonR>0.?sph(ro,rd,moonP,moonR):-1.;
 if(tm>0.&&tm<dep){vec3 n=(ro+rd*tm-moonP)/moonR;c=lin(texture(moon,uvS(n.yxz)).rgb)*2.6*(max(dot(n,normalize(sunP-moonP)),0.)+.03);dep=tm;}
 if(te>0.&&te<dep){float px=te/foc/ER;c=earth(ro+rd*te,rd,clamp(log2(px*4096./6.283)+.0,0.,6.));dep=te;}
 // thin air round the Earth
 if(ER>0.){vec3 q=E-ro;float b=dot(q,rd);if(b>0.&&(te<0.)){float d=length(q-rd*b)/ER;vec3 n=normalize(ro+rd*b-E);float nl=dot(n,normalize(sunP-E));float a=exp(-(d-1.)/.016)*.95+exp(-(d-1.)/.06)*.16;if(b<dep)c+=a*mix(vec3(.010,.03,.08),mix(vec3(1.1,.42,.12),vec3(.22,.55,1.3),smoothstep(-.05,.40,nl)),smoothstep(-.42,.12,nl))*1.5;}}
 if(ringA>0.&&abs(rd.z)>1e-5){float t=-ro.z/rd.z;if(t>0.&&t<dep){vec4 g=ring(ro+rd*t,rd,t);c=mix(c,g.rgb,g.a);}}
 c+=gateL(ro,rd,dep);
 // the extra tile that drops in
 if(leapH>=0.&&abs(rd.z)>1e-5){float t=(leapH-ro.z)/rd.z;if(t>0.&&t<dep){vec3 p=ro+rd*t;float r=length(p.xy);float a=fract(atan(p.y,p.x)/(2.*PI)+.5)-.5;float q=(r-100.)/hw,tw=2.*PI*r/365.2422;float d=a*365.2422+.5;if(abs(q)<1.&&d>0.&&d<1.){float e=min(min(d,1.-d)*tw,(1.-abs(q))*hw);c=mix(c,vec3(1.,.62,.18)*1.6,smoothstep(0.,.06,e-.05)*leap);}}}
 o=vec4(c*expo,dep);}'''
class World:
    def __init__(s,aa=2):
        s.c=c=moderngl.create_context(standalone=True,backend='egl'); s.p=c.program(vertex_shader='#version 330\nin vec2 p;void main(){gl_Position=vec4(p,0,1);}',fragment_shader=FS)
        s.v=c.vertex_array(s.p,[(c.buffer(np.array([-1,-1,3,-1,-1,3],'f4').tobytes()),'2f','p')]); s.fb=c.framebuffer([c.texture((W,H),4,dtype='f4')]); s.aa=aa
        for i,(n,m) in enumerate((('day','RGB'),('night','RGB'),('cloud','L'),('spec','L'),('moon','RGB'))):
            im=Image.open(f'e_{n}.png').convert(m); t=c.texture(im.size,len(m),im.tobytes()); t.build_mipmaps(); t.filter=(moderngl.LINEAR_MIPMAP_LINEAR,moderngl.LINEAR); t.repeat_x=True; t.repeat_y=False; t.use(i); s.p[n]=i
    def draw(s,**k):
        U=dict(hw=4.,gateA=0.,gateH=9.,upv=(0,0,1),foc=1500.,E=(100,0,0),ER=0.,spin=0.,T=0.,sunP=(0,0,0),sunR=9.,ringA=0.,frac=0.,gapA=1.,glowA=1.,tilesN=365.,leap=0.,leapH=-1.,starA=1.,cityA=1.,haze=0.,expo=1.,moonP=(0,0,0),moonR=0.); U.update(k); U['res']=(W,H); s.k=U
        for n,v in U.items():
            if n in s.p: s.p[n].value=tuple(map(float,v)) if hasattr(v,'__len__') else float(v)
        s.fb.use(); a=0
        for j in range(s.aa):
            s.p['jit'].value=((j+.5)/s.aa-.5,((j*.618+.25)%1)-.5); s.v.render(); d=np.frombuffer(s.fb.read(components=4,dtype='f4'),'f4').reshape(H,W,4)[::-1]; a=a+d[...,:3]
        s.dep=d[...,3]; return np.nan_to_num(np.ascontiguousarray(a/s.aa))
    def proj(s,p):
        k=s.k; ro,ta,up=[np.array(k[n],float) for n in('ro','ta','upv')]; F=ta-ro; F/=np.linalg.norm(F); R=np.cross(F,up); R/=np.linalg.norm(R); U=np.cross(R,F); q=np.array(p,float)-ro; z=q@F; return 540+k['foc']*(q@R)/z,960-k['foc']*(q@U)/z,z
def grade(x,vig=.35):
    s=cv2.resize(x,(W//4,H//4),interpolation=cv2.INTER_AREA); h=np.clip(s-.75,0,5); b=sum(cv2.GaussianBlur(h,(0,0),g)*k for g,k in((2.5,.16),(9,.12),(30,.10))); x=x+cv2.resize(b,(W,H),interpolation=cv2.INTER_LINEAR)
    x=np.clip(x,0,None); x=(x*(2.51*x+.03))/(x*(2.43*x+.59)+.14); x=np.clip(x,0,1)**(1/2.2); return x*VG(vig)*255
_y,_x=np.mgrid[0:H,0:W].astype('f4')
def VG(v): return (1-v*np.clip(((_x-540)/1000)**2+((_y-960)/1500)**2,0,1))[...,None]
if __name__=='__main__':
    import time; w=World(); o=[]
    def P(a,r=100,z=0): return (r*math.cos(a),r*math.sin(a),z)
    e=-.10; f=1+e/(2*math.pi); L=dict(gateA=1.,frac=f-.0003,sunR=9.)
    for kw in (dict(ro=P(e-.17,104,9.5),ta=P(e+.03,99.5,3.4),E=P(e,100,4.4),ER=4.,spin=3.55,foc=1500,hw=3.2,**L),
               dict(ro=P(e-.12,113,8.),ta=P(e+.035,97,4.2),E=P(e,100,4.6),ER=4.2,spin=4.2,foc=1300,hw=3.2,**L),
               dict(ro=P(.17,103,7.5),ta=P(-.05,99.6,3.6),E=P(e,100,4.4),ER=4.,spin=1.4,foc=1500,hw=3.2,**L),
               dict(ro=(0,-190,230),ta=(0,-8,0),E=P(-1.),ER=4.5,spin=0,frac=1-1./6.283,foc=1000,sunR=14,gateA=1.)):
        t0=time.time(); im=grade(w.draw(ringA=1.,**kw)); print(time.time()-t0); o.append(im)
    Image.fromarray(np.hstack(o).clip(0,255).astype('u1')).resize((1840,818)).save('w.jpg',quality=92)
