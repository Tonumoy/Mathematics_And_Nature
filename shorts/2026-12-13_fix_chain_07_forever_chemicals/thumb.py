from PIL import Image, ImageDraw, ImageFilter
import gl, tl, comp
u = tl.kitchen_u(0.4); u['camPos'] = [4, 25, -30]
base = gl.render(u, 1080, 1920, ss=2)
im = base.convert('RGB')
ov = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
d.rectangle((0, 0, 1080, 760), fill=(5, 7, 14, 150))
comp.rich(d, 540, 330, [("FOREVER", comp.Y)], 170, alpha=255, stroke=4)
comp.rich(d, 540, 500, [("CHEMICALS", comp.WH)], 150, alpha=255, stroke=4)
comp.pill(d, 540, 650, '1938 accident · 2026 fix · real CDC data', comp.CY, 255, 40)
d.text((1010, 110), 'FIX CHAIN #7', font=comp.F(34), fill=comp.CY + (255,), anchor='rm')
im = im.convert('RGBA'); im.alpha_composite(ov); im.convert('RGB').save('thumbnail.jpg', quality=92)
im.convert('RGB').resize((360, 640), Image.LANCZOS).save('thumb_small.jpg')
