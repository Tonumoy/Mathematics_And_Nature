import subprocess,numpy as np
SR=48000;N=82*SR
rd=lambda f:np.frombuffer(subprocess.run(f'ffmpeg -v error -i {f} -ac 2 -ar {SR} -f f32le -',shell=True,capture_output=True).stdout,np.float32).reshape(-1,2)
m=rd('au/mF.mp3');v=rd('au/voice.wav')
def onset(a,b):
    e=np.array([np.sqrt((m[i:i+480]**2).mean()) for i in range(int(a*SR),int(b*SR),240)]);d=e[4:]-e[:-4];return a+(np.argmax(d)+2)*240/SR
K=onset(7,9);H=onset(71,73);print('music kick',round(K,3),'music hit',round(H,3))
HIT=78.15;START=7.10
out=np.zeros((N,2),np.float32)
def put(t0,t1,src,g,fi=.02,fo=.05):
    n=int((t1-t0)*SR);s=int(src*SR);x=m[s:s+n].copy();n=len(x);t=np.arange(n)/SR;e=np.minimum(1,t/fi)*np.minimum(1,(n/SR-t)/fo);out[int(t0*SR):int(t0*SR)+n]+=x*(e*10**(g/20))[:,None]
put(0,START+.05,K-START,14,.02,.05)             # sly quiet opening, lifted
put(START-.01,59.72,K-.01,0,.005,.30)            # the machine gets built
put(59.70,62.36,.75,19,.05,.25)                  # "never planning something evil": only the sneaky figure
put(62.28,82.0,H-HIT+62.28,0,.06,.35)            # brain, drone, hush, hit
t=np.arange(N)/SR
g=np.interp(t,[0,.05,7.0,7.2,25,59.6,62.4,74,75.9,78.10,78.15,78.5,79.0,80.6,81.0,82],[1,1,1,2,1.5,1.5,1.5,1.5,2,3,0,-4,-9,-9,-3,-3])
out*=(10**(g/20))[:,None]
V=np.zeros((N,2),np.float32);a=int(.12*SR);V[a:a+len(v)]=v[:N-a]
env=np.sqrt(np.convolve((V[:,0]**2),np.ones(4800)/4800,'same'));duck=np.where(env>.012,1.,0);k=int(.22*SR);duck=np.convolve(duck,np.ones(k)/k,'same')
out*=(10**(-6.5*duck/20))[:,None]
mix=out+V;mix=np.tanh(mix*1.02)/1.02
mix.astype(np.float32).tofile('au/mix.raw')
subprocess.run(f'ffmpeg -y -v error -f f32le -ar {SR} -ac 2 -i au/mix.raw -af "loudnorm=I=-14.5:TP=-1.5:LRA=11:linear=true" -ar {SR} au/mix.wav',shell=True,check=True)
db=lambda x:round(float(20*np.log10(np.sqrt((x**2).mean())+1e-9)),1)
for s in range(0,82,3): print(s,'voice',db(V[s*SR:(s+3)*SR]),'music',db(out[s*SR:(s+3)*SR]),end=' | ')
print();print(subprocess.run('ffmpeg -hide_banner -i au/mix.wav -af ebur128=peak=true -f null - 2>&1 | tail -12 | grep -E "I:|Peak:|LRA:"',shell=True,capture_output=True,text=True).stdout)
