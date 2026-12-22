#version 330
// FIX CHAIN #8 taxol / yew — own raymarched scene: one yew tree (hero), background yews, tobacco plant.
uniform vec2 R; uniform float T; uniform vec3 camPos; uniform vec3 camTgt; uniform float fov;
uniform float peel; uniform float life; uniform float stumps; uniform float needleGlow; uniform float tobacco; uniform float leafGlow; uniform float dusk;
out vec4 fc;
#define PI 3.14159265
float h21(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
float h31(vec3 p){return fract(sin(dot(p,vec3(127.1,311.7,74.7)))*43758.5453);}
float n2(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h21(i),h21(i+vec2(1,0)),f.x),mix(h21(i+vec2(0,1)),h21(i+vec2(1,1)),f.x),f.y);}
float n3(vec3 p){vec3 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);
  return mix(mix(mix(h31(i),h31(i+vec3(1,0,0)),f.x),mix(h31(i+vec3(0,1,0)),h31(i+vec3(1,1,0)),f.x),f.y),
             mix(mix(h31(i+vec3(0,0,1)),h31(i+vec3(1,0,1)),f.x),mix(h31(i+vec3(0,1,1)),h31(i+vec3(1,1,1)),f.x),f.y),f.z);}
float sdCap(vec3 p,vec3 a,vec3 b,float r){vec3 pa=p-a,ba=b-a;float h=clamp(dot(pa,ba)/dot(ba,ba),0.,1.);return length(pa-ba*h)-r;}
float smin(float a,float b,float k){float h=clamp(.5+.5*(b-a)/k,0.,1.);return mix(b,a,h)-k*h*(1.-h);}
// materials: 1 ground 2 bark 3 wood(peeled) 4 needles 5 tobacco leaf 6 tobacco stem 7 stump top
vec2 tree(vec3 p, float s, float cut, bool hero){
  vec2 r=vec2(1e9,0.);
  vec3 q=p/s;
  float bd=length(q-vec3(0,4.5,0))-6.5; if(bd>1.0) return vec2(bd*s,0.);
  // trunk with twist + ridges
  float ang=atan(q.z,q.x); float tw=ang+q.y*0.35;
  float rr=0.62-0.05*q.y+0.10*exp(-q.y*2.5);
  float ridge=0.035*sin(tw*14.+n2(vec2(tw*3.,q.y*1.5))*4.)+0.02*n2(vec2(tw*6.,q.y*5.));
  float top = cut>0.5 ? 0.55 : 5.4;
  float tr=max(length(q.xz)-rr-ridge,abs(q.y-top*0.5)-top*0.5);
  float mat=2.;
  if(hero && peel>0.001){
    float band=step(0.5,q.y)*step(q.y,0.5+peel*3.6);
    float side=smoothstep(-0.2,0.2,cos(ang-1.35)+0.25);
    if(band*side>0.5){tr+=0.03; mat=3.;}
  }
  if(cut>0.5 && q.y>0.5) mat=7.;
  r=vec2(tr*s,mat);
  if(cut<0.5){
    // canopy: conifer tiers (drooping layered skirts) + needle noise
    float c=1e9; float ca=atan(q.z,q.x);
    for(int k=0;k<6;k++){
      float fk=float(k); float yk=2.6+fk*1.05; float rk=3.1-fk*0.48;
      vec3 tq=q-vec3(0.,yk,0.); float rad=length(tq.xz);
      float spike=0.22*sin(ca*7.+fk*1.7)+0.12*sin(ca*13.+fk);
      float droop=tq.y+0.42*(rad/rk)*(rad/rk);
      float d=max(rad-(rk+spike), abs(droop)-0.32+0.18*rad/rk);
      c=smin(c,d,0.35);
    }
    c=smin(c,length(q-vec3(0,8.4,0))-0.55,0.4);
    if(c<0.6){ c+= (n3(q*3.0)-0.5)*0.45 + (n3(q*9.0)-0.5)*0.16; }
    c*=0.6;
    if(c*s<r.x) r=vec2(c*s,4.);
  }
  return r;
}
vec2 plant(vec3 p){
  vec2 r=vec2(1e9,0.);
  if(tobacco<0.01) return r;
  vec3 q=(p-vec3(2.3,0.,2.6))/0.62;
  float g=tobacco;
  float bd=length(q-vec3(0,0.9*g,0))-2.2*g; if(bd>0.6) return vec2(bd*0.62,0.);
  float st=sdCap(q,vec3(0,0,0),vec3(0,1.5*g,0),0.025*g+0.005);
  r=vec2(st,6.);
  for(int i=0;i<7;i++){
    float fi=float(i); float a=fi*2.4+0.3; float hgt=(0.15+fi*0.2)*g;
    float L=(1.05-fi*0.09)*g; vec3 dir=vec3(cos(a),0.35-fi*0.02,sin(a));
    vec3 c=vec3(0,hgt,0)+dir*L*0.62;
    vec3 lp=q-c;
    // rotate into leaf frame
    vec3 fw=normalize(dir), up=vec3(0,1,0), rt=normalize(cross(up,fw)); up=cross(fw,rt);
    vec3 l=vec3(dot(lp,rt),dot(lp,up),dot(lp,fw));
    l.y+= -0.30*(l.z+0.6*L)*(l.z+0.6*L)/(L+0.01)*0.35 + 0.04*sin(l.x*11.+l.z*6.);
    float e=length(vec3(l.x/((0.40*L+0.01)*(1.0-0.35*clamp(l.z/(0.62*L),-1.,1.))),l.y/0.03,l.z/(0.62*L+0.01)))-1.;
    float d=e*min(0.035,0.42*L)*0.9;
    if(d<r.x) r=vec2(d,5.);
  }
  r.x*=0.62;
  return r;
}
vec2 map(vec3 p){
  float gh=0.08*n2(p.xz*0.4)+0.03*n2(p.xz*1.7);
  vec2 r=vec2(p.y-gh,1.);
  vec2 t=tree(p,1.0,0.,true); if(t.x<r.x) r=t;
  vec3 bp[4]=vec3[4](vec3(-7.5,0,-7.),vec3(6.5,0,-9.),vec3(-2.5,0,-13.),vec3(10.5,0,-4.5));
  for(int i=0;i<4;i++){
    float cut=step(float(i)+0.5,stumps*4.0);
    vec2 b=tree(p-bp[i],0.8,cut,false); if(b.x<r.x) r=b;
  }
  vec2 pl=plant(p); if(pl.x<r.x) r=pl;
  return r;
}
vec3 nrm(vec3 p){vec2 e=vec2(0.004,0);return normalize(vec3(map(p+e.xyy).x-map(p-e.xyy).x,map(p+e.yxy).x-map(p-e.yxy).x,map(p+e.yyx).x-map(p-e.yyx).x));}
float shadow(vec3 ro,vec3 rd){float res=1.,t=0.05;for(int i=0;i<22;i++){float h=map(ro+rd*t).x;res=min(res,10.*h/t);t+=clamp(h,0.08,0.9);if(res<0.02||t>18.)break;}return clamp(res,0.,1.);}
vec3 sky(vec3 rd,vec3 sd){
  float y=max(rd.y,0.);
  vec3 top=mix(vec3(0.20,0.36,0.62),vec3(0.10,0.12,0.30),dusk);
  vec3 hor=mix(vec3(0.95,0.72,0.48),vec3(0.98,0.50,0.32),dusk);
  vec3 c=mix(hor,top,pow(y,0.55));
  float s=max(dot(rd,sd),0.);
  c+=vec3(1.0,0.75,0.45)*pow(s,8.)*0.6+vec3(1.0,0.9,0.7)*pow(s,300.)*3.;
  return c;
}
void main(){
  vec2 uv=(gl_FragCoord.xy-0.5*R)/R.y;
  vec3 fw=normalize(camTgt-camPos),rt=normalize(cross(fw,vec3(0,1,0))),up=cross(rt,fw);
  vec3 rd=normalize(fw*fov+uv.x*rt+uv.y*up), ro=camPos;
  vec3 sd=normalize(vec3(-0.80,0.62-0.1*dusk,0.45));
  float t=0.02; vec2 h=vec2(0.); bool hit=false;
  for(int i=0;i<120;i++){h=map(ro+rd*t); if(h.x<0.002*t){hit=true;break;} t+=h.x*0.85; if(t>60.)break;}
  vec3 col=sky(rd,sd);
  if(hit){
    vec3 p=ro+rd*t, n=nrm(p); float m=h.y;
    vec3 alb=vec3(0.3);
    float lf=clamp(life,0.,1.);
    if(m<1.5){ float g=n2(p.xz*1.3); alb=mix(vec3(0.16,0.22,0.08),vec3(0.30,0.26,0.14),g); alb=mix(alb,vec3(0.36,0.20,0.10),0.35*smoothstep(0.6,0.9,n2(p.xz*0.5)));}
    else if(m<2.5){ float g=n2(vec2(atan(p.z,p.x)*8.,p.y*6.)); alb=mix(vec3(0.33,0.13,0.09),vec3(0.52,0.24,0.16),g); alb=mix(alb,alb*0.6+vec3(0.08,0.07,0.07),1.-lf);}
    else if(m<3.5){ float aa=atan(p.z,p.x); float g=n2(vec2(aa*40.,p.y*1.5))*0.7+0.3*n2(vec2(aa*120.,p.y*4.)); alb=mix(vec3(0.55,0.30,0.14),vec3(0.80,0.52,0.28),g); alb*=0.85+0.15*sin(aa*60.+n2(vec2(aa*9.,p.y))*6.);}
    else if(m<4.5){ float g=n3(p*4.); alb=mix(vec3(0.03,0.14,0.05),vec3(0.10,0.30,0.10),g); alb*=0.7+0.6*step(0.5,n3(p*28.)); alb=mix(alb,vec3(0.32,0.24,0.12),(1.-lf)*0.85);}
    else if(m<5.5){ float vein=smoothstep(0.90,1.0,abs(sin(dot(p.xz,vec2(14.,9.))))); alb=mix(vec3(0.16,0.40,0.10),vec3(0.30,0.55,0.16),vein*0.5+0.3*n2(p.xz*6.));}
    else if(m<6.5){ alb=vec3(0.30,0.45,0.18);}
    else { float rr=length(fract(vec2(length(p.xz-vec2(-7.5,-7.))*6.))); alb=vec3(0.78,0.62,0.42)*(0.8+0.2*sin(length(p.xz)*40.));}
    float dif=max(dot(n,sd),0.); float sh=dif>0.?shadow(p+n*0.02,sd):0.;
    float ao=clamp(map(p+n*0.3).x/0.3,0.,1.)*0.6+0.4;
    vec3 sunC=mix(vec3(1.25,0.98,0.72),vec3(1.3,0.72,0.45),dusk)*2.6;
    vec3 skyC=mix(vec3(0.32,0.42,0.60),vec3(0.28,0.26,0.45),dusk);
    col=alb*(sunC*dif*sh + skyC*(0.6+0.4*n.y)*ao*1.15 + vec3(0.30,0.26,0.12)*max(-n.y,0.)*0.6);
    // rim / backlight
    float rim=pow(1.-max(dot(n,-rd),0.),3.);
    col+=rim*sunC*0.25*max(dot(rd,sd),0.)*ao;
    if(m>3.5&&m<4.5){ // needle translucency + harvest sparkle
      col+=vec3(0.15,0.35,0.05)*pow(max(dot(rd,sd),0.),4.)*0.6*lf;
      float sp=step(0.985,n3(p*18.+vec3(0,T*1.5,0)));
      col+=vec3(0.9,1.0,0.5)*sp*needleGlow*1.5;
      col+=vec3(0.35,0.55,0.12)*needleGlow*0.35;
    }
    if(m>2.5&&m<3.5) col*=1.35;
    if(m>4.5&&m<5.5){ col+=vec3(0.2,0.45,0.08)*pow(max(dot(rd,sd),0.),3.)*0.8; float sp2=step(0.97,n3(p*22.+vec3(0,T*2.,0))); col+=vec3(1.0,0.80,0.30)*leafGlow*(0.04+1.6*sp2) + vec3(1.0,0.75,0.3)*leafGlow*rim*0.8; }
    float fog=1.-exp(-max(t-6.,0.)*0.022);
    col=mix(col,sky(rd,sd)*0.95,fog);
  }
  // floating golden spores near canopy when needleGlow / leaves glowing (screen-space cheap)
  // light shafts
  float s=max(dot(rd,sd),0.); col+=vec3(1.0,0.8,0.5)*pow(s,3.)*0.12;
  // vignette + tonemap
  col*=1.3; col=col/(1.+col*0.5); col=pow(col,vec3(0.92));
  float v=1.-0.35*dot(uv*0.9,uv*0.9); col*=v;
  fc=vec4(col,1.);
}
