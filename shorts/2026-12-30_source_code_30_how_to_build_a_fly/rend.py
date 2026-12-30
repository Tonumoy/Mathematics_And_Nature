import sys,os,time,multiprocessing as mp;sys.path.insert(0,'/root/.claude/skills/synced/f1f87370-52b8-496e-ba8a-9656ac2139f2_58eef363-56b3-4229-9252-1f16c208ce3b/pro-visual-studio/scripts')
import render_page as r
def go(a):
    from playwright.sync_api import sync_playwright
    u,F=a
    with sync_playwright() as p:
        b,g=r.open_page(p,u,1080,1920);n=0
        for f in F:
            o=f'/home/claude/fly/fr/{f:05d}.jpg'
            open(o+'.t','wb').write(r.shoot(g,f/30));os.replace(o+'.t',o);n+=1
            if n%400==0: b.close();b,g=r.open_page(p,u,1080,1920)
        b.close()
if __name__=='__main__':
    os.makedirs('/home/claude/fly/fr',exist_ok=True);R=sys.argv[1:] or ['0-82'];F=[]
    for x in R: a,b=map(float,x.split('-'));F+=range(int(a*30),min(2460,int(round(b*30))))
    if not sys.argv[1:]: F=[f for f in F if not os.path.exists(f'/home/claude/fly/fr/{f:05d}.jpg')]
    u=f"http://127.0.0.1:{r.serve('/home/claude/fly/work')}/film/film.html";s=time.time();N=3
    P=[mp.Process(target=go,args=((u,F[i::N]),)) for i in range(N)];[p.start() for p in P];[p.join() for p in P];print('done',len(F),time.time()-s)
