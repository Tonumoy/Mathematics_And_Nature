"""Voice + music + event sounds -> mixA.wav / mixB.wav"""
import numpy as np,soundfile as sf,subprocess,json,math,sys,pyloudnorm as pl
from cap import L,K,DUR
SR=48000;n=int(DUR*SR);tt=np.arange(n)/SR
def load(f,ch=2,af='anull'): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-af',af,'-ac',str(ch),'-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,'f4').astype('f8').reshape(-1,ch)
rms=lambda y:20*np.log10(np.sqrt(np.mean(y**2))+1e-9); db=lambda x:10**(x/20)
v=load('vo.mp3',1,f'atempo={K},highpass=f=70,acompressor=threshold=-20dB:ratio=3:attack=5:release=80')[:,0]; vo=np.zeros(n); SP=[]; af=f'atempo={K},highpass=f=70,acompressor=threshold=-20dB:ratio=3:attack=5:release=80'; NEW={}; ref=pl.Meter(SR).integrated_loudness(v[int(4.33/K*SR):int(12/K*SR)])
for q,t_ in(('a1.mp3',.05),('a14.mp3',40.95)): y=load(q,1,af)[:,0]; NEW[t_]=y*db(ref-pl.Meter(SR).integrated_loudness(y))
#first line re-recorded
for a,b,t,s in L:
    lead=.05 if a>0 and a!=38.87 else 0; i,j=int((a/K-lead)*SR),int((b/K+.05)*SR); y=NEW.get(t,v)[i:j].copy(); y[:240]*=np.linspace(0,1,240); y[-1800:]*=np.linspace(1,0,1800); q=int((t-lead)*SR); y=y[:n-q]; vo[q:q+len(y)]+=y; SP.append((t,t+(b-a)/K))
vo*=db(-15.5-pl.Meter(SR).integrated_loudness(vo))
def lay(m,src,at,d,fi=.05,fo=.3): o=np.zeros((n,2)); i=int(at*SR); y=m[int(src*SR):int((src+d)*SR)][:n-i].copy(); a,b=int(fi*SR),int(fo*SR); y[:a]*=np.linspace(0,1,a)[:,None]; y[-b:]*=np.linspace(1,0,b)[:,None]; o[i:i+len(y)]=y; return o
def level(X,tgt=-17.,r=.5,w=1.2):
    e=np.sqrt(np.convolve(X.mean(1)**2,np.ones(int(w*SR))/int(w*SR),'same'))+1e-4; g=np.clip((tgt-20*np.log10(e))*r,-4,9); g=np.where(20*np.log10(e)<-42,0,g); return X*db(np.interp(tt,tt[::4800],g[::4800]))[:,None]
def musA(): m=load('mA.mp3'); return lay(m,0,0,34.0,.004,.5)+lay(m,39.05,33.17,4.75,.4,.35)*1.05+lay(m,54.42,37.75,5.85,.12,.2)      # its big hit (40.3) lands on the snap at 34.42
def musB(): m=load('mB.mp3'); return lay(m,0,0,33.6,.004,1.0)+lay(m,38.35,33.57,9.93,.3,.3)*1.05
fx=np.zeros((n,2)); r=np.random.default_rng(3)
def put(t,y,g=1.,pan=0.): i=int(t*SR); y=np.asarray(y)[:n-i]; fx[i:i+len(y)]+=(y[:,None] if y.ndim==1 else y)*g*np.array([1-max(0,pan),1+min(0,pan)])
def sub(t,g,f=38): w=np.arange(int(1.9*SR))/SR; put(t,np.sin(2*np.pi*(f*w+24*(1-np.exp(-9*w))/9))*np.exp(-2.4*w)*np.clip(w/.004,0,1),g)
def whoosh(t,d,g,rev=False):
    m=int(d*SR); w=np.arange(m)/m; e=np.sin(np.pi*w**(.6 if rev else 1.5))**2; q=np.fft.irfft(np.fft.rfft(r.normal(0,1,m))*np.exp(-((np.fft.rfftfreq(m,1/SR)-700)/900)**2),m); put(t,q/np.abs(q).max()*e,g)
def tick(t,g=.05,f=2300): w=np.arange(1500)/SR; put(t,(np.sin(2*np.pi*f*w)+.5*np.sin(2*np.pi*f*1.51*w))*np.exp(-w*170),g)
def pen(t,d,g=.022): m=int(d*SR); q=np.diff(r.normal(0,1,m),prepend=0); e=(.55+.45*np.sin(np.arange(m)/SR*2*np.pi*7+r.uniform(0,6)))*np.clip(np.arange(m)/2000,0,1)*np.clip((m-np.arange(m))/3000,0,1); put(t,q*e,g)
def thud(t,g,f=62): w=np.arange(int(.5*SR))/SR; put(t,np.sin(2*np.pi*(f*w+30*(1-np.exp(-28*w))/28))*np.exp(-9*w)*np.clip(w/.002,0,1),g); k=np.arange(1400)/SR; put(t,r.normal(0,1,1400)*np.exp(-k*260),g*.35)
def glass(t,g,f): w=np.arange(int(.9*SR))/SR; put(t,sum(a*np.sin(2*np.pi*f*h*w)*np.exp(-w*d) for h,a,d in((1,1,5),(2.76,.45,8),(5.4,.2,13)))*np.clip(w/.002,0,1),g)
whoosh(3.2,1.2,.20)
for i in range(18): tick(4.12+.028*i,.035,1500+i*40)
for w_ in range(6): glass(4.42+w_*.26,.055,[523,587,659,784,880,1047][w_])
for t,g in((7.05,.30),(9.25,.22),(9.56,.26)): whoosh(t-.45,.5,.14,True); thud(t,g)
for i in range(16): tick(6.8+i*.028+r.uniform(0,.01),.05,700+r.uniform(-200,300))
sub(6.80,.20,46); glass(9.78,.10,784); glass(9.86,.08,1175)
for t in(10.75,21.95): whoosh(t,.6,.22)
for t,d in((19.2,.7),(20.1,.9)): pen(t,d)
for k in range(26): glass(13.6+k*.055,.016,900+r.uniform(0,900))
for k in range(20): tick(22.3+k*.1+r.uniform(0,.03),.03,2600+r.uniform(-500,900))
whoosh(23.8,2.2,.20); sub(25.0,.25,50); glass(24.75,.07,311)
whoosh(26.7,1.1,.18)
for k in range(8): glass(27.02+k*.03,.03,330+k*30)
whoosh(29.5,2.1,.15); whoosh(33.1,1.4,.20,True); sub(34.42,.42); thud(34.42,.42); glass(34.42,.12,523); glass(34.50,.10,784); glass(34.58,.09,1047)
whoosh(37.4,.9,.16); sub(42.0,.18,48)
for k in range(5): glass(38.35+k*.42,.035,587+k*60)
def build(name,X):
    X=level(X); X*=db(-17.5-pl.Meter(SR).integrated_loudness(X)); m=X.mean(1); G=np.ones(n)
    for a,b in SP: i,j=int(a*SR),int(b*SR); lo=db(min(0,rms(vo[i:j])-14-rms(m[i:j]))); G=np.minimum(G,1-np.clip((tt-a+.2)/.2,0,1)*np.clip((b+.25-tt)/.25,0,1)*(1-lo))
    sf.write('pre.wav',X*G[:,None]+fx+vo[:,None],SR,subtype='FLOAT'); f='highpass=f=28,alimiter=limit=0.95:level=false,loudnorm=I=-14:TP=-1.5:LRA=14'
    j=subprocess.run(f'ffmpeg -hide_banner -i pre.wav -af {f}:print_format=json -f null -',shell=True,capture_output=True,text=True).stderr; j=json.loads(j[j.rindex('{'):])
    subprocess.run(f"ffmpeg -y -v error -i pre.wav -af {f}:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true -ar 48000 mix{name}.wav",shell=True,check=True)
    M=X*G[:,None]+fx; print(name,'voice over the rest dB',[round(float(rms(vo[int(a*SR):int(b*SR)])-rms(M.mean(1)[int(a*SR):int(b*SR)])),1) for a,b in SP]); print(subprocess.run(f'ffmpeg -hide_banner -i mix{name}.wav -af ebur128=peak=true -f null - 2>&1 | tail -12 | grep -E "I:|Peak:"',shell=True,capture_output=True,text=True).stdout); print('music per s',[round(float(rms((X*G[:,None]).mean(1)[i:i+SR]))) for i in range(0,n-SR+1,SR)])
if __name__=='__main__': [build(k,dict(A=musA,B=musB)[k]()) for k in 'AB']
