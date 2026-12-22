import subprocess,re,json
src='vo_raw.mp3'
out=subprocess.run(['ffmpeg','-hide_banner','-i',src,'-af','silencedetect=n=-40dB:d=0.25','-f','null','-'],capture_output=True,text=True).stderr
st=[float(x) for x in re.findall(r'silence_start: ([\d.]+)',out)]
en=[float(x) for x in re.findall(r'silence_end: ([\d.]+)',out)]
dur=72.96
# speech segments
sil=list(zip(st,en))
segs=[(0.0,2.97)]
for i in range(len(sil)-1):
    segs.append((sil[i][1]-0.05,sil[i+1][0]+0.05))
segs.append((sil[-1][1]-0.05,72.9))
print(sil[0])
GAP=0.14
DROP={29}
parts=[];t=0;newsegs=[]
for k,(a,b) in enumerate(segs):
    if k in DROP: continue
    
    newsegs.append((t,t+b-a,a,b,k)); t+=b-a+GAP
json.dump(newsegs,open('segs.json','w'))
filt=';'.join(f"[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=out:st=%.3f:d=0.06,apad=pad_dur={GAP}[s{i}]" for i,(_,_,a,b,_k) in enumerate(newsegs)) if False else ";".join(f"[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=out:st={max(b-a-0.06,0):.3f}:d=0.06,apad=pad_dur={GAP}[s{i}]" for i,(_,_,a,b,_k) in enumerate(newsegs))
filt+=';'+''.join(f'[s{i}]' for i in range(len(newsegs)))+f'concat=n={len(newsegs)}:v=0:a=1,atempo=1.10[o]'
subprocess.run(['ffmpeg','-y','-hide_banner','-loglevel','error','-i',src,'-filter_complex',filt,'-map','[o]','-ar','44100','vo.wav'],check=True)
print(len(newsegs),t/1.10)
