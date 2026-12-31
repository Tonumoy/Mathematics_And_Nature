import cv2,numpy as np
J=cv2.imread('foot/iss/J.png');M=cv2.imread('foot/iss/M.png');H=np.load('foot/iss/H0.npy').astype('f8')
P=[((548,325),(535,345)),((1265,618),(1200,533)),((885,748),(883,695)),((800,687),(800,685)),((1055,925),(1060,890)),((240,765),(240,765)),((395,592),(410,575)),((370,800),(368,815)),((315,1065),(320,1085)),((170,297),(170,297)),((315,348),(315,348)),((415,265),(415,265)),((1000,120),(965,100)),((590,780),(590,780))]
o=np.float32([300,500]);R=np.float32([p[0] for p in P])+o;G=np.float32([p[1] for p in P])+o
K,_=cv2.findHomography(G,R,cv2.RANSAC,14);H=K@H;print((np.linalg.norm(cv2.perspectiveTransform(G[None],K)[0]-R,axis=1)).round())
g=lambda x:cv2.cvtColor(x,6).astype('f4')
def pre(x,s):
    y=np.minimum(cv2.GaussianBlur(x,(0,0),2),60);return cv2.GaussianBlur(y,(0,0),s)
gj,gm=g(J),g(M)
mel=cv2.dilate((cv2.GaussianBlur(gj,(0,0),12)>95).astype('u1'),np.ones((61,61)))
for s in (14,8,5,3):
    W0=np.linalg.inv(H).astype('f4');W0/=W0[2,2]
    try:
        cc,W=cv2.findTransformECC(pre(gj,s),pre(gm,s),W0.copy(),cv2.MOTION_HOMOGRAPHY,(3,150,1e-6),1-mel,1)
        H=np.linalg.inv(W.astype('f8'));print(s,cc)
    except cv2.error as e: print(s,'fail')
H/=H[2,2];np.save('foot/iss/H.npy',H)
W=cv2.warpPerspective(M,H,(2080,2080));c=np.zeros_like(J);c[...,2]=gj;c[...,1]=g(W);cv2.imwrite('b.jpg',c[500:1900,300:1700])
