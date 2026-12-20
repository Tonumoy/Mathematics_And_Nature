import moderngl, numpy as np
from PIL import Image
_c=None;_p=None;_v=None;_f={}
VS="#version 330\nin vec2 p; void main(){gl_Position=vec4(p,0,1);}"
DEF=dict(T=0.,MODE=0.,ZOOM=1.,PAN=(0.,0.),NST=1.,SHIFT=0.,OBJ=1.,DECKZ=1.6,DECKN=12.,DIM=0.,PR=0.05,ROT=0.,FLASH=0.)
def render(u,W=1080,H=1920):
    global _c,_p,_v
    if _c is None:
        _c=moderngl.create_standalone_context(backend='egl')
        _p=_c.program(vertex_shader=VS,fragment_shader=open('/home/claude/sc24/scene.glsl').read())
        b=_c.buffer(np.array([-1,-1,1,-1,-1,1,1,1],'f4').tobytes()); _v=_c.vertex_array(_p,[(b,'2f','p')])
    if (W,H) not in _f: _f[(W,H)]=_c.simple_framebuffer((W,H))
    fb=_f[(W,H)]; fb.use()
    d=dict(DEF); d.update(u); _p['R'].value=(W,H)
    for k,v in d.items():
        if k in _p: _p[k].value=tuple(v) if isinstance(v,(list,tuple)) else float(v)
    _v.render(moderngl.TRIANGLE_STRIP); _c.finish()
    return Image.frombytes('RGB',(W,H),fb.read(components=3)).transpose(Image.FLIP_TOP_BOTTOM)
