"""Build the Baltimore layer from the published Baltimore Heat Atlas table and census-tract outlines.
Read-only use of github.com/sahiljangra12/baltimore-heat-atlas (MIT). Run once per release of that study, not on a schedule."""
import csv, json, pathlib, sqlite3, struct, sys
from shapely import wkb, geometry
R=pathlib.Path(__file__).resolve().parent.parent
def geom(b):
    env={0:0,1:32,2:48,3:48,4:64}[(b[3]>>1)&7]; return wkb.loads(b[8+env:])
def main(gpkg):
    T={r["GEOID"]:r for r in csv.DictReader(open(R/"data/source/baltimore_heat_tracts.csv"))}
    c=sqlite3.connect(gpkg); tab,col=c.execute("select table_name,column_name from gpkg_geometry_columns").fetchone()
    f=[]; 
    def n(x,d): return None if x in("",None) else round(float(x),d)
    for gid,g in c.execute(f'select GEOID,"{col}" from "{tab}"'):
        t=T[gid]; s=geom(g).simplify(0.00004,preserve_topology=True)
        gj=json.loads(json.dumps(geometry.mapping(s)),parse_float=lambda v:round(float(v),5))
        f.append(dict(type="Feature",id=int(gid),geometry=gj,properties=dict(id=gid,name=t["NAME"],csa=t["csa"],area=n(t["aland_m2"],0),pop=n(t["pop2020"],0),lst=n(t["lst_c"],2),lstp=n(t["lst_popw_c"],2),night=n(t["modis_myd_night_c"],2),tree=n(t["pct_tree"],1),ndvi=n(t["ndvi"],3),built=n(t["pct_built"],1),pov=n(t["pct_poverty"],1),povm=n(t["pct_poverty_moe"],1),inc=n(t["median_income"],0),incm=n(t["median_income_moe"],0),y=[n(t[f"lst_{y}"],2) for y in range(2019,2026)])))
    f.sort(key=lambda x:x["id"]); assert len(f)==199
    (R/"public/data/baltimore.geojson").write_text(json.dumps(dict(type="FeatureCollection",features=f),separators=(",",":"),allow_nan=False))
    keep=["GEOID","NAME","csa","aland_m2","pop2020","lst_c","lst_popw_c","lst_c_npix","modis_myd_night_c","ndvi","pct_tree","pct_built","pct_poverty","pct_poverty_moe","median_income","median_income_moe"]+[f"lst_{y}" for y in range(2019,2026)]
    with open(R/"public/data/baltimore_tracts.csv","w",newline="") as o:
        w=csv.DictWriter(o,keep,extrasaction="ignore"); w.writeheader(); w.writerows(T.values())
main(sys.argv[1])
