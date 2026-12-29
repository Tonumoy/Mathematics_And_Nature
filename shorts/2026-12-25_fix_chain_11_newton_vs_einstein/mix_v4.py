"""v3 sound: Daniel + one unbroken film-score build. C = piano, strings, brass; D = pipe organ."""
import numpy as np, soundfile as sf, subprocess, json, math, pyloudnorm as pl
SR=48000; DUR=50.; n=int(DUR*SR); tt=np.arange(n)/SR
def load(f,ch): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac',str(ch),'-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,'f4').astype('f8').reshape(-1,ch)
rms=lambda y:20*np.log10(np.sqrt(np.mean(y**2))+1e-9); K=1.06
subprocess.run(f'ffmpeg -y -v error -i vo3.mp3 -af "atempo={K},highpass=f=70,acompressor=threshold=-20dB:ratio=3:attack=5:release=80" -ac 1 -ar 48000 vo3.wav',shell=True,check=True); v=sf.read('vo3.wav')[0]
L=[(0,3.72,.25),(4.0,6.32,4.5),(6.88,11.48,7.5),(11.76,16.96,12.35),(17.2,19.8,17.45),(20.08,22.16,20.95),(22.4,25.2,23.6),(25.44,32.16,28.9),(32.48,33.92,36.35),(34.16,37.8,37.85),(37.84,40.84,41.38),(41.12,44.24,44.95)]
vb=None
en=np.sqrt(np.convolve(v**2,np.ones(480)/480,'same')); cut=[0]
for a,b in zip(L,L[1:]): i,j=int((a[1]-.12)/K*SR),int((b[0]+.08)/K*SR); cut.append(i+int(np.argmin(np.convolve(en[i:j],np.ones(720)/720,'same'))))
cut.append(len(v)); vo=np.zeros(n); SP=[]
for k,(a,b,t) in enumerate(L):
    y=v[cut[k]:cut[k+1]].copy(); q=np.nonzero(np.abs(y)>.012)[0]; y=y[max(0,q[0]-1200):q[-1]+3000]; y[:240]*=np.linspace(0,1,240); y[-960:]*=np.linspace(1,0,960); i=int(t*SR); vo[i:i+len(y)]+=y[:n-i]; SP.append((t,round(t+len(y)/SR,2)))
print('voice',SP,'cut',[round(float(en[c]),4) for c in cut[1:-1]]); print('overlaps',[(a,b) for a,b in zip(SP,SP[1:]) if a[1]>b[0]+.02])
subprocess.run('ffmpeg -y -v error -i vo3b.mp3 -af "atempo=1.09,highpass=f=70,acompressor=threshold=-20dB:ratio=3:attack=5:release=80" -ac 1 -ar 48000 vo3b.wav',shell=True,check=True); vb=sf.read('vo3b.wav')[0]
vb=vb*10**((pl.Meter(SR).integrated_loudness(v)-pl.Meter(SR).integrated_loudness(vb))/20)
for k in(7,11): vo[int((SP[k][0]-.05)*SR):int((SP[k][1]+.05)*SR)]=0
NEW=[]
for a,b,t in((0,3.48,28.6),(3.48,5.88,31.78),(5.88,8.92,33.72),(8.92,12.9,44.95)):      # the rewritten lines
    y=vb[int(a/1.09*SR):int(b/1.09*SR)].copy(); q=np.nonzero(np.abs(y)>.012)[0]; y=y[max(0,q[0]-900):q[-1]+2400]; y[:240]*=np.linspace(0,1,240); y[-960:]*=np.linspace(1,0,960); i=int(t*SR); vo[i:i+len(y)]+=y[:n-i]; NEW.append((t,round(t+len(y)/SR,2)))
SP=SP[:7]+NEW[:3]+SP[8:11]+NEW[3:]
print('final voice',SP,[(a,b) for a,b in zip(SP,SP[1:]) if a[1]>b[0]+.02])
vo*=10**((-15.5-pl.Meter(SR).integrated_loudness(vo))/20)
r=np.random.default_rng(3)
def S0(): return np.zeros((n,2))
def put(s,t,y,g=1.,pan=0.): i=int(t*SR); y=y[:max(0,n-i)]; s[i:i+len(y)]+=np.stack([y*(1-pan)*g,y*(1+pan)*g],1)
def band(d,lo,hi): x=np.fft.rfft(r.normal(0,1,int(d*SR))); f=np.fft.rfftfreq(int(d*SR),1/SR); x*=(f>lo)&(f<hi); y=np.fft.irfft(x,int(d*SR)); return y/np.abs(y).max()
s=S0()
for t,d in((3.9,.9),(4.7,.8),(7.35,.8),(8.9,.5),(9.6,.8),(12.3,.9),(14.1,.8),(17.4,.8),(18.2,.6),(38.3,.6),(39.9,.5)): y=band(d,1800,6500); u=np.arange(len(y))/SR; put(s,t,y*np.sin(math.pi*np.clip(u/d,0,1))**.5*(.55+.45*np.sin(2*np.pi*9*u+r.uniform(0,6))),.028)
for t in(15.9,16.02): put(s,t,band(.13,300,3800)*np.linspace(1,0,int(.13*SR))**1.5,.24)
for t,d,g in((3.,.8,.11),(19.7,.6,.18),(36.,.75,.12),(43.6,.45,.13),(48.4,.9,.11)): y=band(d,200,1800); put(s,t,y*np.sin(math.pi*np.linspace(0,1,len(y)))**2,g)
for t in(20.0,28.0,44.0):                                             # hologram flickering on
    y=band(.42,1500,9000); u=np.arange(len(y))/SR; put(s,t,y*np.exp(-u*9)*(np.sin(2*np.pi*31*u)>-.2),.06)
u=np.clip((np.arange(28.4,36,.001)-28.4)/6.9,0,1); LL=.5+1.35*(np.arange(28.4,36,.001)-28.4)*(1-u)+180*u**2.7; last=-1
for k in range(1,181):
    t=28.4+.001*min(len(LL)-1,int(np.searchsorted(LL,k)))
    if t-last>=.05: last=t; y=band(.05,900,4200); put(s,t,y*np.exp(-np.arange(len(y))/SR*130),.07 if k<16 else .035,.6*math.sin(2*math.pi*k/180))
def xf(a,b,at,w=.5):
    """b takes over from a around time 'at'"""
    g=np.clip((tt-at)/w+.5,0,1)[:,None]*math.pi/2; return a*np.cos(g)+b*np.sin(g)
def lay(m,src,at,d): o=S0(); i=int(at*SR); y=m[max(0,int(src*SR)):int((src+d)*SR)]; y=y[:n-i]; o[i:i+len(y)]=y; return o
F=load('mF.mp3',2); X=lay(F,0,0,44.2); X=xf(X,lay(F,20,44,6),44.,.10); X[-int(.9*SR):]*=(np.linspace(1,0,int(.9*SR))**1.5)[:,None]      # the main melody returns, full orchestra, for the takeaway
gF=np.interp(tt,[0,3.9,4,11.9,12,19.4,20,35.9,37,43.7,44,50],[4,4,3,3,1.5,1,.8,.8,5,5,2,1])
E=load('mE.mp3',2); Y=lay(E,0,0,19.3); Y[int(19.0*SR):int(19.3*SR)]*=np.linspace(1,0,int(19.3*SR)-int(19.0*SR))[:,None]; Y=Y+lay(E,21,20,8.05); Y=xf(Y,lay(E,27,28,8.3),28.,.08); Y=xf(Y,lay(E,36,36,8.2),36.05,.35); Y=xf(Y,lay(E,24,44,6),44.,.10); Y[-int(.9*SR):]*=(np.linspace(1,0,int(.9*SR))**1.5)[:,None]
gE=np.interp(tt,[0,11.9,12,19,20,35.9,37,43.7,44,50],[6,5,1,0,0,0,12,11,1,0])
bm=S0(); w=np.arange(int(1.9*SR))/SR
for t in(20.,28.,44.): put(bm,t,np.sin(2*np.pi*(36*w+24*(1-np.exp(-9*w))/9))*np.exp(-2.4*w)*np.clip(w/.004,0,1),.42)
def build(name,X,g,extra):
    X=X*10**(g/20)[:,None]; X*=10**((-16-pl.Meter(SR).integrated_loudness(X))/20); G=np.ones(n); mm=X.mean(1)
    for a,b in SP: i,j=int(a*SR),int(b*SR); lo=10**(min(0,rms(vo[i:j])-10.5-rms(mm[i:j]))/20); G=np.minimum(G,1-np.clip((tt-a+.18)/.18,0,1)*np.clip((b+.22-tt)/.22,0,1)*(1-lo))
    A=X*G[:,None]+extra+s*.9+vo[:,None]; sf.write('pre.wav',A,SR,subtype='FLOAT')
    j=subprocess.run('ffmpeg -hide_banner -i pre.wav -af highpass=f=28,loudnorm=I=-14:TP=-1.5:LRA=14:print_format=json -f null -',shell=True,capture_output=True,text=True).stderr; j=json.loads(j[j.rindex('{'):])
    subprocess.run(f"ffmpeg -y -v error -i pre.wav -af highpass=f=28,loudnorm=I=-14:TP=-1.5:LRA=14:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true -ar 48000 mix{name}.wav",shell=True,check=True)
    print(name,'voice over music dB',[round(float(rms(vo[int(a*SR):int(b*SR)])-rms((mm*G)[int(a*SR):int(b*SR)])),1) for a,b in SP]); print(subprocess.run(f'ffmpeg -hide_banner -i mix{name}.wav -af ebur128=peak=true -f null - 2>&1 | tail -12 | grep -E "I:|Peak:"',shell=True,capture_output=True,text=True).stdout)
    print('music alone',[round(float(rms(mm[i:i+SR]))) for i in range(0,n-SR+1,SR)])
build('F',X,gF,bm*.55); build('E',Y,gE,bm*.75)
