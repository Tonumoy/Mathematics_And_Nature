"""FC8 timeline: VO word times (raw take) / K."""
import math, numpy as np
K=1.07
RW={'cancer':2.32,'tree1':4.96,'y1962':6.0,'taxol':10.32,'mult':12.96,'prob1':14.16,'tenkilo':15.16,'gram':17.12,
'patient':18.4,'three':20.0,'six':20.72,'peel':22.64,'kills':23.92,'fix1':25.36,'needles':26.72,'growback':28.08,
'chemists':29.2,'molecule':30.16,'taxol2':31.84,'prob2':32.88,'many':34.32,'steps':36.16,'now':37.2,'recipe':39.52,
'moved':40.48,'twenty':41.36,'tobacco':43.8,'leaves':45.48,'taxol3':46.16,'notree':48.32,'yes':49.92,'drug':52.08,
'lab':53.84,'yet':55.08,'from':56.12,'growing':57.44,'send':58.84,'end':61.2}
KW={k:v/K for k,v in RW.items()}
TOTAL=round(61.2/K+0.75,2)
def ss(x): x=min(max(x,0.0),1.0); return x*x*(3-2*x)
def pr(t,a,b): return ss((t-a)/max(b-a,1e-6))
def lerp(a,b,u): return a+(b-a)*u
def key(pos,tgt): pos,tgt=np.array(pos,float),np.array(tgt,float); v=pos-tgt; d=np.linalg.norm(v); return (tgt,v/d,d)
F0=key([3.3,0.55,6.3],[0,4.4,0])
k=KW
KF=[(0.0,F0,1.25),(k['tree1'],key([3.6,0.8,6.8],[0,4.3,0]),1.3),
 (k['taxol'],key([5.2,2.6,8.8],[0,4.0,0]),1.4),
 (k['prob1']+0.6,key([2.4,1.4,5.6],[0,2.0,0]),1.4),
 (k['patient']+0.3,key([2.8,1.6,6.0],[0,2.1,0]),1.4),
 (k['three']-0.2,key([6.5,4.2,11.5],[0,2.4,-5]),1.4),
 (k['peel']+0.2,key([6.0,4.0,11.0],[0,2.4,-5]),1.4),
 (k['kills']+0.6,key([3.0,1.6,6.6],[0,2.2,0]),1.4),
 (k['needles'],key([4.6,6.4,8.6],[0,5.4,0]),1.4),
 (k['taxol2'],key([6.0,5.6,8.4],[0,5.0,0]),1.4),
 (k['steps'],key([6.0,3.4,9.0],[0,4.0,0]),1.4),
 (k['moved'],key([5.8,1.6,8.0],[1.2,1.2,1.4]),1.4),
 (k['leaves'],key([5.4,1.4,7.0],[1.4,1.0,1.6]),1.4),
 (k['yes']+0.4,key([4.4,1.0,5.6],[2.1,0.6,2.4]),1.45),
 (k['lab']+0.4,key([5.6,2.2,8.6],[0.8,2.4,0.8]),1.4),
 (TOTAL-0.4,F0,1.25),(TOTAL+1,F0,1.25)]
def cam(t):
    for i in range(len(KF)-1):
        a,b=KF[i],KF[i+1]
        if a[0]<=t<=b[0]:
            u=ss((t-a[0])/max(b[0]-a[0],1e-6))
            ta,da,la=a[1]; tb,db,lb=b[1]
            tg=ta+(tb-ta)*u; dr=da+(db-da)*u; dr/=np.linalg.norm(dr)
            dist=math.exp(math.log(la)+(math.log(lb)-math.log(la))*u)
            return tg+dr*dist,tg,lerp(a[2],b[2],u)
    t_,d_,l_=KF[-1][1]; return t_+d_*l_,t_,KF[-1][2]
def uni(t):
    p,g,f=cam(t)
    # small handheld drift
    p=p+np.array([0.05*math.sin(t*0.7),0.03*math.sin(t*0.9+1),0.04*math.cos(t*0.6)])
    peel=pr(t,k['prob1']+0.3,k['kills']+0.4)*(1-pr(t,k['fix1']+0.3,k['growback']+0.4))
    life=1-0.8*pr(t,k['peel'],k['kills']+0.5)*(1-pr(t,k['fix1'],k['growback']))
    stumps=pr(t,k['three']-0.1,k['peel'])
    needle=pr(t,k['needles']-0.3,k['needles']+0.5)*(1-pr(t,k['prob2'],k['many']))
    tob=pr(t,k['moved']+0.6,k['leaves']-0.3)
    leaf=pr(t,k['leaves'],k['taxol3']+0.4)*(0.75+0.25*math.sin(t*2.0))
    # loop: hide stumps/tobacco at end so last frame = first frame
    endf=pr(t,TOTAL-2.6,TOTAL-0.5)
    stumps*= (1-endf); tob*=(1-endf); leaf*=(1-endf)
    return dict(T=t,camPos=tuple(p),camTgt=tuple(g),fov=f,peel=peel,life=life,stumps=stumps,needleGlow=needle,tobacco=tob,leafGlow=leaf)
