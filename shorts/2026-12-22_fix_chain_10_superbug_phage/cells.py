"""Draws the simulated bacteria as lit, wet 3D capsules (height field -> normals -> light)."""
import numpy as np, numba as nb
W,H=1080,1920
@nb.njit(cache=True,fastmath=True)
def h2(x,y,s):
    n=(x*374761393+y*668265263+s*1274126177)&0xffffffff
    n=((n^(n>>13))*1103515245)&0xffffffff
    return ((n^(n>>16))&0xffff)/65535.0
@nb.njit(cache=True,fastmath=True)
def vn(x,y,s):
    xi=int(np.floor(x));yi=int(np.floor(y));fx=x-xi;fy=y-yi;fx=fx*fx*(3-2*fx);fy=fy*fy*(3-2*fy)
    return (h2(xi,yi,s)*(1-fx)+h2(xi+1,yi,s)*fx)*(1-fy)+(h2(xi,yi+1,s)*(1-fx)+h2(xi+1,yi+1,s)*fx)*fy
@nb.njit(cache=True,fastmath=True)
def draw(img,x,y,th,L,red,life,cx,cy,s,t):
    # red 0..1 tint, life 1=alive ..0=burst/gone ; scale s px per unit
    n=len(x)
    for i in range(n):
        lf=life[i]
        if lf<=0.01: continue
        px=540+(x[i]-cx)*s;py=960+(y[i]-cy)*s
        co=np.cos(th[i]);si=np.sin(th[i]);hl=L[i]/2*s
        swell=1.0+.07*max(0.0,1-lf)*(1 if lf>.55 else 1.0)
        R=.5*s*swell*.985
        ex=abs(co)*hl+R+2;ey=abs(si)*hl+R+2
        x0=max(0,int(px-ex));x1=min(W,int(px+ex)+1);y0=max(0,int(py-ey));y1=min(H,int(py+ey)+1)
        if x0>=x1 or y0>=y1: continue
        a0=min(1.0,lf*1.8);sd=i*7+3
        br=.82+.3*h2(i,5,1)
        for v in range(y0,y1):
            for u in range(x0,x1):
                dx=u-px;dy=v-py
                al=dx*co+dy*si;pe=-dx*si+dy*co
                q=max(-hl,min(hl,al));ax=al-q
                d=np.sqrt(ax*ax+pe*pe)
                if d>=R: continue
                aa=min(1.0,R-d)*a0
                rr=d/R;nz=np.sqrt(max(0.0,1-rr*rr))
                lx=ax/R;ly=pe/R
                nx=lx*co-ly*si;ny=lx*si+ly*co
                lu=al/s;lv=pe/s
                # membrane bumps
                k=9.0;e=.12
                b0=vn(lu*k+sd,lv*k,sd)+.5*vn(lu*k*2.3+sd,lv*k*2.3,sd+1)
                bx=vn((lu+e/2)*k+sd,lv*k,sd)+.5*vn((lu+e/2)*k*2.3+sd,lv*k*2.3,sd+1)-b0
                by=vn(lu*k+sd,(lv+e/2)*k,sd)+.5*vn(lu*k*2.3+sd,(lv+e/2)*k*2.3,sd+1)-b0
                am=.42*min(1.0,s/60.0)
                gx=bx*co-by*si;gy=bx*si+by*co
                mx=nx-gx*am;my=ny-gy*am;mz=nz+.15
                m=1/np.sqrt(mx*mx+my*my+mz*mz);mx*=m;my*=m;mz*=m
                dif=max(0.0,-.45*mx-.62*my+.64*mz)
                sp=max(0.0,-.30*mx-.42*my+.86*mz);sp=sp**30
                fr=(1-nz)**2.2
                # nucleoid glow inside
                co2=np.exp(-((lu/(L[i]*.36))**2*2.2+(lv/.24)**2*1.6))*(.75+.25*np.sin(t*2+sd))
                tr=red[i];w=(.10+.62*dif)*br
                r=(.03+.02*tr)+w*(.07*(1-tr)+.80*tr)+fr*(.12*(1-tr)+.95*tr)*.55+co2*(.10*(1-tr)+.65*tr)*.5+sp*.48
                g=.05*(1-tr)+w*(.60*(1-tr)+.10*tr)+fr*(.85*(1-tr)+.22*tr)*.55+co2*(.65*(1-tr)+.12*tr)*.5+sp*.55
                b=.06*(1-tr)+w*(.56*(1-tr)+.12*tr)+fr*(.80*(1-tr)+.25*tr)*.55+co2*(.50*(1-tr)+.12*tr)*.5+sp*.55
                ed=min(1.0,(R-d)/(R*.10+.8));ed=.35+.65*ed
                p=img[v,u]
                p[0]=p[0]*(1-aa)+aa*r*ed*255;p[1]=p[1]*(1-aa)+aa*g*ed*255;p[2]=p[2]*(1-aa)+aa*b*ed*255
