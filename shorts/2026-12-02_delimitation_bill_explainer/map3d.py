"""3D extruded India map (datameet state boundaries). Heights animated via uniforms."""
import json, math, numpy as np, moderngl, mapbox_earcut as earcut
from PIL import Image

SEATS = {  # Lok Sabha seats now (543); datameet names
 'Uttar Pradesh':80,'Maharashtra':48,'West Bengal':42,'Bihar':40,'Tamil Nadu':39,'Madhya Pradesh':29,'Karnataka':28,
 'Gujarat':26,'Andhra Pradesh':25,'Rajasthan':25,'Odisha':21,'Kerala':20,'Telangana':17,'Assam':14,'Jharkhand':14,
 'Punjab':13,'Chhattisgarh':11,'Haryana':10,'Uttarakhand':5,'Himachal Pradesh':4,'Arunanchal Pradesh':2,'Goa':2,
 'Manipur':2,'Meghalaya':2,'Tripura':2,'Mizoram':1,'Nagaland':1,'Sikkim':1,
 'NCT of Delhi':7,'Jammu & Kashmir':6,'Andaman & Nicobar Island':1,'Chandigarh':1,'Dadara & Nagar Havelli':1,'Daman & Diu':1,
 'Lakshadweep':1,'Puducherry':1}
LAT0, LON0 = 22.5, 82.5
CL = math.cos(math.radians(LAT0))
def proj(lon, lat): return ((lon - LON0) * CL, (lat - LAT0))

geo = json.load(open('states_simpl.json'))
NAMES = sorted(geo.keys())
SID = {n: i for i, n in enumerate(NAMES)}

def polys(g):
    if g['type'] == 'Polygon': return [g['coordinates']]
    return g['coordinates']

def build():
    V = []  # x,y,z, nx,ny,nz, sid, top
    E = []
    cent = {}
    for n in NAMES:
        sid = SID[n]; acc = []
        for poly in polys(geo[n]):
            rings = [np.array([proj(*p) for p in r], 'f8') for r in poly]
            flat = np.concatenate(rings); acc.append(flat)
            ends = np.cumsum([len(r) for r in rings]).astype(np.uint32)
            tri = earcut.triangulate_float64(flat, ends)
            for i in tri:
                x, z = flat[i]; V.append((x, 1.0, -z, 0, 1, 0, sid, 1))
            for r in rings:
                for a in range(len(r) - 1):
                    (x0, z0), (x1, z1) = r[a], r[a + 1]
                    E.append((x0, 1, -z0, 0, 1, 0, sid, 1)); E.append((x1, 1, -z1, 0, 1, 0, sid, 1))
                    dx, dz = x1 - x0, -(z1 - z0); L = math.hypot(dx, dz) or 1
                    nx, nz = dz / L, -dx / L
                    q = [(x0, 0, -z0, 0), (x1, 0, -z1, 0), (x1, 1, -z1, 1), (x0, 0, -z0, 0), (x1, 1, -z1, 1), (x0, 1, -z0, 1)]
                    for (x, y, zz, t) in q: V.append((x, y, zz, nx, 0, nz, sid, t))
        allp = np.concatenate(acc); cent[n] = (allp[:, 0].mean(), -allp[:, 1].mean())
    return np.array(V, 'f4'), cent, np.array(E,'f4')

VS = """#version 330
in vec3 p; in vec3 nrm; in float sid; in float top;
uniform mat4 MVP; uniform float H[40]; uniform float HL[40]; uniform float lift;
out vec3 vn; out float vs; out float vt; out vec3 wp; out float vh;
void main(){ int i=int(sid+0.5); float h=H[i]; vec3 q=p; q.y = top>0.5 ? (0.02+h) : 0.0;
  vn=nrm; vs=sid; vt=top; wp=q; vh=h; gl_Position=MVP*vec4(q,1.0); }"""
FS = """#version 330
in vec3 vn; in float vs; in float vt; in vec3 wp; in float vh;
uniform float HL[40]; uniform float dim; uniform vec3 hlCol; out vec4 fc;
float h1(float x){ return fract(sin(x*91.7)*43758.5); }
void main(){ int i=int(vs+0.5); vec3 n=normalize(vn);
  vec3 L=normalize(vec3(-0.45,0.85,0.35));
  float dif=max(dot(n,L),0.0); float amb=0.35+0.25*n.y;
  float r=h1(vs); vec3 base = mix(mix(vec3(0.55,0.62,0.66), vec3(0.70,0.66,0.58), r), vec3(0.62,0.68,0.60), h1(vs+3.0)*0.5);
  if(n.y<0.5) base*=0.62*(0.55+0.45*clamp(wp.y/max(vh,0.02),0.0,1.0)); // walls: darker at the foot
  float hl=HL[i]; base=mix(base, hlCol, hl*0.85)*(0.18+0.82*dim);
  vec3 c = base*(amb+0.75*dif); c=c/(1.0+0.35*c);
  // top edge glow line
  fc=vec4(c,1.0); }"""

class Map:
    def __init__(self, W, H, ss=2):
        self.W, self.H, self.ss = W, H, ss
        self.ctx = moderngl.create_standalone_context(backend='egl')
        V, self.cent, E = build(); self.n = len(V)
        self.prog = self.ctx.program(vertex_shader=VS, fragment_shader=FS)
        vbo = self.ctx.buffer(V.tobytes())
        self.vao = self.ctx.vertex_array(self.prog, [(vbo, '3f 3f 1f 1f', 'p', 'nrm', 'sid', 'top')])
        self.lprog = self.ctx.program(vertex_shader=VS, fragment_shader="""#version 330
uniform float lineA; out vec4 fc; void main(){ fc=vec4(0.08,0.09,0.11,lineA); }""")
        self.lvao = self.ctx.vertex_array(self.lprog, [(self.ctx.buffer(E.tobytes()), '3f 3f 1f 1f', 'p', 'nrm', 'sid', 'top')])
        self.fbo = self.ctx.framebuffer(self.ctx.renderbuffer((W * ss, H * ss), samples=4),
                                        self.ctx.depth_renderbuffer((W * ss, H * ss), samples=4))
        self.out = self.ctx.simple_framebuffer((W * ss, H * ss))
    def mvp(self, eye, tgt, fovy=35):
        eye, tgt = np.array(eye, 'f8'), np.array(tgt, 'f8')
        f = tgt - eye; f /= np.linalg.norm(f); s = np.cross(f, [0, 1, 0]); s /= np.linalg.norm(s); u = np.cross(s, f)
        V = np.eye(4); V[0, :3], V[1, :3], V[2, :3] = s, u, -f; V[:3, 3] = -V[:3, :3] @ eye
        a = self.W / self.H; t = 1 / math.tan(math.radians(fovy) / 2); n, fa = 0.5, 500
        P = np.zeros((4, 4)); P[0, 0] = t / a; P[1, 1] = t; P[2, 2] = (fa + n) / (n - fa); P[2, 3] = 2 * fa * n / (n - fa); P[3, 2] = -1
        return P @ V
    def project(self, M, x, y, z):
        v = M @ np.array([x, y, z, 1.0]); v /= v[3]
        return ((v[0] + 1) / 2 * self.W, (1 - v[1]) / 2 * self.H)
    def render(self, heights, hl=None, eye=(0, 30, 28), tgt=(0, 0, 1), fovy=35, dim=1.0, hlCol=(1.0, 0.72, 0.2), bg=None):
        M = self.mvp(eye, tgt, fovy)
        Hs = [0.0] * 40; HLs = [0.0] * 40
        for n, i in SID.items():
            Hs[i] = heights.get(n, 0.0); HLs[i] = (hl or {}).get(n, 0.0)
        self.prog['MVP'].write(M.T.astype('f4').tobytes())
        self.prog['H'].value = Hs; self.prog['HL'].value = HLs
        self.prog['dim'].value = dim; self.prog['hlCol'].value = hlCol
        self.fbo.use(); self.ctx.clear(0, 0, 0, 0); self.ctx.enable(moderngl.DEPTH_TEST)
        self.vao.render(moderngl.TRIANGLES)
        self.lprog['MVP'].write(M.T.astype('f4').tobytes()); self.lprog['H'].value = [h+0.004 for h in Hs]
        self.lprog['lineA'].value = 1.0
        self.ctx.line_width = 1.0
        self.lvao.render(moderngl.LINES)
        self.ctx.copy_framebuffer(self.out, self.fbo)
        im = Image.frombytes('RGBA', (self.W * self.ss, self.H * self.ss), self.out.read(components=4)).transpose(Image.FLIP_TOP_BOTTOM)
        if self.ss > 1: im = im.resize((self.W, self.H), Image.LANCZOS)
        return im, M
