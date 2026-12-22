import json, math, numpy as np, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
W,H=1080,1920; FPS=30
TM=json.load(open('vo/timing.json')); S=TM['starts']; D=TM['durs']; END=TM['end']
def e(n): return S[n]+D[n]
FB='/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf'; FM='/usr/share/fonts/truetype/google-fonts/Poppins-Medium.ttf'
F={k:ImageFont.truetype(FB,k) for k in (30,34,40,46,56,62,70,96,120)}; FMd={k:ImageFont.truetype(FM,k) for k in (26,30,34)}
Y=(255,214,0); WH=(255,255,255); CY=(90,225,255); AM=(255,170,40); RD=(255,80,70); GN=(80,235,130)
PL={k:Image.open(f'plates/{k}.png').convert('RGB') for k in ['P1','P0','PX','PD','PH']}
PW,PH_=PL['P1'].size
DS=Image.open('plates/DS.png').convert('RGB'); a=np.asarray(DS).astype(float).max(2); al=np.clip((a-5)*10,0,255).astype(np.uint8)
DS=DS.point(lambda x:min(255,int(x*1.6))); DSA=DS.convert('RGBA'); DSA.putalpha(Image.fromarray(al)); DSA=DSA.crop(DSA.getbbox())
TUMB=lambda i: Image.open(f'tumble/{i:04d}.png').convert('RGB')
def cam(pos,tgt):
    pos=np.array(pos,float); ww=np.array(tgt,float)-pos; ww/=np.linalg.norm(ww); uu=np.cross(ww,[0,1,0]); uu/=np.linalg.norm(uu); vv=np.cross(uu,ww); return pos,uu,vv,ww
CA=cam([390,140,440],[0,-25,0]); CH=cam([120,60,330],[0,-10,40]); CD=cam([0,0,0],[0,-150,-2600])
def proj(c,fov,p,R=(PW,PH_)):
    pos,uu,vv,ww=c; d=np.array(p,float)-pos; z=d@ww
    x=(d@uu)/z*fov; y=(d@vv)/z*fov
    return np.array([x*R[1]+R[0]/2, R[1]/2-y*R[1]]), z
def view(img,zoom,focus,shake=(0,0)):
    bw,bh=PW/zoom,PH_/zoom; fx,fy=focus
    l=min(max(fx-bw/2+shake[0],0),PW-bw); t=min(max(fy-bh/2+shake[1],0),PH_-bh)
    im=img.resize((W,H),Image.LANCZOS,box=(l,t,l+bw,t+bh))
    return im,(l,t,bw/W)
def tos(pt,v): l,t,s=v; return ((pt[0]-l)/s,(pt[1]-t)/s)
ss=lambda x: 0 if x<=0 else 1 if x>=1 else x*x*(3-2*x)
def clip01(x): return max(0,min(1,x))
# ---- text helpers (each on own RGBA layer, then composited)
def txt(d,xy,s,f,fill,anchor='la',sh=True):
    if sh: d.text((xy[0]+3,xy[1]+4),s,font=f,fill=(0,0,0,200),anchor=anchor)
    d.text(xy,s,font=f,fill=fill,anchor=anchor)
def pill(d,x,y,s,f,fg,bg=(6,12,22,200),pad=(20,8),anchor='l'):
    tw=d.textlength(s,font=f); h=f.size+pad[1]*2
    if anchor=='c': x=x-tw/2-pad[0]
    if anchor=='r': x=x-tw-2*pad[0]
    d.rounded_rectangle([x,y,x+tw+2*pad[0],y+h],h//2,fill=bg); d.text((x+pad[0],y+pad[1]-f.size*0.12),s,font=f,fill=fg)
CAP={'L02':('2022: NASA CRASHED A PROBE INTO IT',['CRASHED']),'L03':('ON PURPOSE. CAN WE PUSH AN ASTEROID?',['PUSH']),
'L04':('DID IT WORK?',[]),'L05':('IT CIRCLES A BIGGER ASTEROID',['CIRCLES']),'L06':('GOAL: EACH LAP 73 SECONDS SHORTER',['73','SECONDS']),
'L07':('RESULT: 33 MINUTES SHORTER',['33','MINUTES']),'L08':('PART OF IT: ITS OWN RUBBLE PUSHED TOO',['RUBBLE']),'L09':('THE CRASH BLASTED RUBBLE OUT',['BLASTED']),
'L10':('THE RUBBLE SHOVED IT FORWARD, HARDER',['FORWARD,']),'L11':('LIKE A ROCKET',['ROCKET']),'L12':('THE PUSH: OVER 3× BIGGER',['3×']),
'L13':('HERA SEES THE SCAR',['HERA']),'L14':('A STADIUM-WIDE CRATER',['STADIUM-WIDE']),'L15':('NOW IT TUMBLES',['TUMBLES'])}
def caption(d,t):
    for n,(s,ys) in CAP.items():
        if S[n]-0.05<=t<e(n)+0.15:
            f=F[62]; words=s.split(); lines=[]; cur=''
            for w in words:
                if d.textlength((cur+' '+w).strip(),font=f)>900: lines.append(cur); cur=w
                else: cur=(cur+' '+w).strip()
            lines.append(cur); y0=1400-len(lines)*40
            a=clip01((t-S[n]+0.05)/0.12)
            for i,ln in enumerate(lines):
                tw=d.textlength(ln,font=f); x=(W-tw)/2; y=y0+i*82
                d.rounded_rectangle([x-22,y-6,x+tw+22,y+80],18,fill=(0,0,0,int(150*a)))
                for w in ln.split(' '):
                    c=Y if w in ys else WH; d.text((x,y),w,font=f,fill=c+(int(255*a),)); x+=d.textlength(w+' ',font=f)
# ---- ejecta particles
rng=np.random.default_rng(7); NP=1400
dirs=rng.normal(size=(NP,3)); dirs[:,2]=np.abs(dirs[:,2])*1.6+0.6; dirs/=np.linalg.norm(dirs,axis=1)[:,None]
spd=rng.uniform(15,120,NP); sz=rng.uniform(1.2,3.6,NP); br=rng.uniform(0.5,1.0,NP)
IMP=[0,0,50]
ADv=np.array([-0.7,0.6,0.25]); ADv/=np.linalg.norm(ADv); dirsB=ADv*1.6+rng.normal(size=(NP,3))*0.45; dirsB/=np.linalg.norm(dirsB,axis=1)[:,None]
def ejecta(lay,t0,t,c,fov,v,col,fade=1.0,bias=False):
    if t<t0: return
    dirs_=dirsB if bias else dirs
    dt=t-t0; P=np.array(IMP)+dirs_*(spd*dt*1.3)[:,None]
    d=ImageDraw.Draw(lay)
    for i in range(0,NP):
        q,z=proj(c,fov,P[i]); x,y=tos(q,v)
        if z<=0 or not(-20<x<W+20 and -20<y<H+20): continue
        q2,_=proj(c,fov,P[i]-dirs_[i]*spd[i]*0.08); x2,y2=tos(q2,v)
        a=int(255*br[i]*fade*clip01(1.2-dt/9)); r=sz[i]
        d.line([x2,y2,x,y],fill=col+(a//2,),width=max(1,int(r*0.8))); d.ellipse([x-r,y-r,x+r,y+r],fill=col+(a,))
def glowadd(base,lay,blur=6,gain=1.0):
    g=lay.filter(ImageFilter.GaussianBlur(blur)); rgb=Image.new('RGB',lay.size,(0,0,0)); rgb.paste(g,mask=g.split()[3]); rgb2=Image.new('RGB',lay.size,(0,0,0)); rgb2.paste(lay,mask=lay.split()[3])
    base=ImageChops.add(base,rgb); return ImageChops.add(base,rgb2)
# ---- key times
tI=e('L03')+0.15
cP1=proj(CA,1.45,[0,0,47])[0]
def frame(t):
    ov=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(ov); glow=Image.new('RGBA',(W,H),(0,0,0,0)); gd=ImageDraw.Draw(glow)
    if t<S['L02']:   # HOOK
        z=1.0+0.06*ss(t/S['L02']); im,v=view(PL['P1'],z,cP1)
        c=tos(cP1,v); r=300+10*math.sin(t*3)
        d.ellipse([c[0]-r,c[1]-r*0.8,c[0]+r,c[1]+r*0.8],outline=CY+(235,),width=8)
        for i,(parts) in enumerate([[('NASA PUNCHED',WH)],[('THIS ',WH),('HOLE',Y)]]):
            tw=sum(d.textlength(s,font=F[96]) for s,_ in parts); x=(W-tw)/2
            for s,col in parts: txt(d,(x,250+i*118),s,F[96],col); x+=d.textlength(s,font=F[96])
    elif t<tI:       # REWIND + probe
        u=(t-S['L02'])/(tI-S['L02']); z=1.02+0.10*u**2
        im,v=view(PL['P0'],z,cP1)
        if t-S['L02']<0.45:  # rewind streak
            a=1-(t-S['L02'])/0.45; im=Image.blend(im,view(PL['P1'],1.06,cP1)[0],a*0.6)
            for k in range(18): yy=(k*113+int(t*3000))%H; d.rectangle([0,yy,W,yy+3],fill=(255,255,255,int(90*a)))
            txt(d,(W/2,860),'◀◀ REWIND',F[70],WH+(int(255*a),),anchor='mm')
        pill(d,60,190,'26 SEP 2022 · DART HITS DIMORPHOS',F[34],CY)
        dist=175*(1-u)**1.2+1; AD=np.array([-0.7,0.6,0.25]); AD/=np.linalg.norm(AD); pp=np.array([0,0,80])+AD*dist
        q,zz=proj(CA,1.45,pp); x,y=tos(q,v); sc=7*1080/zz
        qt,_=proj(CA,1.45,np.array([0,0,80])+AD*(dist+60)); xt,yt=tos(qt,v); gd.line([xt,yt,x,y],fill=(255,200,120,160),width=4)
        gd.rectangle([x-sc*1.0,y-sc*1.0,x+sc*1.0,y+sc*1.0],fill=(255,240,210,255))
        for sgn in (-1,1): gd.rectangle([x+sgn*sc*2.2-sc*1.6,y-sc*0.5,x+sgn*sc*2.2+sc*1.6,y+sc*0.5],fill=(120,170,255,255))
        gd.ellipse([x-6,y-6,x+6,y+6],fill=(255,255,255,255))
        if u>0.25: pill(d,x+40,y-90,'DART · 6.1 km/s',F[34],AM,anchor='l')
        caption(d,t)
    elif t<S['L05']: # IMPACT + YES
        dt=t-tI; sh=(int(10*math.sin(dt*60)*max(0,1-dt*3)),int(8*math.cos(dt*53)*max(0,1-dt*3)))
        im,v=view(PL['P1'],1.12-0.04*ss(dt/2),cP1,sh)
        ejecta(glow,tI,t,CA,1.45,v,(255,235,200))
        fl=max(0,1-dt/0.6); c=tos(proj(CA,1.45,[0,0,80])[0],v)
        if fl>0:
            for rr,aa in ((520,60),(260,140),(110,255)): gd.ellipse([c[0]-rr*fl*1.2,c[1]-rr*fl*1.2,c[0]+rr*fl*1.2,c[1]+rr*fl*1.2],fill=(255,245,220,int(aa*fl)))
        if t>S['L04']+1.15:
            a=clip01((t-S['L04']-1.15)/0.15); sz=1+0.3*max(0,1-(t-S['L04']-1.15)*5)
            f=ImageFont.truetype(FB,int(150*sz)); txt(d,(W/2,360),'YES',f,GN+(int(255*a),),anchor='mm')
        caption(d,t)
    elif t<S['L08']: # ORBIT
        im,v=view(PL['PD'],1.0,(PW/2,PH_/2))
        dc=tos(proj(CD,1.3,[0,-100,-2600])[0],v); rx,ry=490,140
        # orbit ring
        pts=[(dc[0]+rx*math.cos(a),dc[1]+ry*math.sin(a)) for a in np.linspace(0,2*math.pi,180)]
        d.line(pts+[pts[0]],fill=CY+(150,),width=3)
        ang=0.35+(t-S['L05'])*0.5; px,py=dc[0]+rx*math.cos(ang),dc[1]+ry*math.sin(ang)
        behind=math.sin(ang)<0 and abs(px-dc[0])<400
        if not behind:
            sp=DSA.resize((130,int(130*DSA.height/DSA.width)),Image.LANCZOS); im.paste(sp,(int(px-65),int(py-sp.height/2)),sp)
            pill(d,min(max(px,210),W-210),py+60,'DIMORPHOS · 151 m',F[30],CY,anchor='c')
        pill(d,dc[0],dc[1]+300,'DIDYMOS · 730 m',F[30],WH,anchor='c')
        txt(d,(W-50,1590),'orbit not to scale',FMd[26],(200,210,220,200),anchor='rs')
        # lap card
        d.rounded_rectangle([60,250,W-60,610],30,fill=(6,12,22,210))
        txt(d,(100,280),'ONE LAP AROUND',F[40],(200,215,230,255),sh=False)
        if t<S['L07']: big='11 h 55 min'; col=WH
        else:
            k=ss((t-S['L07']-0.2)/0.9); mins=int(round(33*k)); big=f'−{mins} min'; col=GN
        txt(d,(100,340),big,F[120],col+(255,),sh=False)
        if t>=S['L06']:
            # bars: goal 73 s vs got 33 min (1980 s)
            g=clip01((t-S['L06'])/0.4); txt(d,(100,500),'GOAL  73 s',F[34],AM+(int(255*g),),sh=False)
            d.rectangle([330,512,330+max(3,int(580*73/1980)),540],fill=AM+(int(255*g),))
            if t>=S['L07']:
                k=ss((t-S['L07']-0.2)/0.9); txt(d,(100,550),'GOT   33 min',F[34],GN,sh=False)
                d.rectangle([330,562,330+int(580*k),590],fill=GN+(255,))
                if k>0.98: txt(d,(940,555),'27×',F[46],Y,sh=False)
        caption(d,t)
    elif t<S['L13']: # X-RAY: why
        u=(t-S['L08'])/(S['L13']-S['L08']); im,v=view(PL['PX'],1.10+0.05*u,cP1)
        im=Image.blend(view(PL['P1'],1.10+0.05*u,cP1)[0],im,0.5*clip01((t-S['L08'])/0.5))
        ejecta(glow,S['L09']-0.4,t,CA,1.45,v,RD,fade=1.0,bias=True)
        c=tos(proj(CA,1.45,[0,0,60])[0],v); cin=tos(proj(CA,1.45,[0,0,-10])[0],v)
        cout=tos(proj(CA,1.45,[0,0,300])[0],v)
        def arrow(p0,p1,col,wd,lab=None):
            d.line([p0,p1],fill=col+(255,),width=wd); ang=math.atan2(p1[1]-p0[1],p1[0]-p0[0])
            for s in (2.6,-2.6): d.line([p1,(p1[0]+40*math.cos(ang+s),p1[1]+40*math.sin(ang+s))],fill=col+(255,),width=wd)
            if lab: pill(d,min(p1[0]+20,W-60-d.textlength(lab,font=F[34])-40),p1[1]+30,lab,F[34],col)
        AD=np.array([-0.7,0.6,0.25]); AD/=np.linalg.norm(AD)
        pa=np.array(tos(proj(CA,1.45,np.array([0,0,80])+AD*120)[0],v)); pb=np.array(tos(proj(CA,1.45,[0,0,80])[0],v))
        u2=(pb-pa)/np.linalg.norm(pb-pa); cc=np.array(tos(proj(CA,1.45,[0,0,0])[0],v))
        if t>=S['L08']: arrow(tuple(pb-u2*260),tuple(pb-u2*20),AM,12,'PROBE  1×')
        if t>=S['L10']:
            k=ss((t-S['L10'])/2.5); base=cc+u2*60
            arrow(tuple(base),tuple(base+u2*(80+200*k)),GN,16,'RUBBLE PUSH' if k>0.9 else None)
        if S['L11']<=t<S['L12']:
            # rocket analogy inset
            d.rounded_rectangle([60,250,500,480],24,fill=(6,12,22,215)); txt(d,(90,270),'LIKE A ROCKET',F[34],WH,sh=False)
            rx0=200+int(80*ss((t-S['L11'])/2)); d.polygon([(rx0,380),(rx0+130,350),(rx0+170,380),(rx0+130,410)],fill=(220,230,240,255))
            for k2 in range(14):
                xx=rx0-20-k2*9-((t*200+k2*37)%60); gd.ellipse([xx-5,380-5+((k2*13)%20-10),xx+5,380+5+((k2*13)%20-10)],fill=RD+(220,))
            arrow((rx0+170,450),(rx0+300,450),GN,8); arrow((rx0-40,450),(rx0-150,450),RD,8)
        if t>=S['L12']:
            k=clip01((t-S['L12'])/0.6); y0=400
            d.rounded_rectangle([60,y0-120,W-60,y0+30],24,fill=(6,12,22,215))
            tot=880; a1=int(tot/3.61); d.rectangle([100,y0-60,100+a1,y0-10],fill=AM+(255,)); d.rectangle([100+a1,y0-60,100+a1+int((tot-a1)*k),y0-10],fill=GN+(255,))
            txt(d,(100,y0-110),'TOTAL PUSH  3.6×  (Cheng et al., Nature 2023)',F[34],Y,sh=False)
        caption(d,t)
    elif t<S['L15']: # HERA
        u=(t-S['L13'])/(S['L15']-S['L13']); hc=proj(CH,1.35,[0,0,47])[0]
        im,v=view(PL['PH'],1.0+0.08*u,hc)
        pill(d,60,190,'HERA · ESA · NOV 2026',F[34],CY)
        if t>=S['L14']:
            k=clip01((t-S['L14'])/0.5); c=tos(hc,v); rw,rh=330,210
            d.rounded_rectangle([c[0]-rw,c[1]-rh,c[0]+rw,c[1]+rh],rh,outline=(255,255,255,int(230*k)),width=6)
            d.rectangle([c[0]-rw*0.55,c[1]-rh*0.45,c[0]+rw*0.55,c[1]+rh*0.45],outline=(120,230,140,int(200*k)),width=4)
            d.line([c[0],c[1]-rh*0.45,c[0],c[1]+rh*0.45],fill=(120,230,140,int(200*k)),width=3)
            pill(d,c[0],c[1]+rh+30,'≈ A FOOTBALL STADIUM',F[34],WH,anchor='c')
        caption(d,t)
    else:            # TUMBLE -> loop
        i=min(119,int((t-S['L15'])/(END-S['L15'])*120)); im=TUMB(i)
        caption(d,t)
    # series tag
    pill(d,W-60,170,'SOURCE CODE #18',F[30],CY,anchor='r')
    im=glowadd(im,glow,5)
    im=im.convert('RGBA'); im.alpha_composite(ov); return im.convert('RGB')
if __name__=='__main__':
    mode=sys.argv[1]
    if mode=='sheet':
        ts=[float(x) for x in sys.argv[2].split(',')]; ims=[frame(t).resize((360,640)) for t in ts]
        s=Image.new('RGB',(370*len(ims),640),(20,20,20)); [s.paste(m,(i*370,0)) for i,m in enumerate(ims)]; s.save(sys.argv[3])
    else:
        a,b,out=float(sys.argv[2]),float(sys.argv[3]),sys.argv[4]
        p=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','veryfast','-crf','16','-pix_fmt','yuv420p',out],stdin=subprocess.PIPE)
        n0,n1=int(round(a*FPS)),int(round(b*FPS))
        for n in range(n0,n1): p.stdin.write(frame(n/FPS).tobytes())
        p.stdin.close(); p.wait()
