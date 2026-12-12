import subprocess,json,re
out=subprocess.run("ffmpeg -hide_banner -i vo_raw.mp3 -af silencedetect=noise=-42dB:d=0.28 -f null -",shell=True,capture_output=True,text=True).stderr
st=[float(x) for x in re.findall(r"silence_start: ([\d.]+)",out)]; en=[float(x) for x in re.findall(r"silence_end: ([\d.]+)",out)]

lead=0.0
gaps=list(zip(st,en)); KEEP=0.18; TEMPO=1.04
# segments of audio to keep
segs=[];t=0.0
for s,e in gaps:
    segs.append((t,s+KEEP/2)); t=e-KEEP/2
segs.append((t,57.31))
# map old->new
def m(x):
    acc=0.0
    for a,b in segs:
        if x<a: return acc/TEMPO
        if x<=b: return (acc+x-a)/TEMPO
        acc+=b-a
    return acc/TEMPO
filt="".join(f"[0:a]atrim={a:.3f}:{b:.3f},asetpts=PTS-STARTPTS[s{i}];" for i,(a,b) in enumerate(segs))
filt+="".join(f"[s{i}]" for i in range(len(segs)))+f"concat=n={len(segs)}:v=0:a=1,atempo={TEMPO}[o]"
subprocess.run(["ffmpeg","-y","-hide_banner","-loglevel","error","-i","vo_raw.mp3","-filter_complex",filt,"-map","[o]","-ar","48000","vo.wav"],check=True)
cues={"L1":0,"n120":1.92,"L2":5.12,"comets":6.64,"L3":9.08,"rock":9.84,"phaethon":10.56,"L4":11.6,"dust":13.36,"L5":14.32,"look":16.56,"L6":17.36,"oval":18.56,"band":19.92,"L7":20.96,"sun":22.32,"mercury":22.88,"L8":24.64,"n750":25.76,"pizza":28.96,"L9":30.16,"cold":32.16,"L10":33.04,"hot":34.08,"cold2":34.88,"cracks":35.48,"glass":36.88,"L11":38.56,"follow":39.76,"L12":41.52,"earth":42.72,"trail":43.92,"L13":44.96,"air":46.04,"n35":46.56,"burns":49.12,"L14":50.16,"star":50.72,"L15":51.92,"am2":54.32,"L16":55.36,"END":57.36}
nc={k:round(m(v),3) for k,v in cues.items()}
json.dump(nc,open("cues.json","w"),indent=0); print(nc["END"])
