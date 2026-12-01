#version 330
// FIX CHAIN #4 - one hero pier, ray-marched (own render). Uniforms drive every beat.
uniform vec2 R;          // resolution
uniform float T;         // time (s) for waves
uniform vec3 camPos;
uniform vec3 camTgt;
uniform float fov;       // focal length factor
uniform float waveH;     // giant swell height (m)
uniform float waveX;     // swell crest position along pier (m)
uniform float breakAmt;  // 0..1 how far the pier end has broken/fallen
uniform float material;  // 0 = wood, 1 = concrete
uniform float rust;      // 0..1 rust/crack amount
uniform float seaRise;   // extra sea level (m)
uniform float sunAng;    // sun elevation factor
uniform float stormy;    // 0..1 sky darkness
uniform float worm;
uniform float surf;
uniform float tar;      // 0..1 storm whitewater everywhere      // 0..1 shipworm holes in piles
out vec4 fragColor;

#define PI 3.14159265
float hash(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
float noise(vec2 p){vec2 i=floor(p),f=fract(p);vec2 u=f*f*(3.-2.*f);
 return mix(mix(hash(i),hash(i+vec2(1,0)),u.x),mix(hash(i+vec2(0,1)),hash(i+vec2(1,1)),u.x),u.y);}
float fbm(vec2 p){float a=.5,s=0.;for(int i=0;i<5;i++){s+=a*noise(p);p=p*2.03+vec2(1.7,9.2);a*=.5;}return s;}
float hash3(vec3 p){return fract(sin(dot(p,vec3(12.9898,78.233,37.719)))*43758.5453);}

// ---------- ocean ----------
// pier runs along +x from shore (x=0) to x=340; shore line at x<0, open sea toward +x
uniform vec3 plumeC;      // spray plume centre
uniform float plume;      // spray plume strength
float swell(vec2 p){
  float d=p.x-waveX;
  float sg=(d<0.0)?7.0:20.0;
  float crest=waveH*exp(-d*d/(2.0*sg*sg))*(0.85+0.15*sin(p.y*0.045+1.3))*(0.8+0.4*fbm(vec2(p.y*0.02,1.0)));
  return crest;
}
float seaH(vec2 p){
  float h=0.;
  h+=0.9*sin(dot(p,vec2(0.06,0.012))+T*0.9);
  h+=0.5*sin(dot(p,vec2(0.11,-0.05))+T*1.3);
  h+=0.25*sin(dot(p,vec2(-0.04,0.21))+T*1.7);
  h+=0.6*(fbm(p*0.08+vec2(T*0.15,0.0))-0.5);
  h+=0.12*(fbm(p*0.6-vec2(T*0.4,T*0.2))-0.5);
  h+=swell(p);
  return h+seaRise;
}
vec3 seaN(vec2 p){float e=0.15;return normalize(vec3(seaH(p-vec2(e,0))-seaH(p+vec2(e,0)),2.0*e,seaH(p-vec2(0,e))-seaH(p+vec2(0,e))));}

// ---------- pier SDF ----------
float sdBox(vec3 p,vec3 b){vec3 q=abs(p)-b;return length(max(q,0.))+min(max(q.x,max(q.y,q.z)),0.);}
float sdCylY(vec3 p,float r,float h){vec2 d=abs(vec2(length(p.xz),p.y))-vec2(r,h);return min(max(d.x,d.y),0.)+length(max(d,0.));}
const float DECK=7.5;      // deck height above mean sea (m)
const float LEN=340.0;     // pier length
const float SPAN=18.0;
int matId;
vec3 breakXform(vec3 p){
  // the L-shaped end (x>300) tips and falls into the sea as breakAmt -> 1
  if(p.x>300.0 && breakAmt>0.0){
    vec3 q=p-vec3(300.0,DECK,0.0);
    float a=-breakAmt*0.55; float b=breakAmt*0.25;
    float c=cos(a),s=sin(a); q.xy=mat2(c,-s,s,c)*q.xy;
    c=cos(b);s=sin(b); q.xz=mat2(c,-s,s,c)*q.xz;
    q.y+=breakAmt*DECK*0.95;
    return q+vec3(300.0,DECK,0.0);
  }
  return p;
}
float pier(vec3 p0){
  vec3 p=breakXform(p0);
  float d=1e9;
  // main deck (shore to 300) + L end (300..340, wider, turns toward +z)
  float deck=sdBox(p-vec3(LEN*0.5,DECK,0.0),vec3(LEN*0.5,0.45,3.2));
  float lend=sdBox(p-vec3(322.0,DECK,9.0),vec3(18.0,0.45,12.0));
  if(p0.x<300.0 || breakAmt<0.001) deck=deck;
  d=min(deck,lend);
  matId=1;
  // railings
  float rail=min(sdBox(p-vec3(LEN*0.5,DECK+1.1,3.1),vec3(LEN*0.5,0.06,0.06)),sdBox(p-vec3(LEN*0.5,DECK+1.1,-3.1),vec3(LEN*0.5,0.06,0.06)));
  rail=min(rail,sdBox(p-vec3(322.0,DECK+1.1,21.0),vec3(18.0,0.06,0.06)));
  vec3 rp=p; rp.x=mod(rp.x,3.0)-1.5;
  float posts=min(sdBox(rp-vec3(0,DECK+0.55,3.1),vec3(0.05,0.55,0.05)),sdBox(rp-vec3(0,DECK+0.55,-3.1),vec3(0.05,0.55,0.05)));
  posts=max(posts,abs(p.x-LEN*0.5)-LEN*0.5);
  rail=min(rail,posts);
  if(rail<d){d=rail;matId=3;}
  // lamp posts
  vec3 lp=p; lp.x=mod(lp.x+12.0,36.0)-18.0;
  float lamp=sdCylY(lp-vec3(0,DECK+2.6,2.9),0.08,2.6);
  lamp=min(lamp,sdBox(lp-vec3(0.35,DECK+5.2,2.9),vec3(0.45,0.08,0.12)));
  lamp=max(lamp,abs(p.x-150.0)-150.0);
  if(lamp<d){d=lamp;matId=3;}
  // piles: pairs every SPAN, plus cross beams
  vec3 q=p; float id=floor(q.x/SPAN); q.x=mod(q.x,SPAN)-SPAN*0.5;
  float pr=mix(0.35,0.55,material);
  float pile=min(sdCylY(q-vec3(0,DECK*0.5-6.0,2.4),pr,DECK*0.5+6.0),sdCylY(q-vec3(0,DECK*0.5-6.0,-2.4),pr,DECK*0.5+6.0));
  // shipworm holes eat the wood near the waterline
  if(worm>0.0){float hn=noise(vec2(p.y*6.0,atan(q.z-sign(q.z)*2.4,q.x)*3.0+id*7.0));pile+= worm*0.12*smoothstep(0.55,0.8,hn)*smoothstep(3.0,-1.0,p.y);}
  float beam=sdBox(q-vec3(0,DECK-1.1,0),vec3(0.35,0.35,2.8));
  pile=min(pile,beam);
  pile=max(pile,-(p.x+1.0)); pile=max(pile,p.x-LEN);
  // L-end piles
  vec3 q2=p-vec3(310.0,0,12.0); q2.xz=mod(q2.xz+9.0,18.0)-9.0;
  float pile2=sdCylY(q2-vec3(0,DECK*0.5-6.0,0),pr,DECK*0.5+6.0);
  pile2=max(pile2,max(abs(p.x-322.0)-18.0,abs(p.z-9.0)-12.0));
  pile=min(pile,pile2);
  if(pile<d){d=pile;matId=2;}
  return d;
}
// shore: cliffs/beach on the -x side
float shoreH(vec2 p){
  float base=smoothstep(10.0,-60.0,p.x)*14.0 - 1.5;
  base+= (fbm(p*0.03)-0.5)*8.0*smoothstep(0.0,-80.0,p.x);
  return base;
}

// ---------- shading ----------
vec3 sunDir(){return normalize(vec3(0.55,mix(0.12,0.45,sunAng),-0.65));}
vec3 sky(vec3 rd){
  vec3 sd=sunDir();
  float y=max(rd.y,0.0);
  vec3 c=mix(vec3(0.95,0.78,0.62),vec3(0.30,0.48,0.72),pow(y,0.45));
  c=mix(c,mix(vec3(0.55,0.58,0.62),vec3(0.22,0.26,0.32),y),stormy*0.8);
  float s=max(dot(rd,sd),0.0);
  c+=vec3(1.0,0.75,0.45)*(pow(s,6.0)*0.35+pow(s,300.0)*3.0)*(1.0-stormy*0.6);
  // clouds
  if(rd.y>0.0){vec2 uv=rd.xz/(rd.y+0.08)*2.0; float cl=smoothstep(0.45,0.85,fbm(uv*0.6+vec2(T*0.01,0)));
    c=mix(c,mix(vec3(1.0,0.92,0.85),vec3(0.45,0.47,0.5),stormy)*(0.7+0.3*s),cl*0.75);}
  return c;
}
float mapAll(vec3 p){return pier(p);}
vec3 pierN(vec3 p){vec2 e=vec2(0.01,0);return normalize(vec3(pier(p+e.xyy)-pier(p-e.xyy),pier(p+e.yxy)-pier(p-e.yxy),pier(p+e.yyx)-pier(p-e.yyx)));}
float shadow(vec3 ro,vec3 rd){float t=0.05,res=1.0;for(int i=0;i<40;i++){float h=pier(ro+rd*t);res=min(res,10.0*h/t);t+=clamp(h,0.05,2.0);if(res<0.01||t>60.0)break;}return clamp(res,0.0,1.0);}

vec3 pierColor(vec3 p,vec3 n,int id){
  vec3 bp=breakXform(p);
  if(id==3) return vec3(0.18,0.2,0.22);
  vec3 wood=mix(vec3(0.33,0.22,0.13),vec3(0.45,0.32,0.2),fbm(bp.xz*vec2(0.5,4.0)+bp.y));
  vec3 conc=mix(vec3(0.62,0.62,0.6),vec3(0.75,0.74,0.71),fbm(bp.xz*0.8+bp.y*0.8));
  wood=mix(wood,vec3(0.07,0.06,0.05)+0.05*fbm(bp.xz*3.0),tar);
  vec3 c=mix(wood,conc,material);
  // wet/dark band near water + algae
  float wet=smoothstep(2.5,-0.5,bp.y);
  c=mix(c,c*0.45+vec3(0.02,0.05,0.03),wet);
  // rust streaks + cracks on concrete
  if(rust>0.0){
    float st=smoothstep(0.55,0.85,fbm(vec2(bp.x*0.9+bp.z*0.9,bp.y*0.15)))*smoothstep(-1.0,6.0,bp.y);
    c=mix(c,vec3(0.45,0.2,0.08),st*rust*0.85);
    float cr=smoothstep(0.03,0.0,abs(fbm(bp.xz*0.35+bp.y*0.6)-0.5));
    c=mix(c,vec3(0.08),cr*rust);
  }
  return c;
}

void main(){
  vec2 uv=(gl_FragCoord.xy-0.5*R)/R.y;
  vec3 ww=normalize(camTgt-camPos), uu=normalize(cross(ww,vec3(0,1,0))), vv=cross(uu,ww);
  vec3 rd=normalize(uv.x*uu+uv.y*vv+fov*ww);
  vec3 ro=camPos;
  vec3 sd=sunDir();
  vec3 col=sky(rd);
  // --- pier march
  float tP=1e9; float t=0.1;
  for(int i=0;i<160;i++){vec3 p=ro+rd*t;float h=pier(p);if(h<0.002*t){tP=t;break;}t+=h*0.9;if(t>900.0)break;}
  int hitId=matId;
  // --- sea march (height field)
  float tS=1e9; t=0.5; float lh=0.0,ly=0.0;
  for(int i=0;i<220;i++){vec3 p=ro+rd*t;float h=p.y-seaH(p.xz);if(h<0.0){tS=t-(h/(h-lh))*(t-ly);break;}lh=h;ly=t;t+=max(0.08,h*0.45)+t*0.004;if(t>1500.0)break;}
  // --- shore
  float tL=1e9; t=1.0; lh=0.0;
  if(rd.x<0.2){for(int i=0;i<120;i++){vec3 p=ro+rd*t;float h=p.y-shoreH(p.xz);if(h<0.0){tL=t;break;}t+=max(0.3,h*0.5);if(t>1500.0)break;}}
  float tm=min(tP,min(tS,tL));
  if(tm<1e8){
    vec3 p=ro+rd*tm;
    if(tm==tP){
      vec3 n=pierN(p);
      vec3 alb=pierColor(p,n,hitId);
      float dif=max(dot(n,sd),0.0)*shadow(p+n*0.02,sd);
      float amb=0.35+0.35*n.y;
      float wetk=smoothstep(3.5,-0.5,breakXform(p).y); float spec=pow(max(dot(reflect(rd,n),sd),0.0),mix(24.0,60.0,wetk))*(0.25+0.6*wetk)*(1.0-material*0.4); float rim=pow(1.0-max(dot(-rd,n),0.0),3.0)*0.18;
      col=alb*(dif*vec3(1.25,1.08,0.92)*(1.0-stormy*0.5)+amb*mix(vec3(0.42,0.5,0.62),vec3(0.4),stormy))+spec+rim*vec3(0.7,0.8,0.9);
    } else if(tm==tS){
      vec3 n=seaN(p.xz);
      float fres=0.04+0.96*pow(1.0-max(dot(-rd,n),0.0),5.0);
      vec3 refl=sky(reflect(rd,n));
      vec3 deep=mix(vec3(0.02,0.10,0.14),vec3(0.02,0.08,0.10),stormy);
      vec3 shallow=vec3(0.06,0.36,0.38);
      float sss=pow(max(dot(n,sd),0.0),2.0)*0.4+smoothstep(0.0,6.0,p.y-seaRise)*0.6;
      vec3 water=mix(deep,shallow,clamp(sss,0.0,1.0));
      col=mix(water,refl,fres*0.75);
      // foam: wave crests, swell face, around piles, shore break
      float crest=smoothstep(1.4,2.4,p.y-seaRise-swell(p.xz));
      float sw=swell(p.xz); float swf=smoothstep(waveH*0.45,waveH*0.85,sw)*step(0.5,waveH);
      float pileF=0.0; {vec3 q=p; q.x=mod(q.x,SPAN)-SPAN*0.5; float dpz=min(abs(abs(q.z)-2.4),9.0); float rr=length(vec2(q.x,dpz)); pileF=smoothstep(2.8,0.4,rr+1.2*(fbm(p.xz*1.3+T*0.8)-0.5))*step(p.x,LEN)*step(0.0,p.x);}
      float shore=smoothstep(40.0,0.0,p.x+20.0);
      float f=clamp(crest*0.5+swf*1.2+pileF*(0.6+surf)+shore+surf*0.55*smoothstep(0.3,1.2,p.y-seaRise-swell(p.xz)+0.6),0.0,1.0)*smoothstep(0.42,0.62,fbm(vec2(p.x*0.6,p.z*0.22)+vec2(T*0.6,T*0.2))*0.7+fbm(p.xz*1.7-T*0.3)*0.3+0.08);
      f+=swf*smoothstep(0.25,0.8,fbm(vec2(p.x*1.4,p.y*0.25+p.z*0.25)-vec2(T,0)))*0.9;
      col=mix(col,vec3(0.93,0.95,0.96)*(0.75+0.35*max(dot(n,sd),0.0)),clamp(f,0.0,1.0));
      col+=vec3(1.0,0.8,0.6)*pow(max(dot(reflect(rd,n),sd),0.0),120.0)*1.5*(1.0-stormy*0.7);
    } else {
      vec3 e=vec3(0.3,0,0);
      vec3 n=normalize(vec3(shoreH(p.xz-e.xy)-shoreH(p.xz+e.xy),2.0*e.x,shoreH(p.xz-e.yx)-shoreH(p.xz+e.yx)));
      vec3 alb=mix(vec3(0.62,0.55,0.42),vec3(0.28,0.33,0.22),smoothstep(3.0,9.0,p.y));
      col=alb*(max(dot(n,sd),0.0)*1.1+0.35);
    }
    // aerial fog
    float fog=1.0-exp(-tm*mix(0.0005,0.0011,stormy));
    col=mix(col,sky(normalize(vec3(rd.x,0.02,rd.z))),fog);
  }
  // volumetric spray plume where the wave hits the pier
  if(plume>0.0){
    vec3 oc=ro-plumeC; float bb=dot(oc,rd); float cc=dot(oc,oc)-40.0*40.0; float hh=bb*bb-cc;
    if(hh>0.0){float t0=max(-bb-sqrt(hh),0.0),t1=min(-bb+sqrt(hh),tm); float acc=0.0; vec3 lc=vec3(0.0);
      for(int i=0;i<28;i++){float tt=mix(t0,t1,(float(i)+0.5)/28.0); vec3 p=ro+rd*tt; vec3 q=p-plumeC;
        float r=length(q*vec3(1.0,0.75,1.0)); float den=smoothstep(22.0,3.0,r)*smoothstep(-2.0,3.0,p.y)
          *smoothstep(0.42,0.8,fbm(vec2(q.x*0.12+q.z*0.07,q.y*0.05-T*0.7))*0.6+fbm(q.xy*0.22+q.z*0.11+vec2(T*0.35,-T*0.6))*0.6);
        den*=plume*0.45; float tr=exp(-acc); float li=0.75+0.35*smoothstep(-10.0,20.0,q.y+q.x*0.3);
        lc+=tr*den*vec3(0.95,0.96,0.97)*li; acc+=den;}
      col=col*exp(-acc)+lc;}
  }
  // grade
  col*=1.15; col=(col*(2.51*col+0.03))/(col*(2.43*col+0.59)+0.14);
  col=pow(col,vec3(1.05));
  float vig=1.0-0.35*dot(uv,uv);
  col*=vig;
  fragColor=vec4(clamp(col,0.0,1.0),1.0);
}
