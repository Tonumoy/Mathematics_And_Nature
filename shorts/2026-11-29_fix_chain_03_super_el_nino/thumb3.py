# FIX CHAIN #3 cover: own-render close-up Earth with the El Nino hot band (rebuilt from hook_b)
from lib3 import *
import scenes3 as SC
from PIL import ImageDraw
D = 2000; vlat = math.radians(4); lon0 = -128
b = space()
b = put_globe(b, D, 540, 1300, vlat, lon0, 0.7, amp=1.22)
L, d = SC.L()
x, y, v = SC.globe_px(D, 540, 1300, vlat, lon0, [-2], [-112])
ring(d, (x[0], y[0]), 215, CYAN, 255, 6)
# buoys row (motion element)
for la, lo in SC.SITES:
    px, py, vv = SC.globe_px(D, 540, 1300, vlat, lon0, [la], [lo])
    if vv[0] and 0 < px[0] < W: d.ellipse([(px[0] - 6) * SS, (py[0] - 6) * SS, (px[0] + 6) * SS, (py[0] + 6) * SS], fill=YELLOW + (230,))
L1 = down(L); b = add_light(b, glow(L1, 20), 0.8); b = over(b, L1)
T = new_layer(); td = ImageDraw.Draw(T)
f = font(FONT_XB, 140 * SS)
def line(yy, parts):
    tw = sum(f.getlength(p) for p, _ in parts); xx = (W * SS - tw) / 2
    for p, c in parts:
        td.text((xx, yy * SS), p, font=f, fill=c + (255,), anchor="lm", stroke_width=10 * SS, stroke_fill=(0, 0, 0, 255)); xx += f.getlength(p)
line(250, [("SUPER ", WHITE), ("EL NIÑO", YELLOW)])
line(410, [("IS HERE", WHITE)])
pill(td, (540, 545), "Pacific +2.5°C too hot · NOAA", CYAN, 38)
td.text(((W - 40) * SS, 90 * SS), "FIX CHAIN #3", font=font(FONT_XB, 34 * SS), fill=YELLOW + (255,), anchor="rm", stroke_width=4 * SS, stroke_fill=(0, 0, 0, 255))
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
sc = np.clip(1 - (yy - 140) / 560, 0, 1) ** 1.5 * 0.6
b = b * (1 - sc[..., None]); b = over(b, down(T))
im = finish(b); im.save('thumbnail.jpg', quality=93); im.resize((360, 640), Image.LANCZOS).save('thumb_phone.png'); print('ok')
