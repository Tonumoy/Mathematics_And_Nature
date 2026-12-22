"""VO + music (even bed, >=18 dB under every VO line) + event SFX -> -14 LUFS"""
import numpy as np,soundfile as sf,subprocess,json,librosa,sys
import pyloudnorm as pl
SR=48000;subprocess.run(['ffmpeg','-y','-v','error','-i',sys.argv[1],'-af','atempo=0.973','m_st.wav'],check=True);L=json.load(open('words_final.json'));import render as R
N=int(1651/30*SR)
def ld(p,mono=True):
    y,_=librosa.load(p,sr=SR,mono=mono);return y
def pad(y):
    o=np.zeros(N);o[:min(N,len(y))]=y[:N];return o
db=lambda x:10**(x/20);rms=lambda y:20*np.log10(np.sqrt(np.mean(y**2))+1e-9)
vo=pad(ld('vo.wav'));vo*=db(-16-pl.Meter(SR).integrated_loudness(vo))
m=librosa.load("m_st.wav",sr=SR,mono=False)[0]
o=librosa.onset.onset_strength(y=m.mean(0),sr=SR);tt=librosa.times_like(o,sr=SR);w=(tt>28)&(tt<30.5);hit=tt[w][np.argmax(o[w])];print('hit',hit,'phage word',R.T(10,4))
sh=int((R.T(10,4)-hit)*SR);print('shift',sh/SR)
if sh<0:m=m[:,-sh:]
else:m=m[:,:]  # keep music from frame 0
M=np.stack([pad(c) for c in m]);e=np.sqrt(np.convolve(M.mean(0)**2,np.ones(SR)/SR,'same'));g=np.clip((np.median(e)/(e+1e-4))**.6,.4,2.2);M*=g
M*=db(-36-rms(M.mean(0)));f=np.ones(N);f[-int(.35*SR):]=np.linspace(1,.25,int(.35*SR));M*=f
env=np.sqrt(np.convolve(vo**2,np.ones(int(.25*SR))/int(.25*SR),'same'));M*=1.55-.55*np.clip(env/.05,0,1)
S=np.zeros(N)
def put(p,t,l,off=0):
    y=ld(p);y=y[int(off*SR):];y*=db(l)/ (np.abs(y).max()+1e-9);i=int(t*SR);n=min(len(y),N-i);S[i:i+n]+=y[:n]
def pk(p): y=ld(p);return np.argmax(np.abs(y))/SR
pp,pw=pk('pop.mp3'),pk('whoosh.mp3');a=max(0,pp-.12);print('peaks',pp,pw)
put('pop.mp3',R.T(3,6)-.1,-15,a);put('pop.mp3',R.T(11,6)-.1,-11,a)
for t in(R.k1,R.k6,R.k9,R.k11,R.k13,R.k15,R.k17,R.k18):put('whoosh.mp3',max(0,t-pw),-21)
X=np.stack([vo+S+c for c in M],1);sf.write('pre.wav',X,SR)
for i,l in enumerate(L):
    s=slice(int(l[0][1]*SR),int(l[-1][2]*SR));print(i,round(rms(vo[s])-rms(M.mean(0)[s]),1),end=' | ')
r=subprocess.run('ffmpeg -hide_banner -i pre.wav -af loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json -f null -',shell=True,capture_output=True,text=True).stderr
j=json.loads(r[r.rindex('{'):])
subprocess.run(f"ffmpeg -y -v error -i pre.wav -af loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true -ar 48000 mix.wav",shell=True,check=True)
print();print(subprocess.run('ffmpeg -hide_banner -i mix.wav -af ebur128=peak=true -f null - 2>&1 | tail -12 | grep -E "I:|Peak:"',shell=True,capture_output=True,text=True).stdout)
