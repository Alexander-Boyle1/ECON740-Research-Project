# Coral bleaching, divers' reef fish counts, heat before each survey, and El Nino heat by month

#%% Setup
import zipfile

import numpy as np
import pandas as pd
from scipy.spatial import cKDTree

from functions import NC_DIR, RAW_DIR, download, heatwaves, km, oisst_cells, xyz

trop = pd.read_csv(RAW_DIR / "coords_tropical_nearcoast.csv")
tree = cKDTree(xyz(trop.latitude.values, trop.longitude.values))
FISH_DIR = NC_DIR / "reef_fish"
FISH_DIR.mkdir(exist_ok=True)


#%% Coral bleaching surveys, matched to the nearest coastal point within 50 km
f = download("https://www.ncei.noaa.gov/data/oceans/archive/arc0196/0228498/1.1/data/0-data/Global_Coral_Bleaching_Database.csv",
             NC_DIR / "Global_Coral_Bleaching_Database.csv")
b = pd.read_csv(f, low_memory=False, encoding="latin-1")
for c in ["PERCENT_BLEACHED", "MIN_PERCENT_BLEACHED", "MAX_PERCENT_BLEACHED", "LATITUDE", "LONGITUDE", "YEAR"]:
    b[c] = pd.to_numeric(b[c], errors="coerce")
b["pct"] = b.PERCENT_BLEACHED.fillna((b.MIN_PERCENT_BLEACHED + b.MAX_PERCENT_BLEACHED) / 2)
b = b.dropna(subset=["pct", "LATITUDE", "LONGITUDE", "YEAR"])
b = b[b.YEAR.between(1983, 2023) & b.pct.between(0, 100)]
dist, b["pt"] = tree.query(xyz(b.LATITUDE.values, b.LONGITUDE.values))
b = b[km(dist) <= 50]
b["site"] = b.LATITUDE.round(3).astype(str) + "_" + b.LONGITUDE.round(3).astype(str)
bl = b.groupby(["site", "pt", "YEAR"], as_index=False).pct.mean().rename(columns={"YEAR": "year"})
bl.assign(Country=trop.Country.values[bl.pt]).to_csv(RAW_DIR / "bleaching_site_year.csv", index=False)


#%% Download reef fish surveys: NOAA monitoring programs and the Reef Life Survey
CARIB = "time,latitude,longitude,YEAR,PRIMARY_SAMPLE_UNIT,STATION_NR,SCIENTIFIC_NAME,NUM"
PAC = "time,latitude,longitude,ISLAND,SITEVISITID,OBS_YEAR,REP,METHOD,SURVEY_RADIUS_M,FAMILY,COUNT,OBS_TYPE"
NOAA = {"CRCP_Reef_Fish_Surveys_Puerto_Rico": CARIB, "CRCP_Reef_Fish_Surveys_USVI": CARIB, "CRCP_Reef_Fish_Surveys_Florida": CARIB,
        "CRCP_Reef_Fish_Surveys_Hawaii": PAC, "CRCP_Reef_Fish_Surveys_American_Samoa": PAC,
        "CRCP_Reef_Fish_Surveys_CNMI_Guam": PAC, "CRCP_Reef_Fish_Surveys_PRIAs": PAC,
        "NCCOS_Reef_Fish_Surveys_Caribbean_Gulf_of_Mexico": "time,latitude,longitude,region,survey_id,scientific_name,num"}
for name, cols in NOAA.items():
    download(f"https://www.ncei.noaa.gov/erddap/tabledap/{name}.csv?{cols}", FISH_DIR / f"{name}.csv")
RLS = "survey_id,realm,ecoregion,site_code,latitude,longitude,survey_date,method,block,family,total"
for y in range(1992, 2026):
    download("https://geoserver-123.aodn.org.au/geoserver/ows", FISH_DIR / f"rls_{y}.csv",
             {"service": "WFS", "version": "1.0.0", "request": "GetFeature", "typeName": "imos:ep_m1_public_data", "outputFormat": "csv",
              "propertyName": RLS, "CQL_FILTER": f"survey_date DURING {y}-01-01T00:00:00Z/{y}-12-31T23:59:59Z"})


#%% Fish per 100 square meters by group, for each survey
FISHED = {"LUTJANIDAE", "EPINEPHELIDAE", "SERRANIDAE", "HAEMULIDAE", "LETHRINIDAE", "CARANGIDAE", "SCARIDAE", "ACANTHURIDAE",
          "MULLIDAE", "SPHYRAENIDAE", "SIGANIDAE", "KYPHOSIDAE", "HOLOCENTRIDAE", "BALISTIDAE", "PRIACANTHIDAE", "CAESIONIDAE"}
HERBIVORE = {"SCARIDAE", "ACANTHURIDAE", "SIGANIDAE", "KYPHOSIDAE"}
NONTARGET = {"POMACENTRIDAE", "LABRIDAE", "GOBIIDAE", "BLENNIIDAE", "APOGONIDAE", "TRIPTERYGIIDAE", "CHAETODONTIDAE", "POMACANTHIDAE",
             "PSEUDOCHROMIDAE", "GRAMMATIDAE", "LABRISOMIDAE", "CHAENOPSIDAE", "CIRRHITIDAE"}

# NOAA Caribbean files give species, not family: look up the family of each genus
z = zipfile.ZipFile(download("https://www.fao.org/fishery/static/ASFIS/ASFIS_sp.zip", NC_DIR / "ASFIS_sp.zip"))
asfis = pd.read_csv(z.open([n for n in z.namelist() if n.endswith(".csv")][0]), encoding="latin-1")
asfis["genus"] = asfis.Scientific_Name.str.split().str[0]
GENUS2FAM = asfis.dropna(subset=["Family"]).groupby("genus").Family.agg(lambda s: s.mode().iat[0]).str.upper().to_dict()
GENUS2FAM.update({"Epinephelus": "EPINEPHELIDAE", "Cephalopholis": "EPINEPHELIDAE", "Mycteroperca": "EPINEPHELIDAE"})


def density(df, fam, n, area, key):
    df = df.assign(fam=fam.str.upper(), n=n)
    out = pd.DataFrame(index=df.groupby(key).size().index)
    for g, families in {"fished": FISHED, "herbivore": HERBIVORE, "nontarget": NONTARGET}.items():
        out[g] = df[df.fam.isin(families)].groupby(key).n.sum()
    out = out.fillna(0)
    return out.div(area.reindex(out.index).values, axis=0) * 100


surveys = []
r = pd.concat([pd.read_csv(f, low_memory=False) for f in sorted(FISH_DIR.glob("rls_*.csv"))])
r = r[(r.method == 1) & (r.latitude.abs() < 30) & ~r.realm.str.startswith("Temperate", na=False)]
g = density(r, r.family.fillna(""), r.total, r.groupby("survey_id").block.nunique() * 250.0, "survey_id")   # 50 m x 5 m blocks
g = g.join(r.drop_duplicates("survey_id").set_index("survey_id")[["site_code", "latitude", "longitude", "survey_date", "ecoregion"]])
g = g.assign(year=g.survey_date.str[:4].astype(int), unit="RLS_" + g.site_code.astype(str), source="RLS", area_fe=g.ecoregion)
surveys.append(g.drop(columns=["site_code", "ecoregion"]))
for name in ["Puerto_Rico", "USVI", "Florida"]:
    x = pd.read_csv(FISH_DIR / f"CRCP_Reef_Fish_Surveys_{name}.csv", skiprows=[1], low_memory=False)
    x["st"] = x.YEAR.astype(str) + "_" + x.PRIMARY_SAMPLE_UNIT.astype(str) + "_" + x.STATION_NR.astype(str)
    st = x.drop_duplicates("st").set_index("st")
    gg = density(x, x.SCIENTIFIC_NAME.str.split().str[0].map(GENUS2FAM).fillna(""), x.NUM, pd.Series(np.pi * 7.5 ** 2, index=st.index), "st")
    surveys.append(gg.join(st[["latitude", "longitude", "YEAR"]]).rename(columns={"YEAR": "year"}).assign(source=name, area_fe=name))
x = pd.read_csv(FISH_DIR / "NCCOS_Reef_Fish_Surveys_Caribbean_Gulf_of_Mexico.csv", skiprows=[1], low_memory=False)
x = x[x.region != "GOM"]
x["st"] = x.region + "_" + x.survey_id.astype(str) + "_" + x.time.str[:10]
st = x.drop_duplicates("st").set_index("st")
gg = density(x, x.scientific_name.str.split().str[0].map(GENUS2FAM).fillna(""), x.num, pd.Series(100.0, index=st.index), "st")
gg = gg.join(st[["latitude", "longitude", "region", "time"]])
surveys.append(gg.assign(year=gg.time.str[:4].astype(int), source="NCCOS_" + gg.region, area_fe="NCCOS_" + gg.region).drop(columns=["region", "time"]))
for name in ["Hawaii", "American_Samoa", "CNMI_Guam", "PRIAs"]:
    x = pd.read_csv(FISH_DIR / f"CRCP_Reef_Fish_Surveys_{name}.csv", skiprows=[1], low_memory=False)
    x = x[x.METHOD == "nSPC"]
    x["rep"] = x.SITEVISITID.astype(str) + "_" + x.REP.astype(str)
    reps = x.drop_duplicates("rep").set_index("rep")
    xc = x[x.OBS_TYPE.isin(["I", "N", "U"])]
    gg = density(xc, xc.FAMILY.fillna(""), xc.COUNT, np.pi * reps.SURVEY_RADIUS_M ** 2, "rep").reindex(reps.index).fillna(0)
    gg = gg.join(reps[["latitude", "longitude", "OBS_YEAR", "ISLAND"]]).rename(columns={"OBS_YEAR": "year"})
    surveys.append(gg.assign(source=name, area_fe=name + "_" + gg.ISLAND.astype(str)).drop(columns="ISLAND"))
s = pd.concat(surveys, ignore_index=True).dropna(subset=["latitude", "longitude", "year"])
dist, s["pt"] = tree.query(xyz(s.latitude.values, s.longitude.values))
s["km"] = km(dist)


#%% Heat at survey sites more than 50 km from the coastal points (mostly Florida and Hawaii): their own 0.5-degree cell
far = s.km > 50
s["clat"], s["clon"] = np.floor(s.latitude * 2) / 2 + 0.25, np.floor(s.longitude * 2) / 2 + 0.25
cells = s.loc[far, ["clat", "clon"]].drop_duplicates().reset_index(drop=True)
cells["pt"] = 1_000_000 + cells.index
sst, dates = oisst_cells(cells.clat.values, cells.clon.values, range(1982, 2026), FISH_DIR, "extra_")
keep = np.isfinite(sst).sum(0) >= 1000
flags, _ = heatwaves(sst[:, keep], dates)
extra = pd.DataFrame(np.array([flags[dates.year == y].sum(0) for y in range(1982, 2026)]), index=range(1982, 2026), columns=cells.pt[keep])
extra.stack().rename("mhw_days").rename_axis(["year", "pt"]).reset_index()[["pt", "year", "mhw_days"]] \
    .to_csv(RAW_DIR / "mhw_reef_extra_cells.csv", index=False)
s.loc[far, "pt"] = s.loc[far, ["clat", "clon"]].merge(cells, how="left").pt.values
s.loc[far, "km"] = 0


#%% Site-year panel (NOAA sites: surveys in the same heat cell; at least 3 surveys)
s = s[s.km <= 50].copy()
s.loc[s.source != "RLS", "unit"] = s.source + "_pt" + s.pt.astype(str)
u = s.groupby(["unit", "source", "area_fe", "pt", "year"], as_index=False).agg(
    n=("fished", "size"), fished=("fished", "mean"), herbivore=("herbivore", "mean"), nontarget=("nontarget", "mean"))
u[(u.source == "RLS") | (u.n >= 3)].to_csv(RAW_DIR / "reef_fish_unit_year.csv", index=False)


#%% Heatwave days in windows before each dated survey (Reef Life Survey)
flags = np.unpackbits(np.load(NC_DIR / "mhw_daily_flags.npy"), axis=0)
dates = pd.DatetimeIndex(np.load(NC_DIR / "mhw_daily_dates.npy"))
flags = flags[:len(dates), :len(trop)]
w = s[(s.source == "RLS") & (s.pt < len(trop))].copy()
w["survey_date"] = pd.to_datetime(w.survey_date, errors="coerce").dt.tz_localize(None).dt.normalize()
day = pd.Series(np.arange(len(dates)), index=dates).reindex(w.survey_date).values
w = w[~np.isnan(day)]
day = day[~np.isnan(day)].astype(int)
cum = np.vstack([np.zeros((1, flags.shape[1]), "int32"), np.cumsum(flags, axis=0, dtype="int32")])
p = w.pt.astype(int).values


def window(start, end):
    return cum[np.clip(day - end, 0, None), p] - cum[np.clip(day - start, 0, None), p]


w["hw_0_12"], w["hw_12_24"], w["hw_24_36"] = window(365, 0), window(730, 365), window(1095, 730)
w["hw_next_12"] = cum[np.clip(day + 365, None, len(dates)), p] - cum[day, p]
w.to_csv(RAW_DIR / "reef_survey_heat_windows.csv", index=False)


#%% Extra heatwave days per month around the three strongest El Ninos, in the quarter of countries most exposed
ym = (dates.year - 1982) * 12 + (dates.month - 1)
monthly = np.zeros((42 * 12, flags.shape[1]), "int16")
np.add.at(monthly, ym, flags.astype("int16"))
nino = pd.read_csv(RAW_DIR / "nino34_annual.csv")
mhw = pd.read_csv(RAW_DIR / "mhw_country_year_global.csv").merge(nino, on="year")
sens = (mhw[mhw.year <= 2000].groupby("Country")
        .apply(lambda g: np.linalg.lstsq(np.column_stack([np.ones(len(g)), g.nino_djf, g.nino_cal]), g.mhw_days.values, rcond=None)[0][1:])
        .apply(pd.Series).rename(columns={0: "b_djf", 1: "b_cal"}))
strong = [1983, 1998, 2016]
n = nino.set_index("year").loc[strong].mean()
exposure = sens.b_djf * n.nino_djf + sens.b_cal * n.nino_cal
top = exposure[exposure >= exposure.quantile(0.75)].index
cm = pd.DataFrame(monthly, columns=trop.Country.values).T.groupby(level=0).mean().T
cm["year"], cm["month"] = np.repeat(np.arange(1982, 2024), 12), np.tile(np.arange(1, 13), 42)
before, after = [y - 1 for y in strong], [y + 1 for y in strong]
rows = []
for c in top:
    for m in range(1, 13):
        x = cm[cm.month == m].set_index("year")[c]
        normal = x[~x.index.isin(strong + before + after)].mean()
        rows.append({"month": m, "year_before_strong": x.loc[before].mean() - normal, "strong_year": x.loc[strong].mean() - normal,
                     "year_after_strong": x.loc[after].mean() - normal})
pd.DataFrame(rows).groupby("month").mean().round(2).to_csv(RAW_DIR / "elnino_heat_by_month.csv")
