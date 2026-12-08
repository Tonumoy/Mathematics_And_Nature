import subprocess,json,numpy as np
sr=44100;T=1.06
raw=subprocess.run(['ffmpeg','-v','error','-i','vo_raw2.mp3','-f','f32le','-ac','1','-ar',str(sr),'-'],capture_output=True).stdout
x=np.frombuffer(raw,np.float32).copy()
W=[w for w in json.load(open('words2_full.json'))['words'] if w.get('type','word')=='word' and not w['text'].startswith('[') and not w['text'].endswith(']')]
# keep spans; compress gaps > 0.28 s to 0.24 s
segs=[];cmap=[];newt=0.0;a=max(0,W[0]['start']-0.04)
for i in range(len(W)-1):
    gap=W[i+1]['start']-W[i]['end']
    if gap>0.2:
        b=W[i]["end"]+0.09
        segs.append(x[int(a*sr):int(b*sr)]);cmap.append((a,b,newt));newt+=b-a;a=W[i+1]["start"]-0.08
b=W[-1]['end']+0.25;segs.append(x[int(a*sr):int(b*sr)]);cmap.append((a,b,newt))
y=np.concatenate(segs);y.astype(np.float32).tofile('vo_tight.f32')
def m(t):
    for a,b,n in cmap:
        if t<=b: return (n+max(0,t-a))/T
    return (cmap[-1][2]+t-cmap[-1][0])/T
json.dump([dict(t=w['text'],s=round(m(w['start']),3),e=round(m(w['end']),3)) for w in W],open('words_new.json','w'))
print(len(y)/sr/T)
