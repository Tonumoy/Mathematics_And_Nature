import map3d, ui, numpy as np, math
from PIL import Image, ImageDraw, ImageFilter
W,H=1080,1920
m=map3d.Map(W,H,ss=2)
def bg():
    y=np.linspace(0,1,H)[:,None]; x=np.linspace(-1,1,W)[None,:]
    r=np.sqrt(x**2*0.6+(y-0.45)**2)
    c0=np.array([26,31,42]); c1=np.array([7,8,12]); a=np.clip(r/0.95,0,1)[...,None]
    return Image.fromarray((c0*(1-a)+c1*a).astype('uint8'),'RGB').convert('RGBA')
def frame(grow, title=True, out='f0.png'):
    hts={n:0.07*s*(1+0.5*grow) for n,s in map3d.SEATS.items()}
    hl={n:0.45*grow for n in map3d.SEATS}
    im,M=m.render(hts, hl=hl, eye=(0.5,88,58), tgt=(0.5,0,2.0), fovy=31, hlCol=(0.95,0.68,0.25))
    b=bg(); a=im.split()[3].filter(ImageFilter.GaussianBlur(22)); sh=Image.new('RGBA',(W,H),(0,0,0,0)); sh.putalpha(a.point(lambda v:int(v*0.55)))
    b.alpha_composite(sh,(16,30)); b.alpha_composite(im)
    ov=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(ov)
    if title:
        ui.text_line(d,[("INDIA'S PARLIAMENT",ui.WH)],W/2,150,78)
        ui.text_line(d,[("GROWS ",ui.WH),("×1.5",ui.Y)],W/2,245,104)
    # hemicycle
    pts=ui.hemicycle_pos(816,W/2,1790,150,440,rows=12)
    n_new=int(round(273*grow))
    order=list(range(816))
    cols=[(205,212,222,255)]*543+[(255,184,51,255)]*n_new+[(255,255,255,30)]*(273-n_new)
    rng=np.random.default_rng(3); idx=rng.permutation(816)
    cc=[None]*816
    for k,i in enumerate(idx): cc[i]=cols[k]
    ui.draw_seats(d,pts,cc,5.5)
    ui.pill(d,'543 seats today',W/2-210,1830,30,fg=(215,220,230))
    ui.pill(d,'+ half more',W/2+215,1830,30,fg=ui.AMB)
    ui.pill(d,"DELIMITATION BILL 2026",W/2,410,30,fg=ui.CY,outline=ui.CY)
    b.alpha_composite(ov); b.convert('RGB').save(out)
frame(1.0)
Image.open('f0.png').resize((360,640),Image.LANCZOS).save('f0_small.png')
