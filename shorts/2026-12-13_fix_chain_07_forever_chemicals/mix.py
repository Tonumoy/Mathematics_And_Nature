import subprocess, json, sys, re
import tl
take = sys.argv[1] if len(sys.argv) > 1 else 'B'
T = tl.TOTAL
ev = [('sizzle', 0.0, 0.30), ('whoosh', tl.S('L04') + 0.5, 0.8), ('whoosh', tl.E('L05') - 0.3, 0.6), ('drops', tl.S('L06') + 0.4, 0.7),
      ('drops', tl.S('L11') + 0.3, 0.5), ('whoosh', tl.S('L12') - 0.2, 0.8), ('pops', tl.KW['eighty'] - 1.4, 0.8), ('pops', tl.KW['eighty'] - 0.2, 0.8),
      ('pops', tl.KW['eighty'] + 0.9, 0.6), ('whoosh', tl.E('L14') - 0.4, 0.6), ('sizzle', tl.S('L15') + 0.2, 0.25)]
inp = ['-i', 'vo/full.mp3', '-i', f'music/{take}.mp3'] + sum([['-i', f'sfx/{n}.mp3'] for n, _, _ in ev], [])
fc = f"[0:a]atempo=1.07,apad=whole_dur={T},atrim=0:{T},highpass=f=70,aresample=48000[vo];[vo]asplit[vo1][vo2];"
fc += f"[1:a]atrim=0:{T},afade=t=out:st={T-1.2}:d=1.2,volume=0.33,highpass=f=30,aresample=48000[mu];"
fc += "[mu][vo2]sidechaincompress=threshold=0.04:ratio=5:attack=20:release=350[mud];"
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
