"""voice lines placed on their pictures, music and effects lowered under the voice"""
import numpy as np,soundfile as sf,librosa,subprocess,json,pyloudnorm as pl
SR=48000;N=37*SR
v=librosa.load('vo_raw.mp3',sr=SR,mono=True)[0]
WT=[(0,2.84),(3.12,6.76),(6.96,9.36),(9.76,12.32),(12.56,14.40),(14.72,15.44),(15.76,17.92),(18.24,20.96),(21.28,24.24)]
AT=[.25,3.85,8.75,13.75,19.55,22.55,27.85,30.5,33.55]
en=np.sqrt(np.convolve(v**2,np.ones(480)/480,'same'));cut=[0]
for (a,b),(c,d) in zip(WT,WT[1:]):   # quietest point between two sentences
    i,j=int((b-.12)*SR),int((c+.12)*SR);cut.append(i+int(np.argmin(np.convolve(en[i:j],np.ones(960)/960,'same'))))
cut.append(len(v));vo=np.zeros(N);SP=[]
for k,t in enumerate(AT):
    y=v[cut[k]:cut[k+1]].copy();q=np.nonzero(np.abs(y)>.012)[0];y=y[max(0,q[0]-int(.03*SR)):q[-1]+int(.08*SR)];n=240;y[:n]*=np.linspace(0,1,n);y[-n*4:]*=np.linspace(1,0,n*4);i=int(t*SR);y=y[:N-i];vo[i:i+len(y)]+=y;SP.append((t,round(t+len(y)/SR,2),round(float(en[cut[k]]),4)))
print(SP)
sf.write('v.wav',vo,SR);subprocess.run('ffmpeg -y -v error -i v.wav -af highpass=f=70,acompressor=threshold=-20dB:ratio=3:attack=5:release=80 v2.wav',shell=True,check=True);vo=sf.read('v2.wav')[0][:N]
vo*=10**((-15.5-pl.Meter(SR).integrated_loudness(vo))/20)
m,_=sf.read('mix3.wav');m=m[:N]*10**(-3.5/20)
g=np.ones(N)
for a,b,_ in SP:
    t=np.arange(N)/SR;d=np.clip((t-a+.25)/.25,0,1)*np.clip((b+.35-t)/.35,0,1);g=np.minimum(g,1-d)
rms=lambda y:20*np.log10(np.sqrt(np.mean(y**2))+1e-9);G=np.ones(N)
for a,b,_ in SP:   # each line: music at least 14 dB under the voice
    s=slice(int(a*SR),int(b*SR));need=rms(vo[s])-14-rms(m[s].mean(1));lo=10**(min(0,need)/20);t=np.arange(N)/SR;d=np.clip((t-a+.25)/.25,0,1)*np.clip((b+.35-t)/.35,0,1);G=np.minimum(G,1-d*(1-lo))
X=m*G[:,None]+vo[:,None];sf.write('pre4.wav',X,SR,subtype='FLOAT')
print([round(rms(vo[int(a*SR):int(b*SR)])-rms((m*G[:,None])[int(a*SR):int(b*SR)].mean(1)),1) for a,b,_ in SP])
r=subprocess.run('ffmpeg -hide_banner -i pre4.wav -af loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json -f null -',shell=True,capture_output=True,text=True).stderr;j=json.loads(r[r.rindex('{'):])
subprocess.run(f"ffmpeg -y -v error -i pre4.wav -af loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true -ar 48000 mix4.wav",shell=True,check=True)
print(subprocess.run('ffmpeg -hide_banner -i mix4.wav -af ebur128=peak=true -f null - 2>&1 | tail -12 | grep -E "I:|Peak:"',shell=True,capture_output=True,text=True).stdout)
