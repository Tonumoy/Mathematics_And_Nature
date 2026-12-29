"""Voice cuts and word times. (from, to, film time, text)"""
import json
K=1.12; DUR=43.6
L=[(0,3.64,.05,"Eight strange letters are hiding inside a virus."),(4.33,7.10,3.70,"DNA is read three letters at a time."),(7.34,9.80,6.30,"Add one letter, and the message breaks."),(9.98,12.08,8.70,"Add three, and it works again."),(12.45,16.98,10.90,"One evening in 1961, two scientists saw it first."),(17.18,21.32,15.10,"Francis Crick told Leslie Barnett: only you and I know this."),(21.66,24.98,19.0,"For 65 years, three has been the rule."),(25.12,29.54,22.15,"This month, the AI Claude read raw DNA from a virus."),(29.86,33.30,26.25,"Inside one gene, eight letters break the threes."),(33.38,36.66,29.50,"It also found a tiny part with two arms."),(36.70,38.82,32.50,"That part may read all eight"),(38.87,40.02,34.86,"as one word."),(40.14,42.02,36.08,"Nobody has tested it yet."),(42.22,45.46,37.90,"So, life reads DNA in threes."),(0,2.70,40.95,"But this virus may use an eight.")]
WT=[float(x) for x in "0 .40 1.04 1.52 1.76 2.24 2.68 2.80 4.347 4.96 5.12 5.52 5.84 6.24 6.4 6.48 7.36 7.68 7.92 8.44 8.56 8.64 9.04 10 10.32 11 11.12 11.32 11.52 12.48 12.6 12.96 13.2 14.72 14.96 15.72 15.92 16.28 17.2 17.52 17.88 18.16 18.52 19.44 19.84 20 20.4 20.48 20.72 21.68 21.88 22.68 23.4 23.68 23.92 24.08 24.32 25.14 25.28 25.84 26 26.4 27.04 27.36 27.68 28.32 28.48 28.56 29.88 30.16 30.4 31.24 31.44 31.92 32.2 32.4 33.4 33.52 33.84 34.16 34.52 34.8 35.2 35.56 35.76 36.72 36.96 37.28 37.52 37.84 38.16 38.88 39.04 39.28 40.16 40.64 40.96 41.2 41.4 42.24 42.88 43.28 43.68 44.32 44.56 0 .32 .56 1.40 1.60 1.84 2.08".split()]
n=sum(len(l[3].split()) for l in L); assert n==len(WT),(n,len(WT))
CAP=[];q=0
for i,(a,b,t,s) in enumerate(L):
    ws=s.split(); W=[[w,t+max(0,WT[q+k]-a)/K] for k,w in enumerate(ws)]; q+=len(ws); e=t+(b-a)/K
    for k in range(len(W)): W[k].append(W[k+1][1] if k+1<len(W) else e)
    if len(s)>27: m=min(range(1,len(ws)),key=lambda k:abs(len(' '.join(ws[:k]))-len(' '.join(ws[k:])))); G=[W[:m],W[m:]]
    else: G=[W]
    nx=L[i+1][2] if i+1<len(L) else DUR; CAP.append(dict(a=t-.05,b=min(nx-.05,e+.4) if i+1<len(L) else 43.3,L=G))
if __name__=='__main__': print([(l[2],round(l[2]+(l[1]-l[0])/K,2)) for l in L]); print(sum(l[2]+(l[1]-l[0])/K>L[i+1][2] for i,l in enumerate(L[:-1])),'overlaps')
