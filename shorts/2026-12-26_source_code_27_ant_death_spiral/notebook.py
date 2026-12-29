"""Golden notebook page: ink figures that draw themselves on old squared paper.
sh fonts.sh ; python3 notebook.py still 3.0 out.jpg ; python3 notebook.py film out.mp4
Every frame depends on t alone, so a film can be split between workers.
Replace figure() and words(); keep page(), wobble() and compose()."""
import sys, math, os, subprocess, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
W, H, FPS, DUR = 1080, 1920, 30, 6.0
HERE = os.path.dirname(os.path.abspath(__file__))
INK, RED, SEPIA, BLUE = (26,16,10), (128,34,16), (84,52,24), (16,58,128)
BLACK_INK = np.array([232,244,250], 'f4')   # what the ink takes out of the light (r,g,b)
RED_INK = np.array([110,222,244], 'f4')
PETALS = 5                                  # the demo's one number
yy, xx = np.mgrid[0:H,0:W].astype('f4')
FONTS = {'head':'head.ttf', 'pen':'pen.ttf'}
def clamp(v): return max(0., min(1., v))
def ease(v): v = clamp(v); return v*v*(3-2*v)
def noise(seed, size):
    h, w = int(H/size)+2, int(W/size)+2
    return cv2.resize(np.random.default_rng(seed).normal(0,1,(h,w)).astype('f4'), (W,H), interpolation=cv2.INTER_CUBIC)
WX = [noise(20+i,26)+noise(40+i,9)*.45 for i in range(4)]
WY = [noise(60+i,26)+noise(80+i,9)*.45 for i in range(4)]
GRAIN = np.clip(1+noise(99,3)*.10+noise(98,11)*.09, .6, 1.25)[...,None]
def wobble(layer, k, a=1.):
    """a hand never draws a perfect line; k changes about 6 times a second"""
    return cv2.remap(layer, xx+WX[k%4]*a, yy+WY[k%4]*a, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
def page():
    n = noise(1,300)*.45+noise(2,120)*.30+noise(3,42)*.16
    r = np.sqrt(((xx-540)/800)**2+((yy-900)/1230)**2)
    v = np.clip(1.10-.42*r**2.2, 0, 1.2)+n*.075
    edge = np.minimum(np.minimum(xx,W-xx), np.minimum(yy,H-yy))+noise(8,60)*16+noise(9,22)*6
    burn = np.exp(-np.clip(edge,0,None)/34)[...,None]
    v = np.clip(v, .05, None)
    im = np.stack([238*v, 190*v**1.12, 104*v**1.45], -1)*(1-burn*np.array([.42,.55,.70],'f4'))
    g = np.zeros((H,W),'f4'); g[:,60::60] = 1; g[60::60,:] = 1
    im *= 1-(cv2.GaussianBlur(g,(0,0),.7)*1.6)[...,None]*np.array([.13,.17,.20],'f4')
    b = np.zeros((H,W),'f4')
    for m, w in ((34,4),(46,1)): cv2.rectangle(b,(m,m),(W-m,H-m),1.,w,cv2.LINE_AA)
    return np.clip(im*(1-wobble(b,0,2.2)[...,None]*.68), 0, 255).astype('f4')
def stroke(ink, pts, colour, width, upto=1.):
    """draw the first part of a path as ink"""
    n = max(2, int(len(pts)*clamp(upto)))
    m = np.zeros((H,W),'u1')
    cv2.polylines(m, [np.round(pts[:n]*16).astype('i4')], False, 255, width, cv2.LINE_AA, 4)
    ink += (m.astype('f4')/255)[...,None]*colour
def write(d, y, parts, size, font, u=1.):
    """parts = [(text, colour)], centred, written on from left to right"""
    if u <= 0: return
    f = ImageFont.truetype(os.path.join(HERE,FONTS[font]), size)
    dr = ImageDraw.Draw(d); tw = sum(dr.textlength(s,font=f) for s,_ in parts)
    layer = Image.new('RGBA',(W,H),(0,0,0,0)); e = ImageDraw.Draw(layer); x = (W-tw)/2
    left = x
    for s, c in parts: e.text((x,y), s, font=f, fill=c+(255,), anchor='ls'); x += e.textlength(s,font=f)
    if u < 1:
        cut = np.clip((left-20+(tw+60)*u-np.arange(W))/22, 0, 1)
        a = np.asarray(layer.getchannel('A')).astype('f4')*cut[None]
        layer.putalpha(Image.fromarray(a.astype('u1')))
    d.alpha_composite(layer)
def figure(ink, t):
    th = np.linspace(0, 2*math.pi, 1600)
    r = 360*np.cos(PETALS*th)
    P = np.stack([540+r*np.cos(th), 980+r*np.sin(th)], 1)
    c = np.stack([540+385*np.cos(th), 980+385*np.sin(th)], 1)
    stroke(ink, c, BLACK_INK*.45, 1, ease(t/1.0))
    for k in range(PETALS):
        a = k*2*math.pi/PETALS
        stroke(ink, np.array([[540,980],[540+385*math.cos(a),980+385*math.sin(a)]]), BLACK_INK*.4, 1) if t>.6+k*.1 else None
    stroke(ink, P, BLACK_INK, 5, ease((t-.8)/3.0)) if t>.8 else None
    stroke(ink, P*.94+np.array([540,980])*.06, RED_INK*.9, 2, ease((t-1.2)/3.0)) if t>1.2 else None
def words(d, t):
    write(d, 262, [('One line of maths',INK)], 92, 'head', t/.45)
    write(d, 365, [('draws a flower',RED)], 92, 'head', (t-.35)/.45)
    write(d, 1530, [('r = cos( ',INK),(str(PETALS),RED),(' × angle )',INK)], 84, 'pen', (t-1.0)/.7)
    write(d, 1610, [(f'{PETALS} petals',SEPIA)], 60, 'pen', (t-3.6)/.5)
PAGE = page()
def compose(ink, text, t):
    k = int(t*6)
    ink = wobble(ink, k, 1.25); ink = ink+cv2.GaussianBlur(ink,(0,0),1.6)*.30
    im = PAGE*np.exp(-np.clip(ink,0,520)/255*GRAIN*1.75)
    im = np.maximum(im, np.array(INK,'f4')*.8*(1-np.exp(-ink/255)))
    l = wobble(np.asarray(text).astype('f4'), k, .55)
    g = np.clip(l[...,3:]/255*.93*GRAIN, 0, 1)
    rgb = l[...,:3]
    return np.clip(im*(1-g)+rgb*g, 0, 255).astype('u1')
def frame(t):
    ink = np.zeros((H,W,3),'f4'); d = Image.new('RGBA',(W,H),(0,0,0,0))
    figure(ink, t); words(d, t); return compose(ink, d, t)
if __name__ == '__main__':
    if sys.argv[1] == 'still': Image.fromarray(frame(float(sys.argv[2]))).save(sys.argv[3], quality=93)
    else:
        p = subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-crf','16','-preset','fast','-pix_fmt','yuv420p',sys.argv[2]], stdin=subprocess.PIPE)
        for i in range(int(DUR*FPS)): p.stdin.write(frame(i/FPS).tobytes())
        p.stdin.close(); sys.exit(p.wait())
