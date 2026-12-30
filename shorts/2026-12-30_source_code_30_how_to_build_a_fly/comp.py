import json,subprocess,sys,os,numpy as np
from PIL import Image,ImageDraw,ImageFont
W,H,FPS=1080,1920,30;N=2460
F=lambda z,w='SemiBold':ImageFont.truetype(f'/usr/share/fonts/opentype/inter/InterDisplay-{w}.otf',z)
INK=(17,17,28);RED=(196,14,26);PALE=(240,238,246)
J=json.load(open('work/film/words.json'))
# captions: (first word, last word, text, key words in red)
C=[(0,1,'You swing.',''),(2,3,'You miss.','miss'),(4,4,'Again.','Again'),(5,5,'Fine.',''),(6,9,"Let's build this fly,",'build'),(10,15,'and see why it always wins.','always wins'),
(16,20,'Everything wants to eat it.','eat'),(21,24,'So give it eyes','eyes'),(25,28,'that watch every side.','every side'),(29,32,'Hundreds of tiny lenses.','Hundreds'),
(33,36,'But tiny lenses see','But'),(37,39,'a blurry mess.','blurry'),(40,43,'So make them fast.','fast'),(44,46,'Your best swing?',''),(47,48,'Slow motion.','Slow motion'),
(49,52,'Engineers copied that eye,','copied'),(53,56,'to help tiny drones',''),(57,58,'dodge walls.','dodge'),
(59,63,'But watching your doom arrive','But'),(64,65,"doesn't help.",''),(66,68,'So add wings.','wings'),(69,73,'200 beats a second.','200'),
(74,77,'But its nerves are','But'),(78,81,'forty times too slow.','too slow'),(82,85,'So turn the chest','chest'),(86,88,'into a spring.','spring'),(89,90,'One signal,','One'),(91,92,'forty beats.','forty'),
(93,96,'But now it spins','But'),(97,100,'like a dropped raisin.','raisin'),(101,105,'So shrink the back wings','shrink'),(106,109,'into two little sticks,','sticks'),(110,113,'that feel every turn.','feel'),
(114,119,'Your phone has that trick too.','phone'),(120,124,"It's why your shaky videos",'shaky'),(125,127,'look almost professional.','almost'),
(128,131,'But flying burns fuel,','But'),(132,136,'so it has to park.','park'),(137,138,'Upside down.','Upside down'),(139,141,'On your ceiling.','ceiling'),(142,145,'So give it hooks,','hooks'),(146,148,'and sticky hairs.','sticky hairs'),
(149,153,'Scientists in Japan copied those,','copied'),(154,158,'for a pad that sticks','sticks'),(159,161,'again and again.',''),
(162,166,'But sticky feet get dirty.','But'),(167,171,'So it rubs them clean.','clean'),(172,176,'And no, it was never',''),(177,179,'planning something evil.','evil'),
(180,183,'But someone has to','But'),(184,186,'drive all this.','drive'),(187,191,'So pack in a brain,','brain'),(192,198,'the size of a grain of salt.','grain of salt'),
(199,202,'It plans an escape','escape'),(203,208,'in a tenth of a second.','tenth'),(209,212,'This month, students used','students'),(213,215,'the wiring of',''),(216,223,'982 of its brain cells,','982'),(224,228,'to steer a real drone.','real drone'),
(229,233,'So next time you miss,','miss'),(234,236,"don't feel bad.",''),(237,241,'You lost to a machine','lost'),(242,244,"we're still copying.",'still copying')]
CAP=[]
for i,(a,b,t,k) in enumerate(C):
    s=J[a]['a']-.05;e=J[b]['b']+.12
    if i+1<len(C): n=J[C[i+1][0]]['a']-.05;e=n if n-e<.35 else e
    CAP.append((s,e,t,k))
# quiet facts at the top: (start, end, title, line)
L=[(0,7.0,'How to build a fly.',''),(9.35,12.84,'Eyes','About 750 lenses in each'),(12.86,15.6,'Fly view, simulated',''),(15.65,18.6,'Up to 4x your speed',''),(18.64,22.38,'Copied eye','CAS, China, 2026'),
(25.1,28.05,'Wings','Shown 40x slower'),(28.15,30.95,'Nerve: 5 a second',''),(31.05,33.78,'Chest = spring',''),(36.45,40.38,'Halteres','Caltech, Aug 2026'),(40.75,44.65,'Gyroscope chip','Same trick, your phone'),
(49.5,51.80,'Hooks, hairs',''),(51.95,56.15,'Sticky pad','NIMS, Japan, 2020'),(64.28,67.24,'Brain','Full map, Sept 2026'),(69.92,72.2,'Real neurons',''),(72.25,76.02,'982 cells, one drone','UC Irvine, 2026'),(78.25,81.75,'Real fly scans','Nature, 2025'),(81.76,82.6,'How to build a fly.','')]
def fit(s,z,mx=960):
    f=F(z)
    while f.getlength(s)>mx: z-=2;f=F(z)
    return f
def rich(d,cx,y,s,key,f,al):
    x=cx-f.getlength(s)/2;i=s.lower().find(key.lower()) if key else -1
    seg=[(s,INK)] if i<0 else [(s[:i],INK),(s[i:i+len(key)],RED),(s[i+len(key):],INK)]
    for p in (0,1):
        q=x
        for a,c in seg:
            if a:
                if p==0: d.text((q,y),a,font=f,fill=PALE+(al,),anchor='lm',stroke_width=11,stroke_fill=PALE+(al,))
                else: d.text((q,y),a,font=f,fill=c+(al,),anchor='lm')
                q+=f.getlength(a)
CY=1475
def over(I,t):
    A=Image.new('RGBA',(W,H),(0,0,0,0));d=ImageDraw.Draw(A)
    for s,e,x,k in CAP:
        if s<=t<e:
            q=min(1,(t-s)/.07);f=fit(x,84);rich(d,W/2,CY+int(14*(1-q)**2),x,k,f,int(255*q));break
    for s,e,a,b in L:
        if s<=t<e:
            q=int(255*max(0,min(1,(t-s)/.15+(1 if s==0 else 0),(e-t)/.15)))
            wd=max(fit(a,80).getlength(a),F(50,'Medium').getlength(b) if b else 0)/2+44;d.rounded_rectangle((W/2-wd,188,W/2+wd,382 if b else 314),34,fill=PALE+(int(q*.80),))
            d.text((W/2,250),a,font=fit(a,80 if b or s else 88),fill=INK+(q,),anchor='mm',stroke_width=8,stroke_fill=PALE+(q,));d.text((W/2,250),a,font=fit(a,80 if b or s else 88),fill=INK+(q,),anchor='mm')
            if b: d.text((W/2,336),b,font=F(50,'Medium'),fill=(66,62,96,q),anchor='mm',stroke_width=7,stroke_fill=PALE+(q,));d.text((W/2,336),b,font=F(50,'Medium'),fill=(66,62,96,q),anchor='mm')
    # one nerve signal, forty beats
    a0,a1=J[89]['a']-.02,33.80
    if a0<=t<a1:
        q=int(255*min(1,(t-a0)/.12,(a1-t)/.12));S=2;B=Image.new('RGBA',(900*S,230*S),(0,0,0,0));z=ImageDraw.Draw(B);z.rounded_rectangle((0,0,900*S-1,230*S-1),28*S,fill=(250,249,253,235),outline=INK+(255,),width=3*S)
        u=min(1,(t-a0)/(J[92]['b']-a0));X=lambda k:(230+640*k)*S
        z.text((26*S,66*S),'Nerve',font=F(44*S,'Medium'),fill=(20,64,220,255),anchor='lm');z.text((26*S,162*S),'Wings',font=F(44*S,'Medium'),fill=RED+(255,),anchor='lm')
        P=[(X(0),84*S),(X(.02),84*S),(X(.03),30*S),(X(.04),96*S),(X(.055),84*S),(X(1),84*S)];z.line([p for p in P if p[0]<=X(max(u,.06))]+[(X(max(u,.06)),84*S)],fill=(20,64,220,255),width=5*S,joint='curve')
        k=np.linspace(0,u,max(2,int(900*u)));z.line([(X(c),(162-34*np.sin(2*np.pi*40*c))*S) for c in k],fill=RED+(255,),width=4*S,joint='curve')
        B=B.resize((900,230),Image.LANCZOS);al=B.getchannel('A').point(lambda v:v*q//255);B.putalpha(al);A.alpha_composite(B,(90,1110))
    # escape clock
    e0,e1=67.28,69.86
    if e0<=t<e1:
        q=int(255*min(1,(t-e0)/.12,(e1-t)/.12));d.rounded_rectangle((W/2-330,160,W/2+330,420),40,fill=PALE+(int(q*.80),));ms=int(round(100*min(1,max(0,(t-67.45)/1.70))));d.text((W/2,262),f'{ms} ms',font=F(150),fill=(RED if ms>=100 else INK)+(q,),anchor='mm',stroke_width=8,stroke_fill=PALE+(q,));d.text((W/2,262),f'{ms} ms',font=F(150),fill=(RED if ms>=100 else INK)+(q,),anchor='mm');d.text((W/2,372),'Caltech, 2008',font=F(50,'Medium'),fill=(66,62,96,q),anchor='mm',stroke_width=7,stroke_fill=PALE+(q,));d.text((W/2,372),'Caltech, 2008',font=F(50,'Medium'),fill=(66,62,96,q),anchor='mm')
    return Image.alpha_composite(I.convert('RGBA'),A).convert('RGB')
if __name__=='__main__':
    if sys.argv[1]=='sheet':
        T=[float(x) for x in sys.argv[2].split(',')];c=int(sys.argv[4]);z=int(sys.argv[5]);S=Image.new('RGB',(c*z,-(-len(T)//c)*z*16//9))
        for i,t in enumerate(T):
            p=f'fr/{int(t*30):05d}.jpg'
            if os.path.exists(p): S.paste(over(Image.open(p),t).resize((z,z*16//9),Image.LANCZOS),(i%c*z,i//c*z*16//9))
        S.save(sys.argv[3])
    else:
        from multiprocessing import Pool
        def g(i): return over(Image.open(f'fr/{i:05d}.jpg'),i/FPS).tobytes()
        w=subprocess.Popen(f'ffmpeg -y -v error -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r {FPS} -i - -i au/mix.wav -c:v libx264 -crf 17 -preset medium -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 256k -t 82 -movflags +faststart {sys.argv[1]}'.split(),stdin=subprocess.PIPE)
        with Pool(3) as p:
            for b in p.imap(g,range(N),8): w.stdin.write(b)
        w.stdin.close();w.wait();print('ok')
for s,e,a,b in L:
    n=len(a+b);print('SHORT' if e-s<n/15+1.5-.12 else 'ok',a,round(e-s,2),'need',round(n/15+1.5,2)) if sys.argv[1]=='sheet' and len(sys.argv)>6 else None
