import json, pathlib, subprocess, sys, shutil
R=pathlib.Path(__file__).resolve().parents[2]; sys.path.insert(0,str(R/"research"))
import verify_sd004 as V
def test_second_calculation_agrees(): assert V.main()==0
def test_equal_values_share_the_better_rank(): assert V.rank_all({"a":3,"b":3,"c":1})=={"a":1,"b":1,"c":3}
def test_ranks_are_taken_before_rounding():
    """Rounding first makes ties that change who is on the list, so ranks must use full precision."""
    _,v,full=V.build(); _,_,whole=V.build(0); assert len(set(v["people"].values()))==len(v["people"]); assert sum(x<=10 for x in full["people"].values())==10; assert sum(x<=10 for x in whole["people"].values())!=10
def test_a_changed_input_stops_the_study(tmp_path):
    for p in("research","data/source","public/data"): shutil.copytree(R/p,tmp_path/p,ignore=shutil.ignore_patterns("*.bin","countries*"))
    f=tmp_path/"data/source/baltimore_blocks.csv"; f.write_text(f.read_text().replace("37.577","38.577",1)); r=subprocess.run([sys.executable,"research/sd004.py","--check"],cwd=tmp_path,capture_output=True,text=True); assert r.returncode and "not the version" in r.stderr
def test_the_missing_poverty_tract_does_not_change_the_answer():
    X=json.loads((R/"public/data/research/SD-004.json").read_text())["results"]; assert X["all"]["tracts"]-X["sd002_sample"]["tracts"]==1
    for k in("5","10","20"): assert X["all"]["area_to_people"][k]["shared"]==X["sd002_sample"]["area_to_people"][k]["shared"]
def test_the_published_numbers_are_reproduced():
    r=subprocess.run([sys.executable,"research/sd004.py","--check"],cwd=R,capture_output=True,text=True); assert r.returncode==0, r.stdout+r.stderr
def test_no_page_uses_the_range_that_includes_water():
    assert not [str(p) for p in (R/"src").rglob("*.astro") if "S2.range" in p.read_text()]
    lo,hi=json.loads((R/"public/data/research/SD-004.json").read_text())["land_range"]; _,v,_=V.build(); assert [round(min(v["land"].values()),1),round(max(v["land"].values()),1)]==[lo,hi]
