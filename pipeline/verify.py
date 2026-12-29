"""Second, separate check of the key published numbers. Standard library only: no numpy, no pandas, no code shared with refresh.py.
Reads the raw downloads and the published files and compares them. Tolerances are fixed here, before any comparison.

python pipeline/verify.py --raw /tmp/sd_raw"""
import argparse, array, csv, gzip, json, math, pathlib, statistics, struct, sys
R=pathlib.Path(__file__).resolve().parent.parent; D=R/"public/data"
fails=[]; n=0
def check(name,got,want,tol):
    global n; n+=1; ok=abs(got-want)<=tol; print(("ok   " if ok else "FAIL "),name,f"got {got:.5g}, expected {want:.5g}, tolerance {tol:g}"); 
    if not ok: fails.append(name)
J=lambda f:json.loads((D/f).read_text())
def nc3(b):
    """Minimal netCDF-3 header reader: returns {name:(type,begin,shape)}. Written from the format specification."""
    p=[4]; 
    def i4(): v=struct.unpack(">i",b[p[0]:p[0]+4])[0]; p[0]+=4; return v
    def name(): k=i4(); s=b[p[0]:p[0]+k].decode(); p[0]+=(k+3)//4*4; return s
    size={1:1,2:1,3:2,4:4,5:4,6:8}; ver=b[3]; i4(); dims=[]
    if i4()==10 or True:
        for _ in range(i4()): dims.append((name(),i4()))
    def atts():
        i4(); 
        for _ in range(i4()): name(); t=i4(); k=i4(); p[0]+=(k*size[t]+3)//4*4
    atts(); i4(); out={}
    for _ in range(i4()):
        nm=name(); sh=[dims[i4()][1] for _ in range(i4())]; atts(); t=i4(); i4()
        if ver==2: beg=struct.unpack(">q",b[p[0]:p[0]+8])[0]; p[0]+=8
        else: beg=i4()
        out[nm]=(t,beg,sh)
    return out
def main(raw):
    raw=pathlib.Path(raw); L=(raw/"GLB.Ts+dSST.csv").read_text().splitlines(); hdr=L[1].split(","); pub={int(r[0]):r[hdr.index("J-D")] for r in (l.split(",") for l in L[2:])}
    T=dict(map(tuple,J("temperature.json")["annual"])); check("annual temperature values that match the source file",sum(abs(T[y]-float(v))<1e-9 for y,v in pub.items() if "*" not in v),sum("*" not in v for v in pub.values()),0)
    b=gzip.decompress((raw/"gistemp1200.nc.gz").read_bytes()); t,beg,sh=nc3(b)["tempanomaly"]; assert t==3 and sh[1:]==[90,180]
    G=J("grid.json"); rec={x[0]:x for x in G["recon"]}; ly=G["years"][1]; grid=(D/"grid.bin").read_bytes(); g8=array.array("b"); g8.frombytes(grid)
    for y in (1900,1951,1998,ly):
        o=beg+(y-1880)*12*16200*2; a=array.array("h"); a.frombytes(b[o:o+12*16200*2]); a.byteswap() if sys.byteorder=="little" else None
        hs=[]; mism=0
        for h in (range(0,45),range(45,90)):
            s=w=0.0
            for r in h:
                # exact share of the sphere between the cell's edges, not the cosine at its centre
                la=-90+2*r; area=math.sin(math.radians(la+2))-math.sin(math.radians(la))
                for c in range(180):
                    v=[a[m*16200+r*180+c] for m in range(12)]; v=[x for x in v if x!=32767]; q=g8[(y-1880)*16200+(89-r)*180+c]
                    if len(v)>=10: m=sum(v)/len(v)/100; s+=m*area; w+=area; mism+=abs(q/10-m)>0.0501
                    else: mism+=q!=-128
            hs.append(s/w)
        check(f"{y} area-weighted mean, exact cell areas",sum(hs)/2,rec[y][1],0.002); check(f"{y} grid cells that differ from the source",mism,0,0)
    for k,f,col in (("co2","co2_mm_mlo.csv","average"),("ch4","ch4_mm_gl.csv","average"),("n2o","n2o_mm_gl.csv","average")):
        r=list(csv.DictReader(l for l in (raw/f).open() if l[0]!="#")); check(f"{k} latest month",J(k+".json")["monthly"][-1][2],float(r[-1][col]),0)
    src={}; 
    for r in csv.DictReader((raw/"owid-co2-data.csv").open(encoding="utf8")): src[(r["iso_code"] or r["country"],r["year"])]=r
    C=J("carbon.json"); y=C["end"]
    for k in ("USA","IND","CHN","DEU"): v=C["countries"][k]; e=src[(k,str(y))]; check(f"{k} {y} emissions per person from totals",float(e["co2"])*1e6/float(e["population"]),v["pc"][-1],0.03*v["pc"][-1])
    S=J("research/SD-003.json"); y3=str(S["year"]); g=[(float(e["consumption_co2"])/float(e["co2"])-1)*100 for (k,yy),e in src.items() if yy==y3 and len(k)==3 and k.isupper() and e["consumption_co2"] and e["co2"] and e["population"] and float(e["population"])>=5e6 and float(e["co2"])>0]
    check("SD-003 number of countries",len(g),S["n"],0); check("SD-003 median change",statistics.median(map(abs,g)),S["median_abs"],0.06); check("SD-003 countries above 20%",sum(abs(x)>20 for x in g),S["over20"],1)
    E=J("energy.json"); w=E["world"]; ren=sum(w[k][-1] for k in("hydro","wind","solar","other"))/w["gen"][-1]*100; check("world renewable share from its parts",ren,w["ren"][-1],0.6)
    B=[r for r in csv.DictReader((D/"baltimore_tracts.csv").open())]; Q=[r for r in B if r["pct_poverty"] and float(r["pop2020"])>0]; S=J("research/SD-002.json"); fl=lambda r,k:float(r[k])
    check("SD-002 resident-weighted mean",sum(fl(r,"lst_popw_c")*fl(r,"pop2020") for r in Q)/sum(fl(r,"pop2020") for r in Q),S["city_pop"],0.01)
    p=[fl(r,"pop2020")*fl(r,"pct_poverty")/100 for r in Q]; o=[fl(r,"pop2020")-x for r,x in zip(Q,p)]; l=[fl(r,"lst_popw_c") for r in Q]; check("SD-002 poverty gap",sum(a*b for a,b in zip(p,l))/sum(p)-sum(a*b for a,b in zip(o,l))/sum(o),S["gap"][0],0.01)
    def rank(v):
        s=sorted(range(len(v)),key=v.__getitem__); k=[0]*len(v); i=0
        while i<len(s):
            j=i
            while j+1<len(s) and v[s[j+1]]==v[s[i]]: j+=1
            for q in s[i:j+1]: k[q]=(i+j)/2
            i=j+1
        return k
    check("SD-002 poverty rank correlation",statistics.correlation(rank(l),rank([fl(r,"pct_poverty") for r in Q])),S["rho_pov"]["tract"],0.011)
    A=[r for r in B if r["lst_c"]]
    P=J("research/SD-001.json"); ys=[T[y] for y in range(1975,P["last"]+1)]; check("SD-001 trend per decade",statistics.linear_regression(range(len(ys)),ys).slope*10,P["trend"]["published"][0],0.0006)
    print(f"{n-len(fails)} of {n} independent checks passed"); return 1 if fails else 0
if __name__=="__main__":
    a=argparse.ArgumentParser(); a.add_argument("--raw",default="/tmp/sd_raw"); sys.exit(main(a.parse_args().raw))
