import subprocess, json, sys, numpy as np, soundfile as sf
sr=48000
def load(p):
    a=subprocess.run(['ffmpeg','-v','quiet','-i',p,'-ac','2','-ar',str(sr),'-f','f32le','-'],capture_output=True).stdout
    return np.frombuffer(a,np.float32).reshape(-1,2).copy()
S=json.load(open('vo/segs_final.json')); st=[s['start'] for s in S]; TOTAL=S[-1]['end']+0.55
N=int(TOTAL*sr)
vo=load('vo/vo_final.wav'); V=np.zeros((N,2),np.float32); V[:min(N,len(vo))]=vo[:N]
def lufs_gain(x,target): # rough RMS-based
    r=np.sqrt(np.mean(x**2)+1e-12); return 10**((target-20*np.log10(r))/20)
V*=lufs_gain(V[V.any(1)],-18.5)
fx=np.zeros((N,2),np.float32)
def put(p,t,g):
    s=load(p)*g; i=int(t*sr); n=min(len(s),N-i); 
    if n>0: fx[i:i+n]+=s[:n]
for k in range(6): put('sfx/click.mp3',2.1+k*0.34,0.18)
put('sfx/whoosh.mp3',st[8]-0.3,0.35)
put('sfx/shimmer.mp3',st[18]-0.4,0.30)
put('sfx/shimmer.mp3',st[1]+0.3,0.18)
env=np.abs(V).max(1); 
k=int(0.05*sr); env=np.convolve(env,np.ones(k)/k,'same'); duck=1-0.45*np.clip(env/ (env.max()*0.15),0,1)
for name in sys.argv[1:]:
    m=load(f'music/{name}.mp3')[:N]; M=np.zeros((N,2),np.float32); M[:len(m)]=m
    fo=int(1.2*sr); M[-fo:]*=np.linspace(1,0,fo)[:,None]
    M*=lufs_gain(M,-33.5)   # ~12.5 dB under VO
    M*=duck[:,None]
    mix=V+M+fx
    sf.write(f'mix_{name}.wav',mix,sr)
    subprocess.run(['ffmpeg','-v','error','-y','-i',f'mix_{name}.wav','-af','highpass=f=30,loudnorm=I=-14:TP=-1.5:LRA=11','-ar','48000',f'mix_{name}_n.wav'])
    # per-line VO over music
    out=[]
    for s in S:
        a,b=int(s['start']*sr),int(s['end']*sr)
        vr=np.sqrt(np.mean(V[a:b]**2)); mr=np.sqrt(np.mean(M[a:b]**2))+1e-9; out.append(20*np.log10(vr/mr))
    print(name,'VO-over-music dB min/median',round(min(out),1),round(float(np.median(out)),1))
