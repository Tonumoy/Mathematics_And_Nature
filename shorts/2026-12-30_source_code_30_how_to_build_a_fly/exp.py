import mujoco,numpy as np,json,trimesh
A='/home/claude/flybody/flybody/fruitfly/assets/';F='/home/claude/fly/fb/x/flybrains/meshes/'
m=mujoco.MjModel.from_xml_path(A+'fruitfly.xml');d=mujoco.MjData(m)
# standing pose: use the model's spring reference (resting) angles
for j in range(m.njnt):
    if m.jnt_type[j]==3 and not any(k in m.joint(j).name for k in('coxa','femur','tibia','tarsus','claw')): d.qpos[m.jnt_qposadr[j]]=m.qpos_spring[m.jnt_qposadr[j]]
mujoco.mj_forward(m,d);buf=[];meta=[];off=0
def add(name,body,mat,V,F_,pos,R):
    global off
    V=np.asarray(V,np.float32);F_=np.asarray(F_,np.uint32);buf.append(V.tobytes());a=off;off+=V.nbytes;buf.append(F_.tobytes());b=off;off+=F_.nbytes
    meta.append(dict(n=name,b=body,m=mat,v=[a,len(V)],f=[b,len(F_)],p=[float(x) for x in pos],R=[float(x) for x in np.asarray(R).ravel()]))
lo=np.full(3,9.);hi=-lo
for g in range(m.ngeom):
    if m.geom_type[g]!=7 or m.geom_group[g]!=1: continue
    k=m.geom_dataid[g];V=m.mesh_vert[m.mesh_vertadr[k]:m.mesh_vertadr[k]+m.mesh_vertnum[k]];f=m.mesh_face[m.mesh_faceadr[k]:m.mesh_faceadr[k]+m.mesh_facenum[k]]
    t=trimesh.Trimesh(V,f,process=True);R=d.geom_xmat[g].reshape(3,3);W=t.vertices@R.T+d.geom_xpos[g];lo=np.minimum(lo,W.min(0));hi=np.maximum(hi,W.max(0))
    c=W.mean(0);hinge=d.xpos[m.geom_bodyid[g]].tolist();add(m.mesh(k).name,m.body(m.geom_bodyid[g]).name,m.mat(m.geom_matid[g]).name,W-c,t.faces,c,np.eye(3));meta[-1]['h']=hinge
print('bounds',lo.round(3),hi.round(3),len(meta))
for n,f in(('brain','BANC_brain.ply'),('cord','BANC_vnc.ply')):
    t=trimesh.load(F+f);print(n,len(t.faces),t.bounds.round(0).tolist())
    V=t.vertices*1e-7   # nm -> cm
    add(n,n,'nerve',V,t.faces,[0,0,0],np.eye(3))
open('work/film/fly.bin','wb').write(b''.join(buf));json.dump(meta,open('work/film/fly.json','w'));print(off/1e6,'MB')
