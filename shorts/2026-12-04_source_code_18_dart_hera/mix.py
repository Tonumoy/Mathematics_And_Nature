"""mix.py A|B -> mix_A.wav : VO + music (ducked) + SFX, -14 LUFS"""
import json, subprocess, sys, re
take = sys.argv[1]
TL = json.load(open('timeline.json')); TOT = TL['total']; T = json.load(open('vo/timing.json'))
S = {l['id']: l['start'] for l in TL['lines']}
ins = ['-i', f'music/{take}.mp3']
filt = []
vo = []
for i, l in enumerate(TL['lines']):
    ins += ['-i', f"vo/{l['id']}.wav"]; ms = int(l['start'] * 1000)
    filt.append(f"[{i+1}:a]aresample=48000,aformat=channel_layouts=stereo,adelay={ms}|{ms}[v{i}]"); vo.append(f'[v{i}]')
n = len(TL['lines']) + 1
tI = T['starts']['L03'] + T['durs']['L03'] + 0.15
sfx = [('sfx_rewind', S['L02'] - 0.05, -4.0), ('sfx_boom', tI - 0.05, 2.0)]
sx = []
for j, (f, t, g) in enumerate(sfx):
    ins += ['-i', f'music/{f}.mp3']; ms = int(t * 1000)
    filt.append(f"[{n+j}:a]aresample=48000,aformat=channel_layouts=stereo,volume={g}dB,adelay={ms}|{ms}[s{j}]"); sx.append(f'[s{j}]')
filt.append(f"{''.join(vo)}amix=inputs={len(vo)}:normalize=0,apad=whole_dur={TOT}[vo]")
filt.append("[vo]asplit[vo1][vo2]")
filt.append(f"[0:a]aresample=48000,aformat=channel_layouts=stereo,volume=-6dB,apad=whole_dur={TOT}[mu]")
filt.append("[mu][vo1]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=350:makeup=1[duck]")
filt.append(f"{''.join(sx)}amix=inputs={len(sx)}:normalize=0,volume=-4dB,apad=whole_dur={TOT}[fx]")
filt.append(f"[duck][vo2][fx]amix=inputs=3:normalize=0,highpass=f=30,atrim=0:{TOT}[pre]")
fc = ';'.join(filt)
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y'] + ins + ['-filter_complex', fc, '-map', '[pre]', '-ar', '48000', f'pre_{take}.wav'], check=True)
r = subprocess.run(['ffmpeg', '-i', f'pre_{take}.wav', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
m = json.loads(r[r.rindex('{'):r.rindex('}') + 1])
ln = f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true"
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', f'pre_{take}.wav', '-af', ln, '-ar', '48000', f'mix_{take}.wav'], check=True)
r = subprocess.run(['ffmpeg', '-i', f'mix_{take}.wav', '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
print(take, re.findall(r'I:\s+(-?[\d.]+) LUFS', r)[-1], 'LUFS', re.findall(r'Peak:\s+(-?[\d.]+)', r)[-1], 'dBTP')
