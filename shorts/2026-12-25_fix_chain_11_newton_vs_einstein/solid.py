"""Solid, lit world for the hologram scenes: bent sheet, plasma Sun, rocky planet, black hole with bent light. Same camera as render3.cam()."""
import numpy as np, math, moderngl, cv2
W,H=1080,1920; CX,CY=540.,940.
FS='''#version 330
out vec4 o; uniform vec2 res; uniform vec2 jit; uniform float T,rot,k,t,sunR,plaR,bh,FOC,cy,sheet,lapGlow; uniform vec3 pla; uniform float sunZ; uniform int mode;
const float PI=3.14159265;
float h1(vec3 p){p=fract(p*.3183099+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
float n3(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(mix(mix(h1(i),h1(i+vec3(1,0,0)),f.x),mix(h1(i+vec3(0,1,0)),h1(i+vec3(1,1,0)),f.x),f.y),mix(mix(h1(i+vec3(0,0,1)),h1(i+vec3(1,0,1)),f.x),mix(h1(i+vec3(0,1,1)),h1(i+vec3(1,1,1)),f.x),f.y),f.z);}
float fbm(vec3 p){float a=.5,s=0.;for(int i=0;i<5;i++){s+=a*n3(p);p=p*2.03+7.1;a*=.5;}return s;}
float dent(float r){return -k*165./sqrt((r/84.)*(r/84.)+.55);}
float sh(vec2 p){return dent(length(p))-8.;}
vec3 toW(vec3 v){ // view (x right, y down, D near) -> world
  float ct=cos(T),st=sin(T),yr=v.y*ct+v.z*st,z=-v.y*st+v.z*ct; float c=cos(rot),s=sin(rot); return vec3(v.x*c+yr*s,-v.x*s+yr*c,z);}
float sph(vec3 ro,vec3 rd,vec3 c,float r){vec3 q=ro-c;float b=dot(q,rd),d=b*b-dot(q,q)+r*r;return d<0.?-1.:-b-sqrt(d);}
float hitSheet(vec3 ro,vec3 rd){ // height field inside a disc
  float t0=0.,t1=4000.; float top=2.; if(rd.z<0.)t0=max(t0,(top-ro.z)/rd.z); float tt=t0,pt=t0; float ph=1.;
  for(int i=0;i<110;i++){vec3 p=ro+rd*tt;float d=p.z-sh(p.xy); if(d<0.){for(int j=0;j<7;j++){float m=.5*(pt+tt);vec3 q=ro+rd*m;if(q.z-sh(q.xy)<0.)tt=m;else pt=m;}return tt;} pt=tt;tt+=clamp(d*.55,1.2,40.);if(tt>t1||(rd.z>0.&&p.z>10.))break;}return -1.;}
vec3 N(vec2 p){float r=length(p)+1e-4,e=.6;float dr=(dent(r+e)-dent(r-e))/(2.*e);vec2 g=p/r*dr;return normalize(vec3(-g,1.));}
float ln(float x,float w,float px){float d=abs(fract(x-.5)-.5);return smoothstep(w+px,w,d);}
vec3 L1=normalize(vec3(-.55,-.5,.9));
vec3 sheetCol(vec3 p,vec3 rd,vec3 sun,float dist){
  vec2 q=p.xy;float r=length(q);vec3 n=N(q);vec3 V=-rd;
  float br=.5+.5*n3(vec3(atan(q.y,q.x)*2.,r*.9,3.)); // turned metal
  vec3 base=mix(vec3(.0075,.0085,.0105),vec3(.0150,.0170,.0205),br);
  // engraved lines
  float px=dist/1250./42.*1.1; float gr=ln(r/42.,.020,px*1.3); float a=atan(q.y,q.x)/(2.*PI)*36.; float ga=ln(a,.020*42./max(r*2.*PI/36.,8.)*1.,dist/1250./max(r*2.*PI/36.,8.)*1.3); float g=max(gr,ga*smoothstep(20.,60.,r));
  vec3 c=base;
  // warm light from the Sun or the gas
  vec3 l=sun-p;float d2=dot(l,l);l=normalize(l);float nl=max(dot(n,l),0.);vec3 hv=normalize(l+V);float sp=pow(max(dot(n,hv),0.),70.);vec3 warm=mode==0?vec3(1.,.62,.26):vec3(1.,.66,.36);
  float fall=(mode==0?52000.:15000.)/(d2+9000.);float shd=1.;
  if(mode==0&&plaR>0.){vec3 o1=p+n*1.5;vec3 qq=pla-o1;float b=dot(qq,l);if(b>0.&&b*b<d2){float h=length(qq-l*b);shd=smoothstep(plaR*.72,plaR*1.25,h);}}
  c+=(base*2.6+.004)*warm*nl*fall*9.*shd+warm*sp*fall*.42*shd;
  // two long cool lamps far away
  vec3 rf=reflect(rd,n);float s1=smoothstep(.10,.0,abs(rf.x*.55+rf.y*.35-.32))*smoothstep(.1,.55,rf.z);float s2=smoothstep(.05,.0,abs(rf.x*.8-rf.y*.3+.52))*smoothstep(.15,.6,rf.z);
  c+=(s1*vec3(.30,.38,.50)+s2*vec3(.22,.30,.42))*(mode==0?.16:.09)*(.55+.45*br);
  float fr=pow(1.-max(dot(n,V),0.),4.);c+=fr*vec3(.07,.11,.17)*.45;
  c+=g*(mode==0?1.:.55)*(vec3(.026,.046,.072)+warm*nl*fall*.34*shd);
  c*=mix(1.,.35,smoothstep(90.,0.,r)*(mode==0?0.:1.));
  float e=smoothstep(560.,548.,r);c=mix(vec3(0.),c,e);c+=vec3(.50,.36,.20)*smoothstep(5.,0.,abs(r-553.))*(.18+.5*s1+.4*s2); return c;}
vec3 sunCol(vec3 n,vec3 V){float m=max(dot(n,V),0.);vec3 p=n*3.2+vec3(0,0,t*.10);float a=fbm(p+1.7*fbm(p*1.6+t*.07));float c2=fbm(n*11.+t*.16);float f=a*.75+c2*.45;vec3 c=mix(vec3(.62,.075,.005),vec3(1.,.40,.055),smoothstep(.34,.66,f));c=mix(c,vec3(1.,.86,.52),smoothstep(.62,.92,f));return c*(.28+.95*pow(m,.6))*1.25;}
vec3 rock(vec3 n,vec3 V,vec3 l){vec3 p=n*3.;float h=0.;vec3 q=n;float s=0.;
  float b=fbm(p*1.4)*.6;for(int i=0;i<9;i++){vec3 c=normalize(vec3(h1(vec3(i,1,2))-.5,h1(vec3(i,5,3))-.5,h1(vec3(i,7,9))-.5));float d=acos(clamp(dot(n,c),-1.,1.)),r=.16+.30*h1(vec3(i,3,8));b+=.42*(smoothstep(r*1.25,r,d)*smoothstep(r*.78,r,d))-.30*smoothstep(r,r*.6,d);}
  float e=.03;vec3 g=vec3(fbm((n+vec3(e,0,0))*4.2)-fbm(n*4.2),fbm((n+vec3(0,e,0))*4.2)-fbm(n*4.2),fbm((n+vec3(0,0,e))*4.2)-fbm(n*4.2))/e;vec3 nn=normalize(n-.22*(g-n*dot(g,n)));
  float d=max(dot(nn,l),0.);vec3 alb=mix(vec3(.30,.27,.25),vec3(.66,.60,.54),clamp(b,0.,1.));float rim=pow(1.-max(dot(n,V),0.),3.);return alb*(d*2.3*vec3(1.,.86,.68)+.05+.42*vec3(.62,.80,1.)*max(dot(nn,normalize(V+vec3(0,0,.7))),0.))+rim*vec3(.28,.42,.60)*.75;}
vec3 stars(vec3 d){vec3 c=vec3(0);for(int i=0;i<2;i++){vec3 p=d*(120.+90.*float(i));vec3 f=floor(p);float h=h1(f);if(h>.9935){float q=length(fract(p)-.5);c+=vec3(.8,.88,1.)*smoothstep(.22,.0,q)*(h-.9935)*120.;}}return c;}
vec3 gas(vec3 p,vec3 rd,float rs,out float al){float r=length(p.xy);float u=(r-rs*2.6)/(rs*5.4);if(u<0.||u>1.){al=0.;return vec3(0);}float an=atan(p.y,p.x);float w=t*3.4*pow(rs*3./r,1.5);float s=fbm(vec3(cos(an+w)*r/rs*.9,sin(an+w)*r/rs*.9,r/rs*2.6));float ring=.55+.45*sin(r/rs*9.+s*5.);float br=pow(1.-u,1.7)*smoothstep(0.,.05,u)*(.35+1.25*s)*ring;
  vec3 v=normalize(vec3(-p.y,p.x,0.));float dop=1.+.62*dot(v,-rd);br*=pow(dop,3.);vec3 c=mix(vec3(1.,.36,.08),vec3(1.,.86,.62),clamp(br*1.1+.35*(1.-u),0.,1.));al=clamp(br*1.5,0.,.96);return c*br*2.6;}
void main(){
  vec2 f=vec2(gl_FragCoord.x,res.y-gl_FragCoord.y)+jit;f*=vec2(1080.,1920.)/res;vec3 ro=toW(vec3(0,0,FOC)),rd=normalize(toW(vec3(f-vec2(540.,cy),-FOC)));
  vec3 col=vec3(.0055,.0065,.009);float dep=1e5; vec3 S=vec3(0,0,sunZ);
  if(mode==0){
    float ts=sph(ro,rd,S,sunR),tp=plaR>0.?sph(ro,rd,pla,plaR):-1.,th=hitSheet(ro,rd);
    if(th>0.){vec3 p=ro+rd*th;if(length(p.xy)<560.){col=sheetCol(p,rd,S+vec3(0,0,sunR*.4),th);dep=th;}else col+=stars(rd);}else col+=stars(rd);
    if(ts>0.&&ts<dep){vec3 n=normalize(ro+rd*ts-S);col=sunCol(n,-rd);dep=ts;}
    if(tp>0.&&tp<dep){vec3 q=ro+rd*tp,n=(q-pla)/plaR;col=rock(n,-rd,normalize(S+vec3(0,0,30.)-q));dep=tp;}
    vec3 oc=S-ro;float b=dot(oc,rd);float d=length(oc-rd*b);if(b<dep+sunR*2.)col+=vec3(1.,.48,.16)*(.34*exp(-max(d-sunR,0.)/20.)+.13*exp(-max(d-sunR,0.)/85.))*step(sunR*.98,d);
  }else{ // light bends round the hole: integrate each ray
    float rs=bh;vec3 p=ro,v=rd;float b=dot(-ro,rd);float bmin=length(ro+rd*b);bool hit=false;vec3 hitc=vec3(0);float soft=smoothstep(rs*17.,rs*8.,bmin);vec3 acc=vec3(0);float tr=1.;bool eaten=false;
    if(bmin<rs*17.){p=ro+rd*max(0.,b-rs*22.);vec3 h=cross(p,v);float h2=dot(h,h);
      for(int i=0;i<190;i++){float r=length(p);float ds=clamp(.09*r,.05*rs,1.2*rs);if(r<rs*4.)ds=min(ds,.16*rs);vec3 a=-1.5*rs*h2*p/pow(r,5.);vec3 np=p+v*ds;v+=a*ds*soft;float d0=p.z-sh(p.xy),d1=np.z-sh(np.xy);if(d0>0.&&d1<0.){vec3 q=mix(p,np,d0/(d0-d1));if(length(q.xy)<560.){vec3 eye=toW(vec3(0,0,FOC));hitc=sheetCol(q,normalize(v),vec3(0,0,24.),length(q-eye));hit=true;if(dep>1e4)dep=length(q-eye);break;}}if(p.z*np.z<0.){vec3 q=mix(p,np,p.z/(p.z-np.z));float al;vec3 g=gas(q,normalize(v),rs,al);if(al>0.){acc+=tr*g;tr*=1.-al;if(dep>1e4)dep=length(q-ro);}}p=np;r=length(p);if(r<rs*1.01){eaten=true;if(dep>1e4)dep=length(p-ro);break;}if(r>rs*24.&&dot(p,v)>0.)break;}
      rd=normalize(v);ro=p;}
    vec3 bgc=vec3(.0055,.0065,.009);if(hit)bgc=hitc;else if(!eaten){float th=hitSheet(ro,rd);if(th>0.){vec3 q=ro+rd*th;if(length(q.xy)<560.){bgc=sheetCol(q,rd,vec3(0,0,20.),length(q-toW(vec3(0,0,FOC))));if(dep>1e4)dep=length(q-toW(vec3(0,0,FOC)));}else bgc+=stars(rd);}else bgc+=stars(rd);}else bgc=vec3(0);
    col=acc+tr*bgc;if(!eaten)col+=vec3(1.,.50,.20)*.045*exp(-max(bmin-rs*3.,0.)/(rs*3.2));}
  o=vec4(col,dep);}'''
_c=None
def ctx():
    global _c
    if _c is None:
        c=moderngl.create_context(standalone=True,backend='egl'); p=c.program(vertex_shader='#version 330\nin vec2 p;void main(){gl_Position=vec4(p,0,1);}',fragment_shader=FS); b=c.buffer(np.array([-1,-1,3,-1,-1,3],'f4').tobytes()); _c=(c,p,c.vertex_array(p,[(b,'2f','p')]),{})
    return _c
def world(mode,T,rot,k,t,sunR=0.,sunZ=0.,pla=(0,0,0),plaR=0.,bh=20.,cy=CY,FOC=1250.,scale=1.,aa=1):
    """linear light (H,W,3) and distance from the eye (H,W)"""
    c,p,v,fb=ctx(); w,h=int(W*scale),int(H*scale)
    if (w,h) not in fb: fb[(w,h)]=c.framebuffer([c.texture((w,h),4,dtype='f4')])
    U=dict(res=(w,h),T=T,rot=rot,k=k,t=t,sunR=sunR,sunZ=sunZ,pla=tuple(map(float,pla)),plaR=plaR,bh=bh,cy=cy,FOC=FOC,mode=mode); f=fb[(w,h)]; f.use(); acc=0; dep=None
    for j in range(aa):
        U['jit']=((j+.5)/aa-.5,((j*.618)%1)-.5) if aa>1 else (0.,0.)
        for a,b in U.items():
            if a in p: p[a].value=b
        v.render(); d=np.frombuffer(f.read(components=4,dtype='f4'),'f4').reshape(h,w,4)[::-1]; acc=acc+d[...,:3]; dep=d[...,3] if dep is None else dep
    acc=np.ascontiguousarray(acc/aa)
    if scale!=1: acc=cv2.resize(acc,(W,H),interpolation=cv2.INTER_AREA if scale>1 else cv2.INTER_CUBIC); dep=cv2.resize(dep.copy(),(W,H),interpolation=cv2.INTER_NEAREST)
    return acc,dep.copy()
def film(x):
    """soft shoulder, slight contrast, sRGB"""
    x=np.clip(x,0,None); x=(x*(2.51*x+.03))/(x*(2.43*x+.59)+.14); return np.clip(x,0,1)**(1/2.2)*255
if __name__=='__main__':
    import time
    from PIL import Image
    t0=time.time(); a,d=world(0,1.02,.6,1.,3.,sunR=80,sunZ=-150,pla=(-250,190,-20),plaR=40); print('sheet',time.time()-t0)
    t0=time.time(); b,d2=world(1,.95,1.5,1.7,3.,bh=24.); print('hole',time.time()-t0)
    S=np.concatenate([film(a),film(b)],1); Image.fromarray(S.astype('u1')).save('solid.jpg',quality=92)
