"""Failure drills: a dead provider, a changed file layout and a bad revision must never replace verified data."""
import json, pathlib, shutil, subprocess, sys, pytest
ROOT=pathlib.Path(__file__).resolve().parents[2]
CO2="# c\nyear,month,decimal date,average,deseasonalized,ndays,sdev,unc\n"+"".join(f"{y},{m},{y},{400+i*.1:.2f},1,1,1,1\n" for i,(y,m) in enumerate((y,m) for y in (2020,2021) for m in range(1,13)))
@pytest.fixture
def box(tmp_path):
    shutil.copytree(ROOT/"pipeline",tmp_path/"pipeline"); (tmp_path/"public/data").mkdir(parents=True); (tmp_path/"raw").mkdir(); (tmp_path/"raw/co2_mm_mlo.csv").write_text(CO2); return tmp_path
def run(b): 
    r=subprocess.run([sys.executable,"pipeline/refresh.py","--offline","--raw","raw","--only","co2"],cwd=b,capture_output=True,text=True); return r,json.loads((b/"public/data/manifest.json").read_text())["datasets"]["co2"]
def test_good_file_is_published(box):
    r,m=run(box); assert m["status"]=="verified" and m["last"]=="2021-12"
def test_unavailable_provider_keeps_last_verified(box):
    run(box); old=(box/"public/data/co2.json").read_bytes(); (box/"raw/co2_mm_mlo.csv").unlink(); r,m=run(box); assert "HELD" in r.stdout and m["status"].startswith("held") and m["last"]=="2021-12" and (box/"public/data/co2.json").read_bytes()==old
@pytest.mark.parametrize("bad",[CO2.replace("average","mean_value"),CO2.replace("2021,6,2021,401.70","2021,6,2021,9999"),"\n".join(l for l in CO2.splitlines() if not l.startswith("2021,5,")),"\n".join(CO2.splitlines()[:-4]),"<html>error</html>"],ids=["column renamed","impossible value","month missing","record got shorter","not a csv"])
def test_bad_file_is_quarantined(box,bad):
    run(box); old=(box/"public/data/co2.json").read_bytes(); (box/"raw/co2_mm_mlo.csv").write_text(bad); r,m=run(box); assert m["status"].startswith("held") and m["problem"] and (box/"public/data/co2.json").read_bytes()==old
def test_recovery_after_a_failure(box):
    run(box); (box/"raw/co2_mm_mlo.csv").write_text("x"); run(box); (box/"raw/co2_mm_mlo.csv").write_text(CO2+"2022,1,2022,402.5,1,1,1,1\n"); r,m=run(box); assert m["status"]=="verified" and m["last"]=="2022-01" and "problem" not in m
def test_python_example_on_dataset_pages():
    import pandas as pd
    for f in (ROOT/"public/data").glob("*.csv"): assert len(pd.read_csv(f,low_memory=False))>0
