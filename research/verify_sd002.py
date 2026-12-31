"""Second calculation for SD-002. It does not import run.py, numpy or scipy, and it uses no published answer as an input.
From the saved zone of every tract in every draw, it checks coverage, the number of zones, that each zone is in one piece, and works out both
correlations again. Then it asks whether the published ends are really the 2.5th and 97.5th percentiles. python research/verify_sd002.py"""
import csv, json, math, pathlib, sys
from shapely.geometry import shape
D=pathlib.Path(__file__).resolve().parent.parent/"public/data"

def quantile(v,q):  # linear interpolation between order statistics, the usual definition (type 7)
    s=sorted(v); h=(len(s)-1)*q; i=math.floor(h); return s[i]+(h-i)*(s[min(i+1,len(s)-1)]-s[i])
def ranks(v):
    pos={}
    for i,x in enumerate(sorted(v),1): pos.setdefault(x,[]).append(i)
    return [sum(pos[x])/len(pos[x]) for x in v]
def pearson(a,b):
    ma,mb=sum(a)/len(a),sum(b)/len(b); return sum((x-ma)*(y-mb) for x,y in zip(a,b))/math.sqrt(sum((x-ma)**2 for x in a)*sum((y-mb)**2 for y in b))
def endpoint_errors(stated,draws,half=.005+1e-9):
    """Each stated end is compared with its own percentile. A correct width with both ends shifted must not pass."""
    return [f"{name}: stated {s}, draws give {quantile(draws,q):.4f}" for name,s,q in zip(("lower end","median","upper end"),stated,(.025,.5,.975)) if abs(s-quantile(draws,q))>half]

def main():
    R=json.loads((D/"research/SD-002.json").read_text()); rows=list(csv.DictReader((D/"research/SD-002-draws.csv").open())); bad=[]
    F=[f for f in json.loads((D/"baltimore.geojson").read_text())["features"] if f["properties"]["pov"] is not None and (f["properties"]["pop"] or 0)>0]
    P=[f["properties"] for f in F]; g=[shape(f["geometry"]) for f in F]; n=len(P)
    near=[[j for j in range(n) if j!=i and g[i].distance(g[j])<=2e-5] for i in range(n)]
    if n!=R["n_tracts"]: bad.append(f"{n} tracts, not {R['n_tracts']}")
    pov,tree=[],[]
    for r in rows:
        z={}
        for i,c in enumerate(r["zone_of_each_tract"]): z.setdefault(c,[]).append(i)
        if sum(map(len,z.values()))!=n: bad.append(f"draw {r['draw']}: a tract is missing")
        if len(z)!=R["n_csa"]: bad.append(f"draw {r['draw']}: {len(z)} zones")
        for m in z.values():
            left=set(m); todo=[left.pop()]
            while todo: k=[j for j in near[todo.pop()] if j in left]; left-=set(k); todo+=k
            if left: bad.append(f"draw {r['draw']}: a zone is in pieces")
        mean=lambda v,w:[sum(P[i][v]*P[i][w] for i in m)/sum(P[i][w] for i in m) for m in z.values()]
        a=pearson(ranks(mean("lstp","pop")),ranks(mean("pov","pop"))); b=pearson(ranks(mean("lst","area")),ranks(mean("tree","area"))); pov.append(a); tree.append(b)
        if abs(a-float(r["rho_poverty_heat"]))>1e-9 or abs(b-float(r["rho_trees_heat"]))>1e-9: bad.append(f"draw {r['draw']}: correlation differs")
    if len(rows)!=R["draws"]: bad.append(f"{len(rows)} draws, not {R['draws']}")
    for name,v,k in (("poverty",pov,"rho_pov"),("trees",tree,"rho_tree")):
        bad+=[name+" "+e for e in endpoint_errors(R[k]["zones"],v)]
        if [round(min(v),2),round(max(v),2)]!=R[k]["extremes"]: bad.append(name+" extremes differ")
        lo,hi=R[k]["zones"][0],R[k]["zones"][2]; print(f"{name}: middle 95% {quantile(v,.025):.4f} to {quantile(v,.975):.4f}; all draws {min(v):.4f} to {max(v):.4f}; {sum(x<lo for x in v)} below {lo}, {sum(x>hi for x in v)} above {hi}")
    if sum(k for _,k in R["hist"])!=len(rows): bad.append("histogram does not add up")
    for lo,k in R["hist"]:
        m=sum(lo-1e-9<=x<lo+.05-1e-9 for x in pov)
        if m!=k: bad.append(f"histogram bar at {lo}: {k}, draws give {m}")
    print("\n".join(bad[:20]) or f"SD-002: {len(rows)} zonings checked, each covering {n} tracts with {R['n_csa']} connected zones"); return 1 if bad else 0
if __name__=="__main__": sys.exit(main())
