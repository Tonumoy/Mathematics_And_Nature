import gl, sys, math, os
a,b=int(sys.argv[1]),int(sys.argv[2]); N=120
A=dict(T=1.0, crater=1.0, flash=0.0, xray=0.0, debris=1.0, probe=-1.0,camPos=[390,140,440], camTgt=[0,-25,0], fov=1.45, didyPos=[-650,-1150,-1100])
for i in range(a,b):
    f=f'tumble/{i:04d}.png'
    if os.path.exists(f): continue
    u=i/(N-1); e=1-(1-u)**2   # ease out to pose 0
    spin=-2.2*(1-e); tilt=0.55*math.sin(math.pi*u)*(1-u)
    gl.render(dict(A,spin=spin,tilt=tilt,T=1.0+u*3),810,1440).resize((1080,1920),__import__("PIL.Image").Image.LANCZOS).save(f)
