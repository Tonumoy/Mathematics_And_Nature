import json,re,subprocess,numpy as np
SR=48000;SPEED=1.05;LEAD=.12
o=subprocess.run('ffmpeg -hide_banner -i au/vA.mp3 -af silencedetect=n=-38dB:d=0.2 -f null - 2>&1',shell=True,capture_output=True,text=True).stdout
S=[(float(e)-float(d),float(e)) for e,d in re.findall(r'silence_end: ([\d.]+) \| silence_duration: ([\d.]+)',o)]
x=np.frombuffer(subprocess.run(f'ffmpeg -v error -i au/vA.mp3 -ac 1 -ar {SR} -f f32le -',shell=True,capture_output=True).stdout,np.float32)
W=json.load(open('au/words.json'));W=W['words'] if isinstance(W,dict) else W;W=[w for w in W if w.get('type','word')=='word']
# pauses kept longer, by the word that follows them (comic timing)
KEEP={'Again.':.34,'Fine.':.46,"Let's":.30,'Slow':.40,'And':.36,'You':.34,'Upside':.30,'On':.28,'This':.34,'Everything':.36}
segs=[];cur=0.;cut=[]
for a,b in S:
    nx=min(W,key=lambda w:abs(w['start']-b))['text'];k=KEEP.get(nx,.21)
    if b-a>k: cut.append((a+k*.6,b-k*.4))
out=[];mp=[];p=0.;t=0.
for a,b in cut: out.append((p,a));mp.append((p,a,t));t+=a-p;p=b
E=len(x)/SR;out.append((p,E));mp.append((p,E,t))
f=int(.006*SR);r=np.linspace(0,1,f);Y=[]
for a,b in out:
    y=x[int(a*SR):int(b*SR)].copy();y[:f]*=r;y[-f:]*=r[::-1];Y.append(y)
y=np.concatenate(Y);y.astype(np.float32).tofile('au/v.raw')
subprocess.run(f'ffmpeg -y -v error -f f32le -ar {SR} -ac 1 -i au/v.raw -af "atempo={SPEED},highpass=f=70,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120,loudnorm=I=-16:TP=-2:LRA=8" -ar {SR} au/voice.wav',shell=True,check=True)
def m(s):
    for a,b,t in mp:
        if s<b: return (t+max(0,s-a))/SPEED+LEAD
    return (t+b-a)/SPEED+LEAD
J=[dict(w=w['text'],a=round(m(w['start']),3),b=round(m(w['end']),3)) for w in W];json.dump(J,open('work/film/words.json','w'))
print(len(y)/SR/SPEED);print(' '.join(f"{i}:{w['w']}@{w['a']}" for i,w in enumerate(J)))
