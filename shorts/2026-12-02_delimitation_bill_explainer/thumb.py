import render, ui
from PIL import Image, ImageDraw
im=render.frame(0.05).convert('RGBA')
# rebuild the header area: cover title
ov=Image.new('RGBA',im.size,(0,0,0,0)); d=ImageDraw.Draw(ov)
d.rectangle([0,0,1080,440],fill=(9,11,16,255))
ui.text_line(d,[("DELIMITATION",ui.WH)],540,120,112)
ui.text_line(d,[("BILL ",ui.WH),("EXPLAINED",ui.Y)],540,250,100)
ui.pill(d,'Every state ×1.5 seats · not law yet',540,410,34,fg=ui.CY,outline=ui.CY)
im.alpha_composite(ov); im.convert('RGB').save('thumbnail.jpg',quality=93)
im.convert('RGB').resize((360,640),Image.LANCZOS).save('thumb_small.png')
