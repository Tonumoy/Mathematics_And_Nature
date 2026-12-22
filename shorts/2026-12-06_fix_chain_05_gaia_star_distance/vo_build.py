import subprocess,json,sys
AT=float(sys.argv[1]) if len(sys.argv)>1 else 1.07
GAP=0.22; BIG={'L03':0.4,'L08b':0.35,'L10':0.35,'L15c':0.45,'L17':0.3}
t=0.15; lines=[]
IDS=['L01','L02','L03','L04','L05','L06','L07','L08b','L09','L10','L11','L12b','L15c','L17','L18']
for n in IDS:
    subprocess.run(['ffmpeg','-loglevel','error','-y','-i',f'vo/{n}.mp3','-af',f'silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.03:stop_periods=-1:stop_duration=0.22:stop_threshold=-42dB:stop_silence=0.16,areverse,silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.08,areverse,atempo={AT}','-ar','48000','-ac','1',f'vo/{n}.wav'],check=True)
    d=float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f'vo/{n}.wav'],capture_output=True,text=True).stdout)
    lines.append({'id':n,'start':round(t,3),'dur':round(d,3)})
    t+=d+BIG.get(n,GAP)
tot=round(t+0.6,2)
json.dump({'total':tot,'atempo':AT,'lines':lines},open('timeline.json','w'),indent=1)
print('total',tot); [print(l) for l in lines]
