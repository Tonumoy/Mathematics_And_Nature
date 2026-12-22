"""FC8 overlays on 3D frames -> raw RGB to stdout.  python3 comp.py a b | ffmpeg ...   or  python3 comp.py --png t1,t2,..."""
import sys, math, json, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import tl
from tl import KW as k, TOTAL, pr, lerp
W, H, FPS = 1080, 1920, 30
FB = '/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf'
FM = '/usr/share/fonts/truetype/google-fonts/Poppins-Medium.ttf'
Y=(255,214,0); WH=(255,255,255); CY=(90,225,255); RED=(255,90,80); GRN=(90,230,140); AMB=(255,170,60)
_fc={}
def F(s,p=FB):
    if (p,s) not in _fc: _fc[(p,s)]=ImageFont.truetype(p,s)
    return _fc[(p,s)]
def fade(t,a,b,fi=0.25,fo=0.25): return pr(t,a,a+fi)*(1-pr(t,b-fo,b))
def rich(d,x,y,parts,size,alpha=255):
    f=F(size); tw=sum(d.textlength(s,font=f) for s,_ in parts); cx=x-tw/2
    for s,c in parts:
        d.text((cx,y),s,font=f,fill=c+(int(alpha),),anchor='lm',stroke_width=2,stroke_fill=(0,0,0,int(alpha*0.7))); cx+=d.textlength(s,font=f)
    return tw
def band(d,cx,cy,w,h,a,r=26,col=(6,10,12)): d.rounded_rectangle((cx-w/2,cy-h/2,cx+w/2,cy+h/2),r,fill=col+(int(a),))
def pill(d,x,y,text,col,a,size=34):
    f=F(size); tw=d.textlength(text,font=f); pad=22; w=tw+pad*2+26
    x=min(max(x,45+w/2),1035-w/2)
    d.rounded_rectangle((x-w/2,y-size*0.85,x+w/2,y+size*0.85),size*0.85,fill=(8,12,14,int(205*a/255)),outline=col+(int(a),),width=3)
    d.ellipse((x-w/2+pad-4,y-8,x-w/2+pad+12,y+8),fill=col+(int(a),))
    d.text((x-w/2+pad+26,y),text,font=f,fill=WH+(int(a),),anchor='lm')
def icon(d,x,y,r,kind,a):
    col=RED if kind=='!' else GRN
    d.ellipse((x-r,y-r,x+r,y+r),fill=col+(int(a),))
    if kind=='!':
        d.rounded_rectangle((x-r*0.13,y-r*0.6,x+r*0.13,y+r*0.15),r*0.1,fill=WH+(int(a),)); d.ellipse((x-r*0.15,y+r*0.32,x+r*0.15,y+r*0.62),fill=WH+(int(a),))
    else:
        d.line([(x-r*0.45,y),(x-r*0.1,y+r*0.38),(x+r*0.5,y-r*0.4)],fill=WH+(int(a),),width=max(3,int(r*0.22)),joint='curve')
# ---------- captions (key word yellow)
CAP=[('cancer',None,None),
 (k['y1962']-0.1,10.45,[("1960s: ",WH),("taxol",Y),(" found in yew bark",WH)]),
 (10.55,k['prob1']-0.2,[("Stops cancer cells ",WH),("multiplying",Y)]),
 (k['prob1']-0.1,k['patient']-0.2,[("10 kg of bark = just ",WH),("1 gram",Y)]),
 (k['patient']-0.1,k['peel']-0.2,[("1 patient = ",WH),("3 to 6 old trees",Y)]),
 (k['peel']-0.1,k['fix1']-0.2,[("Peeling the bark ",WH),("kills the tree",RED)]),
 (k['fix1']-0.1,k['chemists']-0.2,[("Fix: use the ",WH),("needles",GRN),(" (they grow back)",WH)]),
 (k['chemists']-0.1,k['prob2']-0.2,[("Needle molecule ",WH),("+ chemistry = taxol",Y)]),
 (k['prob2']-0.1,k['now']-0.2,[("Many slow, ",WH),("costly",RED),(" steps",WH)]),
 (k['now']-0.1,k['moved']-0.2,[("2026: the yew's ",WH),("full recipe",Y)]),
 (k['moved']-0.1,k['leaves']-0.2,[("20+ yew genes into a ",WH),("tobacco plant",GRN)]),
 (k['leaves']-0.1,k['yes']-0.2,[("Leaves made taxol. ",WH),("No tree cut",GRN)]),
 (k['yes']-0.1,k['lab']-0.2,[("Yes, ",WH),("tobacco",Y),(", making a cancer drug",WH)]),
 (k['lab']-0.1,k['from']-0.2,[("Still a ",WH),("lab test",AMB),(", not a medicine yet",WH)]),
 (k['from']-0.1,k['send']-0.15,[("From cutting trees to ",WH),("growing leaves",GRN)]),
 (k['send']-0.1,TOTAL-0.75,[("Send this to someone who ",WH),("loves trees",Y)])]
def captions(d,t):
    for a,b,parts in CAP:
        if parts is None: continue
        al=255*fade(t,a,b,0.15,0.2)
        if al<2: continue
        f=F(46); tw=sum(d.textlength(x,font=f) for x,_ in parts)
        sz=46 if tw<940 else int(46*940/tw)
        tw=sum(d.textlength(x,font=F(sz)) for x,_ in parts)
        band(d,540,1500,tw+70,94,175*al/255); rich(d,540,1500,parts,sz,al)
# ---------- chain HUD
NODES=[('!','BARK',k['prob1']),('✓','NEEDLES',k['fix1']),('!','STEPS',k['prob2']),('✓','RECIPE',k['now'])]
def hud(d,t):
    a0=pr(t,k['prob1']-0.4,k['prob1'])*(1-pr(t,TOTAL-2.2,TOTAL-1.2))
    if a0<0.01: return
    xs=[200,420,640,860]; y=250
    for i,(kind,lab,t0) in enumerate(NODES):
        a=255*a0*pr(t,t0-0.1,t0+0.3)
        if a<2: continue
        if i>0: d.line([(xs[i-1]+30,y),(xs[i]-30,y)],fill=(255,255,255,int(a*0.6)),width=3)
        pulse=1+0.25*math.exp(-((t-t0)*3)**2)
        icon(d,xs[i],y,int(24*pulse),'!' if kind=='!' else 'v',a)
        d.text((xs[i],y+44),lab,font=F(26),fill=WH+(int(a*0.9),),anchor='mm',stroke_width=2,stroke_fill=(0,0,0,int(a*0.6)))
def tag(d):
    d.text((925,175),"FIX CHAIN #8",font=F(30),fill=(255,255,255,215),anchor='rm',stroke_width=2,stroke_fill=(0,0,0,150))
# ---------- projection (matches shader camera)
def proj(u,P):
    ro=np.array(u['camPos']); tg=np.array(u['camTgt']); fw=tg-ro; fw/=np.linalg.norm(fw)
    rt=np.cross(fw,[0,1,0]); rt/=np.linalg.norm(rt); up=np.cross(rt,fw)
    v=np.array(P,float)-ro; z=v@fw
    if z<0.1: return None
    ux=(v@rt)/z*u['fov']; uy=(v@up)/z*u['fov']
    return (540+ux*H, 960-uy*H, z)
# ---------- molecule (PubChem CID 36314 SMILES -> RDKit 3D)
MOL=json.load(open('taxol3d.json'))
AT=np.array([a[1:] for a in MOL['atoms']]); AT-=AT.mean(0); SYM=[a[0] for a in MOL['atoms']]; SIDE=set(MOL['side'])
COLS={'C':(70,78,84),'O':(235,70,60),'N':(80,130,255),'H':(225,230,235)}
RAD={'C':0.34,'O':0.34,'N':0.34,'H':0.2}
_sprite={}
def sphere(r,col):
    key=(r,col)
    if key in _sprite: return _sprite[key]
    s=int(r*2+4); yy,xx=np.mgrid[0:s,0:s]; cx=cy=s/2; dx=(xx-cx)/r; dy=(yy-cy)/r; rr=dx*dx+dy*dy
    m=np.clip(1-rr,0,1); nz=np.sqrt(m); lam=np.clip(-0.5*dx-0.6*dy+0.62*nz,0,1)
    spec=np.clip(-0.5*dx-0.6*dy+0.62*nz,0,1)**30
    c=np.array(col)/255.; img=np.zeros((s,s,4))
    for i in range(3): img[...,i]=np.clip(c[i]*(0.28+0.85*lam)+spec*0.8,0,1)
    img[...,3]=np.clip((1-rr)*r*1.5,0,1)
    im=Image.fromarray((img*255).astype(np.uint8),'RGBA'); _sprite[key]=im; return im
def molecule(img,t,cx,cy,scale,alpha,sidein=1.0):
    ang=t*0.55; ca,sa=math.cos(ang),math.sin(ang); tilt=0.35
    R1=np.array([[ca,0,sa],[0,1,0],[-sa,0,ca]]); R2=np.array([[1,0,0],[0,math.cos(tilt),-math.sin(tilt)],[0,math.sin(tilt),math.cos(tilt)]])
    P=AT@R1.T@R2.T
    off=np.zeros_like(P)
    if sidein<1:
        for i in SIDE: off[i]=np.array([6.0,3.0,0])*(1-sidein)
    P=P+off
    lay=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(lay)
    persp=lambda p:(cx+p[0]*scale*(1+p[2]*0.03), cy-p[1]*scale*(1+p[2]*0.03))
    for a,b in MOL['bonds']:
        if sidein<0.05 and ((a in SIDE)!=(b in SIDE)): continue
        pa,pb=persp(P[a]),persp(P[b]); z=(P[a][2]+P[b][2])/2
        sh=int(150+60*np.clip(z/6,-1,1))
        d.line([pa,pb],fill=(sh,sh,sh+10,int(alpha*0.9)),width=max(3,int(scale*0.11)))
    order=np.argsort(P[:,2])
    for i in order:
        s=SYM[i]; r=RAD[s]*scale*(1+P[i][2]*0.03)
        a=alpha*(1 if (i not in SIDE or sidein>0.02) else 0)
        if a<3: continue
        sp=sphere(int(max(r,2)),COLS[s])
        if a<250: sp=sp.copy(); sp.putalpha(sp.getchannel('A').point(lambda v:int(v*a/255)))
        x,y=persp(P[i]); lay.alpha_composite(sp,(int(x-sp.width/2),int(y-sp.height/2)))
    img.alpha_composite(lay)
SHOW_A1=True
def mol_panel(img,d,t):
    a1=(1 if SHOW_A1 else 0)*fade(t,k['taxol']-0.2,k['prob1']-0.3,0.35,0.3); a2=fade(t,k['chemists']-0.1,k['prob2']-0.2,0.35,0.3)
    a=max(a1,a2)
    if a<0.01: return
    gl=Image.new('RGBA',(W,H),(0,0,0,0)); g=ImageDraw.Draw(gl)
    g.rounded_rectangle((150,560,930,1300),60,fill=(4,10,12,int(170*a)),outline=(90,225,255,int(120*a)),width=3)
    img.alpha_composite(gl)
    sidein=1.0 if a1>=a2 else pr(t,k['molecule']+0.4,k['taxol2']+0.2)
    molecule(img,t,540,930,34,255*a,sidein)
    d2=ImageDraw.Draw(img)
    if a1>=a2:
        rich(d2,540,620,[("TAXOL",Y),("  C47H51NO14",WH)],40,255*a)
        d2.text((540,1255),"113 atoms · real PubChem data (CID 36314)",font=F(26,FM),fill=(200,235,245,int(230*a)),anchor='mm')
    else:
        lab=[("Needle molecule",GRN)] if sidein<0.6 else [("+ side piece = ",WH),("TAXOL",Y)]
        rich(d2,540,620,lab,40,255*a)
        d2.text((540,1255),"chemists attach the side piece",font=F(26,FM),fill=(200,235,245,int(230*a)),anchor='mm')
def math_card(d,t):
    a=fade(t,k['tenkilo']-0.2,k['peel']-0.2,0.3,0.3)
    if a<0.01: return
    band(d,540,470,880,190,190*a)
    rich(d,540,420,[("10 kg bark",WH),("  =  ",CY),("1 g taxol",Y)],48,255*a)
    if t>k['patient']-0.2:
        b=255*a*pr(t,k['patient']-0.2,k['patient']+0.2)
        rich(d,540,500,[("1 patient ≈ 2 g ≈ ",WH),("20 kg of bark",Y)],38,b)
        # tree icons counting 1..6
    n=0
    if t>k['patient']: n=min(6,int(1+(t-k['patient'])/((k['six']-k['patient'])/5.0)))
    for i in range(n):
        x=540-5*55/2+i*55; y=620; c=(90,200,110) if i<3 else (180,200,120)
        aa=int(255*a*(1 if i<3 else 0.8))
        d.polygon([(x,y-38),(x-20,y+6),(x+20,y+6)],fill=c+(aa,)); d.rectangle((x-4,y+6,x+4,y+20),fill=(140,80,50,aa))
def steps(d,t):
    a=fade(t,k['prob2']-0.1,k['now']-0.1,0.25,0.3)
    if a<0.01: return
    n=min(12,int((t-k['prob2'])*5)+1)
    for i in range(n):
        x=150+(i%6)*156; y=470+(i//6)*120
        aa=int(255*a)
        d.rounded_rectangle((x-60,y-44,x+60,y+44),18,fill=(10,14,18,int(200*a)),outline=RED+(aa,),width=3)
        d.text((x,y),f"step {i+1}",font=F(28),fill=WH+(aa,),anchor='mm')
    if n>=12: d.text((540,730),"…and more",font=F(34),fill=WH+(int(255*a),),anchor='mm',stroke_width=2,stroke_fill=(0,0,0,150))
def genes(img,d,t,u):
    a=fade(t,k['recipe']-0.4,k['leaves']+0.3,0.3,0.4)
    if a<0.01: return
    n=int(min(20,max(0,(t-k['recipe']+0.3)/(k['twenty']-k['recipe']+0.3)*20)))
    lab=f"{n}+" if n>=20 else f"{n}"
    band(d,540,470,640,120,190*a)
    rich(d,540,470,[("yew genes moved: ",WH),(lab,Y)],46,255*a)
    # chips flying from canopy to plant
    src=proj(u,(0,5.2,0)); dst=proj(u,(2.3,0.9*max(u['tobacco'],0.3),2.6))
    if src and dst:
        gl=Image.new('RGBA',(W,H),(0,0,0,0)); g=ImageDraw.Draw(gl)
        for i in range(14):
            ph=((t*0.7+i/14.0)%1.0)
            if t<k['moved']: ph*=0.3
            x=lerp(src[0],dst[0],ph)+40*math.sin(i*2.1+t*3); y=lerp(src[1],dst[1],ph)-120*math.sin(ph*math.pi)
            r=9
            if y<590 or y>1430: continue
            g.ellipse((x-r,y-r,x+r,y+r),fill=(120,255,170,int(220*a)))
        gb=gl.filter(ImageFilter.GaussianBlur(8)); img.alpha_composite(gb); img.alpha_composite(gl)
def leafglow(img,t,u):
    a=u['leafGlow']
    if a<0.02: return
    c=proj(u,(2.3,0.7,2.6))
    if not c: return
    gl=Image.new('RGBA',(W,H),(0,0,0,0)); g=ImageDraw.Draw(gl)
    rr=int(1500/c[2])
    g.ellipse((c[0]-rr*0.6,c[1]-rr*0.45,c[0]+rr*0.6,c[1]+rr*0.45),fill=(255,200,80,int(40*a)))
    for i in range(26):
        ph=(t*0.35+i*0.137)%1.0
        x=c[0]+math.sin(i*7.3)*rr*0.8; y=c[1]+rr*0.5-ph*rr*1.8
        s=4+3*math.sin(i); g.ellipse((x-s,y-s,x+s,y+s),fill=(255,220,120,int(200*a*(1-ph))))
    img.alpha_composite(gl.filter(ImageFilter.GaussianBlur(14))); img.alpha_composite(gl.filter(ImageFilter.GaussianBlur(2)))
def rings(d,t,u):
    # frame 0: cyan pill on the yew; "no tree cut" green ring
    a=255*(1-pr(t,k['tree1']-0.2,k['tree1']+0.3))
    a=max(a,255*pr(t,TOTAL-0.9,TOTAL-0.6))
    if a>2:
        c=proj(u,(0,1.0,0))
        if c: pill(d,c[0],min(c[1]+40,1380),"PACIFIC YEW",CY,a,32)
    b=255*fade(t,k['notree']-0.1,k['yes']+0.2,0.2,0.3)
    if b>2:
        c=proj(u,(0,1.3,0))
        if c:
            r=min(int(1700/c[2]),(c[1]-340)); d.ellipse((c[0]-r*0.5,c[1]-r,c[0]+r*0.5,c[1]+r),outline=GRN+(int(b),),width=6)
            icon(d,c[0]+r*0.6,c[1]-r*0.7,30,'v',b)
def still_open(d,t):
    a=fade(t,k['lab']-0.2,k['from']-0.1,0.25,0.3)
    if a<0.01: return
    band(d,540,470,760,170,205*a,col=(20,14,4))
    d.rounded_rectangle((160,385,920,555),26,outline=AMB+(int(255*a),),width=3)
    d.text((540,435),"STILL OPEN",font=F(40),fill=AMB+(int(255*a),),anchor='mm')
    d.text((540,500),"first lab test · Nature Chem. Biol. 2026",font=F(30,FM),fill=WH+(int(235*a),),anchor='mm')
def year(d,t):
    a=fade(t,k['y1962']-0.2,k['taxol']-0.3,0.2,0.3)
    if a>0.01: pill(d,540,470,"1962 · USA",AMB,255*a,40)
def hook(d,t):
    a=255*max(1-pr(t,k['cancer']+0.6,k['tree1']),pr(t,TOTAL-0.9,TOTAL-0.6))
    if a<2: return
    band(d,540,400,900,200,150*a/255)
    rich(d,540,350,[("THIS TREE",WH)],84,a)
    rich(d,540,448,[("FIGHTS ",WH),("CANCER",Y)],84,a)
def frame(t,base):
    u=tl.uni(t)
    img=base.resize((W,H),Image.LANCZOS).convert('RGB')
    # bloom
    arr=np.asarray(img).astype(np.float32); br=np.clip(arr-170,0,255)*1.4
    bl=Image.fromarray(br.astype(np.uint8)).filter(ImageFilter.GaussianBlur(24))
    arr=np.clip(arr+np.asarray(bl).astype(np.float32)*0.55,0,255)
    img=Image.fromarray(arr.astype(np.uint8)).convert('RGBA')
    leafglow(img,t,u)
    lay=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(lay)
    tag(d); hud(d,t); rings(d,t,u); math_card(d,t); steps(d,t); still_open(d,t); hook(d,t)
    img.alpha_composite(lay)
    genes(img,ImageDraw.Draw(img),t,u)
    mol_panel(img,ImageDraw.Draw(img),t)
    cl=Image.new('RGBA',(W,H),(0,0,0,0)); captions(ImageDraw.Draw(cl),t); img.alpha_composite(cl)
    return img.convert('RGB')
if __name__=='__main__':
    if sys.argv[1]=='--png':
        for ts in sys.argv[2].split(','):
            t=float(ts); f=int(round(t*FPS))
            import os
            p=f'fr/{f:05d}.jpg'
            base=Image.open(p) if os.path.exists(p) else __import__('gl').render(tl.uni(t),540,960)
            frame(t,base).save(f'c_{t:05.1f}.png')
    else:
        a,b=int(sys.argv[1]),int(sys.argv[2]); out=sys.stdout.buffer
        for f in range(a,b): out.write(frame(f/FPS,Image.open(f'fr/{f:05d}.jpg')).tobytes())
