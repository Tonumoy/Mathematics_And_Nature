"""VO + music (even bed, >=18 dB under every VO line) + event SFX -> -14 LUFS.  python3 mix.py musA.mp3 startsec out.wav"""
import numpy as np,soundfile as sf,subprocess,json,librosa,sys,render as R,pyloudnorm as pl
SR=48000;L=json.load(open('words_final.json'));N=int(int(R.DUR*30)/30*SR)
def pad(y):
    o=np.zeros(N);o[:min(N,len(y))]=y[:N];return o
db=lambda x:10**(x/20);rms=lambda y:20*np.log10(np.sqrt(np.mean(y**2))+1e-9);ld=lambda p:librosa.load(p,sr=SR,mono=True)[0]
vo=pad(ld('vo.wav'));vo*=db(-16-pl.Meter(SR).integrated_loudness(vo))
m=librosa.load(sys.argv[1],sr=SR,mono=False)[0];st=float(sys.argv[2])
if st>0:m=m[:,int(st*SR):]
o=librosa.onset.onset_strength(y=m.mean(0),sr=SR);tt=librosa.times_like(o,sr=SR);w=(tt>24)&(tt<36);print('strong onsets',[(round(float(a),2),round(float(b),1)) for b,a in sorted(zip(o[w],tt[w]))[-6:]],'brain word',R.T(8,8))
M=np.stack([pad(c) for c in m]);e=np.sqrt(np.convolve(M.mean(0)**2,np.ones(SR)/SR,'same'));M*=np.clip((np.median(e)/(e+1e-4))**.6,.4,2.4)
M*=db(-37-rms(M.mean(0)));f=np.ones(N);f[-int(.35*SR):]=np.linspace(1,.25,int(.35*SR));f[:480]=np.linspace(0,1,480);M*=f
env=np.sqrt(np.convolve(vo**2,np.ones(int(.25*SR))/int(.25*SR),'same'));M*=1.55-.55*np.clip(env/.05,0,1)
S=np.zeros(N)
def put(p,t,l,off=0,y=None):
    y=ld(p) if y is None else y;y=y[int(off*SR):];y=y*db(l)/(np.abs(y).max()+1e-9);i=int(t*SR);n=min(len(y),N-i);S[i:i+n]+=y[:n]
pk=lambda p:np.argmax(np.abs(ld(p)))/SR
a=max(0,pk('shutter.mp3')-.05);put('shutter.mp3',R.T(3,2)-.06,-11,a);pw=pk('whoosh.mp3')
for t in(*R.CUT,R.T(1,7),R.T(4,11)):q=t-pw;put('whoosh.mp3',max(0,q),-22,max(0,-q))
t=np.arange(int(1.1*SR))/SR;boom=np.sin(2*np.pi*(46*t+18*(1-np.exp(-t*9))/9*2))*np.exp(-t*3.6);put(None,R.T(8,8)-.03,-15,y=boom)      # soft low hit on 'your brain'
X=np.stack([vo+S+c for c in M],1);sf.write('pre.wav',X,SR)
for i,l in enumerate(L):
    s=slice(int(l[0][1]*SR),int(l[-1][2]*SR));print(i,round(rms(vo[s])-rms(M.mean(0)[s]),1),end=' | ')
r=subprocess.run('ffmpeg -hide_banner -i pre.wav -af loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json -f null -',shell=True,capture_output=True,text=True).stderr;j=json.loads(r[r.rindex('{'):])
subprocess.run(f"ffmpeg -y -v error -i pre.wav -af loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true -ar 48000 {sys.argv[3]}",shell=True,check=True)
print();print(subprocess.run(f'ffmpeg -hide_banner -i {sys.argv[3]} -af ebur128=peak=true -f null - 2>&1 | tail -12 | grep -E "I:|Peak:"',shell=True,capture_output=True,text=True).stdout)
