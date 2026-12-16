import subprocess,numpy as np,re,json,soundfile as sf
sr=44100
def load(p): return np.frombuffer(subprocess.run(['ffmpeg','-v','quiet','-i',p,'-ac','1','-ar',str(sr),'-f','f32le','-'],capture_output=True).stdout,np.float32).copy()
def segs_of(p,d=0.25):
    x=load(p); log=subprocess.run(['ffmpeg','-hide_banner','-i',p,'-af',f'silencedetect=n=-40dB:d={d}','-f','null','-'],capture_output=True,text=True).stderr
    st=[float(v) for v in re.findall(r'silence_start: ([\d.]+)',log)]; en=[float(v) for v in re.findall(r'silence_end: ([\d.]+)',log)]
    S=[];t=0.0
    for a,b in zip(st,en):
        if a>t: S.append([t,a])
        t=b
    S.append([t,len(x)/sr]); return x,[[max(0,a-0.06),min(len(x)/sr,b+0.10)] for a,b in S if b-a>0.08]
X,RS=segs_of('vo/vo_raw.mp3'); Y,FS=segs_of('vo/vo_fix.mp3',0.2)
TX=["Photograph the Sun at one clock time, every day, for a year.","It draws a giant eight in the sky.","In Delhi, the year's earliest sunset came in early December.","But the shortest day is December twenty-second.","Why don't they match?","Your clock and the Sun disagree.","Your clock says noon comes every twenty-four hours.","In December,","the Sun's noon comes half a minute later each day.","Why?","In early January, Earth passes closest to the Sun.","Near the Sun, Earth speeds up, like a ball rolling downhill.","Each day, Earth must turn a bit extra.","That takes extra time.","Noon comes later,","so the whole afternoon shifts later.","Sunset moves later,","even while days get shorter.","Earth's tilt moves the Sun higher and lower through the year.","Up and down, plus late and early:","together they draw the eight.","We drew it with NOAA's real sun maths, for Delhi.","Good news:","your earliest sunset is already over.","Send this to someone who hates dark evenings."]
FT=["Why?","Earth also moves around the Sun,","so each day it turns a bit extra to face it.","In December, that extra is the biggest all year:","Earth's tilt,","plus Earth speeding up near the Sun."]
assert len(TX)==len(RS) and len(FT)==len(FS),(len(RS),len(FS))
plan=[('R',i) for i in (0,1,2,3,5,6,7,8)]+[('F',i) for i in range(6)]+[('R',i) for i in (14,15,16,17,18,19,20,21,23,24)]
GAP=0.20;T=1.07;out=[];cur=0.0;segmap=[]
for n,(src,i) in enumerate(plan):
    x,S,txt=(X,RS,TX) if src=='R' else (Y,FS,FT)
    a,b=S[i]; seg=x[int(a*sr):int(b*sr)]
    if src=='F': seg=seg*1.0
    segmap.append({'src':src,'seg':i,'text':txt[i],'start':round(cur/T,3),'end':round((cur+len(seg)/sr)/T,3)})
    out.append(seg);cur+=len(seg)/sr
    if n<len(plan)-1: out.append(np.zeros(int(GAP*sr),np.float32));cur+=GAP
y=np.concatenate(out);sf.write('vo/vo_tight.wav',y,sr)
subprocess.run(['ffmpeg','-v','error','-y','-i','vo/vo_tight.wav','-af',f'atempo={T}','vo/vo_final.wav'])
json.dump(segmap,open('vo/segs_final.json','w'),indent=0)
for k,s in enumerate(segmap): print(k,s['start'],s['end'],s['text'])
# loudness match check
def r(z): return 20*np.log10(np.sqrt(np.mean(z**2)))
print('rms raw',round(r(X),1),'fix',round(r(Y),1))
