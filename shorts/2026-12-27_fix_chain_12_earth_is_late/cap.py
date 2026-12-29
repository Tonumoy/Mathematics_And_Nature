"""Voice cuts and word times. (from, to, film time, text)"""
import json
K=1.10; DUR=52.5
L=[(0,2.45,.10,"On New Year’s Eve, Earth will be late."),(2.92,5.68,2.60,"A year should be one full trip around the Sun."),(6.10,10.2,5.30,"This year, the calendar stops after 365 days."),(10.56,13.1,9.20,"But Earth needs almost six hours more."),(13.54,16.52,11.75,"It is still 600,000 kilometres short."),(16.93,18.42,14.60,"That is farther than the Moon."),
(18.86,22.68,16.40,"So Julius Caesar added a leap day, every four years."),(23.04,25.86,20.0,"But that made each year eleven minutes too long."),(26.18,27.05,22.70,"Tiny, right?"),(27.44,30.98,23.65,"By 1582, spring came ten days early."),
(31.38,34.2,27.20,"A doctor named Luigi Lilio found the fix."),(34.55,37.68,29.90,"Skip three leap days, every 400 years."),(38.02,39.98,32.90,"He died before anyone could use it."),
(40.34,42.9,34.85,"But the old ten-day mistake still had to go."),(43.26,46.1,37.40,"So on the fourth of October, Rome went to sleep."),(46.40,48.12,40.35,"And woke up on the fifteenth."),(48.42,50.7,42.10,"You can still see the gap on an iPhone."),
(51.08,52.85,44.50,"So why is Earth late?"),(53.23,56.5,46.20,"A year is 365 days, and a bit."),(56.83,59.85,49.30,"Leap days, and skipped ones, keep us on time.")]
WT=[float(x) for x in "0 .24 .4 .72 1.36 1.6 1.84 2.08 2.96 3.12 3.44 3.68 3.92 4.32 4.56 4.92 5.12 5.28 6.16 6.4 6.96 7.24 7.52 8 8.4 9.8 10.56 10.8 11.2 11.64 12 12.32 12.72 13.52 13.68 13.92 14.32 15.12 16.16 16.96 17.12 17.28 17.68 17.88 18.08 18.96 19.36 19.84 20.32 20.64 20.8 21.04 21.68 21.92 22.24 23.04 23.2 23.48 23.68 23.92 24.24 24.8 25.2 25.44 26.24 26.88 27.52 27.7 29.12 29.6 30 30.24 30.64 31.44 31.72 32 32.32 32.8 33.36 33.64 33.76 34.64 35.04 35.36 35.76 36.32 36.64 37.2 38.08 38.24 38.72 38.96 39.44 39.6 39.84 40.36 40.48 40.64 41 41.36 42.08 42.32 42.48 42.68 43.36 43.48 43.6 43.84 44.04 44.16 45.04 45.44 45.6 45.76 46.48 46.64 46.88 47.24 47.36 47.56 48.56 48.72 48.96 49.28 49.44 49.64 49.84 50 50.2 51.36 51.6 51.92 52.24 52.56 53.28 53.44 53.84 54.1 55.36 56 56.13 56.24 57 57.32 57.76 57.92 58.32 58.88 59.12 59.28 59.44".split()]
n=sum(len(l[3].split()) for l in L); assert n==len(WT),(n,len(WT))
CAP=[];q=0
for i,(a,b,t,s) in enumerate(L):
    ws=s.split(); W=[[w,t+max(0,WT[q+k]-a)/K] for k,w in enumerate(ws)]; q+=len(ws); e=t+(b-a)/K
    for k in range(len(W)): W[k].append(W[k+1][1] if k+1<len(W) else e)
    if len(s)>27: m=min(range(1,len(ws)),key=lambda k:abs(len(' '.join(ws[:k]))-len(' '.join(ws[k:])))); G=[W[:m],W[m:]]
    else: G=[W]
    nx=L[i+1][2] if i+1<len(L) else DUR; CAP.append(dict(a=t-.05,b=min(nx-.05,e+.4) if i+1<len(L) else 52.12,L=G))
if __name__=='__main__': print([(l[2],round(l[2]+(l[1]-l[0])/K,2)) for l in L]); print(sum(l[2]+(l[1]-l[0])/K>L[i+1][2] for i,l in enumerate(L[:-1])),'overlaps')
