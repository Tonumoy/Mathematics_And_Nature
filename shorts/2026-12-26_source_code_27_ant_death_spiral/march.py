"""Scene 2: a straight column whose front bends back and meets its own tail. The front ant's path is set by us (rain, a log: something bent it);
every other ant only follows scent. After the front ant meets the trail it follows scent too."""
from sim import *
def run(N=136,rec=46,S=56,seed=7,RR=7.6):
    rng=np.random.default_rng(seed); n=560; g=np.random.default_rng(seed); dt=1/60; sp=3.0
    # column enters from the left (-x) along y=-RR and the front follows a loop of radius RR, counter-clockwise
    P=np.zeros((N,6)); P[:,0]=-RR*2.2-np.arange(N)*.36; P[:,1]=-RR+rng.normal(0,.55,N); P[0]=[-RR*2.2,-RR,0,0,1,1]; P[:,3]=rng.uniform(0,9,N); P[:,4]=rng.uniform(.93,1.12,N); P[:,5]=1.; P[0,4]=.95; P[0,5]=6.
    on=np.where(P[:,0]<-25,0,1); on[0]=2; F=np.zeros((n,n)); yy,xx=np.mgrid[0:n,0:n]; X=(xx-n/2)*S/n;Y=(yy-n/2)*S/n; F+=.5*np.exp(-((Y+RR)/.6)**2)*(X<-RR*1.9); A=[];B=[]; s=0; met=None
    for k in range(int(rec*60)):
        P0=P[0].copy(); w=on==0; P[w,0]+=sp*.97*dt; P[w,3]+=sp*.97*dt; on[w&(P[:,0]>-25)]=1; P=step(P,F,on,dt,0.,0.,S,sp,.02,2.,4.6,.08,5.,1.1,g,.8)
        if on[0]==2:
            v=sp*.95; s+=v*dt; L=RR*2.2; tot=2*np.pi*RR
            if s<L: x,y,h=-L+s,-RR+.25*math.sin(s*.5),0.
            else: u=(s-L)/RR; rr=RR-.0*u; x,y,h=rr*math.sin(u),-rr*math.cos(u),u
            P[0,:3]=x,y,h; P[0,3]=P0[3]+v*dt
            if s>L+tot*.97: on[0]=1; met=k; P[0,5]=1.
        # ants still off the screen on the left join; once the front meets the trail the supply line is cut
        F=fade(F,dt,.10,.03)
        if k%2==0: A.append(P[:,:4].astype('f4'))
        if k%4==0: B.append(F.astype('f2')[::2,::2])
    return np.array(A),np.array(B),met/60,P,on,F
A,B,m,PE,OE,FE=run(); np.savez('march.npz',A=A,B=B,met=m,P=PE,on=OE,F=FE); print(A.shape,'met at',m,'scent',[round(float(b.max()),2) for b in B[::60]])
import cv2
o=[]
for t in(2,6,12,16,18,21,26,32,38,45):
    im=np.zeros((400,400,3),'u1'); b=B[min(len(B)-1,int(t*15))].astype('f4'); im[...,0]=im[...,1]=(cv2.resize(b,(400,400))/1.2*200).clip(0,255); p=((A[int(t*30)][:,:2]/56+.5)*400).astype(int)
    for q in p: cv2.circle(im,tuple(map(int,q)),1,(60,140,255),-1)
    cv2.circle(im,tuple(map(int,p[0])),4,(255,255,255),1); o.append(im[::-1])
cv2.imwrite('m.png',np.vstack([np.hstack(o[:5]),np.hstack(o[5:])]))
