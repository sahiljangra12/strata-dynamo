"""Fetch, validate, transform and publish. A dataset that fails any check is held back:
its last verified file stays in public/data and the manifest records the failure.

python pipeline/refresh.py [--raw DIR] [--offline] [--inject-failure ID]
"""
import argparse, csv, datetime as dt, gzip, hashlib, io, json, math, pathlib, sys, time, urllib.request
import numpy as np, pandas as pd
from scipy.io import netcdf_file
from sources import SOURCES
ROOT=pathlib.Path(__file__).resolve().parent.parent
OUT=ROOT/"public/data"
NOW=dt.datetime.now(dt.timezone.utc)
STAMP=NOW.strftime("%Y-%m-%dT%H:%M:%SZ")

class Hold(Exception): "A validation failure. The affected dataset is not published."
def need(ok,msg):
    if not ok: raise Hold(msg)

def fetch(key,raw,offline):
    s=SOURCES[key]; p=raw/s["file"]
    if not offline:
        last=None
        for i in range(4):
            try:
                r=urllib.request.Request(s["url"],headers={"User-Agent":"StrataDynamo (github.com/sahiljangra12/strata-dynamo)"})
                with urllib.request.urlopen(r,timeout=120) as f: b=f.read(200_000_000)
                p.write_bytes(b); break
            except Exception as e: last=e; time.sleep(2**i)
        else: raise Hold(f"{key}: provider unavailable ({last})")
    if not p.exists(): raise Hold(f"{key}: no file")
    return p
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def num(x):
    try: v=float(x)
    except (TypeError,ValueError): return None
    return v if math.isfinite(v) else None
def r(v,n=2): return None if v is None or not math.isfinite(v) else round(float(v),n)
def dump(name,obj): 
    p=OUT/name; p.parent.mkdir(parents=True,exist_ok=True); p.write_text(json.dumps(obj,separators=(",",":"),allow_nan=False)); return p
def dump_csv(name,head,rows):
    p=OUT/name
    with open(p,"w",newline="") as f:
        w=csv.writer(f); w.writerow(head); w.writerows([["" if v is None else v for v in x] for x in rows])
    return p
def previous(name):
    p=OUT/name
    return json.loads(p.read_text()) if p.exists() and p.suffix==".json" else None

# ---------------------------------------------------------------- temperature
MON="Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
def temperature(get):
    p=get("gistemp_table"); L=p.read_text().splitlines()
    i=next((k for k,l in enumerate(L) if l.startswith("Year,")),None); need(i is not None,"header row missing")
    rows=list(csv.DictReader(L[i:])); need(rows and all(m in rows[0] for m in MON+["J-D"]),"columns changed")
    years=[int(x["Year"]) for x in rows]; need(years==list(range(1880,years[-1]+1)),"years are not consecutive from 1880")
    monthly=[[y,m+1,num(x[MON[m]])] for y,x in zip(years,rows) for m in range(12)]
    while monthly[-1][2] is None: monthly.pop()
    need(all(v is not None and -3<v<4 for *_,v in monthly),"implausible or missing month")
    need((monthly[-1][0],monthly[-1][1])<=(NOW.year,NOW.month),"month in the future")
    annual=[[y,num(x["J-D"])] for y,x in zip(years,rows) if num(x["J-D"]) is not None]
    base=[v for y,v in annual if 1951<=y<=1980]; need(abs(sum(base)/30)<0.011,"1951-1980 mean is not zero: reference period changed")
    z=get("gistemp_zonal"); Z=list(csv.DictReader(z.read_text().splitlines()))
    bands=["64N-90N","44N-64N","24N-44N","EQU-24N","24S-EQU","44S-24S","64S-44S","90S-64S"]
    need(all(b in Z[0] for b in bands+["NHem","SHem"]),"zonal columns changed")
    zon={b:[num(x[b]) for x in Z] for b in bands+["NHem","SHem"]}
    old=previous("temperature.json"); rev=[]
    if old:
        o={(a,b):c for a,b,c in old["monthly"]}
        need(len(monthly)>=len(old["monthly"]),"fewer months than the last verified version")
        ch=[(a,b,o[(a,b)],c) for a,b,c in monthly if (a,b) in o and o[(a,b)]!=c]
        need(all(abs(x[3]-x[2])<=0.3 for x in ch),"a past month was revised by more than 0.3 °C: needs review")
        rev=ch
    dump("temperature.json",dict(unit="°C anomaly",baseline="1951–1980",annual=annual,monthly=monthly,zonalYears=[int(x["Year"]) for x in Z],zonal=zon))
    dump_csv("temperature_monthly.csv",["year","month","anomaly_c_vs_1951_1980"],monthly)
    dump_csv("temperature_annual.csv",["year","anomaly_c_vs_1951_1980"],annual)
    return dict(first="1880-01",last=f"{monthly[-1][0]}-{monthly[-1][1]:02d}",records=len(monthly),missing=0,revised=len(rev),files=["temperature.json","temperature_monthly.csv","temperature_annual.csv"],
        checks=["header and columns","years consecutive from 1880","values between -3 and 4 °C","1951–1980 mean is zero","no future month","past revisions no larger than 0.3 °C"])

def grid(get):
    p=get("gistemp_grid"); nc=netcdf_file(io.BytesIO(gzip.decompress(p.read_bytes())),"r",mmap=False)
    v=nc.variables; t=v["tempanomaly"]; need(t.shape[1:]==(90,180),"grid shape changed")
    la=v["lat"].data; lo=v["lon"].data; need(la[0]==-89 and la[-1]==89 and lo[0]==-179 and lo[-1]==179,"cell centers or orientation changed")
    need(abs(float(t.scale_factor)-0.01)<1e-6 and int(t._FillValue)==32767,"scale factor or fill value changed")
    need(b"K" in t.units,"units changed")
    a=t.data.astype("f8"); a[t.data==32767]=np.nan; a*=0.01
    months=a.shape[0]; ny=months//12; last=(1880+(months-1)//12,(months-1)%12+1)
    days=v["time"].data; d0=dt.date(1800,1,1)+dt.timedelta(int(days[0])); need(d0.year==1880 and d0.month==1,"time axis does not start in January 1880")
    dl=dt.date(1800,1,1)+dt.timedelta(int(days[-1])); need((dl.year,dl.month)==last,"time axis has gaps")
    # annual cell mean: at least 10 of 12 months, otherwise missing
    c=a[:ny*12].reshape(ny,12,90,180); n=np.isfinite(c).sum(1); s=np.nansum(c,1); ann=np.where(n>=10,s/np.maximum(n,1),np.nan)
    w=np.cos(np.radians(la))
    def gm(x,weights): m=np.isfinite(x); W=np.broadcast_to(weights[:,None],x.shape); return float(np.nansum(np.where(m,x,0)*W)/(W*m).sum())
    # The published global mean combines two hemispheric means, so gaps in one hemisphere are not filled from the other.
    def hemi(x): return (gm(x[:45],w[:45])+gm(x[45:],w[45:]))/2
    recon=[[1880+i,r(hemi(ann[i]),3),r(gm(ann[i],np.ones(90)),3),r(float((np.isfinite(ann[i])*w[:,None]).sum()/(w.sum()*180)),3)] for i in range(ny)]
    pub=dict(json.loads((OUT/"temperature.json").read_text())["annual"])
    diff=[abs(x[1]-pub[x[0]]) for x in recon if x[0] in pub and x[0]>=1951]
    need(max(diff)<=0.05,f"area-weighted grid mean differs from the published mean by {max(diff):.3f} °C")
    slices=np.concatenate([ann,a[-1][None]]); q=np.where(np.isfinite(slices),np.clip(np.round(slices*10),-127,127),-128).astype("i1")
    q=q[:,::-1,:]  # row 0 is now the northernmost
    (OUT/"grid.bin").write_bytes(q.tobytes()); (OUT/"grid-latest.bin").write_bytes(q[-2:].tobytes())
    dump("grid.json",dict(rows=90,cols=180,years=[1880,1880+ny-1],slices=int(q.shape[0]),latestMonth=f"{last[0]}-{last[1]:02d}",scale=0.1,missing=-128,order="north to south, 180°W to 180°E",rule="annual value needs at least 10 of 12 months",recon=recon))
    dump_csv("grid_reconstruction.csv",["year","area_weighted_c","unweighted_c","area_covered_fraction"],recon)
    np.save("/tmp/sd_ann.npy",ann)
    return dict(first="1880-01",last=f"{last[0]}-{last[1]:02d}",records=int(np.isfinite(a).sum()),missing=int((~np.isfinite(a)).sum()),files=["grid.bin","grid.json","grid_reconstruction.csv"],
        checks=["90 × 180 grid, south to north, 180°W to 180°E","scale factor 0.01 and fill value 32767","time axis has no gaps",f"area-weighted mean within 0.05 °C of the published value for 1951 onward (largest gap {max(diff):.3f})"])

def gas(key,name,col,lo,hi,unit):
    def f(get):
        p=get(key); L=[l for l in p.read_text().splitlines() if not l.startswith("#")]; D=list(csv.DictReader(L))
        need(D and {"year","month",col}<=set(D[0]),"columns changed")
        rows=[[int(x["year"]),int(x["month"]),num(x[col])] for x in D]; rows=[x for x in rows if x[2] is not None and x[2]>0]
        need(all(lo<x[2]<hi for x in rows),"value outside plausible range")
        need(all((b[0]*12+b[1])-(a[0]*12+a[1])==1 for a,b in zip(rows,rows[1:])),"months are not consecutive")
        need(rows[-1][:2]<=[NOW.year,NOW.month],"month in the future")
        old=previous(name+".json")
        if old: need(len(rows)>=len(old["monthly"]),"fewer months than the last verified version")
        ann=[]
        for y in range(rows[0][0],rows[-1][0]+1):
            v=[x[2] for x in rows if x[0]==y]
            if len(v)==12: ann.append([y,r(sum(v)/12,2)])
        dump(name+".json",dict(unit=unit,monthly=rows,annual=ann)); dump_csv(name+"_monthly.csv",["year","month",name+"_"+unit],rows)
        return dict(first=f"{rows[0][0]}-{rows[0][1]:02d}",last=f"{rows[-1][0]}-{rows[-1][1]:02d}",records=len(rows),missing=0,files=[name+".json",name+"_monthly.csv"],
            checks=["columns",f"values between {lo} and {hi} {unit}","months consecutive","no future month","not shorter than the last verified version"])
    return f

def carbon(get):
    d=pd.read_csv(get("owid_co2"),low_memory=False)
    cols=dict(co2="co2",pc="co2_per_capita",cons="consumption_co2",conspc="consumption_co2_per_capita",cum="cumulative_co2",luc="land_use_change_co2",ghg="total_ghg",pop="population",coal="coal_co2",oil="oil_co2",gas="gas_co2",cement="cement_co2")
    need(set(cols.values())<=set(d.columns),"columns changed")
    c=d[d.iso_code.astype(str).str.fullmatch(r"[A-Z]{3}")]; W=d[d.country=="World"]; last=int(c[c.co2.notna()].year.max())
    need(c.iso_code.nunique()>190,"fewer than 190 countries"); need(not c.duplicated(["iso_code","year"]).any(),"duplicate country-year")
    need((c.co2.dropna()>=0).all(),"negative territorial emissions")
    # per-capita must equal emissions over population: checked, not assumed
    k=c[(c.year>=1990)&c.co2.notna()&c.population.notna()&(c.co2>5)]; dev=((k.co2*1e6/k.population)/k.co2_per_capita-1).abs(); need(dev.quantile(.99)<0.03,"per-capita values do not match emissions divided by population")
    y=last-1; tot=c[c.year==y].co2.sum(); ww=float(W[W.year==y].co2.iloc[0]); need(0.9<tot/ww<=1.001,"country sum does not match the world total")
    def pack(g,start):
        g=g[g.year>=start].set_index("year").reindex(range(start,last+1)); o={}
        for a,b in cols.items():
            v=g[b]; 
            if v.notna().any(): o[a]=[None if pd.isna(x) else (int(x) if a=="pop" else float(f"{x:.4g}")) for x in v]
        return o
    E={i:dict(n=g.country.iloc[0],**pack(g,1960)) for i,g in c.groupby("iso_code") if g[g.year>=1960].co2.notna().any()}
    dump("carbon.json",dict(start=1960,end=last,unit="million tonnes CO₂",world=pack(W,1960),countries=E))
    w2=W[W.year>=1850][["year","co2","land_use_change_co2","coal_co2","oil_co2","gas_co2","cement_co2","flaring_co2","other_industry_co2","cumulative_co2"]]
    dump("carbon_world.json",dict(unit="million tonnes CO₂",cols=["year","fossil","landuse","coal","oil","gas","cement","flaring","other","cumulative"],rows=[[int(x[0])]+[r(z,1) if not pd.isna(z) else None for z in x[1:]] for x in w2.itertuples(index=False)]))
    k=c[c.year>=1960][["iso_code","country","year"]+list(cols.values())]; k.to_csv(OUT/"carbon.csv",index=False,float_format="%.6g")
    return dict(first="1850",last=str(last),records=int(c.co2.notna().sum()),missing=int(c[c.year>=1960].co2.isna().sum()),files=["carbon.json","carbon_world.json","carbon.csv"],
        checks=["columns","more than 190 countries","no duplicate country-years","per-capita equals emissions over population","country sum is 90–100% of the world total (the rest is international transport)"])

SRC=dict(coal="coal_electricity",gas="gas_electricity",oil="oil_electricity",nuclear="nuclear_electricity",hydro="hydro_electricity",wind="wind_electricity",solar="solar_electricity",other="other_renewable_electricity")
def energy(get):
    d=pd.read_csv(get("owid_energy"),low_memory=False)
    need(set(SRC.values())|{"electricity_generation","renewables_share_elec","carbon_intensity_elec","electricity_demand"}<=set(d.columns),"columns changed")
    c=d[d.iso_code.astype(str).str.fullmatch(r"[A-Z]{3}")&(d.year>=1990)]; W=d[(d.country=="World")&(d.year>=1990)]
    last=int(c[c.electricity_generation.notna()].year.max()); need(not c.duplicated(["iso_code","year"]).any(),"duplicate country-year")
    k=c[c.year>=2000].dropna(subset=["electricity_generation"]+list(SRC.values())); k=k[k.electricity_generation>5]
    need(((k[list(SRC.values())].sum(axis=1)/k.electricity_generation)-1).abs().quantile(.95)<0.03,"sources do not add up to total generation")
    need(c.renewables_share_elec.dropna().between(0,100.01).all(),"share outside 0–100%")
    allc=dict(**SRC,gen="electricity_generation",dem="electricity_demand",ren="renewables_share_elec",ci="carbon_intensity_elec")
    def pack(g):
        g=g.set_index("year").reindex(range(1990,last+1)); return {a:[None if pd.isna(x) else float(f"{x:.4g}") for x in g[b]] for a,b in allc.items() if g[b].notna().any()}
    E={i:dict(n=g.country.iloc[0],**pack(g)) for i,g in c.groupby("iso_code") if g.electricity_generation.notna().any()}
    dump("energy.json",dict(start=1990,end=last,unit="TWh",world=pack(W),countries=E))
    c[["iso_code","country","year"]+list(allc.values())].to_csv(OUT/"energy.csv",index=False,float_format="%.6g")
    return dict(first="1990",last=str(last),records=int(c.electricity_generation.notna().sum()),missing=int(c.electricity_generation.isna().sum()),files=["energy.json","energy.csv"],
        checks=["columns","no duplicate country-years","sources add up to total generation","shares between 0 and 100%"])

def air(get):
    d=json.loads(get("airnow_baltimore").read_text()); need({"updated","hours","stations","source"}<=set(d),"schema changed")
    H=d["hours"]; S=[]
    for s in d["stations"]:
        if num(s["dist_km"]) is None or s["dist_km"]>40: continue
        ser={k:v for k,v in s["series"].items() if k in("pm25","o3","no2") and any(x is not None for x in v)}
        need(all(len(v)==len(H) for v in ser.values()),"series length does not match hours")
        if ser: S.append({k:s[k] for k in("id","name","lat","lon","agency","dist_km")}|{"series":ser})
    need(S,"no stations"); need(all(38.5<s["lat"]<40.2 and -77.6<s["lon"]<-75.6 for s in S),"station outside the region")
    need(all(x is None or -15<=x<1000 for s in S for v in s["series"].values() for x in v),"implausible concentration")
    n=sum(x is not None for s in S for v in s["series"].values() for x in v); t=sum(len(v) for s in S for v in s["series"].values())
    dump("air.json",dict(updated=d["updated"],hours=H,units=dict(pm25="µg/m³",o3="ppb",no2="ppb"),stations=S))
    dump_csv("air_baltimore.csv",["station_id","station","lat","lon","agency","hour_utc","pollutant","value","unit"],[[s["id"],s["name"],s["lat"],s["lon"],s["agency"],h,k,x,dict(pm25="ug/m3").get(k,"ppb")] for s in S for k,v in s["series"].items() for h,x in zip(H,v)])
    return dict(first=H[0],last=H[-1],records=n,missing=t-n,files=["air.json","air_baltimore.csv"],checks=["schema","series lengths match","stations within 40 km of Baltimore","concentrations plausible (small negatives are instrument noise and are kept)"])

JOBS=dict(temperature=(temperature,["gistemp_table","gistemp_zonal"]),grid=(grid,["gistemp_grid"]),co2=(gas("co2_mlo","co2","average",300,480,"ppm"),["co2_mlo"]),ch4=(gas("ch4_gl","ch4","average",1500,2300,"ppb"),["ch4_gl"]),n2o=(gas("n2o_gl","n2o","average",300,380,"ppb"),["n2o_gl"]),carbon=(carbon,["owid_co2"]),energy=(energy,["owid_energy"]),air=(air,["airnow_baltimore"]))

def main():
    ap=argparse.ArgumentParser(); ap.add_argument("--raw",default="/tmp/sd_raw"); ap.add_argument("--offline",action="store_true"); ap.add_argument("--only"); a=ap.parse_args()
    raw=pathlib.Path(a.raw); raw.mkdir(parents=True,exist_ok=True); OUT.mkdir(parents=True,exist_ok=True)
    mp=OUT/"manifest.json"; M=json.loads(mp.read_text()) if mp.exists() else dict(datasets={}); held=[]
    for k,(fn,keys) in JOBS.items():
        if a.only and k not in a.only.split(","): continue
        got={}
        def get(key): got[key]=fetch(key,raw,a.offline); return got[key]
        prev=M["datasets"].get(k,{})
        keep={f:(OUT/f).read_bytes() for f in prev.get("files",[]) if (OUT/f).exists()}
        try:
            info=fn(get); h={x:sha(p) for x,p in got.items()}
            if h==prev.get("sha256") and prev.get("status")=="verified":
                for f,b in keep.items(): (OUT/f).write_bytes(b)
                prev["checked"]=STAMP; prev.pop("problem",None); M["datasets"][k]=prev; print(f"{k:12} unchanged, last {prev['last']}"); continue
            M["datasets"][k]=dict(status="verified",retrieved=STAMP,checked=STAMP,sha256=h,sources=[SOURCES[x]["url"] for x in keys],**info); print(f"{k:12} verified, last {info['last']}, {info['records']} records")
        except Exception as e:
            for f,b in keep.items(): (OUT/f).write_bytes(b)
            prev.update(status="held: showing last verified version" if keep else "unavailable",checked=STAMP,problem=f"{type(e).__name__}: {e}"[:300]); M["datasets"][k]=prev; held.append(k); print(f"{k:12} HELD: {e}")
    M["checked"]=STAMP; mp.write_text(json.dumps(M,indent=1,ensure_ascii=False)); 
    if held: print("::warning::held:",", ".join(held))
    return 0 if len(held)<len(JOBS) else 1
if __name__=="__main__": sys.exit(main())
