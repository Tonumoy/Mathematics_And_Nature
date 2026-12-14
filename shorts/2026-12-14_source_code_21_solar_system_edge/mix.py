import subprocess, json, sys, re
import tl
take = sys.argv[1]
T = tl.TOTAL; K = tl.K
ev = [('whoosh', 2.5, 0.9), ('boom', tl.KW['ends'] - 0.1, 0.9), ('boom', tl.KW['drop'] + 0.1, 0.6), ('whoosh', tl.S('L12') + 0.2, 0.6),
      ('ping', tl.KW['radio'] - 0.3, 0.45), ('ping', tl.KW['day'] + 0.3, 0.45), ('whoosh', tl.S('L15') + 0.6, 0.7)]
inp = ['-i', 'vo/full_raw.mp3', '-i', f'music/{take}.mp3'] + sum([['-i', f'sfx/{n}.mp3'] for n, _, _ in ev], [])
mg = float(sys.argv[2]) if len(sys.argv) > 2 else 0.08
fc = f"[0:a]atempo={K},apad=whole_dur={T},atrim=0:{T},highpass=f=70,aresample=48000[vo];[vo]asplit[vo1][vo2];"
fc += f"[1:a]atrim=0:{T},afade=t=out:st={T-1.0}:d=1.0,loudnorm=I=-14:LRA=4:TP=-2,volume={mg},highpass=f=30,aresample=48000[mu];"
fc += "[mu][vo2]sidechaincompress=threshold=0.05:ratio=3:attack=30:release=400[mud];"
sx = []
for i, (n, t0, v) in enumerate(ev):
    fc += f"[{i+2}:a]volume={v},adelay={int(t0*1000)}|{int(t0*1000)},aresample=48000[s{i}];"; sx.append(f"[s{i}]")
fc += f"[vo1][mud]{''.join(sx)}amix=inputs={2+len(ev)}:normalize=0:duration=first[m]"
def run(extra, out):
    return subprocess.run(['ffmpeg', '-y', '-hide_banner'] + inp + ['-filter_complex', fc + extra, '-map', '[o]', '-t', str(T)] + out, capture_output=True, text=True)
r = run(';[m]loudnorm=I=-14:TP=-2.0:LRA=11:print_format=json[o]', ['-f', 'null', '-'])
j = json.loads(re.findall(r'\{[^{}]*"input_i"[^{}]*\}', r.stderr)[-1])
ln = f"loudnorm=I=-14:TP=-2.0:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true"
r = run(f';[m]{ln}[o]', ['-ar', '48000', '-c:a', 'pcm_s16le', f'mix_{take}.wav'])
print(r.returncode, r.stderr[-300:] if r.returncode else 'ok')
