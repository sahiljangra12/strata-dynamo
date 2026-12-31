import csv, json, pathlib, sys
R=pathlib.Path(__file__).resolve().parents[2]; sys.path.insert(0,str(R/"research"))
from verify_sd002 import endpoint_errors, main
S=json.loads((R/"public/data/research/SD-002.json").read_text()); V=[float(r["rho_poverty_heat"]) for r in csv.DictReader((R/"public/data/research/SD-002-draws.csv").open())]
def test_every_zoning_is_recalculated(): assert main()==0
def test_published_ends_match_the_draws(): assert endpoint_errors(S["rho_pov"]["zones"],V)==[]
def test_same_width_in_the_wrong_place_fails():
    lo,mid,hi=S["rho_pov"]["zones"]
    for d in (.03,-.03): assert abs((hi+d)-(lo+d)-(hi-lo))<1e-12 and len(endpoint_errors([lo+d,mid,hi+d],V))==2
def test_the_middle_95_is_not_called_the_full_range():
    e=S["rho_pov"]["extremes"]; assert e[0]<S["rho_pov"]["zones"][0] and e[1]>S["rho_pov"]["zones"][2]
    dist=R/"dist"
    pages=[dist/p for p in ("research/index.html","research/sd-002/index.html","stories/lines-on-a-map/index.html")]
    for p in pages:
        if p.exists(): t=p.read_text(); assert "runs from" not in t and "Range of the poverty" not in t, p
