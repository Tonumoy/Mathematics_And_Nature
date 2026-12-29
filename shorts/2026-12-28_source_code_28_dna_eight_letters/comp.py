"""Join the path-traced frames, fill the gaps, add the words. python3 comp.py still t1,t2 out.jpg [scale] | video a b out.mp4"""
import sys,os,math,subprocess,functools,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
from cap import CAP,DUR
W,H,FPS=1080,1920,30; N=int(DUR*FPS)
CUT=[0,110,326,453,570,664,749,785,1082,1136,1228,1308]; SOFT={110,326,453,570,664,785,1082,1136,1228}
cl=lambda v:max(0.,min(1.,v)); S=lambda t,a,b:(lambda u:u*u*(3-2*u))(cl((t-a)/(b-a))); S5=lambda t,a,b:(lambda u:u**3*(u*(6*u-15)+10))(cl((t-a)/(b-a)))
@functools.lru_cache(12)
def raw(i): return cv2.cvtColor(cv2.imread(f'fr/{i:04d}.png'),cv2.COLOR_BGR2RGB)
have=lambda:sorted(int(f[:4]) for f in os.listdir('fr') if f[:4].isdigit())
KEY=have(); DIS=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); gy,gx=np.mgrid[0:1080,0:608].astype('f4')
@functools.lru_cache(4)
def flow(a,b):
    A,B=[cv2.cvtColor(raw(k),cv2.COLOR_RGB2GRAY) for k in(a,b)]; return DIS.calc(A,B,None),DIS.calc(B,A,None)
def base(i):
    lo=max(c for c in CUT if c<=i); hi=min(c for c in CUT if c>i); K=[k for k in KEY if lo<=k<hi]
    if i in K: return raw(i).astype('f4')
    p=[k for k in K if k<i]; q=[k for k in K if k>i]
    if not p or not q: return raw((p or q)[-1 if p else 0]).astype('f4')
    a,b=p[-1],q[0]; u=(i-a)/(b-a); f,g=flow(a,b); w=lambda im,F,s:cv2.remap(im,gx-F[...,0]*s,gy-F[...,1]*s,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).astype('f4')
    A,B=w(raw(a),f,u),w(raw(b),g,1-u); return A*(1-u)+B*u
yy,xx=np.mgrid[0:H,0:W].astype('f4'); VIG=(1-.20*np.clip(np.hypot((xx-540)/760,(yy-960)/1250),0,1.2)**3)[...,None]
def pic(i):
    x=base(i)
    c=max(c for c in CUT if c<=i)
    if c in SOFT and i-c<6: u=(i-c+1)/7; x=base(c-1)*(1-u)+x*u
    x=cv2.resize(np.clip(x,0,255),(W,H),interpolation=cv2.INTER_LANCZOS4); x=x+.55*(x-cv2.GaussianBlur(x,(0,0),1.6)); b=cv2.resize(cv2.GaussianBlur(np.clip(cv2.resize(x,(270,480),interpolation=cv2.INTER_AREA)-165,0,90),(0,0),9),(W,H)); x=(x+.40*b)*VIG
    g=np.random.default_rng(i).normal(0,1,(H//2,W//2)).astype('f4'); return np.clip(x+2.2*cv2.resize(g,(W,H))[...,None],0,255)
G='/usr/share/fonts/truetype/google-fonts/'; SB=G+'Poppins-SemiBold.ttf'; MD=G+'Poppins-Medium.ttf'; BD=G+'Poppins-Bold.ttf'; _f={}
if not os.path.exists(SB): SB=MD=BD
if not os.path.exists(MD): MD=SB
def F(p,s): return _f.setdefault((p,s),ImageFont.truetype(p,s))
WH=(255,255,255); AM=(255,200,90); RE=(255,104,92); CY=(130,226,240)
def line(d,x,y,P,s,a=1.,f=None,an='c'):
    f=F(f or SB,s); w=sum(d.textlength(q,font=f) for q,_ in P); x=x-w/2 if an=='c' else x
    for q,c in P: d.text((x,y),q,font=f,fill=c+(int(255*a),),anchor='ls'); x+=d.textlength(q,font=f)
def zy(t,h):                                   # screen height of base pair h in the Words shot
    Hh=-1.5-4*S(t,6.7,9.7); D=112.4; z=-(h-9)*3.2756-Hh; F_=1920*60/36; p=math.atan2(9,112); return 960-F_*math.tan(math.atan2(z-9,D)+p)
SETS=[(4.15,6.80,['SEE','THE','FAT','CAT','ATE','THE']),(6.98,9.10,['SEE','XTH','EFA','TCA','TAT','ETH']),(9.56,10.95,['SEE','XXX','THE','FAT','CAT','ATE'])]
def words(d,t):
    for j,(a,b,Q) in enumerate(SETS):
        v=S(t,a,a+.18)*(1-S(t,b-.12,b))
        if v<=0: continue
        for k,w in enumerate(Q):
            y=zy(t,3*k+1); e=v*S(t,4.42+k*.26-.12,4.42+k*.26+.1) if j==0 else v
            e*=cl((y-330)/60)*cl((1460-y)/50)
            if e<=0: continue
            q=int(255*e); x=700; r=105; bad=j==1 and k>0; c=RE if bad else (CY if k%2 else WH); d.line([(x-22,y-r),(x,y-r),(x,y+r),(x-22,y+r)],fill=c+(int(q*.8),),width=5); d.line([(x,y),(x+26,y)],fill=c+(int(q*.8),),width=5)
            z=x+48
            for ch in w: cc=AM if ch=='X' else c; d.text((z,y),ch,font=F(SB,112),fill=cc+(q,),anchor='lm'); z+=d.textlength(ch,font=F(SB,112))+6
HD=[(-1,3.45,[[('8 STRANGE LETTERS',WH)],[('inside a virus',RE)]],(94,80),250),(4.05,6.5,[[('3 LETTERS',CY),(' = 1 WORD',WH)]],(84,),245),(6.75,8.8,[[('+1 LETTER: ',WH),('BROKEN',RE)]],(84,),245),(9.45,10.8,[[('+3: ',WH),('IT READS AGAIN',CY)]],(84,),245),
(11.1,14.0,[[('Cambridge, 1961',WH)]],(96,),245),(14.0,15.0,[[('CLEAR SPOT = VIRUS WORKS',AM)]],(66,),240),(15.35,18.75,[[('“You and I are the only people',WH)],[('in the world who know …”',WH)],[('Francis Crick',AM)]],(62,62,50),225),(19.15,21.8,[[('65 YEARS, ',WH),('ONE RULE: 3',CY)]],(76,),222),
(22.4,25.0,[[('UP TO 64,000',CY)],[('letters at a time',WH)]],(100,78),250),(26.35,27.25,[[('3 · 3 · 3 …',CY)]],(104,),260),(27.35,29.4,[[('THEN ',WH),('8',RE)]],(124,),275),(29.75,32.35,[[('A PART WITH ',WH),('2 ARMS',AM)]],(82,),245),(34.6,35.95,[[('8 LETTERS = ',WH),('1 WORD?',AM)]],(82,),245),
(36.12,37.7,[[('STILL A ',WH),('GUESS',AM)],[('no lab test yet',WH)]],(104,76),255),(38.1,40.8,[[('LIFE READS',WH)],[('IN THREES',CY)]],(104,104),255),(41.05,99,[[('THIS VIRUS',WH)],[('MAY USE AN ',WH),('EIGHT',RE)]],(92,92),250)]
def hud(im,t):
    l=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(l); ty=sum(((S(t,a,a+.22) if a>=0 else 1)*(1-S(t,b-.2,b) if b<90 else 1)) for a,b,*_ in HD); Y=yy[...,:1]; m=1-(.58+.24*(19.0<=t<21.95))*np.exp(-((Y-1500)/150)**4)-.50*min(1,ty)*np.exp(-((Y-280)/210)**4); im=im*m[...,None]
    d.text((1022,128),'SOURCE CODE #28',font=F(SB,36),fill=WH+(200,),anchor='rs')
    for a,b,L,s,y in HD:
        v=(S(t,a,a+.22) if a>=0 else 1.)*(1-S(t,b-.2,b) if b<90 else 1.)
        if v>0:
            for i,p in enumerate(L): line(d,540,y+(1-v)*14,p,s[i],v); y+=int((s[i+1] if i+1<len(s) else 0)*1.18)
    if 4<t<10.95: words(d,t)
    v=S(t,30.3,30.6)*(1-S(t,33.8,34.1))
    if v>0: line(d,540,302,[('real RNA from a ribosome (stand-in, not to scale)',WH)],36,v*.85,MD)
    for c in CAP:
        if c['a']<=t<c['b']:
            y=1545-74*(len(c['L'])>1)
            for i,Ln in enumerate(c['L']): line(d,540,y+i*74,[(w+(' ' if k<len(Ln)-1 else ''),AM if a<=t<b else WH) for k,(w,a,b) in enumerate(Ln)],58)
            break
    A=np.asarray(l).astype('f4'); a=A[...,3:]/255; s=np.clip(cv2.GaussianBlur(a[...,0],(0,0),14)*1.7,0,1)[...,None]*.55; o=im*(1-s); return (o*(1-a)+A[...,:3]*a).clip(0,255).astype('u1')
frame=lambda i:hud(pic(i),i/FPS)
if __name__=='__main__':
    if sys.argv[1]=='still':
        sc=float(sys.argv[4]) if len(sys.argv)>4 else .4; o=[cv2.resize(frame(int(round(float(t)*30))),None,fx=sc,fy=sc,interpolation=cv2.INTER_AREA) for t in sys.argv[2].split(',')]; cv2.imwrite(sys.argv[3],cv2.cvtColor(np.hstack(o),cv2.COLOR_RGB2BGR),[1,92])
    else:
        p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-crf','14','-preset','veryfast','-pix_fmt','yuv420p',sys.argv[4]],stdin=subprocess.PIPE)
        for i in range(int(sys.argv[2]),int(sys.argv[3])): p.stdin.write(frame(i).tobytes())
        p.stdin.close(); sys.exit(p.wait())
