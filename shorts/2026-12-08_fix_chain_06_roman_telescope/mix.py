import subprocess,json
T=json.load(open('timeline.json'));D=58.9
def ln(i,o,I,extra=''):
    r=subprocess.run(['ffmpeg','-hide_banner','-i',i,'-af',(extra+',' if extra else '')+f'loudnorm=I={I}:TP=-2:LRA=7:print_format=json','-f','null','-'],capture_output=True,text=True).stderr
    j=json.loads(r[r.rindex('{'):r.rindex('}')+1])
    af=(extra+',' if extra else '')+f"loudnorm=I={I}:TP=-2:LRA=7:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true"
    subprocess.run(['ffmpeg','-v','error','-y','-i',i,'-af',af,'-ar','48000','-ac','2',o],check=True)
ln('vo.wav','vo_n.wav',-16)
def run(m,skip,out):
    # music: start where it is already audible, level it so it stays even, soft bed under the voice
    ln(m,'bed_'+out,-31,f"atrim={skip}:{skip+D+1},asetpts=PTS-STARTPTS,highpass=f=30,dynaudnorm=f=250:g=9:m=30:p=0.5,afade=t=in:d=0.05,afade=t=out:st={D-1.5}:d=1.5")
    fc=(f"[0:a]apad=whole_dur={D}[vo];[1:a]atrim=0:{D}[mu];"
        f"[2:a]adelay={int(T['so1']*1000)}|{int(T['so1']*1000)},volume=-14dB[c];"
        f"[3:a]adelay={int(T['so3']*1000)}|{int(T['so3']*1000)},volume=-12dB[w];"
        f"[4:a]adelay={int(T['tw']*1000)}|{int(T['tw']*1000)},volume=-9dB[b];"
        f"[vo][mu][c][w][b]amix=inputs=5:normalize=0:duration=first,atrim=0:{D}[mx]")
    subprocess.run(['ffmpeg','-v','error','-y','-i','vo_n.wav','-i','bed_'+out,'-i','sfx_click.mp3','-i','sfx_whoosh.mp3','-i','sfx_boom.mp3','-filter_complex',fc,'-map','[mx]','-ar','48000','-ac','2','pre_'+out],check=True)
    ln('pre_'+out,out,-14)
run('music_A.mp3',2.9,'mix_A.wav');run('music_B.mp3',2.0,'mix_B.wav')
