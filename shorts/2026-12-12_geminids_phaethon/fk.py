import re,sys,pyphen
d=pyphen.Pyphen(lang='en_US');t=open(sys.argv[1]).read()
sents=[s for s in re.split(r'[.?!:]\s*|\n',t) if s.strip()]
words=re.findall(r"[A-Za-z']+|\d+",t)
def syl(w):
  if w.isdigit(): return len(w)
  return max(1,len(d.inserted(w).split('-')))
S=sum(syl(w) for w in words)
print('words',len(words),'sents',len(sents),'FK',round(0.39*len(words)/len(sents)+11.8*S/len(words)-15.59,1),'max',max(len(s.split()) for s in sents))
