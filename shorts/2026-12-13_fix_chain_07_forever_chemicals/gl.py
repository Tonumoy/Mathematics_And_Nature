import moderngl, numpy as np, sys, json, time
from PIL import Image
_ctx = None
_prog = {}
_fbo = {}
VS = """#version 330
in vec2 p; void main(){gl_Position=vec4(p,0,1);}"""
DEF = dict(T=0.0, camPos=(0, 26, -30), camTgt=(0, 1, 0), fov=1.5, mode=0.0, coat=1.0, eggPos=(-1.5, 0.75, 0.5),
           eggStick=0.0, dots=0.0, filt=0.0, filtFill=0.0, drip=0.0, fstrip=0.0, pd=0.0, glowF=1.0, steam=0.0)
def ctx():
    global _ctx
    if _ctx is None:
        _ctx = moderngl.create_standalone_context(backend='egl')
    return _ctx
def render(u, W=540, H=960, shader='scene.glsl', ss=1):
    c = ctx()
    if shader not in _prog:
        prog = c.program(vertex_shader=VS, fragment_shader=open(shader).read())
        vbo = c.buffer(np.array([-1, -1, 1, -1, -1, 1, 1, 1], 'f4').tobytes())
        vao = c.vertex_array(prog, [(vbo, '2f', 'p')])
        _prog[shader] = (prog, vao)
    prog, vao = _prog[shader]
    w, h = W * ss, H * ss
    key = (w, h)
    if key not in _fbo: _fbo[key] = c.simple_framebuffer((w, h))
    fbo = _fbo[key]; fbo.use()
    d = dict(DEF); d.update(u)
    prog['R'].value = (w, h)
    for k, v in d.items():
        if k in prog: prog[k].value = tuple(v) if isinstance(v, (list, tuple)) else float(v)
    vao.render(moderngl.TRIANGLE_STRIP)
    im = Image.frombytes('RGB', (w, h), fbo.read(components=3)).transpose(Image.FLIP_TOP_BOTTOM)
    if ss > 1: im = im.resize((W, H), Image.LANCZOS)
    return im
if __name__ == '__main__':
    u = json.loads(sys.argv[1]); out = sys.argv[2]
    t = time.time(); render(u, int(sys.argv[3]) if len(sys.argv) > 3 else 540, int(sys.argv[4]) if len(sys.argv) > 4 else 960).save(out)
    print('ok', round(time.time() - t, 2), 's')
