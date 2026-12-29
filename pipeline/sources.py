"""Every remote file the pipeline reads. Nothing else is fetched."""
OWID="https://raw.githubusercontent.com/owid"
SOURCES={
 "gistemp_table":dict(url="https://data.giss.nasa.gov/gistemp/tabledata_v4/GLB.Ts+dSST.csv",file="GLB.Ts+dSST.csv"),
 "gistemp_zonal":dict(url="https://data.giss.nasa.gov/gistemp/tabledata_v4/ZonAnn.Ts+dSST.csv",file="ZonAnn.Ts+dSST.csv"),
 "gistemp_grid":dict(url="https://data.giss.nasa.gov/pub/gistemp/gistemp1200_GHCNv4_ERSSTv5.nc.gz",file="gistemp1200.nc.gz"),
 "co2_mlo":dict(url="https://gml.noaa.gov/webdata/ccgg/trends/co2/co2_mm_mlo.csv",file="co2_mm_mlo.csv"),
 "ch4_gl":dict(url="https://gml.noaa.gov/webdata/ccgg/trends/ch4/ch4_mm_gl.csv",file="ch4_mm_gl.csv"),
 "n2o_gl":dict(url="https://gml.noaa.gov/webdata/ccgg/trends/n2o/n2o_mm_gl.csv",file="n2o_mm_gl.csv"),
 "owid_co2":dict(url=OWID+"/co2-data/master/owid-co2-data.csv",file="owid-co2-data.csv"),
 "owid_energy":dict(url=OWID+"/energy-data/master/owid-energy-data.csv",file="owid-energy-data.csv"),
 "airnow_baltimore":dict(url="https://raw.githubusercontent.com/sahiljangra12/Baltimore-air/main/data/stations_7d.json",file="stations_7d.json"),
}
