#version 330
uniform vec2 R; uniform float T;
uniform float MODE;      // 0 field, 1 deck, 2 planet, 3 compare, 4 sky(bg for orbits)
uniform float ZOOM; uniform vec2 PAN;
uniform float NST;       // number of stacked frames
uniform float SHIFT;     // 0..1 how much frames are shifted to follow object
uniform float OBJ;       // object amplitude multiplier
uniform float DECKZ;     // deck camera distance
uniform float DECKN;     // cards visible
uniform float DIM;       // overall dim
uniform float PR;        // planet radius (screen frac)
uniform float ROT;       // planet rotation
uniform float FLASH;
out vec4 fc;
const vec2 OP = vec2(0.115, -0.065);   // object position (sky units)
const vec2 OV = vec2(-0.030, 0.018);   // object motion over the whole stack (sky units)
const float DPX = 1.0/430.0;           // detector pixel (TESS-like blocky pixels)

float h21(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
vec2 h22(vec2 p){float n=h21(p);return vec2(n,h21(p+n+3.1));}
float vnoise(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);
 return mix(mix(h21(i),h21(i+vec2(1,0)),f.x),mix(h21(i+vec2(0,1)),h21(i+vec2(1,1)),f.x),f.y);}
float fbm(vec2 p){float s=0.,a=.5;for(int i=0;i<5;i++){s+=a*vnoise(p);p=p*2.03+17.1;a*=.5;}return s;}
uint pcg(uint v){uint st=v*747796405u+2891336453u;uint w=((st>>((st>>28u)+4u))^st)*277803737u;return (w>>22u)^w;}
float hu(vec2 p,float s,uint k){ivec2 q=ivec2(p);return float(pcg(uint(q.x+65536)*1973u^pcg(uint(q.y+65536)*7919u^pcg(uint(s)*9277u+k))))/4294967295.;}
float gauss(vec2 p,float seed){float a=hu(p,seed,1u),b=hu(p,seed,2u);return sqrt(-2.*log(max(a,1e-6)))*cos(6.2831*b);}
float segd(vec2 p,vec2 a,vec2 b){vec2 pa=p-a,ba=b-a;float h=clamp(dot(pa,ba)/max(dot(ba,ba),1e-9),0.,1.);return length(pa-ba*h);}

// stars, optionally smeared along -OV*SHIFT (frames shifted to follow the object)
float stars(vec2 s, float smear, float seed){
  float v=0.;
  vec2 tr=-OV*smear;
  for(int L=0;L<3;L++){
    float g=12.+float(L)*float(L)*14.+float(L)*10.;
    vec2 c=floor(s*g);
    for(int j=-1;j<=1;j++)for(int i=-1;i<=1;i++){
      vec2 cc=c+vec2(i,j);
      vec2 r=h22(cc+seed*0.0+float(L)*7.7);
      float hb=h21(cc*1.7+float(L)*3.3);
      float b=(pow(hb,24.)*3.0+pow(hb,5.)*0.16)/(1.+float(L)*1.2);
      vec2 sp=(cc+r)/g;
      float w=DPX*(0.75+b*0.6);
      float d=segd(s,sp,sp+tr);
      float len=length(tr);
      float amp=b*w/(w+len*0.9);
      v+=amp*exp(-d*d/(2.*w*w));
      if(b>0.9){ // diffraction spikes for bright stars
        vec2 q=abs(s-sp); v+=b*0.06*exp(-q.x/(DPX*.5))*exp(-q.y/(DPX*14.))*step(len,0.002)+b*0.06*exp(-q.y/(DPX*.5))*exp(-q.x/(DPX*14.))*step(len,0.002);
      }
    }
  }
  return v;
}

vec3 field(vec2 s, float N, float shift, float seed){
  // detector pixelation
  vec2 pix=floor(s/DPX); vec2 sc=(pix+.5)*DPX;
  float mw = fbm(sc*3.2+vec2(2.,7.))*fbm(sc*7.+3.);           // milky-way glow
  float band = exp(-pow((sc.y+sc.x*0.35-0.05)/0.38,2.));
  float bg = 0.03 + 0.07*mw*band;
  float st = stars(s, shift, seed);
  // object: moves along OV during the stack; when shift=1 it's sharp at OP
  float w=DPX*1.7;
  float d=segd(sc,OP,OP+OV*(1.-shift)*min(N,2000.)/2000.*1.0);
  float olen=length(OV*(1.-shift)*min(N,2000.)/2000.);
  float obj=0.075*OBJ*w/(w+olen*0.9)*exp(-d*d/(2.*w*w));
  float sig=0.075/sqrt(max(N,1.));
  float tick=floor(T*12.);
  float nz=gauss(pix,tick+seed*13.)*sig;
  float v=bg+st+obj+nz;
  v=max(v,0.);
  vec3 col=vec3(1.-exp(-v*2.4));
  col*=vec3(0.82,0.93,1.05);                               // cool telescope tint
  return col;
}

// ---------- 3D deck of photo cards ----------
vec3 deck(vec2 uv){
  vec3 ro=vec3(0.,0.,DECKZ); vec3 rd=normalize(vec3(uv,-1.6));
  // slight orbit of camera
  float a=0.22+0.05*sin(T*.4); mat2 m=mat2(cos(a),-sin(a),sin(a),cos(a));
  ro.xz=m*ro.xz; rd.xz=m*rd.xz;
  float b=-0.15; mat2 m2=mat2(cos(b),-sin(b),sin(b),cos(b)); ro.yz=m2*ro.yz; rd.yz=m2*rd.yz;
  vec3 col=vec3(0.); float acc=0.;
  // background faint stars
  col+=vec3(pow(h21(floor(uv*500.)),60.))*0.6;
  for(int i=0;i<14;i++){
    if(float(i)>=DECKN) break;
    float z=-float(i)*0.32;
    float t=(z-ro.z)/rd.z; if(t<0.) continue;
    vec3 p=ro+rd*t; vec2 q=p.xy;
    float hw=0.46;
    if(abs(q.x)<hw && abs(q.y)<hw){
      vec3 c=field(q*0.55+vec2(0.0,0.0),1.,0.,float(i));
      float e=min(hw-abs(q.x),hw-abs(q.y));
      c+=vec3(0.25,0.8,1.0)*exp(-e/0.004)*0.9;
      float fade=exp(-float(i)*0.12);
      col=mix(col,c*fade,(1.-acc)); acc=1.; break;
    } else {
      float e=max(abs(q.x)-hw,abs(q.y)-hw);
      col+=vec3(0.2,0.7,1.)*exp(-e/0.01)*0.10*exp(-float(i)*0.15);
    }
  }
  return col;
}

// ---------- icy world ----------
vec3 planetCol(vec2 uv, vec2 c, float r, float seed, vec3 base, float detail){
  vec2 q=(uv-c)/r; float d2=dot(q,q);
  if(d2>1.){ float rim=exp(-(sqrt(d2)-1.)*r*R.y/6.); return base*0.0+vec3(0.5,0.7,1.)*rim*0.08; }
  vec3 n=vec3(q,sqrt(1.-d2));
  vec3 L=normalize(vec3(-0.75,0.45,0.5));
  float lam=max(dot(n,L),0.);
  // spherical coords for texture
  float lon=atan(n.x,n.z)+ROT+seed; float lat=asin(n.y);
  vec2 tc=vec2(lon*2.,lat*2.)*detail;
  float f=fbm(tc*1.3+seed*9.); float cr=fbm(tc*5.+seed);
  vec3 alb=mix(base*0.6,base*1.15,f)*(0.85+0.3*cr);
  alb=mix(alb,vec3(0.90,0.92,0.96),smoothstep(0.55,0.85,fbm(tc*1.1+4.))*0.28); // soft frost
  alb*=0.80+0.35*smoothstep(0.2,0.8,fbm(tc*0.6+11.));
  float cr2=fbm(tc*9.+2.); alb*=0.9+0.2*smoothstep(0.45,0.6,cr2)-0.12*smoothstep(0.6,0.7,cr2);
  float spec=pow(max(dot(reflect(-L,n),vec3(0,0,1)),0.),28.)*0.25;
  float term=smoothstep(-0.05,0.25,dot(n,L));
  vec3 col=alb*(lam*1.15+0.015)+spec*term;
  col+=vec3(0.35,0.55,1.)*pow(1.-n.z,3.)*0.12*term;   // cold rim
  return col;
}

vec3 sky(vec2 uv){
  vec3 c=vec3(0.006,0.008,0.016);
  for(int L=0;L<2;L++){float g=180.+float(L)*260.; vec2 cc=floor(uv*g); vec2 r=h22(cc+float(L)*3.);
    float b=pow(h21(cc*1.3+float(L)),26.); float d=length(uv*g-cc-r);
    c+=vec3(0.8,0.9,1.)*b*exp(-d*d*(14.+b*0.))*1.6*(0.7+0.3*sin(T*2.+h21(cc)*30.));}
  c+=vec3(0.10,0.13,0.25)*fbm(uv*2.5+3.)*fbm(uv*6.)*0.35;
  return c;
}

void main(){
  vec2 uv=(gl_FragCoord.xy-.5*R)/R.y;
  vec3 col;
  if(MODE<0.5){
    vec2 s=uv/ZOOM+PAN;
    col=field(s,NST,SHIFT,0.);
  } else if(MODE<1.5){
    col=deck(uv);
  } else if(MODE<2.5){
    col=sky(uv*0.7);
    vec3 p=planetCol(uv,vec2(0.,-0.03),PR,1.7,vec3(0.78,0.60,0.50),1.);
    float q=length(uv-vec2(0.,-0.03))/PR;
    col = q<1.? p : col+p;
    // distant sun
    vec2 sp=vec2(-0.42,0.62); float sd=length(uv-sp);
    col+=vec3(1.,0.85,0.6)*(0.004/(sd*sd+0.0004))*0.12;
  } else if(MODE<3.5){
    col=sky(uv*0.7);
    // Earth limb bottom
    float rE=PR*15.9;   // PR = TNO-2 radius
    vec2 cE=vec2(0.,-0.5-rE+0.17);
    vec3 e=planetCol(uv,cE,rE,0.3,vec3(0.25,0.42,0.72),3.);
    float qE=length(uv-cE)/rE; if(qE<1.) col=e+vec3(0.1,0.25,0.55)*pow(qE,8.)*0.6; else col+=vec3(0.3,0.55,1.)*exp(-(qE-1.)*rE*R.y/14.)*0.5;
    // Moon, Pluto, TNO-2 (true relative size)
    vec2 cM=vec2(-0.15,0.10), cP=vec2(0.05,0.10), cT=vec2(0.195,0.10);
    float rM=PR*4.34, rP=PR*2.97;
    float qM=length(uv-cM)/rM, qP=length(uv-cP)/rP, qT=length(uv-cT)/PR;
    if(qM<1.) col=planetCol(uv,cM,rM,2.1,vec3(0.62,0.61,0.60),1.5);
    if(qP<1.) col=planetCol(uv,cP,rP,5.3,vec3(0.86,0.72,0.60),1.2);
    if(qT<1.) col=planetCol(uv,cT,PR,1.7,vec3(0.78,0.60,0.50),1.);
    col+=vec3(0.3,0.9,1.)*exp(-abs(qT-1.35)*PR*R.y/3.)*0.6; // cyan ring on TNO-2
  } else {
    col=sky(uv*0.9);
  }
  col*= (1.-DIM);
  col+=vec3(0.7,0.9,1.)*FLASH;
  fc=vec4(col,1.);
}
