#version 330
// SC#18 DART / Dimorphos - ray-marched rubble-pile asteroid + Didymos + stars
uniform vec2 R; uniform float T; uniform vec3 camPos; uniform vec3 camTgt; uniform float fov;
uniform float crater;   // 0 = pre-impact round face, 1 = flattened stadium crater (Hera 2026)
uniform float flash;    // impact flash 0..1
uniform vec3 didyPos;   // Didymos centre (m)
uniform float spin;     // Dimorphos rotation angle
uniform float xray;
uniform float debris;  // floating boulders 0..1
uniform float probe; uniform float hideDim; uniform float tilt;   // DART probe distance to impact (m), <0 = gone
     // 0..1 wireframe/x-ray tint
out vec4 fc;

float h31(vec3 p){ p=fract(p*0.3183099+0.1); p*=17.0; return fract(p.x*p.y*p.z*(p.x+p.y+p.z)); }
float n3(vec3 x){ vec3 i=floor(x), f=fract(x); f=f*f*(3.0-2.0*f);
  return mix(mix(mix(h31(i),h31(i+vec3(1,0,0)),f.x),mix(h31(i+vec3(0,1,0)),h31(i+vec3(1,1,0)),f.x),f.y),
             mix(mix(h31(i+vec3(0,0,1)),h31(i+vec3(1,0,1)),f.x),mix(h31(i+vec3(0,1,1)),h31(i+vec3(1,1,1)),f.x),f.y),f.z); }
float fbm(vec3 p){ float a=0.5,s=0.0; for(int i=0;i<4;i++){ s+=a*n3(p); p=p*2.03+vec3(1.7,9.2,3.1); a*=0.5;} return s; }
mat3 rotY(float a){ float c=cos(a),s=sin(a); return mat3(c,0,-s, 0,1,0, s,0,c); }
mat3 rotX(float a){ float c=cos(a),s=sin(a); return mat3(1,0,0, 0,c,s, 0,-s,c); }

// boulders: voronoi spheres sitting on the surface
float boulders(vec3 p, float cell){
  vec3 q=p/cell; vec3 i=floor(q); float d=1e9;
  for(int x=-1;x<=1;x++)for(int y=-1;y<=1;y++)for(int z=-1;z<=1;z++){
    vec3 c=i+vec3(x,y,z); float h=h31(c);
    vec3 o=c+0.5+0.35*(vec3(h31(c+3.1),h31(c+7.7),h31(c+1.3))-0.5);
    float r= h>0.45 ? 0.12+0.42*(h-0.45)*(h-0.45)*4.0 : -1.0;
    if(r>0.0) d=min(d,length(q-o)-r);
  }
  return d*cell;
}
float sdEll(vec3 p, vec3 r){ float k0=length(p/r), k1=length(p/(r*r)); return k0*(k0-1.0)/k1; }

float dimor(vec3 p){
  // Dimorphos ~177 x 174 x 116 m, centre at origin
  p = rotX(tilt)*rotY(spin)*p;
  float d = sdEll(p, vec3(88.0,58.0,87.0));
  d += (fbm(p*0.03)-0.5)*22.0 + (fbm(p*0.12)-0.5)*4.0;
  // boulders everywhere
  float b = boulders(p, 15.0);
  float b2 = boulders(p+vec3(3.3), 6.0);
  d = min(d, max(b, d-9.0));
  d = min(d, max(b2, d-3.5));
  // DART crater: a wide shallow bowl across the whole +z face (Hera 2026), rough floor
  float depth = mix(-30.0, 40.0, crater);           // how far the bowl bites in
  float Rc = 150.0;
  vec3 cc = vec3(0.0, 0.0, 87.0 - depth + Rc);
  float bowl = length(p-cc) - Rc + (fbm(p*0.08)-0.5)*7.0 + (fbm(p*0.4)-0.5)*1.6;
  float k=10.0; float hh=clamp(0.5-0.5*(d+bowl)/k,0.0,1.0); d=mix(d,-bowl,hh)+k*hh*(1.0-hh);
  return d;
}
float didy(vec3 p){
  vec3 q = rotY(T*0.05)*(p-didyPos);
  // spinning-top: oblate body + equatorial ridge, ~780 m wide
  float d = sdEll(q, vec3(370.0,300.0,370.0));
  float ridge = length(vec2(length(q.xz)-300.0, q.y)) - 95.0;
  d = min(d, ridge) ;
  d += (fbm(q*0.01)-0.5)*45.0 + (fbm(q*0.05)-0.5)*8.0;
  d = min(d, max(boulders(q,40.0), d-25.0));
  return d;
}
float floaters(vec3 p){
  float d=1e9;
  for(int i=0;i<14;i++){
    float fi=float(i);
    vec3 dir=normalize(vec3(h31(vec3(fi,1,2))-0.5, (h31(vec3(fi,5,7))-0.5)*0.8, h31(vec3(fi,9,3))-0.3));
    float r0=140.0+120.0*h31(vec3(fi,4,4));
    vec3 c=dir*r0 + vec3(sin(T*0.2+fi),cos(T*0.17+fi*1.3),sin(T*0.13+fi*2.1))*6.0;
    float rr=(1.5+4.5*h31(vec3(fi,2,8)))*debris;
    vec3 q=p-c; d=min(d, length(q)-rr + (n3(q*0.6+fi)-0.5)*rr*0.6);
  }
  return d;
}
float sdProbe(vec3 p){
  if(probe<0.0) return 1e9;
  // DART: box bus ~1.9 m + two long solar arrays (ROSA ~8.5 m each), approaching along -z toward the +z face
  vec3 q=p-vec3(0.0,0.0,95.0+probe);
  vec3 b=abs(q)-vec3(0.95,0.95,0.95); float bus=length(max(b,0.0))+min(max(b.x,max(b.y,b.z)),0.0);
  vec3 a=abs(q-vec3(0.0,0.0,0.0)); vec3 ab=a-vec3(9.5,0.05,0.9); ab.x=abs(q.x)-6.0>0.0?abs(abs(q.x)-6.0)-3.5:1.0;
  float arr=length(max(vec3(abs(abs(q.x)-6.2)-3.6, abs(q.y)-0.04, abs(q.z)-0.9),0.0));
  return min(bus,arr);
}
vec2 map(vec3 p){ float a=hideDim>0.5?1e9:dimor(p), b=didy(p); vec2 r = a<b? vec2(a,1.0): vec2(b,2.0);
  if(debris>0.0){ float f=floaters(p); if(f<r.x) r=vec2(f,1.0);} 
  float pr=sdProbe(p); if(pr<r.x) r=vec2(pr,3.0);
  return r; }
vec3 nor(vec3 p, float e){ vec2 h=vec2(e,0); return normalize(vec3(map(p+h.xyy).x-map(p-h.xyy).x, map(p+h.yxy).x-map(p-h.yxy).x, map(p+h.yyx).x-map(p-h.yyx).x)); }
float shadow(vec3 ro, vec3 rd){ float t=1.5, r=1.0; for(int i=0;i<48;i++){ float h=map(ro+rd*t).x; if(h<0.05) return 0.0; r=min(r,10.0*h/t); t+=clamp(h,1.0,40.0); if(t>1600.0) break;} return clamp(r,0.0,1.0); }
float ao(vec3 p, vec3 n){ float o=0.0, s=1.0; for(int i=1;i<5;i++){ float h=2.5*float(i); o+=(h-map(p+n*h).x)*s; s*=0.6;} return clamp(1.0-0.06*o,0.0,1.0); }

vec3 stars(vec3 rd){
  vec3 c=vec3(0.0004,0.0006,0.0012);
  vec3 q=rd*420.0; vec3 i=floor(q); float h=h31(i);
  if(h>0.985){ vec3 f=fract(q)-0.5; float s=exp(-dot(f,f)*60.0)*(h-0.985)*70.0; c+=s*mix(vec3(1.0,0.85,0.7),vec3(0.7,0.85,1.0),h31(i+2.0)); }
  // faint milky band
  float band=exp(-pow(dot(rd,normalize(vec3(0.3,0.9,-0.2))),2.0)*18.0);
  c+=band*vec3(0.004,0.0045,0.006)*(0.6+0.8*fbm(rd*6.0));
  return c;
}

void main(){
  vec2 uv=(gl_FragCoord.xy-0.5*R)/R.y;
  vec3 ww=normalize(camTgt-camPos), uu=normalize(cross(ww,vec3(0,1,0))), vv=cross(uu,ww);
  vec3 rd=normalize(uv.x*uu+uv.y*vv+fov*ww);
  vec3 ro=camPos;
  vec3 sun=normalize(vec3(-0.85,0.45,0.25));
  float t=0.0; vec2 h=vec2(1e9,0.0); bool hit=false;
  for(int i=0;i<220;i++){ h=map(ro+rd*t); if(h.x<0.02*t*0.01+0.03){hit=true;break;} t+=h.x*0.75; if(t>4000.0) break; }
  vec3 col=stars(rd);
  if(hit){
    vec3 p=ro+rd*t; vec3 n=nor(p, 0.08+t*0.0006);
    float dif=max(dot(n,sun),0.0); float sh= dif>0.0? shadow(p+n*0.5,sun):0.0;
    float occ=ao(p,n);
    vec3 alb = (h.y>2.5)? vec3(0.75,0.72,0.6) : (h.y<1.5)? mix(vec3(0.13,0.12,0.11), vec3(0.24,0.22,0.19), fbm(p*0.2)) : mix(vec3(0.12,0.115,0.11),vec3(0.2,0.19,0.17),fbm(p*0.03));
    // fresh crater floor is brighter (scoured, fine grains)
    if(h.y<1.5){ vec3 q=rotX(tilt)*rotY(spin)*p; float dep=mix(-30.0,40.0,crater); float inb=length(q-vec3(0,0,87.0-dep+150.0))-150.0; alb=mix(alb, vec3(0.21,0.2,0.18), smoothstep(3.0,-2.0,inb)*crater*0.6); }
    vec3 lit = alb*(4.2*dif*sh*vec3(1.0,0.96,0.9) + 0.035*occ*vec3(0.5,0.6,0.8) + 0.05*max(dot(n,-sun),0.0)*vec3(0.6,0.5,0.4)*occ);
    // earthshine-like cool rim
    lit += alb*0.25*pow(1.0-max(dot(n,-rd),0.0),3.0)*vec3(0.35,0.55,0.9);
    if(xray>0.0){ float g=abs(fract(p.y*0.06)-0.5)<0.04||abs(fract(p.x*0.06)-0.5)<0.04 ? 1.0:0.0; lit=mix(lit, vec3(0.2,0.85,1.0)*(0.25+0.75*g)*(0.4+dif), xray*0.75); }
    col = lit;
  }
  // impact flash glow at the impact point (face centre +z)
  if(flash>0.0){ vec3 ip=vec3(0.0,0.0,95.0); vec3 w=ip-ro; float tb=dot(w,rd); float dd=length(w-rd*tb);
    col += flash*vec3(1.0,0.85,0.6)*(exp(-dd*0.03)*2.5 + exp(-dd*0.004)*0.4); }
  col = col/(1.0+col*0.6);              // soft tonemap
  col = pow(col, vec3(0.4545));
  float vig = 1.0-0.35*dot(uv,uv);
  fc = vec4(col*vig,1.0);
}
