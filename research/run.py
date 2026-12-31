"""Reproduce every published StrataDynamo investigation from public/data. python research/run.py [--check]
--check recomputes and compares with the committed results instead of writing them."""
import csv, json, math, pathlib, sys
import numpy as np
from scipy import stats
R=pathlib.Path(__file__).resolve().parent.parent; D=R/"public/data"; O=R/"public/data/research"
def J(n): return json.loads((D/n).read_text())
def rd(x,n=3): return round(float(x),n)

def ols_ar1(y):
    """Slope per decade with a 95% interval that allows for year-to-year persistence (effective sample size from the lag-1 autocorrelation of residuals)."""
    y=np.asarray(y,float); n=len(y); x=np.arange(n)-(n-1)/2; b=(x*y).sum()/(x*x).sum(); e=y-y.mean()-b*x
    r1=max(0,(e[1:]*e[:-1]).sum()/(e*e).sum()); ne=n*(1-r1)/(1+r1); se=math.sqrt((e*e).sum()/(ne-2)/(x*x).sum()); t=stats.t.ppf(.975,ne-2)
    return [rd(b*10,3),rd((b-t*se)*10,3),rd((b+t*se)*10,3),rd(r1,2),rd(ne,1)]

def sd001():
    T=J("temperature.json"); G=J("grid.json"); pub=dict(map(tuple,T["annual"])); yrs=[y for y in range(1975,T["annual"][-1][0]+1)]
    rec={x[0]:x for x in G["recon"]}; last=yrs[-1]
    A=np.fromfile(D/"grid.bin","i1").reshape(-1,90,180); lat=89-2*np.arange(90); w=np.cos(np.radians(lat)); arc=lat>=65
    m={}
    for k,off in dict(b1880_1900=(1880,1900),b1951_1980=(1951,1980),b1991_2020=(1991,2020)).items():
        ref=np.mean([pub[y] for y in range(off[0],off[1]+1)]); m[k]=dict(period=f"{off[0]}–{off[1]}",offset=rd(ref),last=rd(pub[last]-ref),mean10=rd(np.mean([pub[y] for y in range(last-9,last+1)])-ref))
    d=[rec[y][1]-pub[y] for y in range(1951,last+1)]; e=[rec[y][2]-pub[y] for y in range(1951,last+1)]
    return dict(id="SD-001",last=last,n_years=len(yrs),published=[[y,pub[y]] for y in sorted(pub)],weighted=[[y,rec[y][1]] for y in sorted(rec)],unweighted=[[y,rec[y][2]] for y in sorted(rec)],
        trend=dict(published=ols_ar1([pub[y] for y in yrs]),weighted=ols_ar1([rec[y][1] for y in yrs]),unweighted=ols_ar1([rec[y][2] for y in yrs])),
        last_values=dict(published=pub[last],weighted=rec[last][1],unweighted=rec[last][2]),
        max_gap_weighted=rd(max(map(abs,d))),mean_gap_weighted=rd(np.mean(np.abs(d))),max_gap_unweighted=rd(max(map(abs,e))),mean_gap_unweighted=rd(np.mean(np.abs(e))),
        arctic_cells=rd(arc.mean()*100,1),arctic_area=rd(w[arc].sum()/w.sum()*100,1),baselines=m)

DRAWS=[]  # every random zoning: number, two rank correlations, and one letter per tract naming its zone
def draws_csv():
    return "draw,rho_poverty_heat,rho_trees_heat,zone_of_each_tract\n"+"".join(f"{i},{a:.10f},{b:.10f},{k}\n" for i,a,b,k in DRAWS)

def sd002(draws=1000,seed=20261229):
    from shapely.geometry import shape
    from shapely.strtree import STRtree
    F=[f for f in J("baltimore.geojson")["features"]]; P=[f["properties"] for f in F]
    ok=[i for i,p in enumerate(P) if p["pov"] is not None and p["pop"]>0]; P=[P[i] for i in ok]; g=[shape(F[i]["geometry"]) for i in ok]
    a=lambda k:np.array([p[k] for p in P],float); lst,lstp,pop,pov,tree,area=map(a,("lst","lstp","pop","pov","tree","area")); csa=np.array([p["csa"] for p in P]); u=np.unique(csa)
    wm=lambda v,w:float((v*w).sum()/w.sum()); rho=lambda x,y:float(stats.spearmanr(x,y).statistic)
    poor=pop*pov/100; non=pop-poor
    gap=lambda i:wm(lstp[i],poor[i])-wm(lstp[i],non[i])
    allx=np.arange(len(P)); rng=np.random.default_rng(seed); groups=[np.where(csa==c)[0] for c in u]
    B=[]
    for _ in range(draws):
        i=np.concatenate([groups[k] for k in rng.integers(0,len(u),len(u))]); B.append((gap(i),rho(lstp[i],pov[i]),wm(lstp[i],pop[i])-wm(lst[i],area[i]),rho(lst[i],tree[i])))
    ci=lambda k:[rd(np.quantile([b[k] for b in B],q)) for q in(.025,.975)]
    agg=lambda lab:(lambda L:(np.array([wm(lstp[lab==l],pop[lab==l]) for l in L]),np.array([wm(pov[lab==l],pop[lab==l]) for l in L]),np.array([wm(tree[lab==l],area[lab==l]) for l in L]),np.array([wm(lst[lab==l],area[lab==l]) for l in L])))(np.unique(lab))
    c1,c2,c3,c4=agg(csa)
    # zoning effect: grow random contiguous zones, as many as there are community areas
    tr=STRtree(g); nb=[[int(j) for j in tr.query(x.buffer(1e-5)) if j!=i and g[j].intersects(x.buffer(1e-5))] for i,x in enumerate(g)]
    Z=[]; keep=[]; A="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789"
    for _ in range(draws):
        lab=-np.ones(len(P),int); seeds=rng.choice(len(P),len(u),replace=False); lab[seeds]=np.arange(len(u)); front=[(s,t) for s in seeds for t in nb[s]]
        while front:
            k=rng.integers(len(front)); s,t=front[k]; front[k]=front[-1]; front.pop()
            if lab[t]<0: lab[t]=lab[s]; front+=[(t,v) for v in nb[t] if lab[v]<0]
        lab[lab<0]=np.arange((lab<0).sum())+10**6
        x,y,tt,ll=agg(lab); Z.append((rho(x,y),rho(ll,tt))); keep.append("".join(A[v] for v in lab))  # a label past 61 would mean an unassigned tract, and fails here
    DRAWS[:]=[(i+1,a,b,k) for i,((a,b),k) in enumerate(zip(Z,keep))]
    z=np.array(Z); h=np.histogram(z[:,0],bins=np.arange(-.2,1.01,.05))
    return dict(id="SD-002",version="1.1",n_tracts=len(P),n_csa=len(u),population=int(pop.sum()),draws=draws,seed=seed,
        city_area=rd(wm(lst,area),2),city_pop=rd(wm(lstp,pop),2),pop_minus_area=[rd(wm(lstp,pop)-wm(lst,area),2)]+[rd(x,2) for x in ci(2)],range=[rd(lst.min(),1),rd(lst.max(),1)],
        poor=rd(wm(lstp,poor),2),nonpoor=rd(wm(lstp,non),2),gap=[rd(gap(allx),2)]+[rd(x,2) for x in ci(0)],
        rho_pov=dict(tract=rd(rho(lstp,pov),2),ci=[rd(x,2) for x in ci(1)],csa=rd(rho(c1,c2),2),zones=[rd(np.quantile(z[:,0],q),2) for q in(.025,.5,.975)],extremes=[rd(z[:,0].min(),2),rd(z[:,0].max(),2)]),
        rho_tree=dict(tract=rd(rho(lst,tree),2),ci=[rd(x,2) for x in ci(3)],csa=rd(rho(c4,c3),2),zones=[rd(np.quantile(z[:,1],q),2) for q in(.025,.5,.975)],extremes=[rd(z[:,1].min(),2),rd(z[:,1].max(),2)]),
        hist=[[rd(b,2),int(n)] for b,n in zip(h[1],h[0])],points=[[p["pov"],p["lstp"],p["tree"],p["lst"],p["id"]] for p in P])

def sd003():
    C=J("carbon.json"); s=C["start"]; W=C["world"]; last=max(i for i,v in enumerate(W["co2"]) if v)+s
    has=lambda y:[k for k,c in C["countries"].items() if c.get("cons") and c["cons"][y-s] is not None and c["co2"][y-s] and (c.get("pop") or [0]*99)[y-s] and c["pop"][y-s]>=5e6]
    yr=max(y for y in range(1990,last+1) if len(has(y))>=60)
    def row(k,y):
        c=C["countries"][k]; t,q,p=c["co2"][y-s],c["cons"][y-s],c["pop"][y-s]; return [k,c["n"],t,q,rd(t*1e6/p,2),rd(q*1e6/p,2),rd((q/t-1)*100,1)]
    T=[row(k,yr) for k in has(yr)]; t=np.array([x[4] for x in T]); q=np.array([x[5] for x in T]); rt=stats.rankdata(-t); rq=stats.rankdata(-q)
    for x,a,b in zip(T,rt,rq): x+= [int(a),int(b)]
    pct=np.array([x[6] for x in T]); py=yr-10; prev={k:row(k,py)[6] for k in has(py)}; both=[(x[6],prev[x[0]]) for x in T if x[0] in prev]
    wt=sum(x[2] for x in T); 
    tr={k:[[y,row(k,y)[4],row(k,y)[5]] for y in range(1990,yr+1) if k in has(y)] for k in("USA","GBR","DEU","CHN","IND","CHE","ZAF","JPN")}
    return dict(id="SD-003",year=yr,n=len(T),share_of_world=rd(wt/W["co2"][yr-s]*100,1),importers=int((pct>0).sum()),over20=int((np.abs(pct)>20).sum()),median_abs=rd(np.median(np.abs(pct)),1),spearman=rd(stats.spearmanr(t,q).statistic,3),
        moved5=int((np.abs(rt-rq)>=5).sum()),maxmove=int(np.abs(rt-rq).max()),same_sign=[sum((a>0)==(b>0) for a,b in both),len(both)],prev_year=py,cv=dict(territorial=rd(t.std(ddof=1)/t.mean(),2),consumption=rd(q.std(ddof=1)/q.mean(),2)),table=sorted(T,key=lambda x:-x[6]),series=tr)

def close(a,b,p=""):
    if isinstance(a,dict): return a.keys()==b.keys() and all(close(a[k],b[k],p+"/"+k) for k in a)
    if isinstance(a,list): return len(a)==len(b) and all(close(x,y,p+f"/{i}") for i,(x,y) in enumerate(zip(a,b)))
    ok=a==b or (isinstance(a,(int,float)) and isinstance(b,(int,float)) and abs(a-b)<=1e-6)
    if not ok: print("  differs at",p,a,b)
    return ok
if __name__=="__main__":
    O.mkdir(parents=True,exist_ok=True); bad=0
    for f in (sd001,sd002,sd003):
        r=json.loads(json.dumps(f())); p=O/(r["id"]+".json")
        if r["id"]=="SD-002":
            q=O/"SD-002-draws.csv"
            if "--check" not in sys.argv: q.write_text(draws_csv())
            else:
                same=[l.split(",")[3] for l in q.read_text().split()]==[l.split(",")[3] for l in draws_csv().split()]; bad+=not same; print("SD-002 zonings","reproduced" if same else "DO NOT MATCH")
        if "--check" in sys.argv: ok=close(json.loads(p.read_text()),r); bad+=not ok; print(r["id"],"reproduced" if ok else "DOES NOT MATCH")
        else: p.write_text(json.dumps(r,separators=(",",":"),ensure_ascii=False)); print(r["id"],{k:v for k,v in r.items() if k not in("published","weighted","unweighted","points","table","series","hist")})
    sys.exit(bad)
