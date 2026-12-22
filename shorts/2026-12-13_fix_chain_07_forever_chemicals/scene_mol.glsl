#version 330
// FIX CHAIN #7 forever chemicals - own raymarched scene. mode 0 = kitchen (pan, egg, glass), mode 1 = PFAS molecule close-up
uniform vec2 R; uniform float T; uniform vec3 camPos; uniform vec3 camTgt; uniform float fov;
uniform float mode; uniform float coat; uniform vec3 eggPos; uniform float eggStick; uniform float dots;
uniform float filt; uniform float filtFill; uniform float drip; uniform float fstrip; uniform float pd; uniform float glowF; uniform float steam;
out vec4 fc;
#define PI 3.14159265
float h11(float n){return fract(sin(n)*43758.5453);}
float h21(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
float n2(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h21(i),h21(i+vec2(1,0)),f.x),mix(h21(i+vec2(0,1)),h21(i+vec2(1,1)),f.x),f.y);}
float fbm(vec2 p){float s=0.,a=.5;for(int i=0;i<4;i++){s+=a*n2(p);p*=2.03;a*=.5;}return s;}
float sdBox(vec3 p,vec3 b){vec3 q=abs(p)-b;return length(max(q,0.))+min(max(q.x,max(q.y,q.z)),0.);}
float sdCap(vec3 p,vec3 a,vec3 b,float r){vec3 pa=p-a,ba=b-a;float h=clamp(dot(pa,ba)/dot(ba,ba),0.,1.);return length(pa-ba*h)-r;}
float smin(float a,float b,float k){float h=clamp(.5+.5*(b-a)/k,0.,1.);return mix(b,a,h)-k*h*(1.-h);}
// ---------------- kitchen
// materials: 1 counter 2 pan body 3 handle 4 egg white 5 yolk 6 glass 7 water 8 filter
vec2 kitchen(vec3 p){
  vec2 r=vec2(p.y,1.);
  // pan
  float rr=length(p.xz);
  float side=max(abs(rr-(9.0+0.5*clamp(p.y,0.,2.6)))-0.16,abs(p.y-1.45)-1.15);
  float base=max(rr-9.15,abs(p.y-0.38)-0.22);
  float pan=min(side,base);
  pan=min(pan,sdCap(p,vec3(9.3,2.55,0),vec3(9.3,2.55,0),0.28));
  if(pan<r.x) r=vec2(pan,2.);
  vec3 hp=p-vec3(16.5,3.0,0.);float a=-0.12;hp.xy=mat2(cos(a),-sin(a),sin(a),cos(a))*hp.xy;
  float hd=sdBox(hp,vec3(6.6,0.42,0.75))-0.3;
  if(hd<r.x) r=vec2(hd,3.);
  // egg
  vec3 e=p-eggPos;float ang=atan(e.z,e.x);
  float rad=3.3+0.35*sin(ang*3.+1.)+0.2*sin(ang*7.);
  float wd=max(length(e.xz)-rad+0.25,abs(e.y)-0.02)-0.3;
  if(wd<r.x) r=vec2(wd,4.);
  vec3 ye=(e-vec3(0.4,0.2,-0.3))/vec3(1.25,0.8,1.25);float yd=(length(ye)-1.)*0.8;
  if(yd<r.x) r=vec2(yd,5.);
  // glass of water
  vec3 g=p-vec3(-15.5,0.,7.);float gr=length(g.xz);
  float gd=max(gr-3.3,abs(g.y-0.25)-0.25);
  if(gd<r.x) r=vec2(gd,6.);
  // filter cartridge above glass
  if(filt>0.01){
    vec3 f=g-vec3(0.,9.8+ (1.-filt)*14.,0.);
    float fd=max(length(f.xz)-2.6,abs(f.y)-2.4)-0.15;
    if(fd<r.x) r=vec2(fd,8.);
  }
  return r;
}
// ---------------- molecule (PTFE/PFAS-like chain: carbon zigzag spine + 2 F per C, helical twist)
// materials: 10 carbon 11 fluorine 12 bond 13 Pd fibre 14 H bubble
vec2 molecule(vec3 p){
  vec2 r=vec2(1e9,0.);
  float bnd=length(p)-15.;if(bnd>1.) return vec2(bnd,0.);
  float rot=T*0.25;mat2 m=mat2(cos(rot),-sin(rot),sin(rot),cos(rot));
  vec3 q=p;float tl=1.05;q.xy=mat2(cos(tl),-sin(tl),sin(tl),cos(tl))*q.xy;q.xz=m*q.xz;
  for(int i=0;i<9;i++){
    float fi=float(i);
    float x=(fi-4.)*1.45;
    float tw=fi*0.42;
    vec3 c=vec3(x,0.42*(mod(fi,2.)*2.-1.),0.);
    c.yz=mat2(cos(tw),-sin(tw),sin(tw),cos(tw))*c.yz;
    float dc=length(q-c)-0.62; if(dc<r.x) r=vec2(dc,10.);
    if(i<8){float xn=(fi-3.)*1.45;float twn=(fi+1.)*0.42;vec3 cn=vec3(xn,0.42*(mod(fi+1.,2.)*2.-1.),0.);cn.yz=mat2(cos(twn),-sin(twn),sin(twn),cos(twn))*cn.yz;
      float db=sdCap(q,c,cn,0.17);if(db<r.x) r=vec2(db,12.);}
    for(int k=0;k<2;k++){
      float s=float(k)*2.-1.;
      vec3 dir=normalize(vec3(0.,c.y*1.6,s*1.4));
      dir.yz=mat2(cos(tw*.3),-sin(tw*.3),sin(tw*.3),cos(tw*.3))*dir.yz;
      // strip: fluorine k of atom i leaves when fstrip passes its threshold
      float th=h11(fi*7.+float(k)*3.1)*0.9+0.05;
      float go=clamp((fstrip-th)*6.,0.,1.);
      vec3 fpos=c+dir*(1.25+go*go*5.)+vec3(0.,go*go*1.5,0.);
      float fr=0.78*(1.-go*0.55);
      float df=length(q-fpos)-fr; if(df<r.x) r=vec2(df,11.);
      float dbb=sdCap(q,c,c+dir*1.25*(1.-go),0.13*(1.-go)); if(dbb<r.x) r=vec2(dbb,12.);
    }
  }
  if(pd>0.01){
    for(int j=0;j<5;j++){float fj=float(j);
      vec3 a=vec3(-7.,-6.6-fj*0.18+ (1.-pd)*-10.,-1.5+fj*0.5),b=vec3(7.,-6.2-fj*0.15+(1.-pd)*-10.,-1.2+fj*0.45);
      float d=sdCap(p,a,b,0.09);if(d<r.x) r=vec2(d,13.);}
    for(int j=0;j<14;j++){float fj=float(j);
      float ph=fract(T*0.35+h11(fj*3.3));
      vec3 bp=vec3(-5.+10.*h11(fj*1.7),-6.+ph*10.,-2.+4.*h11(fj*5.1));
      float d=length(p-bp)-0.22*pd*(1.-ph*0.5);if(d<r.x) r=vec2(d,14.);}
  }
  return r;
}
vec2 map(vec3 p){return mode<0.5?kitchen(p):molecule(p);}
vec3 nrm(vec3 p){vec2 e=vec2(0.002,0);return normalize(vec3(map(p+e.xyy).x-map(p-e.xyy).x,map(p+e.yxy).x-map(p-e.yxy).x,map(p+e.yyx).x-map(p-e.yyx).x));}
float shadow(vec3 ro,vec3 rd){float res=1.,t=0.05;for(int i=0;i<40;i++){float h=map(ro+rd*t).x;res=min(res,10.*h/t);t+=clamp(h,0.05,1.5);if(res<0.01||t>40.)break;}return clamp(res,0.,1.);}
float ao(vec3 p,vec3 n){float o=0.,s=1.;for(int i=1;i<5;i++){float h=0.18*float(i);o+=(h-map(p+n*h).x)*s;s*=.7;}return clamp(1.-1.6*o,0.,1.);}
vec3 env(vec3 d){ // warm kitchen bokeh environment for reflections/background
  vec3 c=mix(vec3(0.012,0.016,0.03),vec3(0.05,0.045,0.06),smoothstep(-0.2,0.6,d.y));
  float w=pow(max(dot(d,normalize(vec3(-0.6,0.55,0.5))),0.),24.);
  c+=vec3(1.0,0.62,0.32)*w*1.6;
  c+=vec3(0.25,0.55,1.0)*pow(max(dot(d,normalize(vec3(0.7,0.3,-0.6))),0.),30.)*0.8;
  return c;
}
void main(){
  vec2 uv=(gl_FragCoord.xy-0.5*R)/R.y;
  vec3 ww=normalize(camTgt-camPos),uu=normalize(cross(ww,vec3(0,1,0))),vv=cross(uu,ww);
  vec3 rd=normalize(uv.x*uu+uv.y*vv+fov*ww);
  vec3 ro=camPos;
  float t=0.;vec2 h=vec2(0.);bool hit=false;
  float tmax=mode<0.5?160.:80.;
  for(int i=0;i<110;i++){h=map(ro+rd*t);if(h.x<0.002*t){hit=true;break;}t+=h.x*0.95;if(t>tmax)break;}
  vec3 col;
  // backgrounds
  if(mode<0.5){
    vec3 bg=vec3(0.018,0.02,0.035)+vec3(0.06,0.04,0.03)*smoothstep(-0.3,0.5,uv.y);
    // soft bokeh lights behind
    for(int i=0;i<9;i++){float fi=float(i);vec2 c=vec2(h11(fi*4.1)*1.2-0.6,0.2+h11(fi*9.3)*0.6);
      bg+=mix(vec3(1.,.55,.25),vec3(.3,.6,1.),h11(fi*2.))*0.09*smoothstep(0.09,0.02,length(uv-c));}
    col=bg;
  } else {
    col=mix(vec3(0.01,0.015,0.04),vec3(0.03,0.07,0.12),smoothstep(-0.8,0.8,uv.y));
    for(int i=0;i<14;i++){float fi=float(i);vec2 c=vec2(h11(fi*4.1)*1.4-0.7,h11(fi*9.3)*1.8-0.9);c.y+=0.03*sin(T*0.4+fi);
      col+=vec3(0.2,0.8,0.7)*0.05*smoothstep(0.06,0.0,length(uv-c));}
  }
  if(hit){
    vec3 p=ro+rd*t,n=nrm(p);float m=h.y;
    vec3 L=normalize(vec3(-0.55,0.8,0.45));vec3 L2=normalize(vec3(0.7,0.35,-0.6));
    float sh=mode<0.5?shadow(p+n*0.02,L):1.;float oc=mode<0.5?ao(p,n):0.85+0.15*n.y;
    float dif=max(dot(n,L),0.)*sh;float dif2=max(dot(n,L2),0.);
    vec3 refl=reflect(rd,n);float fre=pow(1.-max(dot(n,-rd),0.),5.);
    vec3 alb=vec3(0.5);float spec=0.3,rough=32.,met=0.;
    if(m<1.5){ // counter: dark stone
      float g=fbm(p.xz*0.35);alb=mix(vec3(0.018,0.018,0.02),vec3(0.06,0.055,0.05),g)*(0.7+0.6*smoothstep(0.55,0.75,fbm(p.xz*1.3)));spec=0.5;rough=40.;
      // wet drip trail from pan to glass
      if(drip>0.01){float tr=abs(p.z-6.*smoothstep(-6.,-15.,p.x)-0.5*sin(p.x*0.7))-0.35;float on=step(p.x,-9.)*step(-9.-drip*6.5,p.x);alb=mix(alb,vec3(0.02),on*smoothstep(0.2,0.,tr));spec+=on*smoothstep(0.2,0.,tr)*1.2;}
    } else if(m<2.5){ // pan: steel -> PTFE coat
      float inside=step(length(p.xz),9.0+0.5*p.y-0.05)*step(p.y,2.5);
      vec3 steel=vec3(0.55,0.56,0.58)*(0.85+0.15*n2(p.xz*6.));
      float scr=smoothstep(0.92,1.,n2(vec2(atan(p.z,p.x)*40.,length(p.xz)*1.5)));steel*=1.-0.25*scr;
      vec3 ptfe=vec3(0.035,0.037,0.045)+vec3(0.01)*n2(p.xz*30.);
      float c=inside*smoothstep(coat*11.-0.8,coat*11.-2.2,length(p.xz));
      alb=mix(steel,ptfe,c);met=mix(1.,0.2,c);spec=mix(0.9,0.7,c);rough=mix(60.,140.,c);
      // burnt egg residue when stuck & uncoated
      float burn=eggStick*(1.-c)*inside*smoothstep(4.2,2.5,length(p.xz-eggPos.xz))*step(p.y,0.75);
      alb=mix(alb,vec3(0.22,0.13,0.05),burn*0.8);
    } else if(m<3.5){alb=vec3(0.03,0.028,0.03);spec=0.35;rough=40.;}
    else if(m<4.5){alb=mix(vec3(0.95,0.94,0.9),vec3(0.75,0.55,0.3),eggStick*smoothstep(2.,3.6,length(p.xz-eggPos.xz)));spec=0.45;rough=50.;}
    else if(m<5.5){alb=vec3(1.0,0.62,0.08);spec=0.5;rough=40.;}
    else if(m<6.5){alb=vec3(0.15,0.2,0.25);spec=1.;rough=120.;}
    else if(m<8.5){alb=vec3(0.04,0.04,0.05)+vec3(0.0,0.25,0.22)*filtFill*(0.5+0.5*n2(p.xy*4.));spec=0.3;rough=30.;}
    else if(m<10.5){alb=vec3(0.13,0.13,0.15);spec=0.6;rough=50.;}
    else if(m<11.5){alb=vec3(0.55,0.95,0.6);spec=0.8;rough=70.;}
    else if(m<12.5){alb=vec3(0.45,0.45,0.5);spec=0.4;}
    else if(m<13.5){alb=vec3(0.8,0.8,0.85);met=1.;spec=1.;rough=100.;}
    else {alb=vec3(0.7,0.9,1.);spec=1.;}
    vec3 lc=vec3(1.0,0.84,0.66)*2.4,lc2=vec3(0.35,0.6,1.0)*0.9;
    if(mode>0.5){lc=vec3(0.9,0.95,1.)*1.6;}
    vec3 diff=alb*(dif*lc+dif2*lc2+vec3(0.06,0.065,0.08)*oc*1.5)*(1.-met*0.7);
    float sp=pow(max(dot(refl,L),0.),rough)*spec*sh;
    vec3 rc=env(refl)*mix(vec3(0.04),alb,met)*(0.6+fre*2.)*oc;
    col=diff+sp*lc*0.9+rc*spec*1.6+fre*0.08*oc;
    if(m>10.5&&m<11.5) col+=vec3(0.3,1.,0.55)*0.35*glowF*(0.6+0.4*fre);
    if(m>13.5) col+=vec3(0.6,0.9,1.)*0.8;
    if(m>12.5&&m<13.5) col+=vec3(0.9,0.9,1.)*0.08*pd;
    // fog
    col=mix(col,vec3(0.02,0.022,0.035),1.-exp(-0.00009*t*t));
  }
  // glass water + PFAS dots (volumetric-ish): analytic ray vs cylinder
  if(mode<0.5){
    vec3 g0=vec3(-15.5,0.,7.);vec3 o=ro-g0;
    float A=dot(rd.xz,rd.xz),B=2.*dot(o.xz,rd.xz),C=dot(o.xz,o.xz)-3.05*3.05;float D=B*B-4.*A*C;
    if(D>0.){float t0=(-B-sqrt(D))/(2.*A),t1=(-B+sqrt(D))/(2.*A);
      if(t0>0.&&(!hit||t0<t)){
        float wl=7.0;float acc=0.;vec3 glowc=vec3(0.);
        for(int i=0;i<24;i++){float tt=mix(t0,min(t1,hit?t:t1),(float(i)+0.5)/24.);vec3 q=ro+rd*tt-g0;
          if(q.y>0.5&&q.y<wl){acc+=1./24.;
            vec3 cell=floor(q*1.6);float hh=h21(cell.xz+cell.y*7.3);
            vec3 cp=(cell+0.5+0.3*vec3(sin(T+hh*9.),cos(T*1.3+hh*5.),sin(T*.7+hh)))/1.6;
            float dd=length(q-cp);glowc+=vec3(0.25,1.,0.6)*smoothstep(0.16,0.,dd)*step(hh,dots*0.55)*0.5;}}
        col=mix(col,col*vec3(0.75,0.88,1.)+vec3(0.02,0.04,0.06),acc*0.8)+glowc;
        // glass rim highlight
        col+=vec3(0.5,0.6,0.7)*0.12*pow(1.-abs(dot(normalize(vec3((ro+rd*t0-g0).x,0.,(ro+rd*t0-g0).z)),-rd)),3.);
      }}
    // steam wisps over pan
    if(steam>0.01){float s=0.;for(int i=0;i<10;i++){float tt=float(i)*2.5+8.;vec3 q=ro+rd*tt;if(!hit||tt<t){float d=length(q.xz)/9.;
      s+=smoothstep(1.,0.,d)*smoothstep(2.,5.,q.y)*smoothstep(14.,6.,q.y)*fbm(q.xz*0.4+vec2(0.,-T*0.6)+q.y*0.3);}}
      col+=vec3(0.7,0.72,0.75)*s*0.06*steam;}
  }
  // vignette + tonemap
  col*=1.-0.35*dot(uv*vec2(1.2,0.8),uv*vec2(1.2,0.8));
  col=col/(1.+col*0.6);col=pow(col,vec3(0.4545));
  fc=vec4(col,1.);
}
