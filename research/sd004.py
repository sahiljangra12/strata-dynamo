"""SD-004. Does Baltimore's list of hottest census tracts change when heat is weighted by where people live?
Exploratory. python research/sd004.py [--check]
Three rankings of the same summers (Landsat, June to August, 2019-2025):
  area        mean of every satellite pixel inside the tract (lst_c, as published)
  land        mean of census blocks weighted by their land area, so harbor water has no weight
  people      mean of census blocks weighted by their 2020 residents (lst_popw_c, as published, rebuilt here)
Rank 1 is the hottest. Equal values share the better rank. Ranks use full precision."""
import hashlib, json, pathlib, sys
import numpy as np, pandas as pd
R=pathlib.Path(__file__).resolve().parent.parent; OUT=R/"public/data/research/SD-004.json"; CSV=R/"public/data/research/SD-004-ranks.csv"; K=(5,10,20); PIXEL=900
def rk(s): return s.rank(ascending=False,method="min").astype(int)
def rd(x,n=2): return round(float(x),n)
def top(d,c,k): return set(d.index[d[c]<=k])
def compare(d,a,b):
    o={}
    for k in K:
        A,B=top(d,a,k),top(d,b,k); mv=lambda S:[dict(id=g,tract=d.name[g],area=d.csa[g],before=int(d[a][g]),after=int(d[b][g])) for g in sorted(S,key=lambda g:d[b][g])]
        o[str(k)]=dict(shared=len(A&B),enter=mv(B-A),leave=mv(A-B))
    return o
def main():
    man=json.loads((R/"research/protocols/SD-004-sources.json").read_text())
    for f in man["files"]:
        if hashlib.sha256((R/f["path"]).read_bytes()).hexdigest()!=f["sha256"]: sys.exit(f"{f['path']} is not the version this study was written for. Stopping.")
    t=pd.read_csv(R/"public/data/baltimore_tracts.csv",dtype={"GEOID":str}).set_index("GEOID"); b=pd.read_csv(R/"data/source/baltimore_blocks.csv",dtype={"GEOID":str,"tract":str})
    geo={f["properties"]["id"] for f in json.loads((R/"public/data/baltimore.geojson").read_text())["features"]}
    audit=dict(rows=len(t),duplicate_ids=int(t.index.duplicated().sum()),without_outline=sorted(set(t.index)-geo),outline_without_row=sorted(geo-set(t.index)),no_residents_or_heat=sorted(t.index[~(t.pop2020>0)|t.lst_c.isna()|t.lst_popw_c.isna()]),no_poverty_estimate=sorted(t.index[(t.pop2020>0)&t.pct_poverty.isna()]))
    q=b[b.lst3.notna()]; w=lambda col,by:(q[col]*q[by]).groupby(q.tract).sum()/q[by].groupby(q.tract).sum()
    t["people"]=w("lst3","POP100"); t["land"]=w("lst3","AREALAND"); t["people_one_pixel"]=(lambda z:(z.lst*z.POP100).groupby(z.tract).sum()/z.POP100.groupby(z.tract).sum())(b[b.lst.notna()])
    d=t[(t.pop2020>0)&t.lst_c.notna()&t.lst_popw_c.notna()].copy(); d["name"]=d.NAME.str.replace("Census Tract ",""); d["water_ratio"]=d.lst_c_npix*PIXEL/d.aland_m2
    yrs=[f"lst_{y}" for y in range(2019,2026)]; res={}
    for key,s in (("all",d),("sd002_sample",d[d.pct_poverty.notna()])):
        s=s.copy(); s["r_area"],s["r_land"],s["r_people"]=rk(s.lst_c),rk(s.land),rk(s.people)
        g=lambda c,k:(lambda v:rd(v[k-1]-v[k],3))(np.sort(s[c].to_numpy())[::-1]); s["avg7"]=s[yrs].mean(axis=1); s["r7"]=rk(s.avg7); s["r1px"]=rk(s.people_one_pixel); s["rr"]=rk(s.people.round(0))
        drop={y[4:]:len(top(s,"r7",10)&set(s.index[rk(s[[z for z in yrs if z!=y]].mean(axis=1))<=10])) for y in yrs}; mv=(s.r_area-s.r_people).abs()
        res[key]=dict(tracts=len(s),residents=int(s.pop2020.sum()),ties=dict(area=int(s.lst_c.duplicated().sum()),land=int(s.land.duplicated().sum()),people=int(s.people.duplicated().sum())),
            area_to_people=compare(s,"r_area","r_people"),area_to_land=compare(s,"r_area","r_land"),land_to_people=compare(s,"r_land","r_people"),
            cutoff_gap={str(k):dict(area=g("lst_c",k),land=g("land",k),people=g("people",k)) for k in K},moved10=int((mv>=10).sum()),median_move=rd(mv.median(),1),
            rank_correlation=rd(s.r_area.corr(s.r_people)),leave_one_summer_out=drop,one_pixel_top10_shared=len(top(s,"r_people",10)&top(s,"r1px",10)))
        if key=="all": full=s
    f=full; wet=f[f.water_ratio>1.15]; lines={}
    # how sensitive is the resident ranking to one census block?
    for gid in sorted(top(f,"r_people",10)|top(f,"r_area",10)):
        z=q[(q.tract==gid)&(q.POP100>0)]; tot=(z.lst3*z.POP100).sum(); n=z.POP100.sum(); alt=(tot-z.lst3*z.POP100)/(n-z.POP100); others=f.people.drop(gid).to_numpy()
        lines[gid]=dict(tract=f.name[gid] if False else f.loc[gid,"name"],blocks=int(len(z)),worst=int(max((others>v).sum() for v in alt)+1),best=int(min((others>v).sum() for v in alt)+1),share_of_residents_in_largest_block=rd(z.POP100.max()/n*100,0))
    out=dict(id="SD-004",version="0.1",kind="exploratory",period="June to August, 2019 to 2025",rebuild=dict(largest_difference=float(f"{(f.people-f.lst_popw_c).abs().max():.2e}")),audit=audit,land_range=[rd(f.land.min(),1),rd(f.land.max(),1)],results=res,
        water=dict(rule="satellite pixels cover at least 15% more ground than the tract's land area",tracts=[dict(id=g,tract=r["name"],area=r.csa,ratio=rd(r.water_ratio),c_area=rd(r.lst_c,1),c_land=rd(r.land,1),c_people=rd(r.people,1),r_area=int(r.r_area),r_land=int(r.r_land),r_people=int(r.r_people)) for g,r in wet.sort_values("water_ratio",ascending=False).iterrows()]),
        one_block_left_out=lines,top=[dict(id=g,tract=r["name"],area=r.csa,residents=int(r.pop2020),trees=rd(r.pct_tree,0),c_area=rd(r.lst_c,1),c_people=rd(r.people,1),r_area=int(r.r_area),r_land=int(r.r_land),r_people=int(r.r_people)) for g,r in f[(f.r_area<=10)|(f.r_people<=10)].sort_values("r_people").iterrows()])
    c=f.sort_values("r_people")[["name","csa","pop2020","lst_c","land","people","r_area","r_land","r_people","water_ratio"]].copy(); c.columns=["tract","community_area","residents_2020","c_every_pixel","c_land_weighted","c_resident_weighted","rank_every_pixel","rank_land_weighted","rank_resident_weighted","pixel_to_land_ratio"]
    c["residents_2020"]=c.residents_2020.astype(int); return json.loads(json.dumps(out)),c.to_csv(lineterminator="\n",float_format="%.6f")
if __name__=="__main__":
    o,c=main(); js=json.dumps(o,separators=(",",":"),ensure_ascii=False)
    if "--check" in sys.argv:
        ok=json.loads(OUT.read_text())==o and CSV.read_text()==c; print("SD-004","reproduced" if ok else "DOES NOT MATCH"); sys.exit(not ok)
    OUT.write_text(js); CSV.write_text(c); print(json.dumps(o,indent=1,ensure_ascii=False))
