import json,subprocess,sys
Q=json.load(open('cues.json')); take=sys.argv[1]; DUR=51.0
ev=[('sfx_star.mp3',0.05,-10),('sfx_peel.mp3',Q['L5']-0.05,-8),('sfx_peel.mp3',Q['L8']-0.05,-8),('sfx_crack.mp3',Q['cracks']-0.05,-4),('sfx_star.mp3',Q['star']-0.1,-9),('sfx_star.mp3',Q['L13']+0.6,-12),('sfx_star.mp3',Q['burns']-0.1,-10)]
inp=['-i','vo.wav','-i',f'music{take}.mp3']; f=[]
for i,(fn,t,g) in enumerate(ev):
    inp+=['-i',fn]; d=int(t*1000); f.append(f'[{i+2}:a]volume={g}dB,adelay={d}|{d},apad=whole_dur={DUR}[e{i}]')
f.append(f'[1:a]highpass=f=30,dynaudnorm=f=400:g=15,volume={ {'A':-18,'B':-16}.get(take,-19) }dB,apad=whole_dur={DUR},afade=t=out:st={DUR-1.2}:d=1.2[m]')
f.append(f'[0:a]apad=whole_dur={DUR}[v]')
f.append('[v][m]'+''.join(f'[e{i}]' for i in range(len(ev)))+f'amix=inputs={len(ev)+2}:normalize=0,atrim=0:{DUR}[mx]')
fc=';'.join(f)
subprocess.run(['ffmpeg','-y','-loglevel','error',*inp,'-filter_complex',fc+';[mx]loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json[o]','-map','[o]','-ar','48000','-f','null','-'],check=True)
r=subprocess.run(['ffmpeg','-y','-hide_banner',*inp,'-filter_complex',fc+';[mx]loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json[o]','-map','[o]','-f','null','-'],capture_output=True,text=True).stderr
js=json.loads(r[r.rfind('{'):r.rfind('}')+1])
ln=f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={js['input_i']}:measured_TP={js['input_tp']}:measured_LRA={js['input_lra']}:measured_thresh={js['input_thresh']}:offset={js['target_offset']}:linear=true"
subprocess.run(['ffmpeg','-y','-loglevel','error',*inp,'-filter_complex',fc+f';[mx]{ln}[o]','-map','[o]','-ar','48000',f'mix{take}.wav'],check=True)
print(subprocess.run(f"ffmpeg -hide_banner -i mix{take}.wav -af ebur128=peak=true -f null - 2>&1 | grep -E 'I:|Peak:' | tail -2",shell=True,capture_output=True,text=True).stdout)
