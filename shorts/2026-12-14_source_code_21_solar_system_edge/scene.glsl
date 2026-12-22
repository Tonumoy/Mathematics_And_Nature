#version 330
uniform vec2 R; uniform float T;
uniform vec3 camPos; uniform vec3 camTgt; uniform float fov;
uniform float elong;   // 0 round bubble, 1 windsock
uniform float swirl;   // filament/vortex visibility
uniform float wind;    // solar wind streak visibility
uniform float shellB;  // shell brightness
uniform float dimAll;  // 0..1 darken for x-ray overlays
uniform float probeOn; uniform float pulse; // radio pulse radius (bubble units), <0 off
uniform float edgeFlash;
uniform vec3 vpos;     // voyager position
uniform float vscale; uniform float sunSize;
out vec4 o;
const float PI=3.14159265;
float h1(vec3 p){p=fract(p*0.3183099+.1);p*=17.0;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
float n3(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);
 return mix(mix(mix(h1(i),h1(i+vec3(1,0,0)),f.x),mix(h1(i+vec3(0,1,0)),h1(i+vec3(1,1,0)),f.x),f.y),
            mix(mix(h1(i+vec3(0,0,1)),h1(i+vec3(1,0,1)),f.x),mix(h1(i+vec3(0,1,1)),h1(i+vec3(1,1,1)),f.x),f.y),f.z);}
float fbm(vec3 p){float a=0.5,s=0.;for(int i=0;i<4;i++){s+=a*n3(p);p=p*2.03+vec3(1.7,9.2,3.1);a*=.5;}return s;}
// heliopause: nose toward +x. radius as function of x
float rad(vec3 p){
  float x=p.x;
  float nose=1.0;
  float tailLen=mix(0.0,2.6,elong);
  // for x<0 extend tail: radius shrinks slowly with -x for windsock; round = sphere
  float r;
  if(x>=0.){ r=nose; }
  else {
    float u=clamp(-x/max(tailLen,1e-3),0.,1.);
    float sock=nose*(1.0-0.22*u)*(1.0+0.08*sin(u*6.0));
    r=mix(nose, sock, step(0.001,elong));
  }
  return r;
}
float sdfBubble(vec3 p){
  float r=rad(p);
  float tailLen=mix(0.0,2.6,elong);
  vec3 q=p; float d;
  if(p.x>=0.){ d=length(p)-r; }
  else { float yz=length(p.yz); float x=-p.x;
    float cap = x-tailLen; // beyond tail end
    float side = yz - r;
    // round: sphere for x<0
    float sph=length(p)-1.0;
    float sock = (cap>0.)? length(vec2(max(side,0.),cap))+min(max(side,cap),0.) : side;
    d=mix(sph, sock, smoothstep(0.,0.15,elong)); }
  // scallops
  float sc=0.035*(fbm(normalize(p+1e-4)*5.0+vec3(0,0,T*0.03))-0.5);
  return d+sc;
}
// voyager sdf (local units, metres-ish)
float sdCyl(vec3 p, float r, float h){vec2 d=abs(vec2(length(p.xz),p.y))-vec2(r,h);return min(max(d.x,d.y),0.)+length(max(d,0.));}
float sdBox(vec3 p, vec3 b){vec3 q=abs(p)-b;return length(max(q,0.))+min(max(q.x,max(q.y,q.z)),0.);}
float sdCap(vec3 p, vec3 a, vec3 b, float r){vec3 pa=p-a, ba=b-a; float h=clamp(dot(pa,ba)/dot(ba,ba),0.,1.); return length(pa-ba*h)-r;}
int vmat;
float voyager(vec3 p){
  // dish: paraboloid shell opening toward +y? we point dish toward -sun later via rotation; local dish axis = +y
  float r=length(p.xz);
  float yd=0.12*r*r; // paraboloid
  float dish=max(abs(p.y-0.55-yd)-0.03, r-1.85);
  float bus=max(sdCyl(p-vec3(0,0.15,0),0.95,0.24), dot(vec2(abs(atan(p.z,p.x))),vec2(0)) -1.);
  // decagon: approximate with cylinder + flats
  float ang=atan(p.z,p.x); float seg=2.*PI/10.; float a2=mod(ang+seg*0.5,seg)-seg*0.5; vec2 rr=vec2(cos(a2),sin(a2))*length(p.xz);
  bus=max(rr.x-0.9, abs(p.y-0.15)-0.24);
  float feed=sdCap(p,vec3(0,0.6,0),vec3(0,1.5,0),0.05);
  float strut=min(sdCap(p,vec3(1.2,0.75,0),vec3(0,1.5,0),0.02),sdCap(p,vec3(-0.6,0.75,1.04),vec3(0,1.5,0),0.02));
  strut=min(strut,sdCap(p,vec3(-0.6,0.75,-1.04),vec3(0,1.5,0),0.02));
  float mag=sdCap(p,vec3(0,0.1,0.9),vec3(0.3,-0.2,6.5),0.03);
  float rtgBoom=sdCap(p,vec3(-0.8,0.0,-0.4),vec3(-3.0,-0.3,-1.6),0.05);
  float rtg=1e9; for(int i=0;i<3;i++){ vec3 c=mix(vec3(-1.6,-0.1,-0.85),vec3(-2.8,-0.28,-1.5),float(i)/2.); rtg=min(rtg,max(sdCap(p,c-vec3(0.0,0.12,0),c+vec3(0.0,0.12,0),0.1), -sdCap(p,c-vec3(0.0,0.2,0),c+vec3(0.0,0.2,0),0.06))); }
  float sciBoom=sdCap(p,vec3(0.8,0.0,-0.4),vec3(2.4,-0.2,-1.4),0.06);
  float plat=sdBox(p-vec3(2.6,-0.2,-1.5),vec3(0.35,0.25,0.3));
  float d=dish; vmat=0;
  if(bus<d){d=bus;vmat=1;}
  if(min(feed,strut)<d){d=min(feed,strut);vmat=2;}
  float thin=min(min(mag,rtgBoom),min(sciBoom,plat)); if(thin<d){d=thin;vmat=2;}
  if(rtg<d){d=rtg;vmat=3;}
  return d;
}
mat3 vrot(){ // dish axis +y should point toward Sun (origin) from vpos
  vec3 y=normalize(-vpos); vec3 x=normalize(cross(y,vec3(0.2,0.3,1.0))); vec3 z=cross(x,y); return mat3(x,y,z);
}
vec3 vlocal(vec3 p){ mat3 m=vrot(); vec3 q=(p-vpos)/vscale; return vec3(dot(q,m[0]),dot(q,m[1]),dot(q,m[2])); }
float vmap(vec3 p){ return voyager(vlocal(p))*vscale; }
vec3 vnorm(vec3 p){ float e=vscale*0.01; vec2 k=vec2(1,-1);
  return normalize(k.xyy*vmap(p+k.xyy*e)+k.yyx*vmap(p+k.yyx*e)+k.yxy*vmap(p+k.yxy*e)+k.xxx*vmap(p+k.xxx*e)); }
vec3 stars(vec3 rd){
  vec3 c=vec3(0);
  for(int i=0;i<2;i++){ float s=180.+i*260.; vec3 q=rd*s; vec3 id=floor(q); float h=h1(id+float(i)*7.);
    if(h>0.985){ vec3 f=fract(q)-0.5; float d=length(f); c+=vec3(0.8+0.2*h1(id+3.),0.85,1.0)*smoothstep(0.12,0.0,d)*(h-0.985)*60.; } }
  float mw=pow(max(0.,1.-abs(dot(rd,normalize(vec3(0.3,1.0,-0.2))))),6.);
  c+=vec3(0.10,0.09,0.14)*mw*fbm(rd*6.)*1.4;
  return c;
}
void main(){
  vec2 uv=(gl_FragCoord.xy-0.5*R)/R.y;
  vec3 ro=camPos; vec3 f=normalize(camTgt-camPos); vec3 rgt=normalize(cross(f,vec3(0,1,0))); vec3 up=cross(rgt,f);
  vec3 rd=normalize(f*fov+uv.x*rgt+uv.y*up);
  vec3 col=stars(rd)*(0.6+0.4*(1.-dimAll));
  // interstellar haze (outside, bluish, flowing -x)
  // ---- probe
  float tHit=1e9; vec3 pc=vec3(0);
  if(probeOn>0.5){
    // bounding sphere
    vec3 oc=ro-vpos; float br=7.5*vscale; float b=dot(oc,rd); float c=dot(oc,oc)-br*br; float hdisc=b*b-c;
    if(hdisc>0.){ float t=max(-b-sqrt(hdisc),0.); float tmax=-b+sqrt(hdisc);
      for(int i=0;i<90;i++){ float d=vmap(ro+rd*t); if(d<vscale*0.002){tHit=t;break;} t+=d; if(t>tmax)break; } }
  }
  // ---- volume: march bubble shell + wind + sun
  float tFar=min(tHit,40.0);
  float t=0.0; vec3 acc=vec3(0); float trans=1.0;
  // start near camera; adaptive step based on distance to shell
  for(int i=0;i<84;i++){
    vec3 p=ro+rd*t; if(t>tFar)break;
    float d=sdfBubble(p);
    float ad=abs(d);
    float w=0.026+0.014*fbm(p*3.0);
    float shell=exp(-ad*ad/(w*w));
    // texture: streaky plasma
    vec3 nrm=normalize(p+1e-4);
    float tex=fbm(p*9.0+vec3(-T*0.05,0,0))*0.8+fbm(p*42.0+vec3(-T*0.1,T*0.02,0))*0.5+fbm(p*170.0+vec3(T*0.2,0,0))*0.35; tex=tex*tex;
    float inside=step(d,0.);
    vec3 cIn=vec3(1.0,0.45,0.22), cOut=vec3(0.2,0.6,1.0);
    vec3 sc=mix(cOut,cIn,smoothstep(0.03,-0.03,d));
    float lim=1.0-abs(dot(nrm,rd)); float em=shell*(0.02+max(tex-0.12,0.0)*1.3)*(0.35+2.2*lim*lim)*shellB*(1.0+2.5*edgeFlash);
    // filament vortex near the nose-flank
    if(swirl>0.001){
      vec3 sw=vec3(0.053,0.774,0.631); vec3 q=p-sw; vec3 ax=normalize(sw); vec3 e1=normalize(cross(ax,vec3(1,0,0))); vec3 e2=cross(ax,e1); float ang=atan(dot(q,e2),dot(q,e1)); float rr=length(q-ax*dot(q,ax));
      float spiral=sin(ang*2.0-rr*28.0+T*0.8);
      float fil=exp(-ad*ad/(0.025*0.025))*smoothstep(0.3,0.03,length(q))*smoothstep(0.75,1.0,spiral)*(0.5+fbm(p*25.0));
      acc+=trans*vec3(0.55,0.95,1.0)*fil*swirl*(0.4+fbm(p*30.0))*0.05;
    }
    // solar wind streaks inside: radial, moving outward
    float r0=length(p);
    if(wind>0.001 && inside>0.5){
      vec3 dir=nrm; float st=n3(dir*60.0)*n3(dir*23.0+5.);
      float flow=0.5+0.5*sin(r0*30.0-T*6.0+st*20.);
      float ws=pow(st,2.0)*flow*wind*1.6/(1.0+r0*r0*4.0);
      acc+=trans*vec3(1.0,0.75,0.4)*ws*0.05;
    }
    // outside haze
    acc+=trans*(1.-inside)*vec3(0.04,0.09,0.2)*0.006*(0.5+fbm(p*2.0+vec3(T*0.05,0,0)));
    // sun
    // radio pulse
    if(pulse>0.){ float pr=abs(r0-pulse); acc+=trans*vec3(0.6,0.9,1.0)*exp(-pr*pr/(0.0025*0.0025))*0.035*smoothstep(0.0,0.1,pulse); }
    acc+=trans*sc*em*0.03;
    trans*=1.0-clamp(shell*0.02,0.,0.2);
    float stp=clamp(ad*0.5,0.004,0.12);
    // near camera tiny steps if camera is very close (closeups)
    stp=max(stp, 0.0015);
    t+=stp;
  }
  col=col*trans+acc;
  { float tb=max(dot(-ro,rd),0.); vec3 cp=ro+rd*tb; float dm=length(cp); float occl=(tb<tHit)?1.0:0.0;
    float sz=sunSize;
    col+=occl*vec3(1.0,0.86,0.62)*(sz*sz*0.9/(dm*dm+sz*sz*0.02)+ sz*0.25/(dm+sz*0.5)); }
  // planets orbits (Earth 1/121, Neptune 30/121) faint rings in plane y=0
  if(abs(rd.y)>1e-4){ float tp=-ro.y/rd.y; if(tp>0. && tp<tHit){ vec3 p=ro+rd*tp; float r=length(p.xz);
    float pw=max(0.0006, tp*0.0012);
    col+=vec3(0.35,0.6,1.0)*0.5*exp(-pow((r-30./121.)/pw,2.))*(1.-dimAll*0.7);
    col+=vec3(0.4,0.8,1.0)*0.9*exp(-pow((r-1./121.)/pw,2.))*(1.-dimAll*0.7);
  }}
  // probe shading
  if(tHit<1e8){
    vec3 p=ro+rd*tHit; vec3 n=vnorm(p); vec3 l=normalize(-p); vec3 v=-rd;
    vec3 lp=vlocal(p); voyager(lp); int m=vmat;
    vec3 alb = (m==0)? vec3(0.88,0.89,0.9)*(0.92+0.08*step(0.5,fract(atan(lp.z,lp.x)*4.77))) : (m==1)? vec3(0.55,0.45,0.25)*(0.8+0.4*n3(lp*6.)) : (m==3)? vec3(0.42,0.42,0.45): vec3(0.45,0.45,0.48);
    float dif=max(dot(n,l),0.);
    float rim=pow(1.-max(dot(n,v),0.),3.);
    vec3 glowDir=normalize(vpos); // shell glow behind probe
    float bounce=max(dot(n,glowDir),0.);
    float spec=pow(max(dot(reflect(-l,n),v),0.),40.)*(m==0?0.6:0.3);
    float amb=(m==0)?0.42:0.08; vec3 pcol=alb*(dif*vec3(1.0,0.95,0.88)*1.2+vec3(0.55,0.62,0.8)*amb+bounce*vec3(1.0,0.7,0.6)*0.25)+rim*vec3(1.0,0.6,0.3)*0.5+spec;
    col=mix(col, pcol, 1.0);
    col+=acc*0.15;
  }
  col*=1.0-0.55*dimAll;
  // tonemap + vignette
  col=1.0-exp(-col*1.7); float lum=dot(col,vec3(0.3,0.59,0.11)); col=mix(vec3(lum),col,1.25);
  col=pow(col,vec3(0.92));
  float vg=1.0-0.35*dot(uv*vec2(1.3,0.9),uv*vec2(1.3,0.9));
  o=vec4(col*vg,1);
}
