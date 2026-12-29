import sys; sys.argv=['x','lib']
exec(open('escape.py').read())
best=None
for seed in range(3,16):
    try: A,B,t0,c=trial(55,.35,12,24,seed)
    except Exception: continue
    if t0 is None or t0>6: continue
    k0=int(t0*30); nd=[]
    for q in range(k0,min(len(A),k0+int(5.4*30))): d=np.hypot(A[q,:,0]-A[q,esc,0],A[q,:,1]-A[q,esc,1]); d[esc]=9; nd.append(d.min())
    print(seed,round(t0,2),c,'closest',round(min(nd),2),flush=True)
    if c[2]>=22 and (best is None or min(nd)>best[0]): best=(min(nd),A[k0:],B[int(t0*15):],esc)
    if best and best[0]>1.15: break
np.savez('escape.npz',A=best[1],B=best[2],esc=best[3],t0=0.); print('kept',best[0],best[1].shape)
