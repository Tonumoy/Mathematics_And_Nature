"""Cover rebuilt from the Short's own render: hero mould + glow + cyan ring, big title, fact pill, series tag."""
import sys; sys.argv = ['x']
exec(open('render.py').read().split("if __name__")[0])
from PIL import ImageEnhance
sx, sy = SRC1[0] * W, SRC1[1] * W
img, d = wall_bg((sx, sy)); img = img.copy()
body, rim, tip, n = draw_colony(get_col('hero'), 1.0, (0, 0, W, H), 3.75, (sx, sy))
img = composite_mould(img, body, rim, tip); img = speck(img, d, 1.15, 0.3)
im = finish(img); im = ImageEnhance.Contrast(im).enhance(1.12); im = ImageEnhance.Brightness(im).enhance(1.08)
lay = alpha_layer(); dr = ImageDraw.Draw(lay)
for yb in range(160, 820, 4):
    a = int(130 * min(1, (yb - 160) / 120, (820 - yb) / 220)); dr.rectangle([0, yb, W, yb + 4], fill=(0, 0, 0, max(0, a)))
f = F(96); y = 260
for ln in [[('IT GROWS TOWARD', WHITE)], [('RADIATION', (255, 214, 60))]]:
    tw = sum(dr.textlength(w, font=f) for w, _ in ln); x = (W - tw) / 2
    for w, c in ln:
        dr.text((x + 4, y + 5), w, font=f, fill=(0, 0, 0, 170)); dr.text((x, y), w, font=f, fill=c); x += dr.textlength(w, font=f)
    y += 140
small_center(dr, 'C H E R N O B Y L   ·   R E A C T O R   4', y + 20, 30, (230, 235, 230))
dr.ellipse([sx - 66, sy - 66, sx + 66, sy + 66], outline=(90, 230, 255, 240), width=6)
fp = 'grew 1.21× in space'; fo = F(40); tw = dr.textlength(fp, font=fo)
dr.rounded_rectangle([(W - tw) / 2 - 26, 1470, (W + tw) / 2 + 26, 1546], 22, fill=(0, 0, 0, 170), outline=CYAN + (255,), width=3)
dr.text(((W - tw) / 2, 1482), fp, font=fo, fill=CYAN)
tag(dr)
im = im.convert('RGBA'); im.alpha_composite(lay); im.convert('RGB').save('thumbnail.jpg', quality=92)
im.convert('RGB').resize((360, 640), Image.LANCZOS).save('thumb_360.png')
print('ok', n)
