"""SC#25 Why does the Moon look so huge?  Real Moon map + JPL data + optics; AI stills (labelled) as sets.
python3 render.py png t1,t2 out | sheet t1,.. out | video a b out"""
import sys,subprocess
from lib import *
import data as DT
LOW=(1.,.80,.55);LOW2=(1.,.56,.30);HI=(1.,.985,.95);DUR=E(13)+.45;R0=math.radians(-52)
# scene starts
k0,k3=0.,T(2,6)-.10
k4,k5=T(4)-.12,T(5)-.10
k7,k8=T(7)-.12,T(8)-.12
k9,k12=T(9)-.12,T(12)-.12
k13=T(13)-.12
CUT=[k3,k4,k5,k7,k8,k9,k12,k13]
def bird(o,t,x,y,s,ph,a):
    f=math.sin(t*7.5+ph);w=s;P=[(x-w,y-w*.55*f-w*.1),(x-w*.45,y-w*.30*f-w*.12),(x,y),(x+w*.45,y-w*.30*f-w*.12),(x+w,y-w*.55*f-w*.1)]
    Q=[(x+w*.42,y-w*.20*f),(x,y+w*.16),(x-w*.42,y-w*.20*f)]
    z=4;n=int(s*2.6);x0,y0=int(x)-n//2,int(y)-n//2;l=Image.new('L',(n*z,n*z),0);ImageDraw.Draw(l).polygon([((p-x0)*z,(q-y0)*z) for p,q in P+Q],fill=int(225*a));l=l.resize((n,n),Image.LANCZOS)
    b=Image.new('RGBA',(n,n),(34,22,34,0));b.putalpha(l);L0=Image.new('RGBA',(W,H),(0,0,0,0));L0.paste(b,(x0,y0));o.im.alpha_composite(L0);o.d=ImageDraw.Draw(o.im)
def tag(o,t): o.d.text((1012,92),'SOURCE CODE #25',font=F(30,'SemiBold'),fill=(225,235,245,205),anchor='rm')
def heat(im,t,a,y0,y1,m=1.):
    """thick warm air near the horizon: tiny row shimmer"""
    if a<=0:return im
    w=np.clip((yy[:,0]-y0)/(y1-y0),0,1)*a;dx=(np.sin(yy[:,0]/7+t*7)+np.sin(yy[:,0]/3.1-t*9)*.6)*1.3*w
    b=cv2.remap(im,xx+dx[:,None].astype('f4'),yy,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE);m=np.where(m>.98,1.,0.).astype('f4');m=cv2.GaussianBlur(cv2.erode(m,np.ones((7,7))),(0,0),2)[...,None];return im*(1-m)+b*m
def giant(t,rise):
    """opening frame family: huge Moon rising behind the skyline"""
    z=1.36+.03*rise;im,m=citycam(z,545,1205,0,x0=760);mx,my,D=560,905-46*rise,820
    im=putmoon(im,mx,my,D,R0,LOW,LOW2,1.0,m,1.,.10,.55,.42,(1.,.70,.42));return heat(im,t,.8,my-150,1240,m),(mx,my,D)
def s1(t,o):
    a0,a1=T(1,5)-.15,T(1,9)+.25;u=ss((t-a0)/(a1-a0))
    rise=t/3.2
    if u<=0:
        im,q=giant(t,rise);k=cl((t+.6)/9)
        for i in range(6): bird(o,t,-40+(t*150+i*62)+(-1)**i*18+230,760-i*(26 if i%2 else -22)-t*26,24+4*(i%3),i*1.3,1)
        a=1-seg(t,T(1)+.05,T(1)+.3)
        o.rich(262,[('THIS MOON IS',WH)],96,a);o.rich(372,[('TRICKING YOU',YE)],112,a,glow=True)
        b=seg(t,T(1)+.1,T(1)+.35);o.pill(540,330,[('5:50 PM',YE),('  MOONRISE',WH)],46,b)
    else:
        r=min(rise,(a0)/3.2+.35*u);z=lerp(1.36+.03*r,1.0,u);sy=lerp(1205,1545,u);im,m=citycam(z,lerp(545,540,u),sy,seg(u,.1,.9),x0=lerp(760,720,u))
        im=im+stars(t,-400*(1-u),seg(u,.35,1))*m[...,None]
        mx=lerp(560,600,u);my=lerp(905-46*r,560,u);D=820*(150/820)**u;tint=[lerp(a,b,u) for a,b in zip(LOW,HI)];t2=[lerp(a,b,u) for a,b in zip(LOW2,HI)]
        im=putmoon(im,mx,my,D,lerp(R0,0,u),tint,t2,1.,m,1.,.10*(1-u),.55,lerp(.42,.9,u),(1,lerp(.70,.93,u),lerp(.42,.86,u)));im=heat(im,t,.8*(1-u),my-150,sy+30,m)
        o.pill(540,330,[('5:50 PM',YE),('  MOONRISE',WH)],46,1-seg(u,.25,.45));o.pill(540,330,[('1:00 AM',CY),('  HIGH UP',WH)],46,seg(u,.55,.8))
        g=seg(t,T(2)+.0,T(2)+.4)
        if g>0:   # the low Moon, as wide as it really was
            im=putmoon(im,330,1190,150,R0,LOW,LOW2,1.,m,g,0,.5*g,.9,(1,.70,.42))
            h=seg(t,T(2,2)-.1,T(2,2)+.35)
            for (x,y,lab,c) in((600,560,'HIGH 0.57°',CY),(330,1190,'LOW 0.56°',YE)):
                w=75+46*(1-h)
                o.lay(lambda d:[d.line((x+q*w,y-104,x+q*w,y+104),fill=c+(int(255*h),),width=5) for q in(-1,1)],True)
                o.dash((x-w+8,y+118),(x+w-8,y+118),c,h,4,12,8);o.rich(y+165,[(lab,c)],52,h,x)
            o.rich(895,[('ALMOST ',WH),('THE SAME SIZE',YE)],58,seg(t,T(2,3)-.1,T(2,3)+.2))
    return im
ss_arr=lambda u:(lambda c:c*c*(3-2*c))(np.clip(u,0,1))
def screen(t):
    """what the phone sees at 1x: the Moon is about 6 thousandths of the frame"""
    w,h=566,1094;a,n,_=city();s=.50;c=cv2.resize(n,None,fx=s*.8,fy=s*.8,interpolation=cv2.INTER_AREA)
    cv=np.zeros((h,w,3),'f4')+np.array([6,10,25],'f4');ch=c.shape[0];y0=h-210-430;src=c[600:600+430+60,5:5+w];src=src*1.7;f=ss_arr(np.arange(len(src))/170)[:,None,None];q0=h-210-len(src);cv[q0:h-210]=cv[q0:h-210]*(1-f)+src*f
    m=mips();k=[q for q in m if q.shape[0]>=20][-1];q=cv2.resize(k,(9,9),interpolation=cv2.INTER_AREA);X,Y=330,330;cv+=(np.exp(-np.hypot(*np.mgrid[-Y:h-Y,-X:w-X])/9.)*60)[...,None]
    cv[Y-4:Y+5,X-4:X+5]=cv[Y-4:Y+5,X-4:X+5]*(1-q[...,3:])+q[...,:3]*255*1.6
    im=Image.fromarray(np.clip(cv,0,255).astype('u1')).convert('RGBA');d=ImageDraw.Draw(im)
    d.rectangle((0,h-210,w,h),fill=(0,0,0,255));d.rectangle((0,0,w,92),fill=(0,0,0,255))
    for i in(1,2):
        d.line((w*i/3,92,w*i/3,h-210),fill=(255,255,255,38),width=1);d.line((0,92+(h-302)*i/3,w,92+(h-302)*i/3),fill=(255,255,255,38),width=1)
    sh=T(3,2)-.02;pr=.12*math.exp(-((t-sh)/.09)**2);r=48*(1-pr);d.ellipse((w/2-58,h-105-58,w/2+58,h-105+58),outline=(255,255,255,255),width=5);d.ellipse((w/2-r,h-105-r,w/2+r,h-105+r),fill=(255,255,255,255))
    d.ellipse((w/2-30,h-262,w/2+30,h-202-0),fill=(0,0,0,150));d.text((w/2,h-232),'1x',font=F(26,'Bold'),fill=YE+(255,),anchor='mm')
    fl=math.exp(-max(0,t-sh)/.12) if t>=sh else 0
    if fl>.02:im.alpha_composite(Image.new('RGBA',im.size,(255,255,255,int(235*fl))))
    return np.asarray(im.convert('RGB')).astype('f4'),(X,Y)
_ph=None
def s3(t,o):
    global _ph
    if _ph is None:_ph=load('phone')
    u=cl((t-k3)/(k4-k3));z=lerp(1.02,1.20,ss(u*.9+.05*u));cx,cy=lerp(735,742,u),lerp(1290,1245,u)
    dx=5*math.sin(t*1.7);dy=6*math.sin(t*1.3+1);s=1440/(1080*z);X=(xx-540-dx)*s+cx;Y=(yy-930-dy)*s+cy
    im=cv2.remap(_ph,X,Y,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
    con,(mx,my)=screen(t);q=np.float32([[440,747],[992,725],[1035,1803],[484,1825]]);h,w=con.shape[:2]
    M=cv2.getPerspectiveTransform(np.float32([[0,0],[w,0],[w,h],[0,h]]),q);A=np.array([[1/s,0,540+dx-cx/s],[0,1/s,930+dy-cy/s],[0,0,1]]);MM=(A@M)
    lay=cv2.warpPerspective(con,MM,(W,H),flags=cv2.INTER_LINEAR);mk=Image.new('L',(w,h),0);ImageDraw.Draw(mk).rounded_rectangle((1,1,w-2,h-2),46,fill=255)
    al=cv2.warpPerspective(np.asarray(mk).astype('f4')/255,MM,(W,H))[...,None];im=im*(1-al)+lay*al
    p=MM@np.array([mx,my,1]);px,py=p[0]/p[2],p[1]/p[2]
    g=seg(t,T(3,6)-.15,T(3,6)+.2)
    if g>0:
        r=lerp(150,46,eo(g));o.lay(lambda d:d.ellipse((px-r,py-r,px+r,py+r),outline=YE+(int(255*g),),width=7),True)
        o.rich(py-104,[('THE MOON',YE)],52,g,px)
    o.rich(300,[('YOUR PHONE',CY),(' ISN’T FOOLED',WH)],62,seg(t,k3+.2,k3+.5));return im
def corona(im,px,py,u):
    d=np.sqrt((xx-px)**2+(yy-py)**2)-93;return im+(np.exp(-np.maximum(d,0)/17)*.6)[...,None]*np.array((255,205,150) if u<.5 else (225,235,255),'f4')
def s4(t,o):
    u=ss((t-T(4,10)+.12)/.95);sy=lerp(1330,2500,u);im,m=citycam(1.02,540,sy,ss(u*1.4),x0=720)
    im=im+stars(t,lerp(0,900,u),seg(u,.3,1))*m[...,None]
    MX,MY=540,800;D=142;ylow=lerp(MY,MY+1170,u);yhi=lerp(MY-1170,MY,u)
    if ylow<H+90:im=putmoon(im,MX,ylow,D,R0,LOW,LOW2,1.,m,1.,.08,.6*(1-u),.8,(1,.70,.42))
    if u>0:im=putmoon(im,MX,yhi,D*1.0175,0,HI,HI,1.,m,1.,0,.55*u,.9,(1,.95,.88))
    r=back((t-k4-.05)/.75);cov=ss((t-T(4,6)+.28)/.42);wob=4*math.sin(t*2.1)*(1-.6*cov)
    px=MX+wob;py=lerp(H+260,MY+260,r)-260*cov+3*math.sin(t*1.6);n=ss(u*1.3)
    if cov>.9 and (u<.08 or u>.92):im=corona(im,px,py,u)
    im=puthand(im,px,py,1.55,[lerp(a,b,n) for a,b in zip((.86,.70,.66),(.46,.54,.76))],math.radians(lerp(5,0,cov)))
    a=seg(t,T(4,1)-.05,T(4,1)+.25)*(1-seg(t,T(4,6)-.15,T(4,6)+.05));o.rich(300,[('1 PEA, ',YE),('ARM’S LENGTH',WH)],66,a)
    for (c,x,lab) in((T(4,8)-.05,300,'LOW MOON'),(T(4,13)-.05,740,'HIGH MOON')):
        g=eo((t-c)/.25)
        if g>0:
            o.pill(x,330,[(lab,WH),('      ',WH)],40,g,GR);tx=x+o.d.textlength(lab,font=F(40,'Bold'))/2+8
            o.lay(lambda d:d.line([(tx-16,330),(tx-4,343),(tx+20,314)],fill=GR+(int(255*g),),width=8,joint='curve'),True)
    o.rich(425,[('BOTH HIDDEN',GR)],56,seg(t,T(4,13)+.2,T(4,13)+.45));return im
def s5(t,o):
    a0,a1=T(6,1)-.05,T(6,7)+.30;u=cl((t-a0)/(a1-a0));u=u*.5+.5*ss(u);phi=u*math.pi/2;h=lerp(DT.RISE,19.5,u)
    zoom=lerp(.93,1.0,eo((t-k5)/1.6));cx,cy,R=520,1130,395*zoom;im=stars(t,120+t*6,.9)+np.array([3,6,16],'f4')
    lay,al,(px,py)=earth(t,phi,R,cx,cy);im=im*(1-al[...,None])+lay
    mx,my,D=520,430,2*R*.2725*.98;im=putmoon(im,mx,my,D,0,(.92,.92,.95),(1,1,.98),1.,None,1.,0,.38,.7,(.85,.92,1))
    # night side of the Moon as seen from above Earth
    b=seg(t,T(5,6)-.1,T(5,6)+.3);y0=cy-R*math.sin(math.radians(28.6))*math.cos(math.radians(62))
    x9=cx+R*.878+46
    o.dash((px,py),(mx+(px-mx)*.0,my+D/2+8),YE if u<.5 else GR,b,6,18,12,-t*60)
    pr=15+3*math.sin(t*6);o.lay(lambda d:(d.ellipse((px-pr-9,py-pr-9,px+pr+9,py+pr+9),outline=(255,255,255,235),width=4),d.ellipse((px-pr+3,py-pr+3,px+pr-3,py+pr-3),fill=YE+(255,))),True)
    a=seg(t,k5+.25,k5+.55);o.rich(py-52 if u<.6 else py-54,[('YOU',WH)],42,a,min(px+(62*(1-u)+0),940)+(-90*u))
    g=seg(t,T(5,6)-.1,T(5,6)+.25);d=DT.dist(h)
    o.rich(180,[('DISTANCE TO THE MOON',(205,220,235))],36,g,w='SemiBold');o.rich(248,[(f'{d:,.0f} km',YE if u<.98 else GR)],80,g,glow=True)
    o.rich(430,[('MOON',WH)],38,a,mx-D/2-86)
    m=int(round((h+5.5)*60/10)*10);hh=(m//60)%24;ck=f'{(hh-1)%12+1}:{m%60:02d} '+('PM' if hh>=12 else 'AM')
    o.pill(520,1605+0,[('DELHI  ',(205,220,235)),(ck,CY)],40,g)
    q=seg(t,T(6,7)+.12,T(6,7)+.42)
    if q>0:
        o.dash((cx-10,y0),(1010,y0),WH,q*.85,3,12,10,0,False);y1=py;xb=985
        o.lay(lambda d:(d.line((xb,y0,xb,y1),fill=GR+(int(255*q),),width=8),d.line((xb-18,y1,xb+18,y1),fill=GR+(int(255*q),),width=8),d.line((xb-18,y0,xb+18,y0),fill=GR+(int(255*q),),width=8)),True)
        o.rich(690,[(f'{DT.dist(DT.RISE)-d:,.0f} km closer',GR)],50,q,1010,anchor='r',glow=True)
    o.d.text((60,1690),'Distance: NASA/JPL Horizons, 24 Dec 2026 · drawing not to scale',font=F(28,'Medium'),fill=(190,205,220,int(230*a)),anchor='lm');return im
def s7(t,o):
    u=cl((t-k7)/(k8-k7));im=stars(t,300,.7)+np.array([4,7,18],'f4');D=lerp(780,820,ss(u));cx,cy=540,800;r=DT.diam(DT.RISE)/DT.diam(19.5)
    q=ss((t-k7-.1)/.7);A=putmoon(im.copy(),cx,cy,D*r,0,LOW,LOW2,1.,None,1.,0,.4,.35,(1,.7,.42));B=putmoon(im.copy(),cx,cy,D,0,HI,HI,1.,None,1.,0,.4,.35,(1,.95,.9))
    mk=np.clip((xx-cx)/1.5+.5,0,1)[...,None];im=A*(1-mk)+B*mk;a=seg(t,k7+.2,k7+.5)
    o.lay(lambda d:d.line((cx,cy-D/2-40,cx,cy+D/2+40),fill=(255,255,255,int(150*a)),width=3))
    o.pill(290,300,[('MOONRISE',YE)],42,a,YE);o.pill(790,300,[('MIDNIGHT',CY)],42,a,CY)
    g=back((t-T(7,5)+.1)/.45)
    if t>T(7,5)-.1 and g>.02:   # magnifier on the top seam
        rr=172*g;gx,gy=540,cy+D/2;k=7.;sx=(xx-gx)/k+cx;sy=(yy-gy)/k+cy+D/2-4;d=np.sqrt((xx-gx)**2+(yy-gy)**2);ma=np.clip(rr-d,0,1)[...,None]
        im=im*(1-ma)+cv2.remap(im,sx,sy,cv2.INTER_CUBIC)*ma*.88;im=im*(1-np.clip((d-rr)/60,0,1)*0)[...,None] if False else im
        o.lay(lambda d:(d.ellipse((gx-rr,gy-rr,gx+rr,gy+rr),outline=WH+(255,),width=7),))
        st=D/2*(1-r)*k;yt=gy+3*k;o.lay(lambda d:[d.line((gx-rr*.55,y,gx+rr*.55,y),fill=GR+(int(230*cl(g)),),width=3) for y in(yt,yt-st)],True)
        o.rich(gy+120,[('+1.7%',GR)],84,cl(g),845,glow=True)
    return im
_br=None
def s8(t,o):
    global _br
    if _br is None:_br=load('brain')
    u=cl((t-k8)/(k9-k8));z=lerp(1.02,1.16,u);s=1440/(1080*z);X=(xx-540)*s+lerp(720,690,u);Y=(yy-960)*s+lerp(1250,1220,u)
    im=cv2.remap(_br,X,Y,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    b=seg(t,T(8,8)-.1,T(8,9)+.1);p=b*(.75+.25*math.sin((t-T(8,9))*9))
    w=np.clip((im[...,0]-im[...,2]-20)/60,0,1);k=lerp(.34,1.25,b);im=im*(1+(k-1)*w[...,None])+cv2.GaussianBlur(w*im[...,0],(0,0),38)[...,None]*np.array([1.,.62,.28],'f4')*1.0*p
    lum=im.mean(2);mt=np.clip(1-(lum-0)/1,0,1)*0+1
    mx,my,D=lerp(790,765,u),lerp(650,610,u),lerp(500,545,u);sil=np.ones((H,W),'f4')
    im=putmoon(im,mx,my,D,R0,LOW,LOW2,.95,headmask(X,Y),1.,.0,.35,.4,(1,.7,.42))
    o.rich(255,[('WHO MAKES IT ',WH),('GIANT?',YE)],66,seg(t,k8+.15,k8+.45)*(1-seg(t,T(8,8)-.15,T(8,8))));o.rich(262,[('YOUR ',WH),('BRAIN',YE)],112,seg(t,T(8,8)-.05,T(8,8)+.2),glow=True);return im
_hm=None
def headmask(X,Y):
    """1 = sky, 0 = person (outline traced from the still's blue rim light)"""
    global _hm
    if _hm is None:
        P=np.array([(0,2110),(210,1940),(330,1880),(400,1770),(395,1690),(300,1570),(225,1450),(205,1340),(225,1210),(330,1130),(400,1050),(500,1000),(690,985),(850,1015),(960,1070),(1020,1160),(1035,1290),(1050,1370),(1150,1440),(1160,1480),(1115,1530),(1125,1610),(1120,1720),(1070,1790),(930,1810),(880,1860),(840,1955),(960,2010),(1100,2040),(1200,2130),(1290,2260),(1360,2400),(1430,2560),(0,2560)],'i4')
        m=np.ones((2560,1440),'f4');cv2.fillPoly(m,[P],0.);_hm=cv2.GaussianBlur(m,(0,0),2.5)
    return cv2.remap(_hm,X,Y,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
_rd=None
def s9(t,o):
    """Ponzo test: two identical discs on a road"""
    global _rd
    if _rd is None:
        a=load('road');lum=a.mean(2);m=np.ones(lum.shape,'f4');sky=(lum>62)&(a[...,2]>40);sky[1535:]=False
        _rd=(a,cv2.GaussianBlur(sky.astype('f4'),(0,0),1.2))
    a,mt=_rd;u=cl((t-k9)/(k12-k9));z=lerp(1.21,1.32,u);s=1440/(1080*z);vx,vy=738,1522;X=(xx-540)*s+vx;Y=(yy-985)*s+vy
    im=cv2.remap(a,X,Y,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT);m=cv2.remap(mt,X,Y,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    D=178;f=T(9,6);fx,fy=540,870;nx,ny=540,1335
    ch=ss((t-T(9,4)+.15)/.45)*(1-ss((t-T(9,6)-.05)/.45))       # caliper check on "the same size"
    g=ss((t-T(10,3)+.05)/.9)*(1-0)                                # what the brain does to the far one
    pf=back((t-k9-.10)/.4);pn=back((t-k9-.25)/.4)
    DF=D*lerp(1,2.75,g);fy2=lerp(fy,790,g)
    im=putmoon(im,nx,ny,D*max(.02,pn),R0,HI,HI,.97,None,1-.55*g,0,.28,.35,(1,.95,.88))
    im=putmoon(im,fx,fy2,DF*max(.02,pf),R0,HI if g<=0 else [lerp(p,q,g) for p,q in zip(HI,LOW)],HI if g<=0 else [lerp(p,q,g) for p,q in zip(HI,LOW2)],.97,None if g<=.0 else np.maximum(m,1-g),1.,0,.28+.25*g,.35,(1,lerp(.95,.72,g),lerp(.88,.45,g)))
    if g>.02:o.dash_circle(fx,fy2 if False else fy2,D/2,CY,g*.9,t)
    if ch>.01:
        for q in(-1,1):o.lay(lambda d:d.line((540+q*(D/2+3),fy-D/2-40,540+q*(D/2+3),ny+D/2+40),fill=CY+(int(235*ch),),width=5),True)
        o.rich((fy+ny)/2-24,[('SAME',CY)],42,ch);o.rich((fy+ny)/2+24,[('WIDTH',CY)],42,ch)
    b=seg(t,T(9,6)-.05,T(9,6)+.2)*(1-seg(t,T(10)-.1,T(10)+.1));o.rich(fy-160,[('FAR',YE)],58,b);o.rich(ny+135 if False else ny-140,[('NEAR',CY)],58,b)
    o.rich(300,[('TWO MOONS. ',WH),('SAME SIZE.',CY)],68,seg(t,k9+.15,k9+.4)*(1-seg(t,T(9,7),T(9,7)+.2)));o.rich(300,[('WHICH LOOKS BIGGER?',YE)],72,seg(t,T(9,7)+.05,T(9,7)+.3)*(1-seg(t,T(10)-.05,T(10)+.15)))
    c=1-seg(t,T(11)-.1,T(11)+.1);o.rich(275,[('LOOKS FAR AWAY',WH)],64,seg(t,T(10,3)-.05,T(10,3)+.2)*c);o.rich(365,[('SO IT MUST BE HUGE',YE)],72,seg(t,T(10,5)-.05,T(10,5)+.2)*c,glow=True)
    e=seg(t,T(11)-.02,T(11)+.25);o.rich(275,[('STILL OPEN',RD)],96,e,glow=True);o.rich(365,[('no single proven answer yet',(225,235,245))],42,e,w='SemiBold');return im
def dash_circle(s,x,y,r,col,a,t):
    def fn(d):
        for i in range(24):
            q=i*15+t*20;d.arc((x-r,y-r,x+r,y+r),q,q+9,fill=col+(int(255*a),),width=5)
    s.lay(fn,True)
O.dash_circle=dash_circle
DOY=[0,31,59,90,120,151,181,212,243,273,304,334];MON=['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec']
def s12(t,o):
    im=stars(t,700,.75)+np.array([4,7,18],'f4');t0=k12+.15;tc=T(12,7)-.05       # chart first, then the closest one takes over
    X=lambda i:270+(DOY[MON.index(DT.FULL[i][0])]+DT.FULL[i][1])/365*665;Y=lambda km:lerp(1180,560,(410000-km)/(410000-352000))
    a=seg(t,k12,k12+.3);v=ss((t-tc)/.8);fa=a*(1-seg(v,.0,.55))
    pr=cl((t-t0)/(T(12,5)-t0))*12.0;P=[(X(i),Y(d[2])) for i,d in enumerate(DT.FULL)]
    if fa>.01:
        for km in(400000,380000,360000):
            y=Y(km);o.dash((50,y),(985,y),(150,170,195),fa*.45,2,8,10,0,False);o.rich(y-24,[(f'{km//1000},000 km',(175,195,215))],28,fa,50,w='SemiBold',anchor='l')
        xs=np.array([p[0] for p in P]);ys=np.array([p[1] for p in P])
        from scipy.interpolate import PchipInterpolator as PI
        c=PI(xs,ys);xe=np.interp(pr,range(13),xs);q=np.linspace(xs[0],xe,160);o.lay(lambda d:d.line([(x,float(c(x))) for x in q],fill=CY+(int(230*fa),),width=6,joint='curve'),True)
        for i in range(12):
            if i in(0,2,4,6,8,10):o.rich(1262,[(MON[i],(190,208,225))],32,fa,270+(DOY[i]+15)/365*665,w='SemiBold')
    for i,(p,d) in enumerate(zip(P,DT.FULL)):
        g=back((pr-i)/1.1+ (0 if i else .4))
        if pr<i-.0 and i:continue
        dec=i==12;x,y=p;D=82*d[3]/1764.7*max(.02,g)
        if dec:x,y=lerp(x,540,v),lerp(y,860,v);D=lerp(D*1.25,860,v)
        if (not dec) and fa<.02:continue
        im=putmoon(im,x,y,D,lerp(0,-.12*(1-v),1 if dec else 0),HI,HI,1.,None,1. if dec else fa,0,(.55 if dec else .12),.5,(1,.93,.82))
    o.rich(300,[('EVERY FULL MOON OF ',WH),('2026',YE)],62,fa);o.rich(372,[('higher = closer to Earth',(190,208,225))],36,fa,w='SemiBold')
    b=seg(t,T(12,8)+.28,T(12,8)+.55);o.rich(240,[('356,738 km',YE)],100,b,glow=True);o.rich(325,[('closest full Moon since 2 Jan 2018',WH)],42,b,w='SemiBold')
    c=seg(t,T(12,9),T(12,9)+.35);r=430*1764.737/2009.198;o.dash_circle(540,860,r,CY,c,t*.4);o.pill(540,1365,[('14% wider',YE),(' than ',WH),('31 May',CY)],46,c)
    o.d.text((60,1690),'Data: NASA/JPL Horizons',font=F(28,'Medium'),fill=(190,205,220,int(230*a)),anchor='lm');return im
def s13(t,o):
    """the pea hides the true-size Moon, drops away, and the Moon swells back to frame 0"""
    r=min(0.,(t-DUR)/3.2);u=ss((t-T(13,4)+.05)/1.0)
    if u<1:
        z=lerp(1.02,1.36+.03*r,u);im,m=citycam(z,lerp(540,545,u),lerp(1330,1205,u),0,x0=lerp(720,760,u));mx,my,D=lerp(540,560,u),lerp(800,905-46*r,u),142*(820/142)**u
        im=putmoon(im,mx,my,D,R0,LOW,LOW2,1.,m,1.,.09,.58,lerp(.8,.42,u),(1,.70,.42));im=heat(im,t,.8*u,my-150,1240,m)
    else:im,_=giant(t,r)
    a=1-ss((t-T(13,4)+.22)/.45)
    if a>.01:
        px=540+4*math.sin(t*2);py=lerp(H+260,800,a)
        if a>.97:im=corona(im,px,py,0)
        im=puthand(im,px,py,1.55,(.86,.70,.66))
    if u>.6:
        for i in range(6): bird(o,t,-40+((t-DUR)*150+i*62)+(-1)**i*18+230,760-i*(26 if i%2 else -22)-(t-DUR)*26,24+4*(i%3),i*1.3+DUR*-7.5,1)
    b=1-seg(t,T(13,4)-.1,T(13,4)+.1);o.rich(300,[('GRAB A ',WH),('PEA',GR)],100,seg(t,k13+.1,k13+.35)*b,glow=True)
    e=seg(t,T(13,4)+.12,T(13,4)+.4)*(1-seg(t,DUR-.42,DUR-.22));o.rich(262,[('SEND THIS TO THE',WH)],72,e);o.rich(357,[('“SO BIG!” FRIEND',YE)],86,e,glow=True)
    h=seg(t,DUR-.25,DUR-.05);o.rich(262,[('THIS MOON IS',WH)],96,h);o.rich(372,[('TRICKING YOU',YE)],112,h,glow=True);return im
SC=[s1,s3,s4,s5,s7,s8,s9,s12,s13]
def zoomim(im,z):
    return im if abs(z-1)<1e-3 else cv2.warpAffine(im,np.float32([[z,0,540*(1-z)],[0,z,900*(1-z)]]),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
_vg=(1-.30*np.clip((((xx-540)/760)**2+((yy-900)/1250)**2)-.55,0,1))[...,None]
_gn=[np.random.default_rng(i).normal(0,1.6,(H,W,1)).astype('f4') for i in range(6)]
def frame(t):
    i=sum(t>=c for c in CUT);o=O();TR=.17
    im=SC[i](t,o);z=1.
    # push-dissolve: outgoing keeps moving in, incoming settles
    for j,c in enumerate(CUT):
        if abs(t-c)<TR:
            w=ss((t-c+TR)/(2*TR));o2=O();other=j if i==j+1 else j+1;im2=SC[other](t,o2)
            A,B=(im2,im) if other==j else (im,im2);oa,ob=(o2,o) if other==j else (o,o2)
            A=np.asarray(oa.over(A)).astype('f4');B=np.asarray(ob.over(B)).astype('f4');im=zoomim(A,1+.16*w)*(1-w)+zoomim(B,1.10-.10*w)*w;o=O();break
    im=np.clip(im,0,255)*_vg+_gn[int(t*FPS)%6]
    tag(o,t);captions(o,t,1435 if t<k3 or t>=k13 else 1500);return o.over(im)
if __name__=='__main__':
    m=sys.argv[1]
    if m in('png','sheet'):
        ts=[float(x) for x in sys.argv[2].split(',')];I=[frame(x) for x in ts]
        if m=='png':[q.save(f'{sys.argv[3]}_{x:.2f}.jpg',quality=93) for q,x in zip(I,ts)]
        else:
            n=len(I);c=min(6,n);r=-(-n//c);S=Image.new('RGB',(c*330,r*587))
            for k,q in enumerate(I):S.paste(q.resize((324,576),Image.LANCZOS),(k%c*330,k//c*587))
            S.save(sys.argv[3],quality=90)
    else:
        a,b=int(sys.argv[2]),int(sys.argv[3]);p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-crf','15','-preset','fast','-pix_fmt','yuv420p',sys.argv[4]],stdin=subprocess.PIPE)
        for f in range(a,b):p.stdin.write(np.asarray(frame(f/FPS)).tobytes())
        p.stdin.close();p.wait()
