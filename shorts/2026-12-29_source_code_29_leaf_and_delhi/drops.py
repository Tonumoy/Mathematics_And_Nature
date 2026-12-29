import numpy as np,soundfile as sf,subprocess,film3 as F
SR=48000; n=int(F.DUR*SR); r=np.random.default_rng(2); out=np.zeros((n,2)); sc=[82.4,98.,110.,123.5,146.8,164.8,196.,220.,246.9,293.7,329.6]
CT=(F.CS[:,:4]-np.r_[F.HOME,0,0])/np.array([1300,-1300,1,1]); EV=[(F.PE['S'],F.PE['P'][0],F.fp,3.0,21.0),(CT,np.zeros(2),F.fc,29.6,45.0)]
for k,x in (('mango',0),('oak',1),('betel',2),('maple',3)):
    D=F.SIM[k]; q=D['S'].copy(); NS=D['NS']; EV.append((q,D['P'][0],lambda t,x=x,NS=NS:1.5+(NS-1.5)*np.clip((t-22.0-.15*x)/5.6,0,1)**1.2+np.arange(len(t))*1e-9,22.0,28.6))
for e,c0,fn,a,b in EV:
    tt=np.linspace(a,b,5000); fs=fn(tt); T=np.interp(e[:,3],fs,tt)
    for i in np.argsort(T):
        t=T[i]
        if e[i,3]>9e5: continue
        c=((T>t-.12)&(T<t+.12)).sum()
        if c>9 and r.random()>9/c: continue
        d=np.hypot(*(e[i,:2]-c0)); f=sc[min(10,int(d/1.2*11))]*2; w=np.arange(int(.55*SR))/SR; y=(np.sin(2*np.pi*f*w)+.25*np.sin(4*np.pi*f*w)*np.exp(-w*9))*np.exp(-w*8.5)*np.clip(w/.006,0,1); k=int(t*SR); y=y[:n-k]; p=np.clip(e[i,0]*1.2,-.6,.6); out[k:k+len(y)]+=y[:,None]*.10/min(c,9)**.5*np.array([1-max(0,p),1+min(0,p)])
for q,g in((.071,.34),(.113,.26),(.171,.18),(.263,.12)): z=np.zeros_like(out); k=int(q*SR); z[k:]=out[:-k][:,::-1]; out+=z*g
sf.write('drops.wav',out,SR)
