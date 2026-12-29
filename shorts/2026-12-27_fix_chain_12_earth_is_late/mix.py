"""Voice + music + event sounds -> mixA.wav / mixB.wav"""
import numpy as np,soundfile as sf,subprocess,json,math,sys,pyloudnorm as pl
from cap import L,K,DUR
SR=48000;n=int(DUR*SR);tt=np.arange(n)/SR
def load(f,ch=2,af='anull'): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-af',af,'-ac',str(ch),'-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,'f4').astype('f8').reshape(-1,ch)
rms=lambda y:20*np.log10(np.sqrt(np.mean(y**2))+1e-9); db=lambda x:10**(x/20)
v=load('vo.mp3',1,f'atempo={K},highpass=f=70,acompressor=threshold=-20dB:ratio=3:attack=5:release=80')[:,0]; vo=np.zeros(n); SP=[]
for i_,(a,b,t,s) in enumerate(L):
    lead=.05 if a>0 else 0; i,j=int((a/K-lead)*SR),int((b/K+.05)*SR); y=v[i:j].copy(); y[:240]*=np.linspace(0,1,240); y[-1800:]*=np.linspace(1,0,1800); q=int((t-lead)*SR); y=y[:n-q]; vo[q:q+len(y)]+=y; SP.append((t,t+(b-a)/K))
vo*=db(-15.5-pl.Meter(SR).integrated_loudness(vo))
def lay(m,src,at,d): o=np.zeros((n,2)); i=int(at*SR); y=m[int(src*SR):int((src+d)*SR)][:n-i]; o[i:i+len(y)]=y; return o
def xf(a,b,at,w=.12): g=np.clip((tt-at)/w+.5,0,1)[:,None]*math.pi/2; return a*np.cos(g)+b*np.sin(g)
def level(X,tgt=-17.,r=.60,w=1.2):
    e=np.sqrt(np.convolve(X.mean(1)**2,np.ones(int(w*SR))/int(w*SR),'same'))+1e-4; g=np.clip((tgt-20*np.log10(e))*r,-4,14); return X*db(np.interp(tt,tt[::4800],g[::4800]))[:,None]
def musA():
    A=load('mA.mp3'); X=lay(A,3,0,27.5); X=xf(X,lay(A,26.0,26.5,19),27.0,.25); X=xf(X,lay(A,56.55,43.8,9.4),44.28,.10); return X
def musB():
    B=load('mB.mp3'); T=load('mB.mp3',2,'highpass=f=260,lowpass=f=2600'); X=lay(B,0,0,9.1); Q=load('mB.mp3',2,'lowpass=f=190,lowpass=f=190'); X=xf(X,lay(B,50.30,8.95,7.6)+lay(Q,8.95,8.95,7.6)*.45,9.0,.08); X=xf(X,lay(B,10.9,16.2,11.1),16.4,.4); X=xf(X,lay(T,21.9,27.0,8.1),27.15,.3); X=xf(X,lay(B,32.4,34.9,6.6),35.05,.3); X=xf(X,lay(B,60.98,41.42,5.0),41.45,.06); return xf(X,lay(B,2.9,46.0,6.6),46.25,.4)
fx=np.zeros((n,2)); r=np.random.default_rng(3)
def put(t,y,g=1.,pan=0.): i=int(t*SR); y=np.asarray(y)[:n-i]; fx[i:i+len(y)]+=(y[:,None] if y.ndim==1 else y)*g*np.array([1-max(0,pan),1+min(0,pan)])
def boom(t,g,f=38): w=np.arange(int(1.9*SR))/SR; put(t,np.sin(2*np.pi*(f*w+24*(1-np.exp(-9*w))/9))*np.exp(-2.4*w)*np.clip(w/.004,0,1),g)
def whoosh(t,d,g,rev=False):
    m=int(d*SR); w=np.arange(m)/m; e=np.sin(np.pi*w**(.6 if rev else 1.5))**2; q=np.fft.irfft(np.fft.rfft(r.normal(0,1,m))*np.exp(-((np.fft.rfftfreq(m,1/SR)-700)/900)**2),m); put(t,q/np.abs(q).max()*e,g)
def tick(t,g=.05,f=2300): w=np.arange(1500)/SR; put(t,(np.sin(2*np.pi*f*w)+.5*np.sin(2*np.pi*f*1.51*w))*np.exp(-w*170),g)
def pen(t,d,g=.05): m=int(d*SR); q=r.normal(0,1,m); q=np.diff(q,prepend=0); e=(.55+.45*np.sin(np.arange(m)/SR*2*np.pi*7+r.uniform(0,6)))*np.clip(np.arange(m)/2000,0,1)*np.clip((m-np.arange(m))/3000,0,1); put(t,q*e,g)
te=load('tear.mp3'); te/=np.abs(te).max()
for t in(16.22,37.25,41.95,44.32): put(t,te,.26); 
whoosh(2.2,1.5,.20,True); whoosh(8.7,1.0,.24); whoosh(12.9,1.5,.24); whoosh(15.15,.95,.24); boom(0,.22); boom(9.03,.42); boom(41.45,.42); boom(26.0,.20)
for k in range(12): tick(3.6+k*(8.75-3.6)/12,.045)
for k in range(4): put(17.15+k*.28,r.normal(0,1,3400)*np.exp(-np.arange(3400)/SR*70),.05)
for k in range(11): tick(21.05+k*.105,.05)
for t,d in((16.7,.6),(20.,.6),(23.5,.5),(23.9,2.0),(25.75,.4),(27.2,1.0),(31.0,.3),(31.28,.3),(31.84,.3),(32.85,.6),(34.85,.5),(36.1,.8),(43.1,.4)): pen(t,d,.022)
put(33.95,np.diff(r.normal(0,1,9000),prepend=0)*np.exp(-np.arange(9000)/SR*22),.05)
for k in range(10): put(42.27+k*.035,te[int(.1*SR):int(.42*SR)]*np.linspace(1,0,int(.42*SR)-int(.1*SR))[:,None],.07)
def build(name,X):
    X=level(X); X*=db(-17.5-pl.Meter(SR).integrated_loudness(X)); X[-int(.25*SR):]*=np.linspace(1,.25,int(.25*SR))[:,None]; m=X.mean(1); G=np.ones(n)
    for a,b in SP: i,j=int(a*SR),int(b*SR); lo=db(min(0,rms(vo[i:j])-14-rms(m[i:j]))); G=np.minimum(G,1-np.clip((tt-a+.2)/.2,0,1)*np.clip((b+.25-tt)/.25,0,1)*(1-lo))
    sf.write('pre.wav',X*G[:,None]+fx+vo[:,None],SR,subtype='FLOAT'); f='highpass=f=28,loudnorm=I=-14:TP=-1.5:LRA=14'
    j=subprocess.run(f'ffmpeg -hide_banner -i pre.wav -af {f}:print_format=json -f null -',shell=True,capture_output=True,text=True).stderr; j=json.loads(j[j.rindex('{'):])
    subprocess.run(f"ffmpeg -y -v error -i pre.wav -af {f}:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true -ar 48000 mix{name}.wav",shell=True,check=True)
    print(name,'voice over music dB',[round(float(rms(vo[int(a*SR):int(b*SR)])-rms((m*G)[int(a*SR):int(b*SR)])),1) for a,b in SP]); print(subprocess.run(f'ffmpeg -hide_banner -i mix{name}.wav -af ebur128=peak=true -f null - 2>&1 | tail -12 | grep -E "I:|Peak:"',shell=True,capture_output=True,text=True).stdout); print('music per s',[round(float(rms((X*G[:,None]).mean(1)[i:i+SR]))) for i in range(0,n-SR+1,SR)])
if __name__=='__main__': [build(k,dict(A=musA,B=musB)[k]()) for k in (sys.argv[1] if len(sys.argv)>1 else 'AB')]
