# =============================================================================
# REEF FISH SURVEYS (run after 17 and 21)
# =============================================================================
# Divers count fish on reefs; these counts do not depend on how much people fished that year,
# so they separate "fewer fish" from "less fishing".
#   CELL 1  NOAA reef fish surveys (ERDDAP, ncei.noaa.gov): Puerto Rico, USVI, Florida, Hawaii,
#           American Samoa, Guam/CNMI, Pacific Remote Islands (2013-2024); NCCOS Caribbean (2001-2012)
#   CELL 2  Reef Life Survey global fish counts (AODN geoserver), tropical sites, 1992-2025
#   CELL 3  fish family -> group (all, fished, herbivores, butterflyfish, non-target)
#   CELL 4  survey -> unit-year densities (fish per 100 m2), matched to the near-coast heat grid
#           Raw Data/reef_fish_unit_year.csv
# =============================================================================

#%% CELL 0: setup
import io, time, zipfile
from pathlib import Path
import numpy as np
import pandas as pd
import requests
from scipy.spatial import cKDTree

DATA_DIR = Path(r"G:\My Drive\ECON740 Research Project")   # change only this line on a new computer
RAW_DIR = DATA_DIR / "Raw Data"
NC_DIR = Path.home() / "Downloads"
FISH_DIR = NC_DIR / "reef_fish"; FISH_DIR.mkdir(exist_ok=True)


def get(url, f, params=None, tries=5):
    for a in range(tries):
        try:
            with requests.get(url, params=params, stream=True, timeout=3600) as r:
                r.raise_for_status()
                tmp = f.with_suffix(".part")
                with open(tmp, "wb") as fh:
                    for ch in r.iter_content(1 << 20): fh.write(ch)
                tmp.rename(f); return
        except Exception as e:
            print(f.name, "retry", e, flush=True); time.sleep(60)


#%% CELL 1: NOAA reef fish surveys
CARIB = "time,latitude,longitude,YEAR,PRIMARY_SAMPLE_UNIT,STATION_NR,SUB_REGION_NAME,HABITAT_CD,PROT,SPECIES_CD,SCIENTIFIC_NAME,{L},NUM"
PAC = ("time,latitude,longitude,ISLAND,SITE,SITEVISITID,OBS_YEAR,REP,REPLICATEID,METHOD,DEPTH,HARD_CORAL,SURVEY_RADIUS_M,"
       "FAMILY,SCIENTIFIC_NAME,TROPHIC_MONREP,LW_A,LW_B,LENGTH_CONVERSION_FACTOR,COUNT,SIZE_,OBS_TYPE")
NOAA = {"CRCP_Reef_Fish_Surveys_Puerto_Rico": CARIB.format(L="LEN"), "CRCP_Reef_Fish_Surveys_USVI": CARIB.format(L="LEN"),
        "CRCP_Reef_Fish_Surveys_Florida": CARIB.replace("SUB_REGION_NAME", "SUB_REGION_NAME,REGION").format(L="length_fish"),
        "CRCP_Reef_Fish_Surveys_Hawaii": PAC, "CRCP_Reef_Fish_Surveys_American_Samoa": PAC,
        "CRCP_Reef_Fish_Surveys_CNMI_Guam": PAC, "CRCP_Reef_Fish_Surveys_PRIAs": PAC,
        "NCCOS_Reef_Fish_Surveys_Caribbean_Gulf_of_Mexico": "time,latitude,longitude,region,study_area,survey_id,fish_method,species_cd,scientific_name,len,num"}
for d, v in NOAA.items():
    f = FISH_DIR / f"{d}.csv"
    if not f.exists():
        get(f"https://www.ncei.noaa.gov/erddap/tabledap/{d}.csv?{v}", f)


#%% CELL 2: Reef Life Survey (method 1 = fish counted along 50 m x 5 m blocks)
# This server refuses filters joined with AND, so we filter by year only and keep the tropics here.
props = "survey_id,country,ecoregion,realm,location,site_code,latitude,longitude,survey_date,depth,method,block,family,species_name,size_class,total,biomass"
for y in range(1992, 2026):
    f = FISH_DIR / f"rls_{y}.csv"
    if not f.exists():
        get("https://geoserver-123.aodn.org.au/geoserver/ows", f,
            {"service": "WFS", "version": "1.0.0", "request": "GetFeature", "typeName": "imos:ep_m1_public_data", "outputFormat": "csv",
             "propertyName": props, "CQL_FILTER": f"survey_date DURING {y}-01-01T00:00:00Z/{y}-12-31T23:59:59Z"})


#%% CELL 3: fish families -> groups
FISHED = {"LUTJANIDAE", "EPINEPHELIDAE", "SERRANIDAE", "HAEMULIDAE", "LETHRINIDAE", "CARANGIDAE", "SCARIDAE", "ACANTHURIDAE",
          "MULLIDAE", "SPHYRAENIDAE", "SIGANIDAE", "KYPHOSIDAE", "HOLOCENTRIDAE", "BALISTIDAE", "PRIACANTHIDAE", "CAESIONIDAE"}
HERBIVORE = {"SCARIDAE", "ACANTHURIDAE", "SIGANIDAE", "KYPHOSIDAE"}
BUTTERFLY = {"CHAETODONTIDAE"}                     # many eat coral: the classic early sign of coral loss
NONTARGET = {"POMACENTRIDAE", "LABRIDAE", "GOBIIDAE", "BLENNIIDAE", "APOGONIDAE", "TRIPTERYGIIDAE", "CHAETODONTIDAE", "POMACANTHIDAE",
             "PSEUDOCHROMIDAE", "GRAMMATIDAE", "LABRISOMIDAE", "CHAENOPSIDAE", "CIRRHITIDAE"}
af = NC_DIR / "ASFIS_sp.zip"
if not af.exists():
    get("https://www.fao.org/fishery/static/ASFIS/ASFIS_sp.zip", af)
z = zipfile.ZipFile(af)
asfis = pd.read_csv(z.open([n for n in z.namelist() if n.endswith(".csv")][0]), encoding="latin-1")
asfis["genus"] = asfis.Scientific_Name.str.split().str[0]
GENUS2FAM = asfis.dropna(subset=["Family"]).groupby("genus").Family.agg(lambda s: s.mode().iat[0]).str.upper().to_dict()
GENUS2FAM.update({"Epinephelus": "EPINEPHELIDAE", "Cephalopholis": "EPINEPHELIDAE", "Mycteroperca": "EPINEPHELIDAE"})


def groups(df, fam, n, area, keys):
    """fish per 100 m2 by group, per survey unit"""
    df = df.assign(fam=fam.str.upper(), n=n)
    out = df.groupby(keys).n.sum().rename("all").to_frame()
    for g, s in {"fished": FISHED, "herbivore": HERBIVORE, "butterfly": BUTTERFLY, "nontarget": NONTARGET}.items():
        out[g] = df[df.fam.isin(s)].groupby(keys).n.sum()
    out = out.fillna(0)
    return out.div(area.reindex(out.index).values, axis=0) * 100


#%% CELL 4: survey -> unit-year, matched to heat grid points
co = pd.read_csv(RAW_DIR / "coords_tropical_nearcoast.csv").reset_index(drop=True); co["pt"] = np.arange(len(co))
xyz = lambda la, lo: np.c_[np.cos(np.radians(la)) * np.cos(np.radians(lo)), np.cos(np.radians(la)) * np.sin(np.radians(lo)), np.sin(np.radians(la))]
tree = cKDTree(xyz(co.latitude.values, co.longitude.values))
surveys = []
# Reef Life Survey: unit = fixed site; survey = sum over blocks of 250 m2
import glob
r = pd.concat([pd.read_csv(f, low_memory=False) for f in sorted(FISH_DIR.glob("rls_*.csv"))])
r = r[(r.method == 1) & (r.latitude.abs() < 30) & ~r.realm.str.startswith("Temperate", na=False)]
area = r.groupby("survey_id").block.nunique() * 250.0
g = groups(r, r.family.fillna(""), r.total, area, ["survey_id"])
g["biomass_all_kg100"] = r.groupby("survey_id").biomass.sum() / area * 100 / 1000
g["biomass_fished_kg100"] = (r[r.family.str.upper().isin(FISHED)].groupby("survey_id").biomass.sum() / area * 100 / 1000).reindex(g.index).fillna(0)
m = r.drop_duplicates("survey_id").set_index("survey_id")
g = g.join(m[["site_code", "latitude", "longitude", "survey_date", "realm", "ecoregion"]])
g["year"] = g.survey_date.str[:4].astype(int); g["unit"] = "RLS_" + g.site_code.astype(str); g["source"] = "RLS"; g["area_fe"] = g.ecoregion
surveys.append(g.reset_index(drop=True))
# NOAA Caribbean RVC (PR, USVI, Florida): station = 7.5 m radius cylinder
for d, L in [("CRCP_Reef_Fish_Surveys_Puerto_Rico", "LEN"), ("CRCP_Reef_Fish_Surveys_USVI", "LEN"), ("CRCP_Reef_Fish_Surveys_Florida", "length_fish")]:
    x = pd.read_csv(FISH_DIR / f"{d}.csv", skiprows=[1], low_memory=False)
    x["st"] = x.YEAR.astype(str) + "_" + x.PRIMARY_SAMPLE_UNIT.astype(str) + "_" + x.STATION_NR.astype(str)
    fam = x.SCIENTIFIC_NAME.str.split().str[0].map(GENUS2FAM).fillna("")
    stations = x.drop_duplicates("st").set_index("st")
    gg = groups(x, fam, x.NUM, pd.Series(np.pi * 7.5 ** 2, index=stations.index), ["st"]).join(stations[["latitude", "longitude", "YEAR"]])
    gg = gg.rename(columns={"YEAR": "year"}).assign(source=d.split("Surveys_")[1], area_fe=d.split("Surveys_")[1])
    surveys.append(gg.reset_index(drop=True))
# NCCOS Caribbean 2001-2012: 25 m x 4 m belt transects
x = pd.read_csv(FISH_DIR / "NCCOS_Reef_Fish_Surveys_Caribbean_Gulf_of_Mexico.csv", skiprows=[1], low_memory=False)
x = x[x.region != "GOM"]
x["st"] = x.region + "_" + x.survey_id.astype(str) + "_" + x.time.str[:10]
fam = x.scientific_name.str.split().str[0].map(GENUS2FAM).fillna("")
stations = x.drop_duplicates("st").set_index("st")
gg = groups(x, fam, x.num, pd.Series(100.0, index=stations.index), ["st"]).join(stations[["latitude", "longitude", "region", "time"]])
gg["year"] = gg.time.str[:4].astype(int); gg = gg.assign(source="NCCOS_" + gg.region, area_fe="NCCOS_" + gg.region)
surveys.append(gg.reset_index(drop=True).drop(columns=["region", "time"]))
# NOAA Pacific stationary point counts: replicate = cylinder of SURVEY_RADIUS_M; keep instantaneous / non-instantaneous counts
for d in ["CRCP_Reef_Fish_Surveys_Hawaii", "CRCP_Reef_Fish_Surveys_American_Samoa", "CRCP_Reef_Fish_Surveys_CNMI_Guam", "CRCP_Reef_Fish_Surveys_PRIAs"]:
    x = pd.read_csv(FISH_DIR / f"{d}.csv", skiprows=[1], low_memory=False)
    x = x[x.METHOD == "nSPC"]
    x["rep"] = x.SITEVISITID.astype(str) + "_" + x.REP.astype(str)
    reps = x.drop_duplicates("rep").set_index("rep")
    xc = x[x.OBS_TYPE.isin(["I", "N", "U"])]
    gg = groups(xc, xc.FAMILY.fillna(""), xc.COUNT, np.pi * reps.SURVEY_RADIUS_M ** 2, ["rep"])
    gg = gg.reindex(reps.index).fillna(0)
    w = xc.COUNT * xc.LW_A * (xc.SIZE_ * xc.LENGTH_CONVERSION_FACTOR) ** xc.LW_B / 1000          # kg
    gg["biomass_all_kg100"] = (w.groupby(xc.rep).sum() / (np.pi * reps.SURVEY_RADIUS_M ** 2) * 100).reindex(gg.index).fillna(0)
    gg["biomass_fished_kg100"] = (w[xc.FAMILY.str.upper().isin(FISHED)].groupby(xc.rep[xc.FAMILY.str.upper().isin(FISHED)]).sum()
                                  / (np.pi * reps.SURVEY_RADIUS_M ** 2) * 100).reindex(gg.index).fillna(0)
    gg = gg.join(reps[["latitude", "longitude", "OBS_YEAR", "ISLAND", "HARD_CORAL"]]).rename(columns={"OBS_YEAR": "year"})
    gg = gg.assign(source=d.split("Surveys_")[1], area_fe=d.split("Surveys_")[1] + "_" + gg.ISLAND.astype(str))
    surveys.append(gg.reset_index(drop=True).drop(columns=["ISLAND"]))
s = pd.concat(surveys, ignore_index=True).dropna(subset=["latitude", "longitude", "year"])
dist, i = tree.query(xyz(s.latitude.values, s.longitude.values))
s["km"] = 2 * 6371 * np.arcsin(np.minimum(dist / 2, 1)); s["pt"] = i
s.to_csv(RAW_DIR / "reef_fish_surveys.csv", index=False)
print(s.groupby("source").agg(surveys=("year", "size"), years=("year", lambda y: f"{y.min()}-{y.max()}"), matched=("km", lambda k: (k <= 50).mean())).round(2))


#%% CELL 5: heat for survey sites outside the near-coast grid (Florida, Hawaii and a few others)
# The grid in 17 covers 130 tropical countries; the United States mainland is not one. For the
# remaining sites we take the same OISST v2.1 daily SST for the four 0.25-degree cells around
# each 0.5-degree point and apply the same heatwave definition (17 cell 4).
def leap_doy(dates):
    doy = dates.dayofyear.values.copy(); doy[(~dates.is_leap_year) & (dates.month > 2)] += 1; return doy


def circular_smooth(arr, width=31):
    half = width // 2; padded = np.concatenate([arr[-half:], arr, arr[:half]])
    return np.convolve(padded, np.ones(width) / width, mode="valid")


def mhw_mask(above, min_days=5, max_gap=2):
    d = np.diff(np.concatenate([[0], above.astype(np.int8), [0]]))
    st, en = np.flatnonzero(d == 1), np.flatnonzero(d == -1); k = (en - st) >= min_days; st, en = st[k], en[k]
    out = np.zeros(len(above), bool)
    if len(st) == 0: return out
    s0, e0 = [st[0]], [en[0]]
    for a, b in zip(st[1:], en[1:]):
        if a - e0[-1] <= max_gap: e0[-1] = b
        else: s0.append(a); e0.append(b)
    for a, b in zip(s0, e0): out[a:b] = True
    return out


far = s[s.km > 50].copy()
far["clat"] = np.floor(far.latitude * 2) / 2 + 0.25; far["clon"] = np.floor(far.longitude * 2) / 2 + 0.25
cells = far[["clat", "clon"]].drop_duplicates().reset_index(drop=True); cells["pt"] = 1_000_000 + cells.index
# Same source as 17 cell 3: NOAA PSL yearly global OISST files; keep the four 0.25-degree cells
# around each 0.5-degree point, then delete the global file.
import xarray as xr
URL = "https://downloads.psl.noaa.gov/Datasets/noaa.oisst.v2.highres/sst.day.mean.{y}.nc"
for y in range(1982, 2026):
    out = FISH_DIR / f"extra_sst_{y}.npy"
    if out.exists(): continue
    f = FISH_DIR / f"global_{y}.nc"
    if not f.exists(): get(URL.format(y=y), f)
    with xr.open_dataset(f) as ds:
        lats, lons = ds.lat.values, ds.lon.values
        dates = pd.to_datetime(ds.time.values).normalize()
        arr = ds["sst"].values.astype("float32")                 # whole year in memory (fast indexing)
    acc = np.zeros((len(dates), len(cells))); cnt = np.zeros_like(acc)
    for dla in (-0.125, 0.125):
        for dlo in (-0.125, 0.125):
            ii = np.abs(lats[None, :] - (cells.clat.values + dla)[:, None]).argmin(1)
            jj = np.abs(lons[None, :] - ((cells.clon.values + dlo) % 360)[:, None]).argmin(1)
            v = arr[:, ii, jj]; ok = ~np.isnan(v); acc += np.where(ok, v, 0); cnt += ok
    del arr
    with np.errstate(invalid="ignore"):
        np.save(out, (acc / cnt).astype("float32"))
    np.save(FISH_DIR / f"extra_dates_{y}.npy", dates.values.astype("datetime64[D]"))
    f.unlink()
    print(y, "done", flush=True)
allv = np.concatenate([np.load(FISH_DIR / f"extra_sst_{y}.npy") for y in range(1982, 2026)])
alld = pd.DatetimeIndex(np.concatenate([np.load(FISH_DIR / f"extra_dates_{y}.npy") for y in range(1982, 2026)]))
rows = []
for k, cc in enumerate(cells.itertuples()):
    vals = allv[:, k].astype("float64")
    if np.isfinite(vals).sum() < 1000: continue
    dates = alld; doy = leap_doy(dates); base = dates.year <= 2011
    th = np.full(366, np.nan)
    for dd in range(1, 367):
        dist = np.minimum(np.abs(doy - dd), 366 - np.abs(doy - dd)); th[dd - 1] = np.nanpercentile(vals[base & (dist <= 5)], 90)
    th = circular_smooth(th)
    m = mhw_mask(vals > th[doy - 1])
    for y in np.unique(dates.year):
        rows.append((cc.pt, y, int(m[dates.year == y].sum())))
extra = pd.DataFrame(rows, columns=["pt", "year", "mhw_days"])
extra.to_csv(RAW_DIR / "mhw_reef_extra_cells.csv", index=False)
far = far.drop(columns="pt").reset_index(names="idx").merge(cells, on=["clat", "clon"], how="left")
s.loc[far.idx.values, "pt"] = far.pt.values                                       # sites now carry their own SST cell
s.loc[s.km > 50, "km"] = 0
s.to_csv(RAW_DIR / "reef_fish_surveys.csv", index=False)


#%% CELL 6: unit-year panel
# unit-year: RLS fixed sites; NOAA random stations grouped by heat grid point (0.5 degree) and source
s = s[s.km <= 50].copy()
s.loc[s.source != "RLS", "unit"] = s.source + "_pt" + s.pt.astype(str)
vals = ["all", "fished", "herbivore", "butterfly", "nontarget", "biomass_all_kg100", "biomass_fished_kg100"]
u = s.groupby(["unit", "source", "area_fe", "pt", "year"], as_index=False).agg(n=("all", "size"), **{v: (v, "mean") for v in vals})
u = u[(u.source == "RLS") | (u.n >= 3)].merge(co[["pt", "Country"]], on="pt", how="left")
u["Country"] = u.Country.fillna(u.source.map({"Florida": "United States", "Hawaii": "United States"})).fillna("other")
u.to_csv(RAW_DIR / "reef_fish_unit_year.csv", index=False)
print(len(u), "unit-years,", u.unit.nunique(), "units,", u.Country.nunique(), "countries")
