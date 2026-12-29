import numpy as np,math,time
from bl import *; from scenes import fast,RG
def img(m,f,inp='Base Color',scale=(1,1,1),color=True,uv=False,strength=None):
    N,L=m.node_tree.nodes,m.node_tree.links; b=next(n for n in N if n.type=='BSDF_PRINCIPLED'); t=N.new('ShaderNodeTexImage'); t.image=bpy.data.images.load('/home/claude/real/'+f,check_existing=True); t.image.colorspace_settings.name='sRGB' if color else 'Non-Color'
    c=N.new('ShaderNodeTexCoord'); mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=scale; L.new(c.outputs['UV'],mp.inputs[0]); L.new(mp.outputs[0],t.inputs[0])
    if strength: q=N.new('ShaderNodeBump'); q.inputs['Strength'].default_value=strength; q.inputs['Distance'].default_value=.05; L.new(t.outputs[0],q.inputs['Height']); L.new(q.outputs[0],b.inputs['Normal'])
    else: L.new(t.outputs[0],b.inputs[inp])
    return t
def quad(w,h,p,m,rz=0,tilt=0):
    bpy.ops.mesh.primitive_plane_add(size=1,location=p); o=bpy.context.object; o.scale=(w,h,1); o.rotation_euler=(tilt,0,rz); o.data.materials.append(m); return o
def lathe(prof,m,p=(0,0,0),n=96):
    V=[];F=[]; k=len(prof)
    for i in range(n):
        a=2*math.pi*i/n
        for r,z in prof: V.append((r*math.cos(a)+p[0],r*math.sin(a)+p[1],z+p[2]))
    for i in range(n):
        for j in range(k-1): a=i*k+j; b=((i+1)%n)*k+j; F.append((a,b,b+1,a+1))
    o=mesh('l',V,F,m); return o
def glass(name='g',c=(.97,.99,1),r=.01): return clear(mat(name,c,rough=r,trans=1.,ior=1.45))
def clear(m,t=.92):
    '''light passes through glass, so its shadow is not black'''
    N,L=m.node_tree.nodes,m.node_tree.links; b=next(n for n in N if n.type=='BSDF_PRINCIPLED'); o=next(n for n in N if n.type=='OUTPUT_MATERIAL'); p=N.new('ShaderNodeLightPath'); tr=N.new('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value=(t,t,t,1); x=N.new('ShaderNodeMixShader'); ma=N.new('ShaderNodeMath'); ma.operation='MAXIMUM'; L.new(p.outputs['Is Shadow Ray'],ma.inputs[0]); L.new(p.outputs['Is Diffuse Ray'],ma.inputs[1]); L.new(ma.outputs[0],x.inputs[0]); L.new(b.outputs[0],x.inputs[1]); L.new(tr.outputs[0],x.inputs[2]); L.new(x.outputs[0],o.inputs['Surface']); return m
def dish(p,R=4.5,plq=True,seed=3):
    g=glass(); w=.12; H=1.5; lathe([(0,0),(R,0),(R+.05,.05),(R+.05,H),(R-w,H),(R-w,w),(0,w)],g,p); ag=mat('agar',(.80,.55,.22),rough=.18,trans=.35,ior=1.34,sss=.25,srad=(1,.6,.3),sscale=.5); lathe([(0,.13),(R-w-.01,.13),(R-w-.01,.52),(R-w-.10,.50),(0,.50)],ag,p)
    m=mat('lawn',(.93,.86,.66),rough=.55); img(m,'lawn_a.png','Alpha',color=False); img(m,'lawn_b.png',color=False,strength=.5); k=128; V=[(0,0,0)]+[((R-w-.10)*math.cos(2*math.pi*i/k),(R-w-.10)*math.sin(2*math.pi*i/k),0) for i in range(k)]; o=mesh('lw',np.array(V)+np.array(p)+(0,0,.525),[(0,i+1,(i+1)%k+1) for i in range(k)],m); u=o.data.uv_layers.new(name='UVMap'); q=2*(R-w-.1)
    for l in o.data.loops: v=V[l.vertex_index]; u.data[l.index].uv=(v[0]/q+.5,v[1]/q+.5)
def room(s,lamp=1.,liquid=True):
    c=s.cycles; c.max_bounces=12; c.transmission_bounces=12; c.glossy_bounces=5; c.transparent_max_bounces=12
    w=mat('wood',rough=.42,coat=.10); img(w,'wood.png',scale=(1,1,1)); quad(74,74,(0,8,0),w)
    pg=mat('page',rough=.8); img(pg,'page.png'); bk=mat('cover',(.05,.015,.012),rough=.55); quad(12.6,16.6,(10.0,2.6,.42),pg,rz=-.13); bpy.ops.mesh.primitive_cube_add(size=1,location=(10.05,2.5,.2)); o=bpy.context.object; o.scale=(13.2,17.2,.4); o.rotation_euler=(0,0,-.13); o.data.materials.append(bk)
    br=mat('brass',(.80,.52,.20),rough=.22,metal=1.); bl=mat('enam',(.012,.055,.035),rough=.16,coat=.6)
    lathe([(0,0),(3.6,0),(3.6,.35),(2.9,.7),(.55,.95),(.32,1.4),(.32,17.5),(0,17.5)],br,(-9.5,15.5,0)); a=np.array((-9.5,15.5,17.4)); b=np.array((-5.2,9.4,19.6)); curve('arm',[(np.array([a*(1-t)+b*t+np.array((0,0,1.6*math.sin(math.pi*t))) for t in np.linspace(0,1,24)]),1.)],.30,br); lathe([(.5,1.9),(1.1,1.7),(2.6,.3),(4.3,-1.6),(4.25,-1.65),(2.5,.15),(1.0,1.5)],bl,tuple(b)); 
    bm=mat('bulb',(1,1,1),emit=(1,.70,.36),ek=90*lamp); bpy.ops.mesh.primitive_uv_sphere_add(radius=.95,location=tuple(b+(0,0,-.7))); bpy.context.object.data.materials.append(bm); bpy.context.object.visible_glossy=False; l=bpy.data.lights.new('lamp','SPOT'); l.energy=26000*lamp; l.color=(1,.74,.44); l.spot_size=2.3; l.spot_blend=.7; l.shadow_soft_size=1.6; o=link(bpy.data.objects.new('lamp',l)); aim(o,tuple(b+(0,0,-2.0)),(b[0]*.55,b[1]*.35,0))
    rk=mat('rack',rough=.5); img(rk,'wood.png',scale=(.25,.25,.25))
    for z in(1.4,5.6): bpy.ops.mesh.primitive_cube_add(size=1,location=(7.5,18.5,z)); o=bpy.context.object; o.scale=(15,3.2,.5); o.data.materials.append(rk)
    for x in(.3,14.7): bpy.ops.mesh.primitive_cube_add(size=1,location=(x,18.5,3)); o=bpy.context.object; o.scale=(.6,3.2,6); o.data.materials.append(rk)
    g=glass('tube'); q=RG(8); lq=[(.75,.30,.05),(.55,.72,.30),(.80,.62,.25),(.35,.55,.70)]
    for i in range(6):
        x=2.2+i*2.1; lathe([(0,.0),(.5,.12),(.8,.6),(.8,9.2),(.95,9.4),(.95,9.5),(.72,9.4),(.70,.65),(.45,.22),(0,.12)],g,(x,18.5,.9),48); h=q.uniform(2.5,5); liquid and lathe([(0,.14),(.44,.25),(.69,.68),(.69,h),(0,h)],clear(mat('lq%d'%i,lq[i%4],rough=.05,trans=.75,ior=1.33),.6),(x,18.5,.9),40)
    lathe([(0,0),(3.2,0),(3.3,.3),(.95,7.2),(.95,9.6),(1.15,9.8),(1.1,9.85),(.82,9.6),(.82,7.1),(3.1,.35),(3.0,.18),(0,.16)],glass('flask'),(-14.5,8.5,0)); lathe([(0,.2),(2.98,.22),(3.05,.4),(2.2,2.7),(0,2.7)],clear(mat('fl',(.70,.36,.08),rough=.05,trans=.7,ior=1.34),.6),(-14.5,8.5,0))
    # night window, far behind
    wl=mat('wall',(.09,.12,.115),rough=.85); quad(160,90,(0,44,40),wl,tilt=math.pi/2); nt=mat('night',(0,0,0),emit=(.03,.075,.17),ek=.55); quad(26,34,(14,43.8,31),nt,tilt=math.pi/2); fr=mat('frame',(.30,.28,.24),rough=.5)
    for x in(1,14,27): quad(1.0,35,(x,43.6,31),fr,tilt=math.pi/2)
    for z in(14,31,48): quad(27,1.0,(14,43.6,z),fr,tilt=math.pi/2)
    area((14,42,30),(0,5,0),26,900,(.35,.55,1.)); world((.010,.014,.022),1.)
def scr(s,hot=1):
    m=mat('scr',(0,0,0),rough=.12,coat=1.); t=img(m,'screen%d.png'%(10*hot),'Emission Color'); b=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'); b.inputs['Emission Strength'].default_value=3.2; quad(27,36,(0,0,20),m,tilt=math.pi/2); bz=mat('bz',(.012,.013,.015),rough=.35,coat=.3)
    for x,z,w,h in((-14.1,20,1.2,38.4),(14.1,20,1.2,38.4),(0,38.6,29.4,1.2),(0,1.4,29.4,1.2)): bpy.ops.mesh.primitive_cube_add(size=1,location=(x,.1,z)); o=bpy.context.object; o.scale=(w,1.6,h); o.data.materials.append(bz)
    dk=mat('desk',(.03,.03,.034),rough=.22,coat=.5); quad(160,90,(0,-20,0),dk); kc=mat('key',(.05,.052,.058),rough=.42); q=RG(2)
    for j in range(5):
        for i in range(15): bpy.ops.mesh.primitive_cube_add(size=1,location=(-14+i*2.0+.5*(j%2),-11-j*2.0,.75)); o=bpy.context.object; o.scale=(1.72,1.72,.7); o.data.materials.append(kc); bv=o.modifiers.new('b','BEVEL'); bv.width=.13; bv.segments=2
    area((-30,-30,40),(0,0,10),20,700,(.35,.5,1.)); area((34,10,30),(0,-5,10),14,1500,(1.,.45,.25)); world((.002,.003,.006),1.); return m
if __name__=='__main__':
    t=time.time(); s=reset(608,1080); fast(s,12); room(s); dish((-1.2,-.5,0)); P=np.array((-7.5,-24.,17.)); c=cam(P,(2.2,6.2,3.6),38,22,1.); c.data.dof.aperture_fstop=1.1; c.data.dof.focus_distance=float(np.linalg.norm(P-(-1.2,-.5,.5))); s.view_settings.look='AgX - Medium High Contrast'; shoot('lab.png'); print('TIME',time.time()-t)
    P=np.array((-3.6,-7.5,6.4)); aim(c,P,(-.9,-.1,.2)); c.data.dof.aperture_fstop=.55; c.data.dof.focus_distance=float(np.linalg.norm(P-(-1.,-.8,.5))); t=time.time(); shoot('lab2.png'); print('TIME',time.time()-t)
    P=np.array((9.,-10.,19.)); aim(c,P,(9.9,2.2,0)); c.data.dof.aperture_fstop=1.2; c.data.dof.focus_distance=float(np.linalg.norm(P-(9.9,1.,.4))); t=time.time(); shoot('lab3.png'); print('TIME',time.time()-t)
