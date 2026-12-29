"""Blender helpers: point clouds of atoms, materials, light, camera"""
import bpy,math,numpy as np
from mathutils import Vector,Matrix
def reset(w=720,h=1280,spp=24):
    bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; s.render.engine='CYCLES'; c=s.cycles; c.device='CPU'; c.samples=spp; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.use_adaptive_sampling=True; c.adaptive_threshold=.03; c.max_bounces=7; c.diffuse_bounces=2; c.glossy_bounces=3; c.transmission_bounces=6; c.transparent_max_bounces=8; c.caustics_reflective=False; c.caustics_refractive=False; c.sample_clamp_indirect=6; s.render.resolution_x=w; s.render.resolution_y=h; s.render.use_persistent_data=True; s.render.threads_mode='FIXED'; s.render.threads=2
    s.view_settings.view_transform='AgX'; s.view_settings.look='AgX - Medium High Contrast'; w_=bpy.data.worlds.new('w'); s.world=w_; w_.use_nodes=True; return s
def world(c,k=1.): n=bpy.context.scene.world.node_tree.nodes; b=next(x for x in n if x.type=='BACKGROUND'); b.inputs[0].default_value=(*c,1); b.inputs[1].default_value=k
def link(o): bpy.context.scene.collection.objects.link(o); return o
def cam(p,t,lens=50,f=None,fs=2.8,roll=0):
    c=bpy.data.cameras.new('c'); o=link(bpy.data.objects.new('cam',c)); bpy.context.scene.camera=o; c.lens=lens; c.sensor_fit='VERTICAL'; c.sensor_height=36; c.clip_end=1e5; c.clip_start=.001; aim(o,p,t,roll); c.dof.use_dof=f is not None
    if f is not None: c.dof.focus_distance=f; c.dof.aperture_fstop=fs
    return o
def aim(o,p,t,roll=0): d=Vector(t)-Vector(p); q=d.to_track_quat('-Z','Y'); o.matrix_world=Matrix.Translation(Vector(p))@q.to_matrix().to_4x4()@Matrix.Rotation(roll,4,'Z')
def area(p,t,size,e,c=(1,1,1),sy=None):
    l=bpy.data.lights.new('l','AREA'); l.energy=e; l.color=c; l.size=size; 
    if sy: l.shape='RECTANGLE'; l.size_y=sy
    o=link(bpy.data.objects.new('l',l)); aim(o,p,t); return o
def mat(name,col=(.8,.8,.8),rough=.4,sss=0.,srad=(1,.3,.2),sscale=1.,metal=0.,trans=0.,ior=1.45,emit=None,ek=0.,attr=None,coat=0.,bump=None,eattr=None,alpha=1.,sheen=0.):
    m=bpy.data.materials.new(name); m.use_nodes=True; N,L=m.node_tree.nodes,m.node_tree.links; b=next(n for n in N if n.type=='BSDF_PRINCIPLED'); I=b.inputs; I['Base Color'].default_value=(*col,1); I['Roughness'].default_value=rough; I['Metallic'].default_value=metal; I['IOR'].default_value=ior; I['Transmission Weight'].default_value=trans; I['Subsurface Weight'].default_value=sss; I['Subsurface Radius'].default_value=srad; I['Subsurface Scale'].default_value=sscale; I['Coat Weight'].default_value=coat; I['Alpha'].default_value=alpha; I['Sheen Weight'].default_value=sheen
    if attr: a=N.new('ShaderNodeAttribute'); a.attribute_name=attr; L.new(a.outputs['Color'],I['Base Color'])
    if emit: I['Emission Color'].default_value=(*emit,1); I['Emission Strength'].default_value=ek
    if eattr: a=N.new('ShaderNodeAttribute'); a.attribute_name=eattr; L.new(a.outputs['Color'],I['Emission Color']); I['Emission Strength'].default_value=1.
    if bump: sc,st,dist=bump; t=N.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=sc; t.inputs['Detail'].default_value=5; q=N.new('ShaderNodeBump'); q.inputs['Strength'].default_value=st; q.inputs['Distance'].default_value=dist; co=N.new('ShaderNodeTexCoord'); L.new(co.outputs['Object'],t.inputs['Vector']); L.new(t.outputs[0],q.inputs['Height']); L.new(q.outputs[0],I['Normal'])
    return m
def cloud(name,X,R,m,col=None,emi=None):
    pc=bpy.data.pointclouds.new(name); pc.resize(len(X)); o=link(bpy.data.objects.new(name,pc)); pc.materials.append(m); setc(o,X,R,col,emi); return o
def setc(o,X,R=None,col=None,emi=None):
    pc=o.data; at=pc.attributes; at['position'].data.foreach_set('vector',np.asarray(X,'f4').ravel())
    if R is not None: a=at.get('radius') or at.new('radius','FLOAT','POINT'); a.data.foreach_set('value',np.broadcast_to(np.asarray(R,'f4'),(len(X),)).copy())
    for n,v in(('col',col),('emi',emi)):
        if v is not None: a=at.get(n) or at.new(n,'FLOAT_COLOR','POINT'); a.data.foreach_set('color',np.c_[np.broadcast_to(np.asarray(v,'f4'),(len(X),3)),np.ones(len(X),'f4')].astype('f4').ravel())
    pc.update_tag()
def mesh(name,V,F,m,smooth=True):
    d=bpy.data.meshes.new(name); d.from_pydata([tuple(v) for v in V],[],[tuple(f) for f in F]); d.update()
    if smooth: d.polygons.foreach_set('use_smooth',np.ones(len(d.polygons),bool))
    if m: d.materials.append(m)
    return link(bpy.data.objects.new(name,d))
def curve(name,Ps,r,m,res=2):
    c=bpy.data.curves.new(name,'CURVE'); c.dimensions='3D'; c.bevel_depth=1.; c.bevel_resolution=res; c.use_fill_caps=True
    for P,rr in Ps:
        s=c.splines.new('POLY'); s.points.add(len(P)-1); rr=np.broadcast_to(rr,(len(P),)); s.points.foreach_set('co',np.c_[P,np.ones(len(P))].astype('f4').ravel()); s.points.foreach_set('radius',np.asarray(rr*r,'f4')); s.use_smooth=True
    c.materials.append(m); return link(bpy.data.objects.new(name,c))
def shoot(path,s=None): s=s or bpy.context.scene; s.render.filepath=path; s.render.image_settings.file_format='PNG'; bpy.ops.render.render(write_still=True)
