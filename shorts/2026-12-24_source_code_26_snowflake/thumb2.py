from render2 import *
import render2 as R
R._p=paper();im=R._p.copy();V=(1075/2.2,.10,.30,.5,540,1040);lattice(im,V,.9);crystal(im,1e9,V,1.,0,bright=1.15)
im=im+cv2.GaussianBlur(im,(0,0),2.2)*.35+cv2.GaussianBlur(np.clip(im-30,0,400),(0,0),18)*.5
mx=im.max(2,keepdims=True);q=np.clip(mx,255,None);im=im*(255/q)+np.clip((mx-330)/900,0,.42)*(255-im*(255/q));o=O()
o.text(235,[('IT BUILT',WH)],165,1.);o.text(405,[('ITSELF',GO)],180,1.,glow=True)
o.lay(lambda d:d.rounded_rectangle((130,1590,950,1706),20,fill=(8,16,32,240),outline=IC+(255,),width=4));mono(o,540,1648,[('if ',KW),('b[x] >= ',OP),('beta',NUM),(': ice = ',OP),('1',NUM)],46,1.,500,'c')
ImageDraw.Draw(o.im).text((1012,92),'SOURCE CODE #26',font=FM(32),fill=(190,215,240,255),anchor='rm')
q=o.over(im);q.save('thumbnail.jpg',quality=93);q.resize((360,640),Image.LANCZOS).save('thumb_small.jpg')
