"""Independent check. Stars: Yale Bright Star Catalogue (not the source of the film). Lines: IAU / Sky & Telescope charts in Stellarium. Dots: measured in the finished 4K video."""
import json,re,math,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
import film,zod
Y={d['HD']:(sum(float(x)/60**i for i,x in enumerate(re.findall(r'[\d.]+',d['RA'])))*15,(-1 if d['Dec'][0] in'-−' else 1)*sum(float(x)/60**i for i,x in enumerate(re.findall(r'[\d.]+',d['Dec']))),float(d['Vmag'])) for d in json.load(open('deps/ybs/bsc5.json')) if 'RA' in d and 'HD' in d}
hd=lambda h:zod.NM[str(h)]['hd'].replace('HD','').strip().strip('\u2009')
K={c['id'].split()[-1]:c for c in json.load(open('deps/st/skycultures/modern_iau/index.json'))['constellations']}
im78,im73=[cv2.imread(f) for f in('c78.png','c73.png')]
def info(t):
    u=float(film.PHI(t))-film.X_[0]-film.L_[0]-(film.X_[1]-film.X_[0]);return film.N_shot(u)[1]
I78,I73=info(78.3),info(73.6);fs=lambda n:ImageFont.truetype(film.ID+'InterDisplay-SemiBold.otf',n);fd=ImageFont.truetype('tex/deva.ttf',34)
CELL=560;S=Image.new('RGB',(CELL*4+0,3*720),(10,12,20));D=ImageDraw.Draw(S);tot=[]
for i,(cn,sh) in enumerate(zod.SHAPE):
    L=[[h for h in l if isinstance(h,int)] for l in K[cn]['lines']];H=sorted({h for l in L for h in l})
    v=[]
    for h in H:
        ra,de,_=Y[hd(h)];a,d=math.radians(ra),math.radians(de);v.append((math.cos(d)*math.cos(a),math.cos(d)*math.sin(a),math.sin(d)))
    v=np.array(v);c=v.mean(0);c/=np.linalg.norm(c);n=np.array([0,0,1.])-c*c[2];n/=np.linalg.norm(n);e=np.cross(n,c);q=v/(v@c)[:,None];X=np.stack([-(q@e),q@n],1)     # looking up: north up, east to the LEFT
    T={n_['desig']:int(k) for k,n_ in zod.NM.items() if n_.get('c')==cn and int(k) in zod.ST and n_['desig']};names=[]
    for part in sh.split('|'):
        for a in part.split():
            if a not in names: names.append(a)
    wd=zod.FIG[i][0];img,inf=(im73,I73) if cn=='Leo' else (im78,I78);M={}
    for a,p in zip(names,wd):
        x,y=film.proj((p[0],p[1],0.),inf['ro'],inf['ta'],1500.);x,y=2*x+.5,2*y+.5;R=7;x0,y0=int(x)-R,int(y)-R;w=img[y0:y0+2*R+1,x0:x0+2*R+1].astype(float).min(2);w=np.clip(w-(150 if w.max()>200 else w.max()*.7),0,None)
        yy,xx=np.mgrid[0:w.shape[0],0:w.shape[1]];M[T[a]]=(x0+(w*xx).sum()/w.sum(),y0+(w*yy).sum()/w.sum())      # where the dot really is
    ok=set(H)==set(M);m=np.array([M[h] for h in H])*[1,-1];m0=m.mean(0);x0=X.mean(0);A=(X-x0)[:,0]+1j*(X-x0)[:,1];B=(m-m0)[:,0]+1j*(m-m0)[:,1]
    s=(np.conj(A)@B)/(np.conj(A)@A);r=np.abs(B-s*A);s2=(A@B)/(A@np.conj(A));r2=np.abs(B-s2*np.conj(A)).mean();sz=np.abs(B).max()*2
    print(f'{cn} stars {len(H)} same set {ok} | mean error {r.mean()/sz*100:.1f}% max {r.max()/sz*100:.1f}% of its size | turned by {math.degrees(np.angle(s)):.1f} deg | if mirrored error would be {r2/sz*100:.0f}%');tot.append(r.mean()/sz)
    # picture: chart above, film below
    cx,cy=(i%4)*CELL,(i//4)*720;sc=min(420/np.ptp(X[:,0]),235/np.ptp(X[:,1]));Q=(X-(X.max(0)+X.min(0))/2)*sc*[1,-1]+[cx+CELL/2,cy+205];P=dict(zip(H,Q))
    for l in L:
        for a,b in zip(l,l[1:]): D.line([tuple(P[a]),tuple(P[b])],fill=(150,150,160),width=3)
    for h in H: r_=max(4,11-1.6*Y[hd(h)][2]);D.ellipse([P[h][0]-r_,P[h][1]-r_,P[h][0]+r_,P[h][1]+r_],fill=(255,255,255))
    D.text((cx+22,cy+18),film.SIGN[i][1],font=fs(30),fill=(255,205,90));D.text((cx+CELL-22,cy+50),film.SIGN[i][0],font=fd,fill=(255,205,90),anchor='rs');D.text((cx+22,cy+54),'star chart',font=fs(20),fill=(150,160,180))
    pm=np.array(list(M.values()));c_=(pm.max(0)+pm.min(0))/2;hw=max(np.ptp(pm[:,0])/2*1.18,np.ptp(pm[:,1])/2*1.18*(CELL-40)/290,60);hh=hw*290/(CELL-40);cr=img[int(c_[1]-hh):int(c_[1]+hh),int(c_[0]-hw):int(c_[0]+hw)]
    S.paste(Image.fromarray(cv2.resize(cr,(CELL-40,290),interpolation=cv2.INTER_CUBIC)[:,:,::-1]),(cx+20,cy+400));D.text((cx+22,cy+366),'our film',font=fs(20),fill=(150,160,180));D.rectangle([cx,cy,cx+CELL-1,cy+719],outline=(50,56,75),width=2)
S.save('star_check.jpg',quality=93);print('average',round(np.mean(tot)*100,2),'%')
# order of the slots against the real zodiac (ecliptic longitude of each figure)
E=[]
for cn,_ in zod.SHAPE:
    H={h for l in K[cn]['lines'] for h in l if isinstance(h,int)};w=np.mean([[math.cos(math.radians(d))*math.cos(math.radians(r)),math.cos(math.radians(d))*math.sin(math.radians(r)),math.sin(math.radians(d))] for r,d,_ in (Y[hd(h)] for h in H)],0);ep=math.radians(23.4393);E.append(round((math.degrees(math.atan2(w[1]*math.cos(ep)+w[2]*math.sin(ep),w[0]))-24.2)%360))
print('sky longitude of each figure (sidereal), slots 12,1..11:',E)
