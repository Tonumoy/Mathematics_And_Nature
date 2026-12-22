import sys, os, gl, tl
W,H,FPS,A,B,OUT=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5]),sys.argv[6]
os.makedirs(OUT,exist_ok=True)
for f in range(A,B):
    p=f'{OUT}/{f:05d}.jpg'
    if os.path.exists(p): continue
    gl.render(tl.uni(f/FPS),W,H).save(p,quality=95)
print('done',A,B)
