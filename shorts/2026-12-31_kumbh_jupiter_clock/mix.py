import subprocess,numpy as np
SR=48000;import json;OF=json.load(open('off.json'));DD,X,L,SK=OF['D'],OF['X'],OF['L'],OF['SK'];T=sum(L)-SK;D0=round((61.0+DD+T)*30)/30;WP=json.load(open('warp.json'));D=WP['DUR'];INV=lambda q:float(np.interp(q,[b for _,b in WP['A']],[a for a,_ in WP['A']])) if q>50.6 else q;N=int(D*SR)
rd=lambda f:np.frombuffer(subprocess.run(f'ffmpeg -v error -i {f} -ac 2 -ar {SR} -f f32le -',shell=True,capture_output=True).stdout,np.float32).reshape(-1,2)
m=rd('au/m.mp3');f=rd('au/f2.mp3');v=np.repeat(np.fromfile('au/V.raw',np.float32)[:,None],2,1)
def onset(x,a,b):
    e=np.array([np.sqrt((x[i:i+960]**2).mean()) for i in range(int(a*SR),int(b*SR),240)]);d=e[6:]-e[:-6];return a+(np.argmax(d)+3)*240/SR
H=onset(m,28,36);print('hit in music',round(H,2))
OUT=31.62;off=OUT-H      # the big hit lands on "out"
o=np.zeros((N,2),np.float32)
def put(x,at,src,ln,g,fi,fo):
    s=int(src*SR);n=min(int(ln*SR),len(x)-s,N-int(at*SR));y=x[s:s+n].copy();t=np.arange(n)/SR;e=np.minimum(1,t/fi)*np.minimum(1,(n/SR-t)/fo);i=int(at*SR);o[i:i+n]+=y*(e*10**(g/20))[:,None]
print('offset',round(off,2))
if off>=0: put(m,0,0,off+.6,3,.02,.5)
put(m,max(off,0),max(-off,0),36.6+DD-max(off,0)+1.2,3,.4 if off>0 else .02,2.6)
z0=X[0]+L[0]                                       # the clock part ends, "So who are these people?"
put(m,34.3,H-20.5,z0-34.3+1.2,2.0,1.4,2.6)          # the quiet clock music carries the full and half rounds
f0=D0-41.0;print('flute from',round(f0,2),'reveal at',round(z0,2))
# flute carries on: phrase one, the middle, then the long ending on the last screen
a0=55.35-16.6;put(f,a0+.6,.6,24.6,-1.2,1.2,2.4)      # flute, once: its climb to high D ends exactly on "gather", the city lights
s2=np.fromfile('au/score2.raw','f4').reshape(-1,2);o[:min(N,len(s2))]+=s2[:N]*(10**(np.interp(np.arange(min(N,len(s2)))/SR,[62,64,73,76,91.5,93.2,97],[-1.5,-2.5,-2.5,.5,.5,-3,-3])/20))[:,None].astype('f4')      # new second half (score.py): runs, rounds, thank you, home
# deep soft swell under the two grand moments (own sound, no pitch clash: only very low)
def swell(at,ln,g):
    n=int(ln*SR);t=np.arange(n)/SR;e=np.minimum(1,t/.9)**2*np.exp(-np.maximum(t-.9,0)/1.5)*np.minimum(1,(ln-t)/.5);r=np.random.RandomState(4).randn(n);r=np.convolve(r,np.ones(400)/400,'same');r/=np.abs(r).max()
    y=(np.sin(2*np.pi*(46*t))*.8+np.sin(2*np.pi*69*t)*.25+r*.35)*e*10**(g/20);i=int(at*SR);o[i:i+n]+=y[:len(o)-i,None].astype('f4')
swell(INV(53.63)-.25,5.5,-19);swell(INV(56.87)-.6,5.5,-19)
V=np.zeros((N,2),np.float32);v=v[:N];V[:len(v)]=v
import json;w=json.load(open('words.json'));print('voice ends',len(v)/SR,'last word',w[-1])
env=np.sqrt(np.convolve(V[:,0]**2,np.ones(4800)/4800,'same'));dk=np.where(env>.012,1.,0);k=int(.25*SR);dk=np.convolve(dk,np.ones(k)/k,'same');o*=(10**(-6.5*dk/20))[:,None]
T_=np.arange(N)/SR;G=np.interp(T_,[0,26,27.2,31.2,31.54,31.72,32.8]+[36+DD,X[0]+L[0]+4,X[0]+L[0]+6,D-3.0,D-2.2,D-.4,D],[0,0,-5.5,-7,-7,-1.5,-1.5,0,0,-3.2,-3.2,-.5,-.5,-6]);o*=(10**(G/20))[:,None]
tk=rd('au/tick.mp3')[:int(.12*SR)].copy();tk*=np.minimum(1,(len(tk)-np.arange(len(tk)))/2400)[:,None]
import film
for i,q in enumerate(film.TK+[a for _,a in film.LAND]+[34.22]+[X[0]+q for q in film.S1+film.S2+film.S4]+[INV(X[1]+L[0]+q) for q in film.N1+film.N2]):
    gk=5.0 if i<2 or 11<i<17 else 2.8;j=int((q-.01)*SR);o[j:j+len(tk)]+=tk*gk
x=np.tanh((o+V)*1.02)/1.02;x.astype('f4').tofile('au/x.raw')
subprocess.run(f'ffmpeg -y -v error -f f32le -ar {SR} -ac 2 -i au/x.raw -af "loudnorm=I=-14.5:TP=-1.5:LRA=11:linear=true" -ar {SR} au/mix.wav',shell=True,check=True)
db=lambda q:round(float(20*np.log10(np.sqrt((q**2).mean())+1e-9)),1)
for s in range(0,int(D)-2,3): print(s,db(V[s*SR:(s+3)*SR]),db(o[s*SR:(s+3)*SR]),end=' | ')
print(subprocess.run('ffmpeg -hide_banner -i au/mix.wav -af ebur128=peak=true -f null - 2>&1 | tail -12 | grep -E "I:|Peak:"',shell=True,capture_output=True,text=True).stdout)
