from PIL import Image, ImageDraw
import gl, tl, comp
u = tl.uni(0.0)
base = gl.render(u, 1080, 1920)
ov = Image.new('RGBA', base.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
for i in range(60): d.rectangle((0, 1150 + i * 8, 1080, 1158 + i * 8), fill=(5, 7, 14, min(200, i * 5)))
comp.rich(d, 540, 1330, [("THE SOLAR", comp.WH)], 130, alpha=255, stroke=4)
comp.rich(d, 540, 1480, [("SYSTEM'S ", comp.WH), ("EDGE", comp.Y)], 130, alpha=255, stroke=4)
comp.pill(d, 540, 1640, 'Voyager 1 · 121 AU · real NASA data', comp.CY, 255, 38)
q = tl.project(tl.VP, 0.0)
comp.ring(d, q[0] + 10, q[1] - 20, 260, comp.CY, 255, 8)
comp.tag(d, 0)
im = base.convert('RGBA'); im.alpha_composite(ov); im.convert('RGB').save('thumbnail.jpg', quality=92)
im.convert('RGB').resize((360, 640)).save('thumb_small.jpg')
