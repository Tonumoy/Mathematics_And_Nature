import skia, math
from lib import *
from PIL import Image
s=skia.Surface(W*SS,H*SS); c=s.getCanvas(); c.scale(SS,SS); t=3.0
space_bg(c,t)
glow(c,540,1500,800,PINK,0.25)
meteor_shower(c,6.0,a=1.0,seed=5)
meteor_shower(c,7.1,a=1.0,seed=8)
rooftop(c,t,0.0)
# crumb trail behind Phae
for k in range(40):
    u=k/40; x=540+380*u+30*math.sin(k*1.7); y=1000-420*u+40*math.cos(k*2.3)
    crumb(c,x,y,8+10*(1-u),t,seed=k,hot=0.6*(1-u))
phae(c,520,1020,230,t,heat=0.65,crack=1.0,sweat=0.8,mood='grumpy',look=(-0.3,0))
c.drawCircle(520,1020,290,paint(CYAN,0.9,stroke=8))
text(c,'SHOOTING STARS',540,330,92,CREAM)
text(c,'FROM A ROCK?',540,450,110,YEL)
pill(c,540,1420,700,76,(20,30,70),0.9); text(c,'GEMINIDS · WATCH SUNDAY NIGHT',540,1435,40,CYAN,shadow=False)
pill(c,880,190,280,52,(255,122,162),0.92); text(c,'SOURCE CODE #20',880,201,28,(40,16,50),shadow=False)
im=Image.fromarray(s.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)[:,:,:3]).resize((1080,1920),Image.LANCZOS)
im.save('thumbnail.jpg',quality=92); im.resize((360,640),Image.LANCZOS).save('thumb_small.png')
