import mujoco,numpy as np,json
A='/home/claude/flybody/flybody/fruitfly/assets/'
m=mujoco.MjModel.from_xml_path(A+'fruitfly.xml');d=mujoco.MjData(m)
J={m.joint(j).name:(m.jnt_qposadr[j],m.jnt_dofadr[j],j) for j in range(m.njnt)}
LEG=('coxa','femur','tibia','tarsus')
q0=m.qpos0.copy()
for n,(a,_,j) in J.items():
    if m.jnt_type[j]==3 and not any(k in n for k in LEG): q0[a]=m.qpos_spring[a]
spring=q0.copy()
for n,(a,_,j) in J.items():
    if any(k in n for k in LEG): spring[a]=m.qpos_spring[a]
def fk(q):
    d.qpos[:]=q;mujoco.mj_forward(m,d);X=np.zeros((m.nbody,4,4));X[:,:3,:3]=d.xmat.reshape(-1,3,3);X[:,:3,3]=d.xpos;X[:,3,3]=1;return X
X0=fk(q0);X0i=np.linalg.inv(X0)
site={s:d.site('claw_'+s).xpos.copy() for s in('T1_left','T1_right','T2_left','T2_right','T3_left','T3_right')}
print({k:v.round(3).tolist() for k,v in site.items()})
def ik(q,goals,it=60,reg=.02):
    q=q.copy()
    for _ in range(it):
        d.qpos[:]=q;mujoco.mj_forward(m,d)
        for s,g in goals.items():
            dofs=[(a,v,j) for n,(a,v,j) in J.items() if s in n and any(k in n for k in LEG)];jac=np.zeros((3,m.nv));mujoco.mj_jacSite(m,d,jac,None,d.site('claw_'+s).id)
            K=jac[:,[v for _,v,_ in dofs]];e=np.asarray(g)-d.site('claw_'+s).xpos;e=np.clip(e,-.03,.03)
            home=np.array([q0[a]-q[a] for a,_,_ in dofs]);dq=K.T@np.linalg.solve(K@K.T+1e-6*np.eye(3),e);N=np.eye(len(dofs))-np.linalg.pinv(K)@K;dq=dq+N@home*reg
            for (a,_,j),x in zip(dofs,dq): q[a]=np.clip(q[a]+np.clip(x,-.25,.25),*m.jnt_range[j])
    mujoco.mj_forward(m,d);d.qpos[:]=q;mujoco.mj_forward(m,d);err=max(np.linalg.norm(np.asarray(g)-d.site('claw_'+s).xpos) for s,g in goals.items());return q,err
tr={}
def rec(name,qs): tr[name]=np.array([[(X@Y) for X,Y in zip(fk(q),X0i)] for q in qs])[:,:,:3,:].astype(np.float32)
# wing cycle: base pattern shipped with flybody (yaw, roll, pitch); halteres swing opposite to the wings
x=np.linspace(0,2*np.pi,49)[:-1];Q=[]
for u in x:
    q=q0.copy()
    for s in('left','right'):
        q[J['wing_yaw_'+s][0]]=1.1*np.sin(u-np.pi/2)+.3;q[J['wing_roll_'+s][0]]=.25*np.sin(u*1.0)-.1;q[J['wing_pitch_'+s][0]]=1.35*np.sin(u)+.8;q[J['haltere_'+s][0]]=.55*np.sin(u+np.pi/2)
    Q.append(q)
rec('wing',Q)
rec('wingopen',[q0+(Q[0]-q0)*k for k in np.linspace(0,1,13)])
rec('tuck',[q0+(spring-q0)*(k*k*(3-2*k)) for k in np.linspace(0,1,21)])
# foot rubbing: front feet meet below and ahead of the head and slide along each other
def rub(p,mix=1.):
    s=.016*np.sin(p);c=np.array([.150,0,-.062]);t={'T1_left':c+[s,.004,.5*s],'T1_right':c+[-s,-.004,-.5*s]};return {k:site[k]*(1-mix)+np.asarray(v)*mix for k,v in t.items()}
q=q0.copy();In=[q0];
for k in np.linspace(.08,1,16):
    q,e=ik(q,rub(0,k*k*(3-2*k)));In.append(q)
print('rub reach error',round(e,4));G=[]
for p in np.linspace(0,2*np.pi,25)[:-1]: q,e=ik(q,rub(p),25);G.append(q)
print('rub error',round(e,4));rec('rubin',In);rec('rub',G)
# tripod walk, feet on the ground
Wk=[];q=q0.copy();T={'T1_left':0,'T2_right':0,'T3_left':0,'T1_right':np.pi,'T2_left':np.pi,'T3_right':np.pi};me=0
for rep in range(2):
    Wk=[]
    for p in np.linspace(0,2*np.pi,41)[:-1]:
        g={}
        for s,o in T.items():
            a=(p+o)%(2*np.pi);st=.036
            if a<np.pi: dx=st*(1-2*a/np.pi);dz=0
            else: b=(a-np.pi)/np.pi;dx=st*(-np.cos(np.pi*b));dz=.022*np.sin(np.pi*b)
            g[s]=site[s]+[dx,0,dz]
        q,e=ik(q,g,20);me=max(me,e);Wk.append(q)
print('walk error',round(me,4));rec('walk',Wk)
off=0;meta={'bodies':[m.body(i).name for i in range(m.nbody)],'tracks':{}};b=b''
for n,a in tr.items(): meta['tracks'][n]=dict(o=len(b)//4,f=a.shape[0]);b+=a.tobytes()
open('work/film/pose.bin','wb').write(b);json.dump(meta,open('work/film/pose.json','w'));print(len(b)/1e6,{n:a.shape for n,a in tr.items()})
# real neurons in the real hemibrain mesh (8 nm voxels), centred, micrometres
import trimesh
H=trimesh.load('fb/x/flybrains/meshes/JRCFIB2018Fraw.ply');c=H.bounds.mean(0);H=H.simplify_quadric_decimation(face_count=16000) if len(H.faces)>16000 and hasattr(H,'simplify_quadric_decimation') else H
N=[]
for f in('722817260','754534424','754538881','1734350788','1734350908'):
    L=[l.split() for l in open(f'nv/x/navis/data/swc/{f}.swc') if l[0]!='#'];P={int(l[0]):(np.array([float(v) for v in l[2:5]])-c)*.008 for l in L};par={int(l[0]):int(l[6]) for l in L};dist={}
    for k in P:
        ch=[];z=k
        while z not in dist and par[z]!=-1: ch.append(z);z=par[z]
        if par[z]==-1: dist.setdefault(z,0.)
        for w in reversed(ch): dist[w]=dist[par[w]]+float(np.linalg.norm(P[w]-P[par[w]]))
    N.append([[*(round(float(v),2) for v in P[par[k]]),*(round(float(v),2) for v in P[k]),round(dist[k],1)] for k in P if par[k]!=-1])
json.dump(dict(v=np.round((H.vertices-c)*.008,2).tolist(),f=H.faces.tolist(),n=N),open('work/film/brain.json','w'));print('neurons',[len(n) for n in N],'um',((H.bounds[1]-H.bounds[0])*.008).round())
