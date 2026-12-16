import numpy as np, datetime as dt, json
from astral import Observer
from astral.sun import azimuth, elevation
from zoneinfo import ZoneInfo
z=ZoneInfo("Asia/Kolkata"); o=Observer(28.6139,77.2090)
def series(hh=12,mm=0,year=2027):
    out=[]
    for k in range(365):
        d=dt.datetime(year,1,1,hh,mm,tzinfo=z)+dt.timedelta(days=k)
        out.append((d.strftime('%d %b'),azimuth(o,d),elevation(o,d)))
    return out
def vec(az,el):
    a=np.radians(az);e=np.radians(el); return np.array([np.cos(e)*np.sin(a),np.cos(e)*np.cos(a),np.sin(e)])
def project(S):
    V=np.array([vec(a,e) for _,a,e in S]); c=V.mean(0); c/=np.linalg.norm(c)
    up=np.array([0,0,1.0]); r=np.cross(c,up); r/=np.linalg.norm(r); u=np.cross(r,c)
    P=[(v@r/(v@c), v@u/(v@c)) for v in V]
    return np.array(P)
if __name__=='__main__':
    S=series(); P=project(S)
    print('x',P[:,0].min(),P[:,0].max(),'y',P[:,1].min(),P[:,1].max())
    json.dump({'dates':[s[0] for s in S],'az':[s[1] for s in S],'el':[s[2] for s in S],'xy':P.tolist()},open('ana_delhi_1200.json','w'))
    # eq of time check (NOAA approx) in minutes
    for doy in (1,41,104,166,226,307,335,355):
        B=np.radians(360/365*(doy-81)); print(doy, round(9.87*np.sin(2*B)-7.53*np.cos(B)-1.5*np.sin(B),1))
