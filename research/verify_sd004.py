"""Second calculation for SD-004, with the standard library only. It does not import sd004.py and reads its answer only to compare.
Starts from the block and tract tables and rebuilds every rank. python research/verify_sd004.py"""
import csv, json, pathlib, sys
R=pathlib.Path(__file__).resolve().parent.parent; D=R/"public/data"
def rank_all(v): return {k:1+sum(o>x for o in v.values()) for k,x in v.items()}
def build(digits=None):
    s={}
    for r in csv.DictReader((R/"data/source/baltimore_blocks.csv").open()):
        if r["lst3"] in("","nan"): continue
        a=s.setdefault(r["tract"],[0,0,0,0]); t,p,l=float(r["lst3"]),int(r["POP100"]),int(r["AREALAND"]); a[0]+=t*p; a[1]+=p; a[2]+=t*l; a[3]+=l
    T={r["GEOID"]:r for r in csv.DictReader((D/"baltimore_tracts.csv").open()) if r["pop2020"] and float(r["pop2020"])>0 and r["lst_c"] and r["lst_popw_c"]}
    v=dict(area={k:float(r["lst_c"]) for k,r in T.items()},land={k:s[k][2]/s[k][3] for k in T},people={k:s[k][0]/s[k][1] for k in T})
    if digits is not None: v={a:{k:round(x,digits) for k,x in b.items()} for a,b in v.items()}
    return T,v,{a:rank_all(b) for a,b in v.items()}
def main():
    T,v,r=build(); O=json.loads((D/"research/SD-004.json").read_text()); X=O["results"]["all"]; bad=[]; ok=lambda c,m: None if c else bad.append(m)
    ok(len(T)==X["tracts"],"number of tracts"); ok(max(abs(v["people"][k]-float(T[k]["lst_popw_c"])) for k in T)<1e-9,"the published resident weighting cannot be rebuilt from blocks")
    for a,b,name in(("area","people","area_to_people"),("area","land","area_to_land"),("land","people","land_to_people")):
        for k in(5,10,20):
            A={g for g in T if r[a][g]<=k}; B={g for g in T if r[b][g]<=k}; q=X[name][str(k)]
            ok(len(A&B)==q["shared"],f"{name} {k}: shared"); ok({(e["id"],e["before"],e["after"]) for e in q["enter"]}=={(g,r[a][g],r[b][g]) for g in B-A},f"{name} {k}: entering"); ok({(e["id"],e["before"],e["after"]) for e in q["leave"]}=={(g,r[a][g],r[b][g]) for g in A-B},f"{name} {k}: leaving")
    names={T[g]["NAME"].replace("Census Tract ",""):g for g in T}
    for row in csv.DictReader((D/"research/SD-004-ranks.csv").open()):
        g=names[row["tract"]]; ok([int(row["rank_every_pixel"]),int(row["rank_land_weighted"]),int(row["rank_resident_weighted"])]==[r["area"][g],r["land"][g],r["people"][g]],f"ranks of tract {row['tract']}")
    print("\n".join(bad[:20]) or f"SD-004: {len(T)} tracts, every rank and every list rebuilt from the block table"); return 1 if bad else 0
if __name__=="__main__": sys.exit(main())
