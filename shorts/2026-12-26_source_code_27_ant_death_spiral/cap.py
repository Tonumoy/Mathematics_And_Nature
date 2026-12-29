import json
K=1.09
L=[(0,2.68,.15,'These ants are stuck in a circle.'),(3.18,4.66,2.75,'Many will walk until they die.'),(5.16,6.49,4.65,'They are almost blind.'),(6.93,8.38,6.05,'So they follow a smell.'),(8.82,11.30,7.65,'Each ant leaves a smell trail for the next one.'),(11.70,13.88,10.5,'On a straight path, that works perfectly.'),(14.31,16.72,13.2,'But sometimes, the path bends back.'),(17.12,19.77,15.6,'Now the front ant is following the back ant.'),(20.13,21.34,18.45,'Nobody is leading.'),(21.70,24.27,19.7,'And every lap makes the smell stronger.'),(24.81,28.6,22.3,'In 1921, a scientist wrote about a giant circle.'),(28.98,31.56,25.95,'It was longer than three football fields.'),(31.92,34.42,28.75,'One lap took two and a half hours.'),(34.80,37.78,31.4,'The next day, one tired ant wandered off.'),(38.14,39.77,34.25,'A few others followed its smell.'),(40.18,41.45,36.7,'And the circle broke.'),(41.94,43.73,40.1,'So why do ants get stuck?'),(44.10,46.69,42.0,'Everyone follows, and nobody checks the way.'),(47.05,49.80,44.85,'But one ant stepping out can break the circle.')]
def main():
    C=[]; T=[float(x) for x in open('words.txt').read().split()]; assert len(T)==sum(len(l[3].split()) for l in L),(len(T),sum(len(l[3].split()) for l in L)); q=0
    for i,(a,b,t,s) in enumerate(L):
        d=(b-a)/K; ws=s.split(); n=sum(len(w)+1.6 for w in ws); x=t; W=[]
        for k,w in enumerate(ws): W.append([w,t+max(0,T[q+k]-a)/K,(t+(T[q+k+1]-a)/K) if k+1<len(ws) else t+d])
        W[-1][2]+=.1; q+=len(ws)
        if len(s)>27:
            best=min(range(1,len(ws)),key=lambda k:abs(len(' '.join(ws[:k]))-len(' '.join(ws[k:])))); LL=[W[:best],W[best:]]
        else: LL=[W]
        nx=L[i+1][2] if i+1<len(L) else 47.75; C.append(dict(a=t-.05 if i else 0.,b=min(nx-.05,t+d+.35),L=LL))
    json.dump(C,open('cap.json','w'))
main()
if __name__=='__main__': print([(round(t,2),round(t+(b-a)/K,2)) for a,b,t,s in L])
