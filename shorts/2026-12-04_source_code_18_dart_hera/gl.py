import moderngl, numpy as np, sys, json, time
from PIL import Image
_ctx = None
_prog = {}
VS = """#version 330
in vec2 p; void main(){gl_Position=vec4(p,0,1);}"""
def ctx():
    global _ctx
    if _ctx is None:
        _ctx = moderngl.create_standalone_context(backend='egl')
    return _ctx
def render(u, W=540, H=960, shader='scene.glsl', ss=1):
    c = ctx()
    if shader not in _prog:
        prog = c.program(vertex_shader=VS, fragment_shader=open(shader).read())
        vbo = c.buffer(np.array([-1,-1,1,-1,-1,1,1,1], 'f4').tobytes())
        vao = c.vertex_array(prog, [(vbo, '2f', 'p')])
        _prog[shader] = (prog, vao)
    prog, vao = _prog[shader]
    w, h = W*ss, H*ss
    fbo = c.simple_framebuffer((w, h)); fbo.use()
    defaults = dict(hideDim=0.0, tilt=0.0, T=0.0, camPos=(380,40,-120), camTgt=(250,0,0), fov=1.6, waveH=0.0, waveX=330.0,
                    breakAmt=0.0, material=1.0, rust=0.0, seaRise=0.0, sunAng=0.4, stormy=0.0, worm=0.0, plumeC=(328,8,8), plume=0.0, surf=0.0, tar=0.0)
    defaults.update(u)
    prog['R'].value = (w, h)
    for k, v in defaults.items():
        if k in prog: prog[k].value = tuple(v) if isinstance(v, (list, tuple)) else float(v)
    vao.render(moderngl.TRIANGLE_STRIP)
    im = Image.frombytes('RGB', (w, h), fbo.read(components=3)).transpose(Image.FLIP_TOP_BOTTOM)
    fbo.release()
    if ss > 1: im = im.resize((W, H), Image.LANCZOS)
    return im
if __name__ == '__main__':
    u = json.loads(sys.argv[1]); out = sys.argv[2]
    t = time.time(); render(u, int(sys.argv[3]) if len(sys.argv) > 3 else 540, int(sys.argv[4]) if len(sys.argv) > 4 else 960).save(out)
    print('ok', round(time.time()-t, 2), 's')
