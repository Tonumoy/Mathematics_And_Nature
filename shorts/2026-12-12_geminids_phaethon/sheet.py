import sys,time
from render import frame,Q
from PIL import Image
ts=[float(x) for x in sys.argv[2:]]
ims=[];t0=time.time()
for t in ts: ims.append(Image.fromarray(frame(t)[:,:,:3]).resize((360,640),Image.LANCZOS))
print('per frame',(time.time()-t0)/len(ts))
cols=min(6,len(ims)); rows=(len(ims)+cols-1)//cols
S=Image.new('RGB',(cols*360,rows*640))
for i,im in enumerate(ims): S.paste(im,((i%cols)*360,(i//cols)*640))
S.save(sys.argv[1])
