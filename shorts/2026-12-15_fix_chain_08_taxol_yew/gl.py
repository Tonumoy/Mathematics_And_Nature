import moderngl, numpy as np, sys, json, time
from PIL import Image
_ctx=None; _prog={}; _fbo={}
VS="""#version 330
in vec2 p; void main(){gl_Position=vec4(p,0,1);}"""
DEF=dict(T=0.0,camPos=(4.5,2.2,7.5),camTgt=(0,3.5,0),fov=1.5,peel=0.,life=1.,stumps=0.,needleGlow=0.,tobacco=0.,leafGlow=0.,dusk=0.)
def ctx():
    global _ctx
    if _ctx is None: _ctx=moderngl.create_standalone_context(backend='egl')
    return _ctx
def render(u,W=540,H=960,shader='scene.glsl'):
    c=ctx()
    if shader not in _prog:
        prog=c.program(vertex_shader=VS,fragment_shader=open(shader).read())
        vbo=c.buffer(np.array([-1,-1,1,-1,-1,1,1,1],'f4').tobytes()); vao=c.vertex_array(prog,[(vbo,'2f','p')]); _prog[shader]=(prog,vao)
    prog,vao=_prog[shader]
    if (W,H) not in _fbo: _fbo[(W,H)]=c.simple_framebuffer((W,H))
    fbo=_fbo[(W,H)]; fbo.use()
    d=dict(DEF); d.update(u); prog['R'].value=(W,H)
    for k,v in d.items():
        if k in prog: prog[k].value=tuple(v) if isinstance(v,(list,tuple)) else float(v)
    vao.render(moderngl.TRIANGLE_STRIP); c.finish()
    return Image.frombytes('RGB',(W,H),fbo.read(components=3)).transpose(Image.FLIP_TOP_BOTTOM)
if __name__=='__main__':
    u=json.loads(sys.argv[1]); t=time.time(); render(u,int(sys.argv[3]),int(sys.argv[4])).save(sys.argv[2]); print('ok',round(time.time()-t,2))
