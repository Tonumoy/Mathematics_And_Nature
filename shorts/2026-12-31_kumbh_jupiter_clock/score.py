"""Second half of the score. Flute = the performance in end.mp3, taken apart with WORLD and put back with every note on Raag Jaunpuri (D E F G A Bb C). Bed = our own tanpura, strings and soft drum in the same tuning."""
import numpy as np,pyworld as pw,librosa,subprocess
from scipy.signal import butter,sosfilt,fftconvolve
from scipy.ndimage import gaussian_filter1d
SR=48000;DUR=96.9667;N=int(DUR*SR);A4=440*2**(.025/12)
x,_=librosa.load('au/end.mp3',sr=SR);x=x.astype('f8')
f0,t=pw.harvest(x,SR,f0_floor=300,f0_ceil=900,frame_period=5.);f0=pw.stonemask(x,f0,t,SR);sp=pw.cheaptrick(x,f0,t,SR);ap=pw.d4c(x,f0,t,SR)
v=f0>0;mi=np.where(v,69+12*np.log2(np.maximum(f0,1)/A4),np.nan)
SC=np.array([0,2,4,5,7,9,10])            # relative to C: C D E F G A Bb
AL=np.sort(np.concatenate([SC+12*o for o in range(3,8)]))
def tomap(m):      # slow pitch goes to the nearest raga note, glides and vibrato stay
    ok=~np.isnan(m);z=np.interp(np.arange(len(m)),np.where(ok)[0],m[ok]);s=gaussian_filter1d(z,16);tg=[]
    for q in s:
        r=round(q);r={6:-1,1:-1,11:-1,8:-1,3:-1}.get(r%12,0)+r if (r%12) in(6,1,11,8,3) else r;tg.append(AL[np.abs(AL-r).argmin()])
    tg=gaussian_filter1d(np.array(tg,float),9);return np.where(ok,tg+(z-s)*.8,np.nan)
m2=tomap(mi)
def synth(a,b,shift=0,force=None):
    i,j=int(a*200),int(b*200);m=m2[i:j].copy()
    if force is not None:
        d=m-np.nanmedian(m[len(m)//3:]);u=np.linspace(0,1,len(m));m=force(u)+np.nan_to_num(np.clip(d,-.35,.35))
    f=np.where(np.isnan(m),0,A4*2**((m+shift-69)/12));y=pw.synthesize(f.astype('f8'),sp[i:j].copy(order='C'),ap[i:j].copy(order='C'),SR,5.);n=len(y);e=np.minimum(1,np.arange(n)/SR/.05)*np.minimum(1,(n-np.arange(n))/SR/.12);return y*e
Fl=np.zeros(N+SR*6)
def put(y,at,g=1.): i=int(at*SR);Fl[i:i+len(y)]+=y*g
OFF=61.75
put(synth(1.9,15.4),1.9+OFF)                      # enters under "one river", runs down on "its name is Kumbh"
put(synth(16.4,24.45),16.4+OFF,1.25)
put(synth(24.45,29.6),24.45+OFF,1.25)
lin=lambda *k:(lambda u:np.interp(u,[a for a,_ in k],[b for _,b in k]))
put(synth(3.0,6.9,force=lin((0,77),(.24,77),(.30,76),(.55,76),(.62,74),(1,74))),91.75,.95)   # the end: F5 E5 D5, home
def lab(z): 
    o=[]
    for a in np.arange(0,29.5,.5):
        q=z[int(a*200):int(a*200+100)]
        if np.isfinite(q).sum()>40: o.append((round(a+OFF,1),librosa.midi_to_note(int(round(np.nanmedian(q))),unicode=False)))
    return [q for i,q in enumerate(o) if i==0 or o[i-1][1]!=q[1]]
print('flute was',lab(mi));print('flute now',lab(m2))
# ---- bed
rs=np.random.RandomState(7);T=np.arange(N+SR*6)/SR;B=np.zeros((len(T),2))
hz=lambda m:A4*2**((m-69)/12)
def add(y,at,g,p=0.):
    i=int(at*SR);n=min(len(y),len(B)-i);B[i:i+n,0]+=y[:n]*g*np.sqrt(.5-p/2);B[i:i+n,1]+=y[:n]*g*np.sqrt(.5+p/2)
def tanp(m,ln=5.):
    n=int(ln*SR);t=np.arange(n)/SR;y=np.zeros(n)
    for h in range(1,22):
        f=hz(m)*h*(1+.00006*h*h)
        if f>7000: break
        y+=np.sin(2*np.pi*f*t+rs.rand()*6)*(1/h**.75)*np.exp(-t*(.55+.10*h))*(1-np.exp(-t*(60/h)))
    return y*np.minimum(1,(ln-t)/.4)/3
T0,T1=62.,95.2
k=0;a=T0
while a<T1: add(tanp([57,62,62,50][k%4]),a,.050*min(1,(a-T0)/4+.2),[-.4,.2,.4,0][k%4]);a+=1.;k+=1
def pad(ms,a,b,g,at=2.2,rl=2.6):
    n=int((b-a+rl)*SR);t=np.arange(n)/SR;e=np.clip(t/at,0,1)**1.4*np.clip((b-a+rl-t)/rl,0,1)**1.2
    for m in ms:
        for d,p in((-.06,-.6),(.0,0),(.055,.6)):
            f=hz(m+d);ph=2*np.pi*np.cumsum(np.full(n,f)*(1+.0016*np.sin(2*np.pi*(4.6+rs.rand())*t+rs.rand()*6)))/SR;y=sum(np.sin(h*ph)/h**1.55*np.exp(-h*f/2600) for h in range(1,14) if h*f<6000);add(y*e,a,g/len(ms),p)
P=[([38,50,57,62,65],64.6,70.7),([34,46,58,62,65],70.7,75.3),([36,48,55,60,64],75.3,79.8),([31,43,55,62,58],79.8,84.4),([38,50,57,62,65],84.4,88.),([34,46,58,62,65],88.,91.7),([38,50,57,62,65],91.7,94.6)]
for ms,a,b in P: pad(ms,a,b,.165)
def drum(f,ln,g,at,br=.2):
    n=int(ln*SR);t=np.arange(n)/SR;y=np.sin(2*np.pi*(f*t+f*.35*.03*(1-np.exp(-t/.03))))*np.exp(-t/(ln*.28));z=rs.randn(n)*np.exp(-t/.012)*br;z=np.convolve(z,np.ones(12)/12,'same');add((y+z)*np.minimum(1,t/.003),at,g)
def na(at,g,f=294): 
    n=int(.35*SR);t=np.arange(n)/SR;add(sum(np.sin(2*np.pi*f*r*t)*a*np.exp(-t/d) for r,a,d in((1,1,.09),(2,.5,.06),(3,.25,.03)))*np.minimum(1,t/.002),at,g,.25)
drum(55,2.2,.34,65.72);drum(55,2.0,.26,70.72)
b0=70.83;bt=.5                                       # gentle keherwa, on the picture: the rounds
for i in range(27):
    a=b0+i*bt;q=i%8;w=min(1,.45+i*.08)*(1 if i<23 else 1-(i-22)*.2)
    if q in(0,3,6): drum(73.4,.9,.20*w*(1 if q==0 else .65),a,.12)
    if q in(1,2,4,5,7): na(a,.026*w*(1 if q in(2,4) else .7))
    if q in(2,6): na(a+.25,.014*w)
drum(55,2.6,.36,84.45);drum(55,3.0,.34,92.95)
# ---- room
n=int(2.8*SR);ir=rs.randn(n,2)*np.exp(-np.arange(n)/SR/.62)[:,None];ir=sosfilt(butter(2,[250,5200],'band',fs=SR,output='sos'),ir,axis=0);ir/=np.sqrt((ir**2).sum(0))
Fl/=np.abs(Fl).max();Fl=sosfilt(butter(2,190,'high',fs=SR,output='sos'),Fl);Fs=np.stack([Fl,Fl],1)
wet=np.stack([fftconvolve(Fl,ir[:,c])[:len(Fl)] for c in(0,1)],1);bw=np.stack([fftconvolve(B[:,c],ir[:,c])[:len(B)] for c in(0,1)],1)
o=(Fs*.30+wet*.26*.9)*1.0+B*.8+bw*.22;o=o[:N];o*=np.minimum(1,(DUR-np.arange(N)/SR)/.6)[:,None]
o.astype('f4').tofile('au/score2.raw');subprocess.run(f'ffmpeg -y -v error -f f32le -ar {SR} -ac 2 -i au/score2.raw au/score2.wav',shell=True)
db=lambda q:round(float(20*np.log10(np.sqrt((q**2).mean())+1e-9)),1);print('flute/bed dB',[(a,db(Fs[a*SR:(a+3)*SR]*.3),db(B[a*SR:(a+3)*SR]*.8)) for a in range(62,96,3)],'peak',np.abs(o).max())
