import numpy as np, math, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import gl

W,H=1080,1920; FPS=30; K=1/1.07; DUR=51.2
GF='/usr/share/fonts/truetype/google-fonts/'
def F(n,s): return ImageFont.truetype(GF+n,s)
MONO='/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf'
def M(s): return ImageFont.truetype(MONO,s)
CY=(80,220,255); YE=(255,214,64); AM=(255,170,60); RD=(255,80,80); GR=(90,240,150); WH=(255,255,255)

WORDS=open('/home/claude/sc24/vo.txt').read().split()
ST=[0,.32,.56,1.04,1.36,1.72,1.84,2,2.88,3.12,3.32,3.52,
4.32,4.8,5.2,5.44,5.76,6,6.56,7.04,
8.08,8.56,8.72,9.2,9.52,9.84,10.28,10.4,10.56,
11.6,12.08,12.64,13.12,
14.04,14.16,14.48,14.84,15.12,15.48,15.68,16.08,16.32,
17.2,17.52,17.76,18.24,18.64,19,19.2,19.68,
20.72,20.88,21.28,22.08,22.4,22.64,23.08,23.28,23.84,24,24.32,
24.96,25.28,25.6,26,26.24,26.48,26.72,27.6,27.76,28.24,28.8,29.12,
30,30.24,30.52,30.64,30.96,31.68,32.6,32.8,33.04,33.32,33.44,
34.32,34.56,35.04,35.44,36,36.24,36.72,37,
37.72,37.96,38.4,38.64,39.4,39.52,39.68,39.92,40.24,40.64,41.32,41.6,41.76,42.64,
43.6,44.24,44.4,45.12,45.36,45.64,45.84,46.4,46.56,46.72,
47.44,47.68,47.84,48.44,49.12,49.48,49.88,50.16,50.48,50.72,
51.68,52.16,52.32,52.56,52.72,53.04,53.24,53.6]
assert len(ST)==len(WORDS),(len(ST),len(WORDS))
ST=[s*K for s in ST]
# line boundaries (index of first word of each line)
LINES=[]; i=0
for ln in open('/home/claude/sc24/vo.txt').read().strip().split('\n'):
    n=len(ln.split()); LINES.append((i,i+n)); i+=n

yy,xx=np.mgrid[0:H,0:W]; VIG=(1-0.42*(((xx-W/2)/(W*0.75))**2+((yy-H/2)/(H*0.7))**2)).clip(0.45,1).astype(np.float32)
def cl(x,a=0,b=1): return max(a,min(b,x))
def ease(x): x=cl(x); return x*x*(3-2*x)
def eo(x): x=cl(x); return 1-(1-x)**3
def seg(t,a,b): return cl((t-a)/(b-a))
def lerp(a,b,x): return a+(b-a)*x

OP=np.array([0.115,-0.065]); OV=np.array([-0.030,0.018])
def w2s(s,zoom,pan): return (540+(s[0]-pan[0])*zoom*H, 960-(s[1]-pan[1])*zoom*H)

class Ov:
    def __init__(s):
        s.im=Image.new('RGBA',(W,H),(0,0,0,0)); s.d=ImageDraw.Draw(s.im)
        s.g=Image.new('RGBA',(W,H),(0,0,0,0)); s.gd=ImageDraw.Draw(s.g)
    def text(s,xy,txt,font,fill=WH,anchor='mm',a=1.,shadow=True,glow=False):
        if a<=0: return
        f=tuple(fill)+(int(255*a),)
        if shadow:
            s.d.text((xy[0]+3,xy[1]+4),txt,font=font,fill=(0,0,0,int(170*a)),anchor=anchor)
        s.d.text(xy,txt,font=font,fill=f,anchor=anchor)
        if glow: s.gd.text(xy,txt,font=font,fill=f,anchor=anchor)
    def pill(s,xy,txt,font,fg=WH,bg=(10,20,30),edge=CY,a=1.,anchor='mm'):
        if a<=0: return
        l,t,r,b=s.d.textbbox(xy,txt,font=font,anchor=anchor); p=18
        lay=Image.new('RGBA',(W,H),(0,0,0,0)); ld=ImageDraw.Draw(lay)
        ld.rounded_rectangle((l-p,t-p*0.7,r+p,b+p*0.7),radius=(b-t)//2+p,fill=tuple(bg)+(int(200*a),),outline=tuple(edge)+(int(255*a),),width=3)
        s.im.alpha_composite(lay); s.d=ImageDraw.Draw(s.im)
        s.gd.rounded_rectangle((l-p,t-p*0.7,r+p,b+p*0.7),radius=(b-t)//2+p,outline=tuple(edge)+(int(160*a),),width=4)
        s.d.text(xy,txt,font=font,fill=tuple(fg)+(int(255*a),),anchor=anchor)
    def ring(s,c,r,col=CY,a=1.,w=4,dash=False):
        if a<=0: return
        box=(c[0]-r,c[1]-r,c[0]+r,c[1]+r); f=tuple(col)+(int(255*a),)
        if dash:
            for k in range(0,360,20): s.d.arc(box,k,k+11,fill=f,width=w); s.gd.arc(box,k,k+11,fill=f,width=w+2)
        else: s.d.ellipse(box,outline=f,width=w); s.gd.ellipse(box,outline=f,width=w+4)
    def line(s,p,col,a=1.,w=3,glow=True):
        if a<=0: return
        f=tuple(col)+(int(255*a),); s.d.line(p,fill=f,width=w)
        if glow: s.gd.line(p,fill=f,width=w+4)
    def done(s):
        g=s.g.filter(ImageFilter.GaussianBlur(9))
        out=Image.new('RGBA',(W,H),(0,0,0,0)); out.alpha_composite(g); out.alpha_composite(g); out.alpha_composite(s.im)
        return out

fBIG=F('Poppins-Bold.ttf',104); fMID=F('Poppins-Bold.ttf',64); fCAP=F('Poppins-SemiBold.ttf',56) if False else F('Poppins-Bold.ttf',54)
fSM=F('Poppins-Medium.ttf',38); fTAG=F('Poppins-Bold.ttf',30); fM=M(46); fMS=M(34); fMB=M(80); fXS=F('Poppins-Medium.ttf',26); fDJ=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',30)

def captions(o,t,a=1.):
    if t<4.0 or a<=0: return
    li=None
    for k,(i0,i1) in enumerate(LINES):
        if ST[i0]-0.05<=t: li=k
    i0,i1=LINES[li]
    end=ST[LINES[li+1][0]] if li+1<len(LINES) else DUR
    if t>end-0.02: return
    # chunk into groups of <=4 words
    idx=list(range(i0,i1)); nc=max(1,math.ceil(len(idx)/4)); sz=math.ceil(len(idx)/nc); chunks=[idx[j:j+sz] for j in range(0,len(idx),sz)]
    cur=max([w for w in idx if ST[w]<=t+0.02] or [i0])
    ch=[c for c in chunks if cur in c][0]
    words=[WORDS[w].upper() for w in ch]
    sp=18; widths=[o.d.textlength(w,font=fCAP) for w in words]; tot=sum(widths)+sp*(len(words)-1)
    x=540-tot/2; y=300
    for w,wd,wi in zip(words,widths,ch):
        if wi==cur:
            lay=Image.new('RGBA',(W,H),(0,0,0,0)); ImageDraw.Draw(lay).rounded_rectangle((x-10,y-38,x+wd+10,y+40),radius=14,fill=(20,120,200,int(230*a)))
            o.im.alpha_composite(lay); o.d=ImageDraw.Draw(o.im)
        col=WH if ST[wi]<=t+0.02 else (200,210,220)
        o.text((x,y),w,fCAP,fill=col,anchor='lm',a=a*(1. if ST[wi]<=t+0.02 else 0.55))
        x+=wd+sp

def frame(t):
    o=Ov(); u=dict(T=t)
    T_=lambda i: ST[LINES[i][0]]
    tB,tC,tD,tE,tF,tG,tH,tI,tJ=T_(1),T_(2),T_(4),T_(5),T_(6),T_(7),T_(8),T_(9),T_(10)
    tL,tM,tN=T_(11),T_(12),T_(13)
    tK=38.6
    zoom,pan=1.0,np.array([0.,0.])
    # ---------- scenes ----------
    if t<tB:          # A hook
        zoom=lerp(1.0,1.10,ease(t/tB)); pan=np.array([0.,0.])
        u.update(MODE=0,ZOOM=zoom,PAN=tuple(pan),NST=1)
        a=1.
        o.text((540,600),'1 NEW WORLD',fBIG,a=a); o.text((540,720),'IS ',fBIG,anchor='rm',a=a) if False else None
        o.text((540,720),'IS HIDING HERE',fBIG,fill=WH,a=a)
        # yellow keyword overdraw
        wIS=o.d.textlength('IS ',font=fBIG); wAll=o.d.textlength('IS HIDING HERE',font=fBIG)
        o.d.text((540-wAll/2+wIS,720),'HIDING',font=fBIG,fill=YE,anchor='lm')
        o.text((540,860),'can you find it?',fSM,fill=(210,230,255),a=ease(seg(t,2.6,3.1)))
        # wandering search reticle (not on the object)
        ang=t*1.3; c=(540+300*math.cos(ang)-60, 1250+170*math.sin(ang*1.7))
        o.ring(c,58,col=CY,a=0.85,w=3); o.line([(c[0]-80,c[1]),(c[0]-64,c[1])],CY,0.8,3); o.line([(c[0]+64,c[1]),(c[0]+80,c[1])],CY,0.8,3)
    elif t<tC:        # B deck of years
        x=seg(t,tB,tC)
        if x<0.12:
            u.update(MODE=0,ZOOM=1.1+x*2,NST=1,FLASH=ease(x/0.12)*0.25)
        else:
            u.update(MODE=1,DECKZ=lerp(1.25,3.1,eo((x-0.12)/0.88)),DECKN=1+13*ease((x-0.12)/0.7),FLASH=max(0,0.25-(x-0.12)*2))
        yr=2019+int(7*ease(seg(t,tB+0.4,tC-0.4)))
        o.text((540,1520),str(yr),fMB,fill=WH,glow=True)
        o.text((540,1610),'NASA TESS · public photos',fXS,fill=(170,200,230))
        o.pill((540,1700),'NOBODY SPOTTED IT',fTAG,fg=AM,edge=AM,a=ease(seg(t,tB+0.8,tB+1.2)))
    elif t<tD:        # C the prompt
        x=seg(t,tC,tD)
        u.update(MODE=1,DECKZ=lerp(3.1,3.5,x),DECKN=14,DIM=0.55*ease(x*4))
        a=ease(seg(t,tC+0.1,tC+0.5))
        lay=Image.new('RGBA',(W,H),(0,0,0,0)); ld=ImageDraw.Draw(lay)
        ld.rounded_rectangle((80,760,1000,1120),radius=28,fill=(8,14,24,int(225*a)),outline=CY+(int(255*a),),width=3)
        o.im.alpha_composite(lay); o.d=ImageDraw.Draw(o.im); o.gd.rounded_rectangle((80,760,1000,1120),radius=28,outline=CY+(int(120*a),),width=6)
        for k,cc in enumerate([(255,95,86),(255,189,46),(39,201,63)]): o.d.ellipse((115+k*42,792,139+k*42,816),fill=cc+(int(255*a),))
        o.text((300,804),'ai-agent · telescope archive',fXS,fill=(150,180,210),anchor='lm',a=a,shadow=False)
        o.text((120,900),'student@toronto:~$',fMS,fill=GR,anchor='lm',a=a,shadow=False)
        full='> Please find Planet 9.'
        p0=ST[LINES[3][0]]; p1=p0+1.5
        n=int(len(full)*cl((t-p0)/(p1-p0))) if t>=p0 else 1
        cur='_' if (int(t*2.5)%2==0) else ' '
        o.text((120,990),full[:n]+cur,fM,fill=WH,anchor='lm',a=a,shadow=False,glow=t>=p1)
        o.pill((540,640),'PhD STUDENT  →  AI',fDJ,fg=CY,a=ease(seg(t,tC+0.3,tC+0.7)))
    elif t<tE:        # D too faint
        x=ease(seg(t,tD,tD+1.4)); zoom=lerp(1.0,1.7,x); pan=OP*0.75*x
        u.update(MODE=0,ZOOM=zoom,PAN=tuple(pan),NST=1,FLASH=max(0,0.3-(t-tD)*1.2))
        c=w2s(OP,zoom,pan); a=ease(seg(t,tD+1.2,tD+1.6))
        o.ring(c,70,col=AM,a=a,w=4,dash=True); o.text((c[0],c[1]-120),'?',fMID,fill=AM,a=a,glow=True)
        o.pill((540,1560),'TOO FAINT FOR ONE PHOTO',fTAG,fg=AM,edge=AM,a=ease(seg(t,tD+1.8,tD+2.2)))
    elif t<tF:        # E stacking (no shift yet)
        x=seg(t,tE,tF); zoom=1.7; pan=OP*0.75
        N=10**(3.04*ease(x))
        u.update(MODE=0,ZOOM=zoom,PAN=tuple(pan),NST=N,SHIFT=0)
        # flying card outlines
        for k in range(6):
            ph=(x*5+k/6.)%1.0; s=lerp(0.12,1.0,eo(ph)); al=(1-ph)*0.9*(1 if x<0.97 else 0)
            hw,hh=500*s,900*s; o.line([(540-hw,960-hh),(540+hw,960-hh),(540+hw,960+hh),(540-hw,960+hh),(540-hw,960-hh)],CY,al*0.7,3)
        o.text((540,1520),f'{int(N):,}',fMB,fill=WH,glow=True)
        o.text((540,1610),'PHOTOS STACKED',fTAG,fill=CY)
    elif t<tG:        # F shift to follow
        x=ease(seg(t,tF+0.3,tG-0.6)); zoom=1.7; pan=OP*0.75
        u.update(MODE=0,ZOOM=zoom,PAN=tuple(pan),NST=1100,SHIFT=x)
        c=w2s(OP,zoom,pan)
        # nudge arrow along motion
        d=np.array([OV[0],-OV[1]])/np.linalg.norm(OV)
        a=ease(seg(t,tF+0.2,tF+0.6))*(1-ease(seg(t,tG-0.5,tG)))
        p0=(c[0]-d[0]*260,c[1]-d[1]*260); p1=(c[0]+d[0]*40,c[1]+d[1]*40)
        o.line([(p1[0],p1[1]),(p0[0],p0[1])],YE,a,5)
        o.text((540,1520),'1,100',fMB,fill=WH,glow=True); o.text((540,1610),'PHOTOS STACKED',fTAG,fill=CY)
        o.pill((540,1720),'EACH PHOTO NUDGED TO FOLLOW',fTAG,fg=YE,edge=YE,a=a)
    elif t<tH:        # G light piles up, fuzz fades
        x=seg(t,tG,tH); zoom=lerp(1.7,1.9,ease(x)); pan=OP*lerp(0.75,0.9,ease(x))
        boost=1+1.3*ease(seg(t,tG+0.4,tG+1.4))
        u.update(MODE=0,ZOOM=zoom,PAN=tuple(pan),NST=lerp(1100,1500,x),SHIFT=1,OBJ=boost)
        c=w2s(OP,zoom,pan); o.ring(c,62,col=CY,a=ease(seg(t,tG+0.5,tG+1.0)),w=4)
        # clarity meter
        v=1+30.6*eo(seg(t,tG+0.3,tH-0.8)); a=ease(seg(t,tG,tG+0.4))
        lay=Image.new('RGBA',(W,H),(0,0,0,0)); ld=ImageDraw.Draw(lay)
        ld.rounded_rectangle((90,1380,990,1780),radius=26,fill=(6,12,22,int(200*a)),outline=CY+(int(200*a),),width=2)
        o.im.alpha_composite(lay); o.d=ImageDraw.Draw(o.im)
        o.text((140,1440),'CLEARER',fTAG,fill=(170,200,230),anchor='lm',a=a,shadow=False)
        o.text((140,1530),f'×{v:.0f}',fMB,fill=GR,anchor='lm',a=a,glow=True)
        o.text((560,1450),'light  ×N',fMS,fill=WH,anchor='lm',a=a,shadow=False)
        o.text((560,1520),'fuzz   ×√N',fMS,fill=(190,200,210),anchor='lm',a=a*ease(seg(t,ST[LINES[7][0]+7]-0.2,ST[LINES[7][0]+7]+0.3)),shadow=False)
        o.text((560,1600),'→ ×√1,000 ≈ 31',fMS,fill=GR,anchor='lm',a=a*ease(seg(t,tH-1.6,tH-1.1)),shadow=False)
        bw=int(800*cl(v/31)); o.d.rounded_rectangle((140,1690,140+max(bw,8),1716),radius=12,fill=GR+(int(255*a),)); o.gd.rounded_rectangle((140,1690,140+max(bw,8),1716),radius=12,fill=GR+(int(150*a),))
        o.text((940,1748),'ideal case',fXS,fill=(140,160,180),anchor='rm',a=a,shadow=False)
    elif t<tI:        # H 25,000 routes
        x=seg(t,tH,tI); zoom=lerp(1.9,1.15,ease(seg(t,tH,tH+1.0))); pan=OP*lerp(0.9,0.4,ease(seg(t,tH,tH+1.0)))
        u.update(MODE=0,ZOOM=zoom,PAN=tuple(pan),NST=1)
        c=w2s(OP,zoom,pan); n=int(25000*eo(seg(t,tH+0.6,tI-0.3)))
        rng=np.random.default_rng(7); nl=int(420*cl(n/25000))
        ang=np.sort(rng.uniform(0,2*math.pi,420)); ln=rng.uniform(120,560,420); br=rng.uniform(0.15,0.6,420)
        for k in range(nl):
            o.line([c,(c[0]+math.cos(ang[k])*ln[k],c[1]+math.sin(ang[k])*ln[k])],CY,br[k],2 if br[k]>0.45 else 1,glow=k%2==0)
        o.text((540,1520),f'{n:,}',fMB,fill=WH,glow=True); o.text((540,1610),'UP TO 25,000 ROUTES · EACH PATCH',fTAG,fill=CY)
    elif t<tJ:        # I one route lights up
        x=seg(t,tI,tJ); zoom=1.15; pan=OP*0.4
        lit=ST[LINES[9][0]+6]   # 'lit'
        u.update(MODE=0,ZOOM=zoom,PAN=tuple(pan),NST=1 if t<lit else 1500,SHIFT=0 if t<lit else 1,OBJ=2.3,FLASH=0.35*max(0,1-abs(t-lit)*4))
        c=w2s(OP,zoom,pan)
        rng=np.random.default_rng(7); ang=np.sort(rng.uniform(0,2*math.pi,420)); ln=rng.uniform(120,560,420); br=rng.uniform(0.15,0.6,420)
        fa=(1-ease(seg(t,tI,lit)))
        for k in range(420): o.line([c,(c[0]+math.cos(ang[k])*ln[k],c[1]+math.sin(ang[k])*ln[k])],CY,fa*br[k],1,glow=False)
        d=np.array([OV[0],-OV[1]])/np.linalg.norm(OV)
        o.line([c,(c[0]+d[0]*280,c[1]+d[1]*280)],YE,ease(seg(t,lit-1.0,lit-0.4)),5)
        o.ring(c,64,col=CY,a=ease(seg(t,lit,lit+0.3)),w=5)
        o.pill((c[0]-60,c[1]+140),'FOUND',fMID,fg=GR,edge=GR,a=ease(seg(t,lit+0.1,lit+0.4)))
        hrs=4.0*ease(seg(t,tI,lit-0.3)); txt='< 5 h' if t>=lit-0.3 else f'{int(hrs)} h'; o.text((540,1520),txt,fMB,fill=WH,glow=True); o.text((540,1610),'SEARCH TIME',fTAG,fill=CY)
    elif t<tK:        # J the icy world
        x=seg(t,tJ,tK)
        u.update(MODE=2,PR=lerp(0.02,0.25,eo(x*1.3)),ROT=t*0.25,FLASH=0.6*max(0,1-(t-tJ)*3))
        a=ease(seg(t,tJ+0.2,tJ+0.5))*(1-ease(seg(t,tJ+1.9,tJ+2.2)))
        o.text((540,440),'PLANET 9',fBIG,fill=WH,a=a)
        if t>tJ+0.7: o.line([(250,455),(830,425)],RD,a,10)
        o.pill((540,1640),'A NEW ICY WORLD',fMID,fg=WH,edge=CY,a=ease(seg(t,tJ+2.1,tJ+2.5)))
        o.text((540,1745),'TESS TNO-2 · candidate',fXS,fill=(170,200,230),a=ease(seg(t,tJ+2.3,tJ+2.7)))
    elif t<tL:        # K size compare
        x=seg(t,tK,tL)
        u.update(MODE=3,PR=0.022,ROT=t*0.25,FLASH=0.3*max(0,1-(t-tK)*4))
        cx=lambda X,Y:(540+X*H,960-Y*H)
        def lab(X,Y,r,name,km,col,dl):
            a=ease(seg(t,tK+dl,tK+dl+0.3)); p=cx(X,Y)
            o.text((p[0],p[1]+r*H+50),name,fTAG,fill=col,a=a); o.text((p[0],p[1]+r*H+88),km,fXS,fill=(200,215,230),a=a)
        lab(-0.15,0.10,0.022*4.34,'MOON','3,474 km',WH,0.0); lab(0.05,0.10,0.022*2.97,'PLUTO','2,377 km',WH,0.25)
        lab(0.195,0.10,0.022*1.35,'NEW WORLD','~800 km',CY,0.5)
        o.text((540,1720),'EARTH · 12,742 km',fTAG,fill=(190,215,255),a=ease(seg(t,tK+0.7,tK+1.0)))
    elif t<tN:        # L/M orbits + still open
        x=seg(t,tL,tN)
        u.update(MODE=4)
        sc=lerp(15.0,9.0,ease(seg(t,tL,tL+2.5)))   # px per AU
        cxy=(540,1000); tilt=0.42
        def ell(a,e,rot,col,al,w,dash=False):
            pts=[]
            for k in range(181):
                th=k/180*2*math.pi; r=a*(1-e*e)/(1+e*math.cos(th))
                X=r*math.cos(th+rot); Y=r*math.sin(th+rot)
                pts.append((cxy[0]+X*sc,cxy[1]+Y*sc*tilt))
            if dash:
                for k in range(0,180,4): o.line(pts[k:k+3],col,al,w)
            else: o.line(pts,col,al,w)
            return pts
        a0=ease(seg(t,tL,tL+0.6))
        o.d.ellipse((cxy[0]-18,cxy[1]-18,cxy[0]+18,cxy[1]+18),fill=(255,220,150,255)); o.gd.ellipse((cxy[0]-40,cxy[1]-40,cxy[0]+40,cxy[1]+40),fill=(255,190,90,200))
        ell(30.07,0.009,0,(120,160,255),a0*0.8,2); ell(39.5,0.25,1.97,(220,200,180),a0*0.8,2)
        p=ell(52.0,0.52,4.2,CY,a0,3,dash=True)   # illustrative: aphelion ~79 AU = ~2x Pluto's mean distance
        i=int((t*1.2)%181); q=p[min(i,180)]
        q=p[20]
        o.d.ellipse((q[0]-9,q[1]-9,q[0]+9,q[1]+9),fill=CY+(255,)); o.gd.ellipse((q[0]-18,q[1]-18,q[0]+18,q[1]+18),fill=CY+(220,))
        pn=(cxy[0]+30.07*sc*math.cos(2.4),cxy[1]+30.07*sc*math.sin(2.4)*tilt); o.d.ellipse((pn[0]-7,pn[1]-7,pn[0]+7,pn[1]+7),fill=(120,160,255,255))
        pl=(cxy[0]+39.5*0.75*sc*math.cos(1.97+3.3),cxy[1]+39.5*0.75*sc*math.sin(1.97+3.3)*tilt); o.text((cxy[0]-310,cxy[1]-150),'Pluto',fSM,fill=(220,200,180),a=a0)
        o.text((pn[0]-20,pn[1]+30),'Neptune',fSM,fill=(150,180,255),a=a0)
        o.text((cxy[0]+40,cxy[1]-30),'Sun',fSM,fill=(255,220,160),a=a0,anchor='lm')
        o.text((540,1480),'orbit shape: illustration',fXS,fill=(140,160,180),a=a0*0.9)
        if t<tM:
            a1=ease(seg(t,tL+0.3,tL+0.7)); a2=ease(seg(t,tL+1.4,tL+1.8))
            o.pill((300,620),'✓  STUDENT + AI',fDJ,fg=GR,edge=GR,a=a1); o.pill((780,620),'✓  MIT TEAM',fDJ,fg=GR,edge=GR,a=a2)
            o.line([(300,660),q],GR,a1*0.7,2); o.line([(780,660),q],GR,a2*0.7,2)
            o.text((540,1620),'FOUND TWICE, SEPARATELY',fMID,fill=WH,a=ease(seg(t,tL+2.0,tL+2.4)))
        else:
            a1=ease(seg(t,tM,tM+0.4))
            lay=Image.new('RGBA',(W,H),(0,0,0,0)); ld=ImageDraw.Draw(lay)
            ld.rounded_rectangle((110,540,970,820),radius=28,fill=(25,14,4,int(215*a1)),outline=AM+(int(255*a1),),width=3)
            o.im.alpha_composite(lay); o.d=ImageDraw.Draw(o.im)
            o.text((540,610),'STILL OPEN',fMID,fill=AM,a=a1,glow=True)
            o.text((540,700),'a candidate · not confirmed yet',fSM,fill=WH,a=a1)
            a2=ease(seg(t,ST[LINES[12][0]+4]-0.1,ST[LINES[12][0]+4]+0.3))
            gp=(905,1330); o.ring(gp,46,col=(200,200,220),a=a2*0.8,w=3,dash=True); o.text(gp,'?',fMID,fill=(220,220,235),a=a2)
            o.text((540,1640),'PLANET 9: STILL MISSING',fMID,fill=WH,a=a2)
    else:             # N back to the photo -> loop
        x=seg(t,tN,DUR)
        zoom=lerp(1.25,1.0,eo(x)); u.update(MODE=0,ZOOM=zoom,NST=1,FLASH=0.5*max(0,1-(t-tN)*3))
        a=ease(seg(t,tN+0.5,tN+0.9))*(1-ease(seg(t,DUR-0.55,DUR-0.25)))
        o.text((540,660),'WHAT ELSE',fBIG,a=a); o.text((540,780),'IS HIDING?',fBIG,fill=YE,a=a)
        b=ease(seg(t,DUR-0.45,DUR-0.1))
        if b>0:
            o.text((540,600),'1 NEW WORLD',fBIG,a=b)
            o.text((540,720),'IS HIDING HERE',fBIG,a=b)
            wIS=o.d.textlength('IS ',font=fBIG); wAll=o.d.textlength('IS HIDING HERE',font=fBIG)
            o.d.text((540-wAll/2+wIS,720),'HIDING',font=fBIG,fill=YE+(int(255*b),),anchor='lm')
    # common
    capa=1.0
    if tC<=t<tD: capa=0.0 if t>=ST[LINES[3][0]]-0.05 else 1.0   # prompt typed in terminal, no duplicate caption
    if t>=tN: capa=0.0
    captions(o,t,capa)
    o.text((1040,90),'SOURCE CODE #24',fTAG,fill=(200,220,240),anchor='rm',shadow=False)
    o.text((40,1880),'illustration · simulated telescope frame' if u.get('MODE',0) in (0,1) else 'illustration',fXS,fill=(120,135,150),anchor='lm',shadow=False)
    base=gl.render(u)
    a=np.asarray(base).astype(np.float32)
    hi=np.clip(a-150,0,None)*1.6
    bl=np.asarray(Image.fromarray(hi.clip(0,255).astype(np.uint8)).resize((270,480),Image.BILINEAR).filter(ImageFilter.GaussianBlur(6)).resize((W,H),Image.BILINEAR)).astype(np.float32)
    a=a+bl*0.55
    a=a*VIG[...,None]
    base=Image.fromarray(a.clip(0,255).astype(np.uint8)).convert('RGBA')
    base.alpha_composite(o.done())
    return base.convert('RGB')

if __name__=='__main__':
    mode=sys.argv[1]
    if mode=='sheet':
        ts=[float(x) for x in sys.argv[2].split(',')]
        ims=[frame(t) for t in ts]
        cols=len(ims); sh=Image.new('RGB',(cols*360,640))
        for i,im in enumerate(ims): sh.paste(im.resize((360,640),Image.LANCZOS),(i*360,0))
        sh.save(sys.argv[3])
    elif mode=='still':
        frame(float(sys.argv[2])).save(sys.argv[3])
    elif mode=='video':
        a,b=float(sys.argv[2]),float(sys.argv[3]); out=sys.argv[4]
        p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','veryfast','-crf','14','-pix_fmt','yuv420p',out],stdin=subprocess.PIPE)
        n0,n1=int(round(a*FPS)),int(round(b*FPS))
        for n in range(n0,n1): p.stdin.write(frame(n/FPS).tobytes())
        p.stdin.close(); p.wait()
