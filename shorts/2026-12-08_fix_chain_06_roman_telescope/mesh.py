import moderngl, numpy as np, trimesh
from PIL import Image
_c = None; _p = None; _v = None; _info = {}

VS = """#version 330
uniform mat4 M; uniform mat4 VP;
in vec3 pos; in vec3 nrm; in float mat;
out vec3 wp; out vec3 wn; out vec3 lp; flat out float m;
void main(){ vec4 w=M*vec4(pos,1); wp=w.xyz; wn=mat3(M)*nrm; lp=pos; m=mat; gl_Position=VP*w; }"""
FS = """#version 330
uniform vec3 cam; uniform vec3 key; uniform vec3 rimDir; uniform float coldGlow; uniform float chips; uniform float panelsOn;
in vec3 wp; in vec3 wn; in vec3 lp; flat in float m; out vec4 o;
float hash(vec3 p){p=fract(p*0.3183099+.1);p*=17.0;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
float noise(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);
 return mix(mix(mix(hash(i),hash(i+vec3(1,0,0)),f.x),mix(hash(i+vec3(0,1,0)),hash(i+vec3(1,1,0)),f.x),f.y),
            mix(mix(hash(i+vec3(0,0,1)),hash(i+vec3(1,0,1)),f.x),mix(hash(i+vec3(0,1,1)),hash(i+vec3(1,1,1)),f.x),f.y),f.z);}
void main(){
  vec3 n=normalize(wn); vec3 v=normalize(cam-wp); if(dot(n,v)<0.) n=-n;
  vec3 alb; float sp; float rough; vec3 emit=vec3(0);
  if(m<0.5){ alb=vec3(0.82,0.83,0.86)*(0.9+0.1*noise(lp*0.6)); sp=0.35; rough=24.; }          // white blanket
  else if(m<1.5){ float c=noise(lp*1.4)*0.6+noise(lp*4.)*0.4; n=normalize(n+0.35*(vec3(noise(lp*2.1),noise(lp*2.1+5.),noise(lp*2.1+9.))-0.5));
                  alb=mix(vec3(0.33,0.19,0.04),vec3(0.95,0.7,0.25),c); sp=2.0; rough=60.; }      // gold foil
  else if(m<2.5){ vec2 g=fract(vec2(lp.x*2.6,lp.y*3.4)); float line=step(0.92,max(g.x,g.y));
                  alb=mix(vec3(0.025,0.05,0.16),vec3(0.3,0.38,0.6),line); sp=1.4; rough=110.; } // solar cells
  else { alb=vec3(0.18,0.18,0.2); sp=0.8; rough=50.; }                                          // dark parts
  float dif=max(dot(n,key),0.);
  float ri=pow(max(dot(n,rimDir),0.),1.6);
  float fres=pow(1.-max(dot(n,v),0.),4.);
  float s=pow(max(dot(n,normalize(key+v)),0.),rough)*sp;
  vec3 col=alb*(dif*vec3(1.0,0.92,0.8)*1.35 + vec3(0.10,0.11,0.14) + ri*vec3(1.0,0.62,0.32)*0.8)
          + s*vec3(1.0,0.95,0.85)*dif + fres*vec3(0.35,0.8,1.0)*0.25;
  col += coldGlow*vec3(1.0,0.3,0.08)*(0.5+0.5*dif);
  col = col/(1.+col*0.7);
  o=vec4(pow(col,vec3(1./1.1)),1.);
}"""

def persp(fovy, aspect, n, f):
    t = 1/np.tan(fovy/2); m = np.zeros((4, 4), 'f4')
    m[0, 0] = t/aspect; m[1, 1] = t; m[2, 2] = (f+n)/(n-f); m[2, 3] = 2*f*n/(n-f); m[3, 2] = -1; return m
def look(eye, tgt, up=(0, 1, 0)):
    eye, tgt, up = map(lambda a: np.array(a, 'f4'), (eye, tgt, up))
    f = tgt-eye; f /= np.linalg.norm(f); s = np.cross(f, up); s /= np.linalg.norm(s); u = np.cross(s, f)
    m = np.eye(4, dtype='f4'); m[0, :3] = s; m[1, :3] = u; m[2, :3] = -f; m[:3, 3] = -m[:3, :3]@eye; return m
def rot(ax, a):
    c, s = np.cos(a), np.sin(a); m = np.eye(4, dtype='f4')
    if ax == 'x': m[1, 1] = c; m[1, 2] = -s; m[2, 1] = s; m[2, 2] = c
    if ax == 'y': m[0, 0] = c; m[0, 2] = s; m[2, 0] = -s; m[2, 2] = c
    if ax == 'z': m[0, 0] = c; m[0, 1] = -s; m[1, 0] = s; m[1, 1] = c
    return m

def classify(m):
    """material per face from geometry (STL has no materials)."""
    c = m.triangles_center; n = m.face_normals
    mat = np.zeros(len(c), 'f4')
    return mat, c, n

def setup(path='roman.stl'):
    global _c, _p, _v
    m = trimesh.load(path)
    m.apply_translation(-m.bounds.mean(0)); m.apply_scale(1/np.max(m.extents)*6)
    mat = np.load('mat.npy') if __import__('os').path.exists('mat.npy') else np.zeros(len(m.faces), 'f4')
    tri = m.triangles.reshape(-1, 3).astype('f4')
    nr = np.repeat(m.face_normals, 3, 0).astype('f4')
    mm = np.repeat(mat, 3).astype('f4')
    data = np.hstack([tri, nr, mm[:, None]]).astype('f4')
    _c = moderngl.create_standalone_context(backend='egl')
    _p = _c.program(vertex_shader=VS, fragment_shader=FS)
    vbo = _c.buffer(data.tobytes())
    _v = _c.vertex_array(_p, [(vbo, '3f 3f 1f', 'pos', 'nrm', 'mat')])
    _info['mesh'] = m
    return m

def render(W, H, model, eye, tgt, fov=0.5, key=(0.6, 0.45, 0.65), rim=(-0.6, 0.6, -0.5), coldGlow=0.0, ss=2):
    w, h = W*ss, H*ss
    tex = _c.texture((w, h), 4); dep = _c.depth_renderbuffer((w, h))
    fbo = _c.framebuffer(color_attachments=[tex], depth_attachment=dep)
    fbo.use(); fbo.clear(0, 0, 0, 0); _c.enable(moderngl.DEPTH_TEST)
    VP = persp(fov, w/h, 0.1, 200)@look(eye, tgt)
    _p['M'].write(model.T.astype('f4').tobytes()); _p['VP'].write(VP.T.astype('f4').tobytes())
    _p['cam'].value = tuple(eye); k = np.array(key); _p['key'].value = tuple(k/np.linalg.norm(k))
    r = np.array(rim); _p['rimDir'].value = tuple(r/np.linalg.norm(r)); _p['coldGlow'].value = coldGlow
    _v.render(moderngl.TRIANGLES)
    im = Image.frombytes('RGBA', (w, h), fbo.read(components=4)).transpose(Image.FLIP_TOP_BOTTOM)
    fbo.release(); tex.release(); dep.release()
    return im.resize((W, H), Image.LANCZOS) if ss > 1 else im
