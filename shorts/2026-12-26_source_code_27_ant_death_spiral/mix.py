"""Voice + music + ant feet, paper, hits. Two music takes: A and B."""
import numpy as np,soundfile as sf,subprocess,json,math,pyloudnorm as pl
from cap import L,K
SR=48000;DUR=48.;n=int(DUR*SR);tt=np.arange(n)/SR
def load(f,ch=2,af='anull'): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-af',af,'-ac',str(ch),'-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,'f4').astype('f8').reshape(-1,ch)
rms=lambda y:20*np.log10(np.sqrt(np.mean(y**2))+1e-9); db=lambda x:10**(x/20)
v=load('vo.mp3',1,f'atempo={K},highpass=f=70,acompressor=threshold=-20dB:ratio=3:attack=5:release=80')[:,0]; vo=np.zeros(n); SP=[]
for a,b,t,s in L:
    i,j=int((a/K-.06)*SR) if a>0 else 0,int((b/K+.12)*SR); y=v[i:j].copy(); y[:240]*=np.linspace(0,1,240); y[-2400:]*=np.linspace(1,0,2400); q=int((t-(.06 if a>0 else 0))*SR); vo[q:q+len(y)]+=y[:n-q]; SP.append((t,t+(b-a)/K))
vo*=db(-15.5-pl.Meter(SR).integrated_loudness(vo))
def lay(m,src,at,d): o=np.zeros((n,2)); i=int(at*SR); y=m[int(src*SR):int((src+d)*SR)][:n-i]; o[i:i+len(y)]=y; return o
def xf(a,b,at,w=.12): g=np.clip((tt-at)/w+.5,0,1)[:,None]*math.pi/2; return a*np.cos(g)+b*np.sin(g)
def level(X,tgt=-17.,r=.55,w=1.2):                 # gentle ride so that no section disappears, hits stay
    e=np.sqrt(np.convolve(X.mean(1)**2,np.ones(int(w*SR))/int(w*SR),'same'))+1e-4; g=np.clip((tgt-20*np.log10(e))*r,-4,11); return X*db(np.interp(tt,tt[::4800],g[::4800]))[:,None]
A=load('mA.mp3'); X=lay(A,0,0,44.3); X=xf(X,lay(A,40,44,4.2),44.02); X[-int(.35*SR):]*=np.linspace(1,0,int(.35*SR))[:,None]
B=load('mB.mp3'); Y=lay(B,0,0,10.4); Y=xf(Y,lay(B,9.62-.1,10.0,8.3),10.05); Y=xf(Y,lay(B,19.22-.1,17.9,4.5),17.95); Y=xf(Y,lay(B,24.0,22.0,4.2),22.05,.3); Y=xf(Y,lay(B,28.81-.1,25.9,5.6),25.95); Y=xf(Y,lay(B,34.4,31.2,5.1),31.3,.4); Y=xf(Y,lay(B,38.4-.1,35.9,8.3),35.95); Y=xf(Y,lay(B,43.,44.,4.2),44.05,.3); Y[-int(.35*SR):]*=np.linspace(1,0,int(.35*SR))[:,None]
fx=np.zeros((n,2)); feet=load('feet.mp3'); feet=np.concatenate([feet]*8); feet/=np.abs(feet).max(); hh=np.interp(tt,[0,4,5.5,10,10.3,12.4,14.5,21.8,22,31.2,31.8,32.6,34,35,39.7,40,43,46,48],[.5,.5,1.1,1.1,.8,.8,.18,.22,0,0,.15,.6,.6,.15,.10,.3,.3,.35,.5]); fx+=feet[:n]*hh[:,None]*.20
te=load('tear.mp3'); te/=np.abs(te).max(); 
for t in(21.95,31.15): i=int(t*SR); y=te[:int(1.4*SR)].copy(); y[-9600:]*=np.linspace(1,0,9600)[:,None]; fx[i:i+len(y)]+=y*.30
r=np.random.default_rng(3); w=np.arange(int(1.8*SR))/SR
for t,g in((0,.3),(18.,.42),(26.,.2),(36.,.42),(44.02,.3)): y=np.sin(2*np.pi*(38*w+22*(1-np.exp(-9*w))/9))*np.exp(-2.5*w)*np.clip(w/.004,0,1)*g; i=int(t*SR); y=y[:n-i]; fx[i:i+len(y)]+=y[:,None]
for k in range(4):                                  # one pencil tap for each pitch
    i=int((26.3+k*.22)*SR); y=r.normal(0,1,int(.07*SR))*np.exp(-np.arange(int(.07*SR))/SR*70); fx[i:i+len(y)]+=y[:,None]*.05
for k in range(12):                                 # clock ticks as the hands turn
    i=int((29.0+k*.155)*SR); y=np.sin(2*np.pi*2300*np.arange(1400)/SR)*np.exp(-np.arange(1400)/SR*190); fx[i:i+1400]+=y[:,None]*.06
def build(name,X):
    X=level(X); X*=db(-17.5-pl.Meter(SR).integrated_loudness(X)); m=X.mean(1); G=np.ones(n)
    for a,b in SP: i,j=int(a*SR),int(b*SR); lo=db(min(0,rms(vo[i:j])-11-rms(m[i:j]))); G=np.minimum(G,1-np.clip((tt-a+.2)/.2,0,1)*np.clip((b+.25-tt)/.25,0,1)*(1-lo))
    sf.write('pre.wav',X*G[:,None]+fx+vo[:,None],SR,subtype='FLOAT'); f='highpass=f=28,loudnorm=I=-14:TP=-1.5:LRA=14'
    j=subprocess.run(f'ffmpeg -hide_banner -i pre.wav -af {f}:print_format=json -f null -',shell=True,capture_output=True,text=True).stderr; j=json.loads(j[j.rindex('{'):])
    subprocess.run(f"ffmpeg -y -v error -i pre.wav -af {f}:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true -ar 48000 mix{name}.wav",shell=True,check=True)
    print(name,'voice over music dB',[round(float(rms(vo[int(a*SR):int(b*SR)])-rms((m*G)[int(a*SR):int(b*SR)])),1) for a,b in SP]); print(subprocess.run(f'ffmpeg -hide_banner -i mix{name}.wav -af ebur128=peak=true -f null - 2>&1 | tail -12 | grep -E "I:|Peak:"',shell=True,capture_output=True,text=True).stdout); print([round(float(rms((X*G[:,None]).mean(1)[i:i+SR]))) for i in range(0,n-SR+1,SR)])
build('A',X); build('B',Y)
