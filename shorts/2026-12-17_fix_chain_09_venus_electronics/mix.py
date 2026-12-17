import subprocess
D=58.65
R=lambda *a: subprocess.run(['ffmpeg','-y','-loglevel','error',*a],check=True)
# music: SC#22 unused take B (16 Dec), slowed 0.955 to fit; levelled ~14 dB under VO, light sidechain
R('-i','m1.mp3','-af',f'atempo=0.955,atrim=0:{D},loudnorm=I=-30:LRA=5,afade=t=out:st={D-1.2}:d=1.2,apad=whole_dur={D},aresample=48000','mt.wav')
R('-i','vo.wav','-af',f'apad=whole_dur={D},highpass=f=70,loudnorm=I=-16:LRA=7,aresample=48000','vt.wav')
R('-i','vt.wav','-i','mt.wav','-filter_complex','[0:a]asplit[v1][v2];[1:a][v2]sidechaincompress=threshold=0.05:ratio=3:attack=20:release=300[md];[v1][md]amix=inputs=2:normalize=0:duration=longest,highpass=f=30,alimiter=limit=0.84,aresample=48000[o]','-map','[o]','mix_pre.wav')
R('-i','mix_pre.wav','-af',f'loudnorm=I=-14:TP=-1.5:LRA=9,aresample=48000,apad=whole_dur={D},atrim=0:{D}','mix.wav')
R('-i','silent.mp4','-i','mix.wav','-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','192k','FC9_venus_1080.mp4')
