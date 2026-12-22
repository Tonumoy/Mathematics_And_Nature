import numpy as np, cv2, json, sys, math, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import mesh
W, H, FPS = 1080, 1920, 30
DUR = 58.9
FB = '/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf'
F = {s: ImageFont.truetype(FB, s) for s in (28, 34, 40, 46, 56, 64, 96, 112)}
CY, YEL, RED, GRN, WHT = (80, 230, 255), (255, 214, 64), (255, 80, 70), (90, 235, 130), (255, 255, 255)
words = json.load(open('words_new.json'))

# ---------- real Roman galactic-centre mosaic (NASA/STScI) ----------
cv2.setNumThreads(8)
src = cv2.cvtColor(cv2.imread('gc_12.jpg', cv2.IMREAD_COLOR), cv2.COLOR_BGR2RGB)
PYR = [src]
while PYR[-1].shape[1] > 1500:
    PYR.append(cv2.resize(PYR[-1], (PYR[-1].shape[1]//2, PYR[-1].shape[0]//2), interpolation=cv2.INTER_AREA))
SH, SW = src.shape[:2]

def view(cx, cy, vw, ow=W, oh=H):
    """cx,cy in source px; vw = source px across output width."""
    scale = vw/ow
    lvl = 0
    while lvl+1 < len(PYR) and scale/2**(lvl+1) >= 1.0: lvl += 1
    img = PYR[lvl]; f = 2**lvl; s = scale/f
    M = np.array([[1/s, 0, ow/2-(cx/f)/s], [0, 1/s, oh/2-(cy/f)/s]], np.float32)
    return cv2.warpAffine(img, M, (ow, oh), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0))

CORE = (SW*0.40, SH*0.615)   # Sgr A* region (bright orange core)
FULLW = SW*1.05

def ease(x): x = min(max(x, 0), 1); return x*x*(3-2*x)
def lerp(a, b, x): return a+(b-a)*x
def seg(t, a, b): return ease((t-a)/(b-a)) if b > a else float(t >= a)

# ---------- telescope (NASA 3D model, own lighting) ----------
mesh.setup()
BASE = mesh.rot('z', 0.55)@mesh.rot('y', 0.35)
def tele(size, yaw=0.0, eye=(11, 5, -3), cold=0.0, fov=0.5, key=(0.4, 0.6, -0.7)):
    M = mesh.rot('y', yaw)@BASE
    return mesh.render(size, size, M, eye, (0, 0, 0), fov=fov, ss=2, key=key, rim=(-0.7, 0.5, 0.6), coldGlow=cold)

# ---------- text helpers ----------
def ctext(d, y, s, f, fill, x=None):
    w = d.textlength(s, font=f); d.text(((W-w)/2 if x is None else x, y), s, font=f, fill=fill)
def pill(L, x, y, s, f, fg=CY, bg=(0, 0, 0, 160), center=False):
    d = ImageDraw.Draw(L); w = d.textlength(s, font=f); h = f.size
    if center: x = (W-w)/2
    d.rounded_rectangle([x-22, y-10, x+w+22, y+h+18], 30, fill=bg); d.text((x, y-2), s, font=f, fill=fg)

def caption(L, t):
    """key words of the current line, 1-2 yellow words, dark band."""
    lines = CAPS
    cur = None
    for a, b, txt, hi in lines:
        if a <= t < b: cur = (txt, hi)
    if not cur: return
    txt, hi = cur
    d = ImageDraw.Draw(L); f = F[56]
    parts = txt.split(' '); ws = [d.textlength(p+' ', font=f) for p in parts]; tw = sum(ws)
    y = 1400
    d.rounded_rectangle([(W-tw)/2-30, y-14, (W+tw)/2+20, y+80], 26, fill=(0, 0, 0, 170))
    x = (W-tw)/2
    for p, w in zip(parts, ws):
        d.text((x, y), p, font=f, fill=YEL if p.strip('.,?!').upper() in hi else WHT); x += w

def ws(word, n=1):
    c = [w['s'] for w in words if w['t'].strip('.,?!').lower() == word.lower()]
    return c[n-1]
T = dict(nasa=ws("NASA's"), how=ws('how'),
         p1=ws('Problem', 1), roman2=ws('Roman', 2), so1=ws('So', 1), p2=ws('Problem', 2), so2=ws('So', 2), like1=ws('Like', 1),
         p3=ws('Problem', 3), warm=ws('Warm'), so3=ws('So', 3), shade=ws('shade'), p4=ws('Problem', 4), so4=ws('So', 4), like2=ws('Like', 2),
         tw=ws('Twenty-eight'), at=ws('At'), andn=ws('And'), every=ws('Every'))
json.dump(T, open('timeline.json', 'w'), indent=1)
CAPS = [
 (T['nasa'], T['how'], 'TAKEN IN LESS THAN A DAY', {'DAY'}),
 (T['how'], T['p1'], '4 PROBLEMS. 4 FIXES.', {'4'}),
 (T['p1'], T['roman2'], 'HUBBLE: A STRAW-SIZED VIEW', {'STRAW-SIZED'}),
 (T['roman2'], T['so1'], 'SAME MIRROR. 18 CAMERA SENSORS', {'18'}),
 (T['so1'], T['p2'], '~100x MORE SKY PER SHOT', {'~100x'}),
 (T['p2'], T['so2'], 'DUST HIDES THE MIDDLE', {'DUST'}),
 (T['so2'], T['p3'], 'INFRARED SEES THROUGH DUST', {'INFRARED'}),
 (T['p3'], T['so3'], 'WARM THINGS GLOW IN INFRARED', {'GLOW'}),
 (T['so3'], T['p4'], 'A MILLION MILES OUT, IN SHADE', {'MILLION'}),
 (T['p4'], T['so4'], 'STARS DROWN OUT PLANETS', {'DROWN'}),
 (T['so4'], T['tw'], 'A TINY COVER BLOCKS THE STAR', {'COVER'}),
 (T['tw'], T['at'], '10 BILLION PIXELS', {'10'}),
]

def hud(L, t):
    """4 chain nodes, red ! -> green tick when each fix lands."""
    if t < T['how'] or t >= T['every']: return
    d = ImageDraw.Draw(L)
    fixes = [T['roman2'], T['so2'], T['so3'], T['so4']]
    probs = [T['p1'], T['p2'], T['p3'], T['p4']]
    a = seg(t, T['how'], T['how']+0.5)
    x0, y0, gap = 120, 165, 150
    for i in range(4):
        x = x0+i*gap
        if i < 3: d.line([x+30, y0+30, x+gap-30, y0+30], fill=(255, 255, 255, int(90*a)), width=3)
        done = t >= fixes[i]; act = probs[i] <= t
        col = GRN if done else (RED if act else (120, 120, 130))
        d.ellipse([x, y0, x+60, y0+60], fill=(0, 0, 0, int(180*a)), outline=col+(int(255*a),), width=4)
        if done: d.line([x+16, y0+32, x+27, y0+43, x+45, y0+19], fill=col+(int(255*a),), width=6)
        else: d.text((x+30, y0+30), '!' if act else str(i+1), font=F[34], fill=col+(int(255*a),), anchor='mm')

def tag(L):
    d = ImageDraw.Draw(L); s = 'FIX CHAIN #6'; w = d.textlength(s, font=F[28])
    d.rounded_rectangle([W-w-100, 165, W-50, 215], 25, fill=(0, 0, 0, 150), outline=CY, width=2)
    d.text((W-w-75, 169), s, font=F[28], fill=CY)

def counter(L, t, val, label, y=230, sub=None, big=112):
    d = ImageDraw.Draw(L)
    d.rounded_rectangle([90, y-20, 990, y+250], 36, fill=(0, 0, 0, 120))
    if sub: ctext(d, y, sub, F[64], WHT)
    ctext(d, y+70, val, F[big], YEL)
    ctext(d, y+190, label, F[46], WHT)

# ---------- frame 0 composition (also the last frame) ----------
TEL0 = None
def frame0(t_yaw=0.0):
    bg = view(SW*0.47, SH*0.52, SW*0.56)
    im = Image.fromarray(bg).convert('RGBA')
    # telescope hero lower-right, glow
    tel = tele(900, yaw=t_yaw)
    a = np.array(tel)[:, :, 3].astype(np.float32)/255
    g = cv2.GaussianBlur(a, (0, 0), 30)*0.45
    glow = np.zeros((900, 900, 4), np.uint8); glow[..., :3] = (255, 175, 95); glow[..., 3] = (np.clip(g, 0, 1)*255).astype(np.uint8)
    im.alpha_composite(Image.fromarray(glow), (220, 760)); im.alpha_composite(tel, (220, 760))
    return im

def ring(L, cx, cy, r):
    R = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(R)
    d.ellipse([cx-r, cy-r, cx+r, cy+r], outline=CY+(255,), width=5)
    L.alpha_composite(R.filter(ImageFilter.GaussianBlur(8))); L.alpha_composite(R)

def overlay0(L, t):
    counter(L, t, '300,000,000', 'STARS', sub='ONE PHOTO.', y=270)
    pill(L, 0, 1640-150, "NASA's new Roman telescope", F[34], center=True)

# ---------- scene builders ----------
FOOT = None
def roman_footprint(cx, cy, scale):
    """18 detectors in Roman's 6x3 curved layout; returns list of rects."""
    rects = []
    dw, dh, gx, gy = 1.0, 1.0, 0.12, 0.16
    for col in range(6):
        off = [0.55, 0.2, 0.0, 0.0, 0.2, 0.55][col]
        for row in range(3):
            x = (col-2.5)*(dw+gx); y = (row-1)*(dh+gy)+off
            rects.append((cx+(x-dw/2)*scale, cy+(y-dh/2)*scale, cx+(x+dw/2)*scale, cy+(y+dh/2)*scale))
    return rects

def visible_sim(rgb):
    """what our eyes would see: dust blocks most light (simulated)."""
    f = rgb.astype(np.float32)/255
    lum = f.mean(2)
    red = f[:, :, 0]-f[:, :, 2]
    dust = np.clip((red*2.2+0.25)-lum*0.6, 0, 1)
    dust = cv2.GaussianBlur(dust, (0, 0), 6)
    v = f*(1-0.9*dust[..., None])*0.8
    v[:, :, 0] *= 0.9; v[:, :, 2] *= 0.85
    return (np.clip(v, 0, 1)*255).astype(np.uint8)

STARS = None
def bright_star(t, blocked):
    """illustration: a star with glare and three faint planets."""
    base = view(SW*0.70, SH*0.22, 2600).astype(np.float32)*0.35
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    cx, cy = W/2, 760
    r = np.sqrt((xx-cx)**2+(yy-cy)**2)+1
    glare = (1-blocked*0.97)*(60000/(r**1.6))+ (1-blocked*0.97)*0.6*np.exp(-(r/220)**2)*255
    spikes = (1-blocked*0.97)*80*(np.exp(-((xx-cx)/3)**2)*np.exp(-np.abs(yy-cy)/380)+np.exp(-((yy-cy)/3)**2)*np.exp(-np.abs(xx-cx)/380))
    img = base+np.stack([glare+spikes]*3, -1)*np.array([1.0, 0.95, 0.88])
    # planets (always there, only visible when glare is gone)
    for (px, py, b) in [(cx+150, cy-60, 120), (cx-230, cy+110, 90), (cx+60, cy+300, 70)]:
        pr = np.sqrt((xx-px)**2+(yy-py)**2)
        img += (b*np.exp(-(pr/5)**2))[..., None]*np.array([0.8, 0.9, 1.0])
    return np.clip(img, 0, 255).astype(np.uint8)

def frame(t):
    L = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    if t < T['p1'] or t >= T['every']:
        im = frame0(t_yaw=0.0 if (t < 0.01 or t > DUR-0.05) else 0.18*math.sin(t/DUR*2*math.pi))
        if t >= T['every']:
            pass
        else:
            # slow push-in during hook
            pass
        overlay0(L, t)
        if T['how'] <= t < T['p1']: pass
    elif t < T['p2']:
        # P1 + F1 on the real image
        z = lerp(FULLW*0.62, 2400, seg(t, T['p1'], T['p1']+1.5))
        bg = view(CORE[0], CORE[1]-SH*0.05, z).astype(np.float32)
        cx, cy = W/2, 820
        scale = 70*seg(t, T['so1'], T['so1']+1.4)+0.0001
        rects = roman_footprint(cx, cy, 70) if t >= T['so1'] else []
        mask = np.zeros((H, W), np.float32)
        hb = 15  # Hubble box half-size: (2*15)^2 = 900 px^2 ~ 1/100 of 18 x 70^2 = 88,200 px^2
        hub_area = (2*hb)**2
        if t < T['so1']:
            cv2.rectangle(mask, (int(cx-hb), int(cy-hb)), (int(cx+hb), int(cy+hb)), 1, -1)
        else:
            k = seg(t, T['so1'], T['so1']+1.4)
            for (x0, y0, x1, y1) in roman_footprint(cx, cy, lerp(18, 70, k)):
                cv2.rectangle(mask, (int(x0), int(y0)), (int(x1), int(y1)), 1, -1)
        dim = 0.3+0.7*mask
        bg = (bg*dim[..., None]).astype(np.uint8)
        im = Image.fromarray(bg).convert('RGBA'); d = ImageDraw.Draw(L)
        d.rectangle([cx-hb, cy-hb, cx+hb, cy+hb], outline=RED+(255,), width=3)
        if t < T['so1']: d.ellipse([cx-70, cy-70, cx+70, cy+70], outline=RED+(160,), width=3)
        if t < T['so1']: pill(L, 0, cy+100, "HUBBLE'S VIEW (TO SCALE)", F[34], fg=RED, center=True)
        if t >= T['so1']:
            k = seg(t, T['so1'], T['so1']+1.4)
            for (x0, y0, x1, y1) in roman_footprint(cx, cy, lerp(18, 70, k)):
                d.rectangle([x0, y0, x1, y1], outline=GRN+(255,), width=3)
            pill(L, 0, 1170, "ROMAN'S VIEW: 18 SENSORS", F[34], fg=GRN, center=True)
        # hero in the corner with sensors lighting up
        tl = tele(420, yaw=0.3)
        im.alpha_composite(tl, (640, 1480-420+60))
        if t >= T['roman2']:
            pass
    elif t < T['p3']:
        # dust: simulated visible vs real infrared wipe
        cxs, cys = CORE[0]-200, CORE[1]-500
        z = lerp(3400, 3000, seg(t, T['p2'], T['p3']))
        real = view(cxs, cys, z)
        vis = visible_sim(real)
        k = seg(t, T['so2'], T['so2']+2.2)
        edge = int(lerp(-20, H+20, k))
        out = vis.copy(); out[:max(edge, 0)] = real[:max(edge, 0)]
        im = Image.fromarray(out).convert('RGBA'); d = ImageDraw.Draw(L)
        if 0 < edge < H:
            d.line([0, edge, W, edge], fill=CY+(255,), width=4)
        if t < T['so2'] + 0.6:
            pill(L, 0, 1170, 'VISIBLE LIGHT (SIMULATED)', F[34], fg=WHT, center=True)
        if t >= T['so2']:
            pill(L, 0, 300, 'INFRARED · REAL ROMAN IMAGE', F[34], fg=CY, center=True)
    elif t < T['p4']:
        # P3/F3: telescope glows warm, then flies far out into shade
        k_glow = seg(t, T['warm'], T['warm']+1.2)*(1-seg(t, T['so3']+0.3, T['so3']+1.8))
        k_out = seg(t, T['so3'], T['shade'])
        bg = view(SW*0.72, SH*0.36, 5200).astype(np.float32)*lerp(0.45, 0.6, k_out)
        im = Image.fromarray(bg.astype(np.uint8)).convert('RGBA'); d = ImageDraw.Draw(L)
        size = int(lerp(980, 520, k_out))
        tl = tele(size, yaw=0.5*k_out, cold=0.9*k_glow)
        x = int(lerp((W-size)/2, W-size-40, k_out)); y = int(lerp(560, 640, k_out))
        if k_out > 0.01:
            # Sun and Earth far away (left), shade side faces them
            sx, sy = int(lerp(-200, 120, k_out)), 900
            r = np.sqrt((np.mgrid[0:H, 0:W][1]-sx)**2+(np.mgrid[0:H, 0:W][0]-sy)**2)+1
            sun = (k_out*9000/(r**1.3)).clip(0, 255)
            arr = np.array(im).astype(np.float32); arr[..., :3] += sun[..., None]*np.array([1, 0.85, 0.6]); im = Image.fromarray(arr.clip(0, 255).astype(np.uint8))
            ex, ey = sx+230, sy+20
            d.ellipse([ex-16, ey-16, ex+16, ey+16], fill=(70, 130, 230, int(255*k_out)), outline=(200, 230, 255, int(255*k_out)), width=2)
            d.text((sx+40, sy+70), 'Sun', font=F[28], fill=(255, 220, 160, int(255*k_out)))
            d.text((ex-30, ey-62), 'Earth', font=F[28], fill=(170, 210, 255, int(255*k_out)))
            d.line([ex+30, ey, x+60, y+size/2], fill=(255, 255, 255, int(110*k_out)), width=2)
            d.text(((ex+x+60)/2-90, (ey+y+size/2)/2+20), 'Earth to Roman:', font=F[28], fill=(255, 255, 255, int(230*k_out)))
            d.text(((ex+x+60)/2-90, (ey+y+size/2)/2+56), '1.5 million km', font=F[34], fill=(255, 255, 255, int(230*k_out)))
            pill(L, 0, 300, 'ILLUSTRATION · NOT TO SCALE', F[28], fg=WHT, center=True)
        im.alpha_composite(tl, (x, y))
        if k_glow > 0.2:
            pill(L, 0, 300, 'ILLUSTRATION', F[28], fg=WHT, center=True)
            pill(L, 0, 1170, 'INFRARED: THE WARM TELESCOPE GLOWS', F[34], fg=(255, 140, 60), center=True)
        elif t > T['shade']:
            pill(L, 0, 1170, 'COLD = A CLEAN, DARK VIEW', F[34], fg=CY, center=True)
    elif t < T['tw']:
        blocked = seg(t, T['so4'], T['so4']+1.3)
        img = bright_star(t, blocked)
        im = Image.fromarray(img).convert('RGBA'); d = ImageDraw.Draw(L)
        if blocked > 0:
            cx, cy = W/2, 760; rr = 70
            ox = lerp(W+120, cx, blocked)
            d.ellipse([ox-rr, cy-rr, ox+rr, cy+rr], fill=(8, 8, 12, 255), outline=CY+(200,), width=3)
            pill(L, ox-120, cy+rr+20, 'CORONAGRAPH COVER', F[28], fg=CY)
        if blocked > 0.8:
            for (px, py) in [(W/2+150, 700), (W/2-230, 870), (W/2+60, 1060)]:
                d.ellipse([px-26, py-26, px+26, py+26], outline=GRN+(220,), width=3)
        pill(L, 0, 300, 'ILLUSTRATION', F[28], fg=WHT, center=True)
    else:
        # 28 shots -> TVs -> planets, on the real mosaic, zooming out
        z = lerp(2600, FULLW, seg(t, T['tw'], T['tw']+2.6))
        cy0 = lerp(CORE[1]-SH*0.05, SH*0.5, seg(t, T['tw'], T['tw']+2.6))
        cx0 = lerp(CORE[0], SW*0.5, seg(t, T['tw'], T['tw']+2.6))
        bg = view(cx0, cy0, z)
        im = Image.fromarray(bg).convert('RGBA'); d = ImageDraw.Draw(L)
        sc = W/z
        if t < T['at']:
            # 28 tiles (7 x 4 grid, schematic) lighting up one by one
            n = int(28*seg(t, T['tw']+0.2, T['tw']+2.4))
            gx0, gy0 = W/2-cx0*sc, H/2-cy0*sc; tw, th = SW*sc/4, SH*sc/7
            for i in range(n):
                r, c = divmod(i, 4)
                bx = [max(40, gx0+c*tw+2), max(260, gy0+r*th+2), min(1040, gx0+(c+1)*tw-2), min(1590, gy0+(r+1)*th-2)]
                if bx[2] > bx[0] and bx[3] > bx[1]: d.rectangle(bx, outline=CY+(200,), width=2)
            counter(L, t, '28', 'SHOTS, ONE PICTURE', y=300, big=112)
            pill(L, 0, 1170, 'TILE GRID = SCHEMATIC', F[28], fg=WHT, center=True)
        elif t < T['andn']:
            k = seg(t, T['at'], T['at']+2.5)
            step = int(lerp(60, 6, k))
            for yy in range(0, H, step):
                for xx in range(0, W, int(step*1.78)):
                    d.rectangle([xx, yy, xx+int(step*1.78)-2, yy+step-2], outline=(255, 255, 255, 60))
            counter(L, t, '500,000+', '4K TVs AT FULL SIZE', y=300)
            pill(L, 0, 1170, 'TV GRID = ILLUSTRATION', F[28], fg=WHT, center=True)
        else:
            k = seg(t, T['andn'], T['andn']+2.6)
            val = int(100000*k)
            counter(L, t, f'{val:,}', 'PLANETS EXPECTED (NASA)', y=300)
            pill(L, 0, 1170, 'DOTS = ILLUSTRATION', F[28], fg=WHT, center=True)
            rng = np.random.default_rng(int(t*30))
            for _ in range(int(60*k)):
                px, py = rng.uniform(80, W-80), rng.uniform(560, 1350)
                d.ellipse([px-4, py-4, px+4, py+4], fill=GRN+(200,))
    hud(L, t); tag(L); caption(L, t)
    im = im.convert('RGBA'); im.alpha_composite(L)
    return im.convert('RGB')

if __name__ == '__main__':
    mode = sys.argv[1]
    if mode == 'sheet':
        ts = [0, 6, 12, 18.5, 22, 26, 31, 36, 40, 44, 47.5, 51, 55, 59.2]
        ims = [frame(t).resize((270, 480), Image.LANCZOS) for t in ts]
        s = Image.new('RGB', (270*7, 480*2))
        for i, im in enumerate(ims): s.paste(im, ((i % 7)*270, (i//7)*480))
        s.save('sheet.png'); print('sheet ok')
    elif mode == 'f0':
        frame(0).save('f0_real.png')
    else:
        a, b = int(sys.argv[2]), int(sys.argv[3])
        p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                              '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '17', '-pix_fmt', 'yuv420p', f'part_{a:05d}.mp4'], stdin=subprocess.PIPE)
        for i in range(a, b):
            p.stdin.write(np.asarray(frame(i/FPS)).tobytes())
        p.stdin.close(); p.wait(); print('done', a, b)
