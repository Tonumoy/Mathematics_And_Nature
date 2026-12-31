"""Instagram story 2: one city, the lights, the clock, no answer given. Voice lines come from the final film itself."""
import film as f,math,json,subprocess,sys,numpy as np,cv2
from gl import GL,tone
f.g=GL(1.5);DUR=16.4;ss=f.ss
C0=51.05            # film time of story second 0
JA,JB=6.75,10.05    # Jupiter
QA=10.45            # "So who are these people?"
EA=12.35            # end card
TICK=[10.0+i*.19 for i in range(13)]
CP=[(.05,1.28,'This is one city,'),(1.28,2.45,'on a normal night.'),(2.75,4.95,'And this... is when they gather.'),(5.4,6.6,'Seen from space.'),(JA+.1,JA+1.42,'Millions of people'),(JA+1.42,JA+3.05,'use this planet as a clock.'),(QA-.05,QA+1.75,'So who are these people?')]
tc=lambda t:float(f.PHI(C0+t))-f.L_[0]-f.D
def cityf(t):
    s=f.city(tc(t)).astype('f4');yy=np.arange(f.H);z=1+.012*t
    M=np.float32([[z,0,540*(1-z)],[0,z,960*(1-z)]]);s=cv2.warpAffine(s,M,(f.W,f.H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    return s*(1-.62*np.clip((640-yy)/330,0,1)-.38*np.exp(-((yy-1552)/95.)**2)).astype('f4')[:,None,None]
def jup(t):
    u=f.gate_shot(0.);k=ss(JB-.55,JB+.1,t);q=t-JA;u.update(T=.836+q*.0065,hR=f.mix(1.22+q*.045,.35,k),hC=(f.mix(.10,.2,k),f.mix(-.30,.5,k),-3.6),hE=(0,f.mix(-4.4,-6.2,k),-3.1));return tone(f.g.draw(**u)).astype('f4')
def clk(t):
    o=30*sum(f.eo(a,a+.13,t) for a in TICK)-30;k,info=f.shot(t,o,cl(o),1.-ss(EA-.1,EA+.3,t),0.,f.bump(t,TICK[-1]),79.+t);im=f.zlay(tone(f.g.draw(**k)),k,info,[1.]*12,[(1.,.80)]*12,80+t)
    return im.astype('f4')*(1-.70*ss(EA-.1,EA+.35,t)),info
cl=lambda o:float(min(max(o,0.),360.))
def frame(t):
    info=None
    if t<JA+.35: im=cityf(t)
    if t>=JA: 
        j=None
        if t<JB+.3: j=jup(t)
        if t>=JB-.1: c,info=clk(t);w=ss(JB-.1,JB+.3,t);j=c if j is None else j*(1-w)+c*w
        im=j if t>=JA+.35 else im*(1-ss(JA,JA+.35,t))+j*ss(JA,JA+.35,t)
    d=f.T(f.finish(im.astype('f4'),t))
    H1=lambda a,l1,l2,s1,s2:(d.t(540,340,l1,'B',s1,f.WH,a,'ms'),d.t(540,340+s2*.98,l2,'B',s2,f.Y,a,'ms'))
    H1((1-ss(2.6,2.8,t)),'ONE CITY','NORMAL NIGHT',140,122)
    H1(ss(3.75,3.95,t)*(1-ss(JA-.2,JA,t)),'SAME CITY','WHEN THEY GATHER',140,98)
    d.t(540,1668,'Real photos: NASA, from the space station','M',38,(205,210,220),(1-ss(JA-.2,JA,t))*.95,'ms')
    H1(ss(JA+.15,JA+.4,t)*(1-ss(JB-.35,JB-.1,t)),'THIS PLANET','IS A CLOCK',136,146)
    if info: f.numbers(d,info,ss(JB+.1,JB+.4,t)*(1-ss(EA-.15,EA+.1,t)))
    H1(ss(JB+.25,JB+.5,t)*(1-ss(EA-.2,EA,t)),'WHO ARE','THESE PEOPLE?',140,118)
    a=ss(EA+.05,EA+.3,t);d.t(540,520,'WHO ARE THEY?','B',112,f.WH,a,'ms')
    a=ss(EA+.45,EA+.7,t);d.t(540,650,'AND WHY A PLANET?','B',90,f.Y,a,'ms')
    a=ss(EA+1.1,EA+1.35,t);d.t(540,800,'The answer takes 97 seconds.','S',60,f.WH,a,'ms')
    a=ss(EA+1.7,EA+1.95,t);d.t(540,1010,'FULL FILM ON YOUTUBE','B',76,f.WH,a,'ms')
    if a>.01:
        for i in range(2):
            y=1062+i*38+9*math.sin((t-9)*5-i*.6);d.d.line([(494,y),(540,y+38),(586,y)],fill=(255,196,70,int(255*a*(1-.45*(1-i)))),width=13,joint='curve')
    for p,q,x in CP:
        if p<=t<q: d.t(540,1572,x,'S',62,f.WH,1,'ms')
    return d.done()
def sound():
    SR=48000;N=int(DUR*SR);rd=lambda p:np.frombuffer(subprocess.run(f'ffmpeg -v error -i {p} -ac 1 -ar {SR} -f f32le -',shell=True,capture_output=True).stdout,np.float32)
    V=np.fromfile('au/V.raw','f4');o=np.zeros(N,'f4')
    def v(a,b,at):
        y=V[int(a*SR):int(b*SR)].copy();n=1400;y[:n]*=np.linspace(0,1,n);y[-n:]*=np.linspace(1,0,n);i=int(at*SR);o[i:i+len(y)]+=y
    v(51.08,57.75,.03);v(0.,3.05,JA+.1);v(48.68,50.3,QA-.09)
    m=np.zeros(N,'f4')
    def put(x,at,src,ln,g,fi,fo):
        s=int(src*SR);n=min(int(ln*SR),len(x)-s,N-int(at*SR));t=np.arange(n)/SR;i=int(at*SR);m[i:i+n]+=x[s:s+n]*np.minimum(1,t/fi)*np.minimum(1,(n/SR-t)/fo)*10**(g/20)
    fl=rd('au/f2.mp3');put(fl,0,16.6-(55.35-C0),12.4,-1.2,.3,1.6);s2=np.fromfile('au/score2.raw','f4').reshape(-1,2).mean(1);L2=min(len(s2)/SR,96.97);put(s2,DUR-5.7,L2-5.7,5.7,0,1.2,.35)
    n=int(5*SR);t=np.arange(n)/SR;e=np.minimum(1,t/.9)**2*np.exp(-np.maximum(t-.9,0)/1.5)*np.minimum(1,(5-t)/.5);i=int(2.75*SR);m[i:i+n]+=((np.sin(2*np.pi*46*t)*.8+np.sin(2*np.pi*69*t)*.25)*e*10**(-19/20)).astype('f4')
    env=np.sqrt(np.convolve(o**2,np.ones(4800)/4800,'same'));dk=np.convolve(np.where(env>.012,1.,0),np.ones(12000)/12000,'same');m*=(10**(-6.5*dk/20)).astype('f4')
    tk=rd('au/tick.mp3')[:int(.12*SR)].copy();tk*=np.minimum(1,(len(tk)-np.arange(len(tk)))/2400)
    for a in TICK: j=int(a*SR);m[j:j+len(tk)]+=tk*3
    np.tanh(o+m).astype('f4').tofile('au/st2.raw')
    for s in range(0,16,2): print(s,*[round(float(20*np.log10(np.sqrt((q[s*SR:(s+2)*SR]**2).mean())+1e-9)),1) for q in(o,m)],end=' | ')
if __name__=='__main__':
    if sys.argv[1]=='s':
        fs=[cv2.resize(frame(float(x)),(405,720),interpolation=cv2.INTER_AREA) for x in sys.argv[3:]];cv2.imwrite(sys.argv[2],np.hstack(fs)[:,:,::-1])
    elif sys.argv[1]=='a': sound()
    else:
        p=subprocess.Popen(f'ffmpeg -y -v error -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r 30 -i - -f f32le -ar 48000 -ac 1 -i au/st2.raw -af loudnorm=I=-14.5:TP=-1.5 -ac 2 -ar 48000 -c:v libx264 -crf 17 -pix_fmt yuv420p -c:a aac -b:a 256k -t {DUR} -movflags +faststart out/story2.mp4',shell=True,stdin=subprocess.PIPE)
        for i in range(int(DUR*30)): p.stdin.write(frame(i/30).tobytes())
        p.stdin.close();p.wait()
