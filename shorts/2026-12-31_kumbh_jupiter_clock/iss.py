import cv2,numpy as np
def st(p): 
    r=lambda n:cv2.imread(f'foot/iss/{p}{n}.png')
    return np.vstack([np.hstack([r('00'),r('01')]),np.hstack([r('10'),r('11')])])
J,M=st('j'),st('m');print(J.shape,M.shape)
cv2.imwrite('foot/iss/J.png',J);cv2.imwrite('foot/iss/M.png',M)
# picked points in the small close-ups -> css -> mosaic
jp=lambda x,y:((x/2.89+740-690)*4,(y/2.89+340-263)*4)
mp=lambda x,y:((x/2.336+700-645)*4,(y/2.336+360-271)*4)
P=[((372,730),(345,350)),((430,742),(295,395)),((400,832),(253,338)),((442,878),(195,352)),((388,947),(180,285)),((360,570),(460,400)),((705,432),(340,712)),((640,270),(492,745)),((465,325),(550,510)),((497,345),(520,590))]
A=np.float32([mp(*a) for a,b in P]);B=np.float32([jp(*b) for a,b in P])
H,_=cv2.findHomography(A,B,0);e=np.linalg.norm(cv2.perspectiveTransform(A[None],H)[0]-B,axis=1);print(e.round())
np.save('foot/iss/H0.npy',H)
W=cv2.warpPerspective(M,H,(2080,2080))
c=J.copy();c[...,2]=cv2.cvtColor(J,6);c[...,1]=cv2.cvtColor(W,6);c[...,0]=0
cv2.imwrite('b.jpg',c[500:1900,300:1700])
