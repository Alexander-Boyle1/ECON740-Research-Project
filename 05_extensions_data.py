# =============================================================================
# EXTENSIONS DATA PIPELINE (run after 01_weather_pipeline.ipynb)
# =============================================================================
# Builds the extra inputs for 06_robustness_and_extensions.Rmd:
#
#   CELL  WHAT IT DOES                                         WRITES
#   0     Setup: paths, helpers                                (nothing)
#   1     FAO FishStat catch -> catch files (same split as     Final Data/fish_<outcome>_<group>[_1980_2023].csv
#         the original fish_*.csv files, plus robustness ones)
#   2     EEZ grid points for the SIDS (Marine Regions)        Raw Data/coords_sids_tier1.csv, coords_sids_tier2.csv
#   3     Hurricane / cyclone direct hits, all basins          Raw Data/hits_<group>.csv
#   4     NOAA OISST daily SST for the SIDS points             Downloads/oisst_sids_<tier>/sst_daily_<year>.csv
#   5     Marine heatwaves for the SIDS (same code as cell 9)  Raw Data/mhw_country_year_sids_<tier>.csv
#
# Groups: "carib" = the original 27 Caribbean countries, "sids_tier1" = 16 small
# island states, "sids_tier2" = 10 island territories. Kept separate so each can be
# included or left out.
# Downloads are skipped if the file already exists.
# =============================================================================

#pip install xarray netCDF4 pandas numpy geopandas shapely requests

#%% CELL 0: setup
import json, subprocess, sys, time, zipfile
from pathlib import Path
import numpy as np
import pandas as pd
import requests
import xarray as xr

DATA_DIR = Path(r"G:\My Drive\ECON740 Research Project")   # change only this line on a new computer
RAW_DIR = DATA_DIR / "Raw Data"
FINAL_DIR = DATA_DIR / "Final Data"
NC_DIR = Path.home() / "Downloads"                          # big downloads, kept off Google Drive

TIER1 = ["Fiji", "Samoa", "Tonga", "Vanuatu", "Solomon Islands", "Palau",
         "Micronesia (Federated States of)", "Marshall Islands", "Kiribati", "Tuvalu",
         "Maldives", "Mauritius", "Seychelles", "Comoros", "Cabo Verde", "Sao Tome and Principe"]
TIER2 = ["French Polynesia", "New Caledonia", "Guam", "American Samoa", "Northern Mariana Islands",
         "Cook Islands", "Niue", "Wallis and Futuna", "Reunion", "Mayotte"]


def download(url, path):
    """Download url to path unless it already exists."""
    path = Path(path)
    if not path.exists():
        print("downloading", url, flush=True)
        with requests.get(url, stream=True, timeout=600) as r:
            r.raise_for_status()
            with open(path, "wb") as f:
                for chunk in r.iter_content(1 << 20):
                    f.write(chunk)
    return path


#%% CELL 1: FAO FishStat catch files
# Source: FAO global capture production, bulk download (2026.1.0 release; the
# original Caribbean files match this release to within 0.03 t).
# Split by ISSCAAP group (a judgment call, see README):
near = ["Abalones, winkles, conchs", "Lobsters, spiny-rock lobsters", "Crabs, sea-spiders",
        "Miscellaneous coastal fishes", "Miscellaneous demersal fishes", "Clams, cockles, arkshells",
        "Oysters", "Sea-urchins and other echinoderms", "Miscellaneous marine crustaceans",
        "Miscellaneous marine molluscs"]
off = ["Miscellaneous pelagic fishes", "Herrings, sardines, anchovies", "Tunas, bonitos, billfishes"]
other_marine = ["Marine fishes not identified", "Sharks, rays, chimaeras", "Shrimps, prawns",
                "Squids, cuttlefishes, octopuses", "Flounders, halibuts, soles", "Cods, hakes, haddocks"]
# nearshore_broad = near + "Marine fishes not identified" (most Pacific reef catch is reported unidentified)
# total_ex_tuna   = total marine without "Tunas, bonitos, billfishes"
# total marine = near + off + other_marine, caught in marine areas
# (plus "Miscellaneous coastal fishes" reported under inland areas, as in the originals)
# Robustness outcomes:
#   nearshore_broad     = nearshore + "Marine fishes not identified"
#   total_ex_tuna       = total marine without tunas/billfishes
#   nearshore_finfish   = "Miscellaneous coastal fishes" + "Miscellaneous demersal fishes"
#   nearshore_shellfish = the other nearshore groups (conch, lobster, crab, ...)

FAO_ZIP = download("https://www.fao.org/fishery/static/Data/Capture_2026.1.0.zip", NC_DIR / "FAO_Capture_2026.1.0.zip")
fao_dir = NC_DIR / "FAO_Capture_2026.1.0"
if not fao_dir.exists():
    zipfile.ZipFile(FAO_ZIP).extractall(fao_dir)

q = pd.read_csv(fao_dir / "Capture_Quantity.csv", dtype={"COUNTRY.UN_CODE": str, "AREA.CODE": str})
q = q[q.MEASURE == "Q_tlw"]
sp = pd.read_csv(fao_dir / "CL_FI_SPECIES_GROUPS.csv", usecols=["3A_Code", "ISSCAAP_Group_En"])
ar = pd.read_csv(fao_dir / "CL_FI_WATERAREA_GROUPS.csv", dtype={"Code": str}, usecols=["Code", "InlandMarine_Group_En"])
co = pd.read_csv(fao_dir / "CL_FI_COUNTRY_GROUPS.csv", dtype={"UN_Code": str}, usecols=["UN_Code", "Name_En"])
q = (q.merge(sp, left_on="SPECIES.ALPHA_3_CODE", right_on="3A_Code")
      .merge(ar, left_on="AREA.CODE", right_on="Code")
      .merge(co, left_on="COUNTRY.UN_CODE", right_on="UN_Code"))
q["Country"] = q.Name_En.replace({"Réunion": "Reunion", "Wallis and Futuna Islands": "Wallis and Futuna"})
q = q[q.PERIOD.between(1980, 2023)]

g = q.ISSCAAP_Group_En
marine = q.InlandMarine_Group_En == "Marine areas"
inland_coastal = (~marine) & (g == "Miscellaneous coastal fishes")   # counted, as in the originals
finfish = ["Miscellaneous coastal fishes", "Miscellaneous demersal fishes"]
outcomes = {
    "nearshore": (marine & g.isin(near)) | inland_coastal,
    "offshore_pelagic": marine & g.isin(off),
    "total_marine": (marine & g.isin(near + off + other_marine)) | inland_coastal,
    "nearshore_broad": (marine & g.isin(near + ["Marine fishes not identified"])) | inland_coastal,
    "total_ex_tuna": (marine & g.isin(near + off + other_marine) & (g != "Tunas, bonitos, billfishes")) | inland_coastal,
    "nearshore_finfish": (marine & g.isin(finfish)) | inland_coastal,
    "nearshore_shellfish": marine & g.isin([x for x in near if x not in finfish]),
}
carib = pd.read_csv(FINAL_DIR / "fish_total_marine_1980_2023.csv").Country.tolist()
groups = {"carib": carib, "sids_tier1": TIER1, "sids_tier2": TIER2}
for grp, countries in groups.items():
    for o, keep in outcomes.items():
        w = (q[keep & q.Country.isin(countries)].groupby(["Country", "PERIOD"]).VALUE.sum().unstack("PERIOD")
             .reindex(index=sorted(countries), columns=range(1980, 2024)).fillna(0))
        w.insert(0, "Unit", "Tonnes - live weight")
        w.columns = [str(c) for c in w.columns]
        w.index.name = "Country"
        w.reset_index().to_csv(FINAL_DIR / f"fish_{o}_{grp}_1980_2023.csv", index=False)
        w[["Unit"] + [str(y) for y in range(2010, 2024)]].reset_index().to_csv(FINAL_DIR / f"fish_{o}_{grp}.csv", index=False)
print("catch files written")


#%% CELL 2: EEZ grid points for the SIDS
# Same rules as swh_coordinates.csv (checked: rebuilds all 1,316 Caribbean points,
# same countries, plus 10 coastal points):
#   * 0.5-degree grid points inside the country's 200 NM EEZ, or inside a joint /
#     overlapping-claim area where the country is listed first; one country per point
#   * drop points where all four surrounding OISST 0.25-degree cells are land
import geopandas as gpd
from shapely.affinity import translate
from shapely.geometry import Point
from shapely.ops import unary_union

WFS = ("https://geo.vliz.be/geoserver/MarineRegions/wfs?service=WFS&version=1.0.0&request=GetFeature"
       "&typeName=MarineRegions:eez&outputFormat=application/json&propertyName=mrgid,territory1,the_geom"
       "&cql_filter=mrgid%20IN%20({ids})")
# Marine Regions EEZ ids (eez v12) -> our country names
EEZ_IDS = {
    "sids_tier1": {8325: "Fiji", 8445: "Samoa", 8448: "Tonga", 8313: "Vanuatu", 8314: "Solomon Islands",
                   8315: "Palau", 8316: "Micronesia (Federated States of)", 8318: "Marshall Islands",
                   8488: "Kiribati", 8450: "Kiribati", 8441: "Kiribati", 8326: "Tuvalu", 8345: "Maldives",
                   8343: "Mauritius", 8337: "Seychelles", 8334: "Comoros", 8362: "Cabo Verde",
                   8397: "Sao Tome and Principe", 21797: "Sao Tome and Principe"},
    "sids_tier2": {8440: "French Polynesia", 8312: "New Caledonia", 48957: "Guam", 8444: "American Samoa",
                   48980: "Northern Mariana Islands", 8446: "Cook Islands", 8447: "Niue",
                   8454: "Wallis and Futuna", 8338: "Reunion", 48944: "Mayotte"},
}
# Left out on purpose: Chagos (claimed by Mauritius, UK-administered) and Matthew and
# Hunter Islands (France / Vanuatu claim). Mayotte uses its France / Comoros claim area.
lsmask = xr.open_dataset(download("https://downloads.psl.noaa.gov/Datasets/noaa.oisst.v2.highres/lsmask.oisst.nc",
                                  NC_DIR / "lsmask.oisst.nc"))["lsmask"].squeeze(drop=True)   # 1 = ocean

for tier, ids in EEZ_IDS.items():
    eez = gpd.read_file(WFS.format(ids=",".join(str(i) for i in ids)))
    eez["Country"] = eez.mrgid.map(ids)
    rows = []
    for (country, mrgid), grp in eez.groupby(["Country", "mrgid"]):
        geom = unary_union(grp.geometry.values)
        if geom.bounds[2] - geom.bounds[0] > 180:          # crosses the date line: use 0-360
            parts = getattr(geom, "geoms", [geom])
            geom = unary_union([translate(p, xoff=360) if p.bounds[2] < 0 else p for p in parts])
        minx, miny, maxx, maxy = geom.bounds
        lats = np.arange(np.ceil(miny * 2) / 2, maxy + 1e-9, 0.5)
        lons = np.arange(np.ceil(minx * 2) / 2, maxx + 1e-9, 0.5)
        pts = gpd.GeoSeries([Point(x, y) for y in lats for x in lons])
        for p in pts[pts.within(geom)]:
            lon360 = p.x % 360
            cells = lsmask.sel(lat=[p.y - 0.125, p.y + 0.125],
                               lon=[(lon360 - 0.125) % 360, (lon360 + 0.125) % 360], method="nearest")
            if float(cells.max()) < 1:                     # all four cells are land
                continue
            rows.append((country, p.y, ((p.x + 180) % 360) - 180))
    out = pd.DataFrame(rows, columns=["Country", "latitude", "longitude"]).drop_duplicates(["latitude", "longitude"])
    out.to_csv(RAW_DIR / f"coords_{tier}.csv", index=False)
    print(tier, len(out), "points,", out.Country.nunique(), "countries")


#%% CELL 3: Hurricane / cyclone direct hits (all ocean basins)
# Same definition as 04_models_heat_hurricanes.Rmd block 5 (checked: identical for
# the Caribbean): hit64 = days with a 64 kt+ storm fix (USA_WIND) within 150 km of a
# grid point, summed over the country's points / number of points. hit96 = 96 kt+.
IBTRACS = download("https://www.ncei.noaa.gov/data/international-best-track-archive-for-climate-stewardship-ibtracs/"
                   "v04r01/access/csv/ibtracs.ALL.list.v04r01.csv", NC_DIR / "ibtracs_ALL.csv")
tc = pd.read_csv(IBTRACS, usecols=["ISO_TIME", "LAT", "LON", "USA_WIND"], skiprows=[1], low_memory=False)
tc["wind"] = pd.to_numeric(tc.USA_WIND, errors="coerce")
tc["date"] = pd.to_datetime(tc.ISO_TIME).dt.normalize()
tc = tc[(tc.wind >= 64) & tc.date.dt.year.between(1980, 2023)].dropna(subset=["LAT", "LON"])
lat2 = np.radians(tc.LAT.astype(float).values)
lon2 = np.radians(tc.LON.astype(float).values)


def cyclone_hits(co):
    rows = []
    for c, lat, lon in co[["Country", "latitude", "longitude"]].itertuples(index=False):
        la, lo = np.radians(lat), np.radians(lon)
        a = np.sin((lat2 - la) / 2) ** 2 + np.cos(la) * np.cos(lat2) * np.sin((lon2 - lo) / 2) ** 2
        near_ = tc[12742 * np.arcsin(np.sqrt(a)) <= 150]
        if len(near_):
            d64 = near_.groupby(near_.date.dt.year).date.nunique()
            n96 = near_[near_.wind >= 96]
            d96 = n96.groupby(n96.date.dt.year).date.nunique()
            rows += [(c, y, d64[y], d96.get(y, 0)) for y in d64.index]
    h = pd.DataFrame(rows, columns=["Country", "year", "hit64", "hit96"])
    n = co.groupby("Country").size()
    out = h.groupby(["Country", "year"])[["hit64", "hit96"]].sum().div(n, axis=0, level="Country")
    full = pd.MultiIndex.from_product([sorted(co.Country.unique()), range(1980, 2024)], names=["Country", "year"])
    return out.reindex(full, fill_value=0).reset_index().round(4)


carib_coords = pd.read_csv(RAW_DIR / "swh_coordinates.csv")[["Country", "latitude", "longitude"]].drop_duplicates()
cyclone_hits(carib_coords).to_csv(RAW_DIR / "hits_carib.csv", index=False)
for tier in ["sids_tier1", "sids_tier2"]:
    cyclone_hits(pd.read_csv(RAW_DIR / f"coords_{tier}.csv")).to_csv(RAW_DIR / f"hits_{tier}.csv", index=False)
print("hits written")


#%% CELL 4: NOAA OISST daily SST for the SIDS points
# Downloads each whole-year global file (~480 MB, about 15 s), extracts the points,
# then deletes it. Same values as notebook cell 8b (checked: identical for the
# Caribbean to 0.001 deg C): average of the four 0.25-deg cells around each point.
URL = "https://downloads.psl.noaa.gov/Datasets/noaa.oisst.v2.highres/sst.day.mean.{y}.nc"
tiers = {t: pd.read_csv(RAW_DIR / f"coords_{t}.csv") for t in ["sids_tier1", "sids_tier2"]}
OUT = NC_DIR
for t in tiers:
    (OUT / f"oisst_{t}").mkdir(exist_ok=True)
def complete(p, y):
    if not p.exists(): return False
    n = pd.read_csv(p, usecols=["date"]).date.nunique()
    return n == (366 if pd.Timestamp(f"{y}-12-31").dayofyear == 366 else 365)
NC = NC_DIR
for y in range(1982, 2024):
    outs = {t: OUT / f"oisst_{t}" / f"sst_daily_{y}.csv" for t in tiers}
    if all(complete(p, y) for p in outs.values()): continue
    f = NC / f"sst.day.mean.{y}.nc"
    for attempt in range(5):
        try:
            f.unlink(missing_ok=True); download(URL.format(y=y), f); break
        except Exception as e:
            print(y, "download failed, retrying:", e, flush=True); time.sleep(30)
    with xr.open_dataset(f) as ds:
        lats = ds.lat.values; lons = ds.lon.values
        dates = pd.to_datetime(ds.time.values).normalize()
        arr = ds["sst"].values.astype("float32")          # (time, lat, lon), whole year in memory
    for t, co in tiers.items():
        lat = co.latitude.values; lon = co.longitude.values % 360
        acc = np.zeros((len(dates), len(co)), "float64"); cnt = np.zeros_like(acc)
        for dla in (-0.125, 0.125):
            for dlo in (-0.125, 0.125):
                i = np.abs(lats[None, :] - (lat + dla)[:, None]).argmin(1)
                j = np.abs(lons[None, :] - ((lon + dlo) % 360)[:, None]).argmin(1)
                assert np.abs(lats[i] - (lat + dla)).max() < 0.01 and np.abs(lons[j] - ((lon + dlo) % 360)).max() < 0.01
                v = arr[:, i, j]; ok = ~np.isnan(v)
                acc += np.where(ok, v, 0); cnt += ok
        with np.errstate(invalid="ignore"): val = acc / cnt
        wide = pd.DataFrame(val, index=dates)
        long = wide.reset_index(names="date").melt(id_vars="date", var_name="pt", value_name="sst").dropna()
        long = long.merge(co.reset_index(names="pt"), on="pt")[["Country", "latitude", "longitude", "date", "sst"]]
        long["sst"] = long.sst.round(3)
        long.to_csv(outs[t], index=False)
        print(y, t, long.date.nunique(), "days,", long.Country.nunique(), "countries,",
              len(co) - long.drop_duplicates(["latitude", "longitude"]).shape[0], "points all-NaN", flush=True)
    f.unlink()



#%% CELL 5: Marine heatwaves for the SIDS (same definition and code as notebook cell 9)
MHW_BASELINE = (1982, 2011)
MHW_PCTILE = 90
MHW_MIN_DAYS = 5
MHW_MAX_GAP = 2

def leap_doy(dates):
    """Day of year on a 366-day calendar, so 1 March is always day 61."""
    doy = dates.dayofyear.values.copy()
    shift = (~dates.is_leap_year) & (dates.month > 2)
    doy[shift] += 1
    return doy


def circular_smooth(arr, width=31):
    """Moving average along axis 0 (366 days), wrapping around the year end."""
    half = width // 2
    padded = np.concatenate([arr[-half:], arr, arr[:half]])
    kernel = np.ones(width) / width
    return np.apply_along_axis(lambda c: np.convolve(c, kernel, mode="valid"), 0, padded)


def mhw_mask(above, min_days, max_gap):
    """
    above: 1-D bool array, True on days above the threshold.
    Returns a bool array, True on days inside a heatwave.
    """
    def runs(x):
        d = np.diff(np.concatenate([[0], x.astype(np.int8), [0]]))
        return np.flatnonzero(d == 1), np.flatnonzero(d == -1)  # start, end (exclusive)

    starts, ends = runs(above)
    keep = (ends - starts) >= min_days
    starts, ends = starts[keep], ends[keep]
    out = np.zeros(len(above), dtype=bool)
    if len(starts) == 0:
        return out
    # join heatwaves separated by short gaps
    s0, e0 = [starts[0]], [ends[0]]
    for s, e in zip(starts[1:], ends[1:]):
        if s - e0[-1] <= max_gap:
            e0[-1] = e
        else:
            s0.append(s)
            e0.append(e)
    for s, e in zip(s0, e0):
        out[s:e] = True
    return out



def marine_heatwaves(coords, oisst_dir, out_csv):
    # ---- Load daily SST into one table: rows = date, columns = grid point ---------
    files = sorted(oisst_dir.glob("sst_daily_*.csv"))
    print(len(files), "OISST yearly files")
    daily = pd.concat(
        [pd.read_csv(f, parse_dates=["date"]) for f in files], ignore_index=True
    ).merge(coords, on=["Country", "latitude", "longitude"])
    sst = daily.pivot_table(index="date", columns="pt", values="sst")
    sst = sst.reindex(pd.date_range(sst.index.min(), sst.index.max(), freq="D"))
    print("days:", len(sst), "| points:", sst.shape[1],
          "| missing values:", int(sst.isna().sum().sum()))

    dates = sst.index
    vals = sst.to_numpy(dtype="float64")
    doy = leap_doy(dates)

    # ---- Climatology: threshold and mean for each calendar day and point ----------
    base = (dates.year >= MHW_BASELINE[0]) & (dates.year <= MHW_BASELINE[1])
    thresh = np.full((366, vals.shape[1]), np.nan)
    clim = np.full((366, vals.shape[1]), np.nan)
    for d in range(1, 367):
        dist = np.abs(doy - d)
        dist = np.minimum(dist, 366 - dist)              # wrap around the new year
        window = vals[base & (dist <= 5)]
        thresh[d - 1] = np.nanpercentile(window, MHW_PCTILE, axis=0)
        clim[d - 1] = np.nanmean(window, axis=0)
    thresh = circular_smooth(thresh)
    clim = circular_smooth(clim)

    anom = vals - clim[doy - 1]                          # deg C above normal for that day
    above = vals > thresh[doy - 1]

    # ---- Heatwave days at each point ----------------------------------------------
    in_mhw = np.zeros_like(above)
    for j in range(vals.shape[1]):
        in_mhw[:, j] = mhw_mask(above[:, j], MHW_MIN_DAYS, MHW_MAX_GAP)
    starts = in_mhw & ~np.vstack([np.zeros((1, in_mhw.shape[1]), bool), in_mhw[:-1]])

    year = dates.year.values
    pt_year = []
    for y in np.unique(year):
        r = year == y
        a = np.where(in_mhw[r], anom[r], 0.0)
        pt_year.append(pd.DataFrame({
            "pt": sst.columns,
            "year": y,
            "mhw_days": in_mhw[r].sum(axis=0),
            "mhw_events": starts[r].sum(axis=0),
            "mhw_cum_int": a.sum(axis=0),
            "mhw_max_int": a.max(axis=0),
        }))
    pt_year = pd.concat(pt_year).merge(coords[["pt", "Country"]], on="pt")

    mhw_cy = (
        pt_year.groupby(["Country", "year"], as_index=False)
        [["mhw_days", "mhw_events", "mhw_cum_int", "mhw_max_int"]]
        .mean()
        .round(3)
    )

    mhw_cy.to_csv(out_csv, index=False)
    print("SAVED", out_csv, mhw_cy.shape)
    return mhw_cy
    #print(mhw_cy.groupby("year")[["mhw_days", "mhw_cum_int"]].mean().round(1).to_string())


for t in ["sids_tier1", "sids_tier2"]:
    co_t = pd.read_csv(RAW_DIR / f"coords_{t}.csv")[["Country", "latitude", "longitude"]].drop_duplicates().reset_index(drop=True)
    co_t["pt"] = np.arange(len(co_t))
    coords = co_t          # the heatwave code reads the global `coords`
    marine_heatwaves(co_t, NC_DIR / f"oisst_{t}", RAW_DIR / f"mhw_country_year_{t}.csv")
