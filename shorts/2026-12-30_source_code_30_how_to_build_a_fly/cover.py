from PIL import Image,ImageDraw,ImageFont
F=lambda z,w='ExtraBold':ImageFont.truetype(f'/usr/share/fonts/opentype/inter/InterDisplay-{w}.otf',z)
I=Image.open('fr/01851.jpg').convert('RGB');W,H=I.size
# hero lower and larger, clean room above for the title
bg=I.crop((0,0,W,2)).resize((W,H));k=1.10;J=I.resize((int(W*k),int(H*k)),Image.LANCZOS);x=(J.width-W)//2
C=J.crop((x,60,x+W,60+H));d=ImageDraw.Draw(C);INK=(17,17,28);RED=(196,14,26)
def t(y,s,z,c):
    f=F(z)
    while f.getlength(s)>960: z-=2;f=F(z)
    d.text((W/2,y),s,font=f,fill=c,anchor='mm',stroke_width=12,stroke_fill=(236,234,243));d.text((W/2,y),s,font=f,fill=c,anchor='mm')
t(300,'WHY YOU',190,INK);t(490,'ALWAYS MISS',190,RED)
s='How to build a fly';f=F(60,'SemiBold');w=f.getlength(s)/2+44;d.rounded_rectangle((W/2-w,1480,W/2+w,1590),55,fill=(38,52,111));d.text((W/2,1535),s,font=f,fill='white',anchor='mm')
C.save('cover.jpg',quality=93);C.resize((360,640),Image.LANCZOS).save('cs.png')
