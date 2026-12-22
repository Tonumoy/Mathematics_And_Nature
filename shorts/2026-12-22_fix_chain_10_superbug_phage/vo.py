"""Tighten the single VO take: cap pauses, small speed-up, remap word times -> words_final.json, vo.wav"""
import json,subprocess,numpy as np,re,soundfile as sf
subprocess.run('ffmpeg -y -v error -i vo_raw.mp3 -ar 48000 -ac 1 raw.wav',shell=True,check=True)
a,sr=sf.read('raw.wav');SP=1.08;CAP=0.21
r=subprocess.run('ffmpeg -hide_banner -i raw.wav -af silencedetect=n=-38dB:d=0.18 -f null -',shell=True,capture_output=True,text=True).stderr
s=[float(x) for x in re.findall(r'silence_start: ([\d.-]+)',r)];e=[float(x) for x in re.findall(r'silence_end: ([\d.]+)',r)]
if len(e)<len(s): e.append(len(a)/sr)
cuts=[]
first=np.argmax(np.abs(a)>.02)/sr
cuts.append((0,max(0,first-.03)))
for x,y in zip(s,e):
    if y-x>CAP and x>.2: cuts.append((x+CAP*.45,y-CAP*.55))
out=[];p=0
for x,y in cuts:
    seg=a[int(p*sr):int(x*sr)].copy();n=min(240,len(seg)//2)
    if n: seg[:n]*=np.linspace(0,1,n);seg[-n:]*=np.linspace(1,0,n)
    out.append(seg);p=y
out.append(a[int(p*sr):]);sf.write('tight.wav',np.concatenate(out),sr)
def m(t): return (t-sum(max(0,min(t,y)-x) for x,y in cuts if t>x))/SP
W=json.load(open('words.json'));W=W if isinstance(W,list) else W['words']
W=[w for w in W if w.get('type','word')=='word' and '[' not in w['text'] and ']' not in w['text']]
L=[l.split() for l in open('vo.txt').read().strip().split('\n')];F=[]
i=0
for k,l in enumerate(L):
    toks=l if k!=3 else ['In','nineteen','forty-one,']+l[2:]
    row=[]
    for w in toks:
        g=W[i];assert re.sub(r'\W','',g['text']).lower()==re.sub(r'\W','',w).lower(),(g['text'],w)
        row.append([w,round(m(g['start']),3),round(m(g['end']),3)]);i+=1
    if k==3: row=[row[0],['1941,',row[1][1],row[2][2]]]+row[3:]
    F.append(row)
subprocess.run(f'ffmpeg -y -v error -i tight.wav -af atempo={SP},highpass=f=70,acompressor=threshold=-20dB:ratio=3:attack=5:release=80 vo.wav',shell=True,check=True)
json.dump(F,open('words_final.json','w'));print(len(sf.read('vo.wav')[0])/sr)
for k,r in enumerate(F): print(k,r[0][1],r[-1][2],' '.join(w[0] for w in r))
