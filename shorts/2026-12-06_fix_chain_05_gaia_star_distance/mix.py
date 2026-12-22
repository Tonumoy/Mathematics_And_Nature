"""mix.py A|B -> mix_A.wav : VO + music (ducked, -15 dB) + SFX, -14 LUFS, TP -1.5; prints VO-over-music dB per line"""
import json, subprocess, sys, re, numpy as np
take = sys.argv[1]
TL = json.load(open('timeline.json')); TOT = round(TL['total'] + 0.3, 2)
S = {l['id']: l['start'] for l in TL['lines']}
ins = ['-i', f'music/{take}.mp3', '-i', 'vo2/vo_full.wav']; filt = []; vo = []
filt.append("[1:a]aresample=48000,acompressor=threshold=-30dB:ratio=4:attack=5:release=250:makeup=6,aformat=channel_layouts=stereo[v0]"); vo.append('[v0]')
n = 2
sfx = [('sfx_boom', 0.0, -8.0), ('sfx_rewind', S['L04'] - 0.9, -4.0),
       ('sfx_click', S['L05'] + 1.55, -6.0), ('sfx_click', S['L06'] + 0.0, -6.0),
       ('sfx_coin', S['L09'] + 0.25, -3.0), ('sfx_coin', S['L15c'] + 1.2, -6.0),
       ('sfx_boom', S['L17'] - 0.3, -2.0)]
sx = []
for j, (f, t, g) in enumerate(sfx):
    ins += ['-i', f'music/{f}.mp3']; ms = int(max(0, t) * 1000)
    filt.append(f"[{n+j}:a]aresample=48000,aformat=channel_layouts=stereo,volume={g}dB,adelay={ms}|{ms}[s{j}]"); sx.append(f'[s{j}]')
filt.append(f"[v0]apad=whole_dur={TOT}[vo]")
filt.append("[vo]asplit=3[vo1][vo2][vo3]")
filt.append(f"[0:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{TOT},afade=t=out:st={TOT-1.2}:d=1.2,volume={-13 if take=="A" else -14.5}dB,apad=whole_dur={TOT}[mu]")
filt.append("[mu][vo1]sidechaincompress=threshold=0.02:ratio=8:attack=15:release=400:makeup=1[duck]")
filt.append("[duck]asplit[duck1][duck2]")
filt.append(f"{''.join(sx)}amix=inputs={len(sx)}:normalize=0,volume=-3dB,apad=whole_dur={TOT}[fx]")
filt.append(f"[duck1][vo2][fx]amix=inputs=3:normalize=0,highpass=f=30,atrim=0:{TOT}[pre]")
fc = ';'.join(filt)
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y'] + ins + ['-filter_complex', fc, '-map', '[pre]', '-ar', '48000', f'pre_{take}.wav',
                '-map', '[duck2]', '-ar', '48000', f'stem_mu_{take}.wav', '-map', '[vo3]', '-ar', '48000', f'stem_vo_{take}.wav'], check=True)
r = subprocess.run(['ffmpeg', '-i', f'pre_{take}.wav', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
m = json.loads(r[r.rindex('{'):r.rindex('}') + 1])
ln = f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true"
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', f'pre_{take}.wav', '-af', ln, '-ar', '48000', f'mix_{take}.wav'], check=True)
r = subprocess.run(['ffmpeg', '-i', f'mix_{take}.wav', '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
print(take, re.findall(r'I:\s+(-?[\d.]+) LUFS', r)[-1], 'LUFS', re.findall(r'Peak:\s+(-?[\d.]+)', r)[-1], 'dBTP')
import soundfile as sf
v, sr = sf.read(f'stem_vo_{take}.wav'); mu, _ = sf.read(f'stem_mu_{take}.wav')
out = []
for l in TL['lines']:
    a, b = int(l['start'] * sr), int((l['start'] + l['dur']) * sr)
    rv = np.sqrt(np.mean(v[a:b] ** 2) + 1e-12); rm = np.sqrt(np.mean(mu[a:b] ** 2) + 1e-12)
    out.append(f"{l['id']} {20*np.log10(rv/rm):.1f}")
print('VO over music dB:', ' '.join(out))
