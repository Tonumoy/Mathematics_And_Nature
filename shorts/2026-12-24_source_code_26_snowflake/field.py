"""re-run the hero flake and keep the vapour field, so the lines on screen are the real field"""
import os;os.environ['SN']='421'
import re,pickle,numpy as np
q=pickle.load(open('fl_19.pkl','rb'))
s=open('snow.py').read()
s=s.replace("S[k,i,j]=c[i,j] if a[i,j] else 0","S[k,i,j]=0 if a[i,j] else d[i,j]").replace("St[k]=R;k+=1","St[k]=t;k+=1")
open('snowf.py','w').write(s);import snowf
P=np.array([p[1] for p in q['ph']],np.float32);T=np.array([p[0] for p in q['ph']],np.int64);ev=max(1,q['T']//220)
a,c,at,S,St,t,R=snowf.run(22000,q['rho'],P,T,1,ev,225,188,0.)
print(q['T'],t,R,q['rho'],(at!=q['at']).sum(),S.shape,S.max(),(at>=0).sum(),q['ph'],[int(((at>=0)&(at<=x)).sum()) for x in T])
np.savez('field.npz',S=S.astype('f2'),St=St)
