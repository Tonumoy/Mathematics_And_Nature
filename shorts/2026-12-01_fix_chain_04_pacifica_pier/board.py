import gl
from PIL import Image, ImageDraw, ImageFont, ImageFilter
FB='/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf'
import glob
xb=[f for f in glob.glob('/usr/share/fonts/truetype/google-fonts/Poppins-ExtraBold*.ttf')]
FX=xb[0] if xb else FB
W,H=1080,1920
def txt(im,parts,y,size=64,band=True):
    # parts: list of (text,color)
    d=ImageDraw.Draw(im); f=ImageFont.truetype(FX,size)
    tw=sum(d.textlength(t,font=f) for t,c in parts); x=(W-tw)/2
    if band:
        ov=Image.new('RGBA',im.size,(0,0,0,0)); od=ImageDraw.Draw(ov)
        od.rounded_rectangle([x-30,y-18,x+tw+30,y+size+28],24,fill=(5,12,20,150)); im.alpha_composite(ov)
        d=ImageDraw.Draw(im)
    for t,c in parts:
        d.text((x+3,y+3),t,font=f,fill=(0,0,0,160)); d.text((x,y),t,font=f,fill=c); x+=d.textlength(t,font=f)
def tag(im):
    d=ImageDraw.Draw(im); f=ImageFont.truetype(FB,30)
    d.rounded_rectangle([760,60,1040,112],20,fill=(5,12,20,170)); d.text((780,68),'FIX CHAIN #4',font=f,fill=(120,230,255))
def ring(im,c,r):
    ov=Image.new('RGBA',im.size,(0,0,0,0)); od=ImageDraw.Draw(ov)
    od.ellipse([c[0]-r,c[1]-r,c[0]+r,c[1]+r],outline=(60,220,255,230),width=7)
    ov=ov.filter(ImageFilter.GaussianBlur(1)); im.alpha_composite(ov)
Y=(255,214,0); Wt=(255,255,255)
base=dict(T=3,stormy=0.6,material=1)
beats=[
 ('0.0s  L01', dict(camPos=[200,40,-25],camTgt=[315,3,12],fov=1.2,waveH=7,waveX=322,breakAmt=0.5,plume=1.0,plumeC=[316,9,10],surf=0.8), [('This pier ',Wt),('fell.',Y),(' Why?',Wt)], (670,1010)),
 ('L04-05 wood + clam', dict(camPos=[150,16,-40],camTgt=[200,4,0],fov=1.5,material=0,worm=1,stormy=0.1,sunAng=0.7,T=1), [('Problem 1: a ',Wt),('clam',Y),(' eats wood',Wt)], None),
 ('L07 concrete', dict(camPos=[150,30,-80],camTgt=[230,4,0],fov=1.5,material=1,stormy=0.1,sunAng=0.8,T=2), [('Fix 2: ',Wt),('concrete',Y),(' + steel',Wt)], None),
 ('L08-09 rust', dict(camPos=[178,4,-13],camTgt=[189,2.5,-2.4],fov=1.4,material=1,rust=1,stormy=0.3,T=2), [('Problem 3: ',Wt),('rust',Y),(' cracks it',Wt)], None),
 ('L10-11 sea rise + wave', dict(camPos=[120,35,-110],camTgt=[260,3,0],fov=1.5,material=1,rust=0.6,seaRise=1.2,waveH=7,waveX=345,stormy=0.7,T=4,surf=0.4), [('Sea up ',Wt),('10 in',Y),(' since 1900',Wt)], None),
]
ims=[]
for name,u,parts,rc in beats:
    d=dict(base); d.update(u)
    im=gl.render(d,W,H).convert('RGBA')
    if rc: ring(im,rc,150)
    txt(im,parts,250 if rc else 1500,74 if rc else 60); tag(im)
    ims.append(im.convert('RGB')); print(name,'done',flush=True)
ims[0].save('frame0.png')
sheet=Image.new('RGB',(5*360+40,640),'black')
for i,im in enumerate(ims): sheet.paste(im.resize((360,640),Image.LANCZOS),(i*370,0))
sheet.save('storyboard.png')
