"""python3 mix5.py 1|2 out.wav. 1 = never-posted take B of SC#19 (C minor, 78 BPM). 2 = never-posted take B of SC#27 (D minor, 100 BPM). Voice dry, no room on it."""
import sys,re,numpy as np,soundfile as sf,subprocess
from scipy.signal import butter,sosfilt,sosfiltfilt
from scipy.ndimage import maximum_filter1d
SR=48000; N=50*SR; T=np.arange(N)/SR; K=sys.argv[1]; U='/mnt/user-data/uploads/Mathematics_And_Nature/'; rg=np.random.default_rng(1)
rd=lambda p,af='anull':np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-af',af,'-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,'f4').reshape(-1,2).astype(float)
bp=lambda x,a,b:sosfiltfilt(butter(2,[a,b],'band',output='sos',fs=SR),x,axis=0)
def env(x,s): m=(x**2).mean(1) if x.ndim>1 else x**2; return np.sqrt(np.maximum(sosfiltfilt(butter(1,1/s,output='sos',fs=SR),m),1e-10))
m=np.zeros((N,2))
def lay(M,a,b,at,fi=.02,fo=.02):
    y=M[int(a*SR):int(b*SR)].copy(); i=int(at*SR); y=y[:N-i]; n1,n2=int(fi*SR),int(fo*SR); y[:n1]*=np.sin(np.linspace(0,np.pi/2,n1))[:,None]; y[-n2:]*=np.cos(np.linspace(0,np.pi/2,n2))[:,None]; m[i:i+len(y)]+=y
if K=='1':
    M=rd(U+'2026-12-07_source_code_19_chernobyl_fungus/music_B.mp3'); o=2.81; lay(M,50-o-.04,49.96,0,.004,.5); lay(M,0,50-o,o,.05,.004); BT=.76944; B0=19.11+o; PEN=[0,3,5,7,10]; BASE=130.81
    CV=[(0,-7),(2.6,-8),(3.0,-24),(5,-20),(9,-16.5),(14,-13),(18,-11),(21.4,-9.5),(24,-9.5),(28.6,-8),(30,-13),(34,-10),(38,-7),(42,-4),(44.8,-1.5),(45.4,0),(48,-3),(50,-7)]
else:
    M=rd(U+'2026-12-26_source_code_27_ant_death_spiral/mB.mp3'); lay(M,35.0-.02,38.0,0,.004,.4); lay(M,0,18.65,3.0,.01,.05); lay(M,6.63,35.02,21.63,.05,.004); BT=.6; B0=30.02+15; PEN=[0,3,5,7,10]; BASE=146.83
    CV=[(0,-6),(2.6,-7),(3.0,-22),(5,-18),(9,-15),(14,-12),(18,-9.5),(21.6,-8),(28.6,-7),(30,-13),(34,-9.5),(38,-6.5),(42,-4),(44.8,-1.5),(45.4,0),(48,-3),(50,-6)]
    fc=np.interp(T,(0,2.9,3.0,8,14,21,29,30,38,44,50),(12000,12000,500,900,2200,7000,9000,900,3500,14000,14000)); y=np.zeros_like(m); st=np.zeros((2,2)); H=480     # the sound opens up as things grow
    for i in range(0,N,H):
        a=np.exp(-2*np.pi*min(fc[i],20000)/SR) if fc[i]<11000 else 0; b=m[i:i+H]
        for c in(0,1):
            from scipy.signal import lfilter
            q,z1=lfilter([1-a],[1,-a],b[:,c],zi=st[0,c:c+1]); q,z2=lfilter([1-a],[1,-a],q,zi=st[1,c:c+1]); y[i:i+H,c]=q; st[0,c],st[1,c]=z1[0],z2[0]
    m=y
tg=np.interp(T,*zip(*CV)); lv=20*np.log10(np.maximum(env(m,1.6),10**(-52/20))); g=np.clip(tg-20-lv+4,-14,20); g=sosfiltfilt(butter(1,1.2,output='sos',fs=SR),g); cut=T<3.0; m=m*(10**(g/20))[:,None]
# pulse on the music's own beat: a clock tick and a heart that get stronger
P=np.zeros((N,2)); k=np.arange(-80,80)
for q in B0+BT/2*k:
    if not 3.2<q<44.9: continue
    n=int(round((q-B0)/(BT/2))); a=10**(np.interp(q,(3,10,21,29,30,38,45),(-13,-10,-7,-6,-12,-6,-3))/20); i=int(q*SR); u=np.arange(int(.05*SR))/SR; x=(np.sin(2*np.pi*2350*u)+.6*np.sin(2*np.pi*3720*u))*np.exp(-u*150)*.12*a*(1 if n%2==0 else .55); P[i:i+len(u)]+=x[:,None]*np.array([1,.8] if n%2 else [.8,1])
    if n%4==0 or (n%4==2 and (15<q<29 or q>34)):
        u=np.arange(int(.4*SR))/SR; x=np.sin(2*np.pi*(50*u+4*(1-np.exp(-u*30))/3))*np.exp(-u*9)*.42*a; P[i:i+len(u)]+=x[:,None]
i=int((B0 if K=='2' else B0+30*BT)*SR) if 1 else 0; hit=i/SR if K=='2' else 45.0+.19; i=int(hit*SR); u=np.arange(N-i)/SR; P[i:]+=(np.sin(2*np.pi*(40*u+6*(1-np.exp(-u*16))/2.5))*np.exp(-u*1.7)*.55)[:,None]; j=int(2.93*SR); w=np.arange(int(2.6*SR))/SR; P[j:j+len(w)]+=sum(np.sin(2*np.pi*BASE/2*h*w)*a_ for h,a_ in((1,.30),(2,.12),(3,.05)))[:,None]*(np.clip(w/.02,0,1)*np.exp(-w*1.5))[:,None]; d=int(2.2*SR); P[i-d:i]+=bp(rg.normal(0,1,(d,2)),700,7000)*(np.linspace(0,1,d)**3)[:,None]*.10; print('hit',round(hit,2))
# one small note for every place that is reached: far = high, so it climbs as it grows
s=open('drops.py').read(); s=s.replace("sf.write('drops.wav',out,SR)","").replace('sc=[82.4,98.,110.,123.5,146.8,164.8,196.,220.,246.9,293.7,329.6]',f'sc=[{BASE}*2**((12*(i//5)+{PEN}[i%5])/12) for i in range(11)]').replace('int(d/1.2*11)','int(d/1.15*11)'); ns={}; exec(s,ns); dr=ns['out'][:N]; de=np.maximum(env(dr,.25),1e-4); dr=dr*np.clip(.005/de,0,1)[:,None]
# voice: dry, close, a little less chest, a little quicker
v=rd('vo.mp3','atempo=1.06')[:,0]; at_=1.06; v=sosfilt(butter(2,95,'high',output='sos',fs=SR),v); v=v-.32*bp(v,140,330)+.30*bp(v,2600,6500)
SEG=[(.13,4.05,.10),(4.15,7.84,4.55),(7.84,11.16,8.95),(11.17,14.52,15.95),(14.53,18.42,22.3),(18.46,20.70,30.0),(20.72,22.46,34.75),(22.47,24.95,39.55),(25.05,28.52,46.45)]; vo=np.zeros(N)
for a,b,t in SEG:
    y=v[int(a/at_*SR):int(b/at_*SR)].copy(); e=np.abs(y)>.012; e=maximum_filter1d(e.astype(int),int(.20*SR)).astype(bool); f0=np.argmax(e); y=y[f0:len(e)-np.argmax(e[::-1])]; q=np.abs(maximum_filter1d(np.abs(y),int(.03*SR)))<.012
    keep=np.ones(len(y),bool); r=0                      # long pauses inside a line are shortened to a quarter second
    for j in range(0,len(y),240):
        r=r+240 if q[j] else 0
        if r>.24*SR: keep[j:j+240]=False
    y=y[keep]; n=int(.012*SR); y[:n]*=np.linspace(0,1,n); y[-n:]*=np.linspace(1,0,n); y*=.115/np.sqrt((y[np.abs(y)>.02]**2).mean()); i=int(t*SR); y=y[:N-i]; vo[i:i+len(y)]+=y; print(f'{t:.2f}-{t+len(y)/SR:.2f}',end='  ')
c=np.maximum(env(vo,.06),1e-3); vo*=np.clip((c/.10)**-.4,.55,1.5); vo*=.72/np.abs(vo).max(); V=np.c_[vo,vo]
bed=m*.95+P*.55+dr*np.interp(T,(0,3,8,14,21,30,45,50),(.0,.9,.7,.45,.4,.6,.35,.0))[:,None]; bed*=.95/np.abs(bed).max()*.8
db=lambda x:20*np.log10(np.sqrt((x**2).mean())+1e-9); k=maximum_filter1d((env(vo,.05)>.012).astype(float),int(.5*SR)); k=np.clip(sosfiltfilt(butter(1,2.2,output='sos',fs=SR),k),0,1); D=np.full(N,4.)
for a,b,t in SEG: i,j=int(t*SR),int(min(50,t+(b-a)/at_)*SR); D[max(0,i-SR//2):j+SR//2]=max(2,9.5-(db(V[i:j])-db(bed[i:j])))
D=sosfiltfilt(butter(1,2.5,output='sos',fs=SR),D); bd=bed*(10**(-D*k/20))[:,None]; print('\nvoice over bed',[round(db(V[int(t*SR):int(min(50,t+2)*SR)])-db(bd[int(t*SR):int(min(50,t+2)*SR)]),1) for _,_,t in SEG]); print('bed per 3 s',[round(db(bed[int(i*SR):int((i+3)*SR)]),1) for i in range(0,48,3)])
x=bd+V; sf.write(sys.argv[2],x/np.abs(x).max()*.9,SR); sf.write('bed'+K+'.wav',bed,SR)
