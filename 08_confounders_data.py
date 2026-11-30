# =============================================================================
# CONFOUNDER DATA (run after 05_extensions_data.py)
# =============================================================================
# Builds country-year variables for the alternative explanations tested in
# 09_confounder_checks.Rmd. Each cell writes one file to Raw Data/.
#
#   CELL  VARIABLE                         SOURCE                                    WRITES
#   1     Coral bleaching heat stress      NOAA Coral Reef Watch DHW (5 km, 1985+)   dhw_country_year.csv
#   2     Sargassum (July, 2011-2018)      USF / NOAA NCEI accession 0190272         sargassum_july_country_year.csv
#   3     Lionfish establishment year      GBIF occurrence records                   lionfish_gbif.csv
#   4     GDP, tourism, remittances        World Bank API                            wb_panel.csv
#   5     Conch share of nearshore catch   FAO FishStat (from 05 cell 1 download)    conch_share.csv
# Coral disease (SCTLD) is tested by sample cut-off in 09 (it reached the
# Caribbean outside Florida from mid-2018), so it needs no data file.
# =============================================================================

#pip install xarray netCDF4 pandas numpy requests tifffile imagecodecs

#%% CELL 0: setup
import glob, json, time
from pathlib import Path
import numpy as np
import pandas as pd
import requests
import xarray as xr

DATA_DIR = Path(r"G:\My Drive\ECON740 Research Project")   # change only this line on a new computer
RAW_DIR = DATA_DIR / "Raw Data"
FINAL_DIR = DATA_DIR / "Final Data"
NC_DIR = Path.home() / "Downloads"
groups = {"carib": RAW_DIR / "swh_coordinates.csv",
          "sids_tier1": RAW_DIR / "coords_sids_tier1.csv",
          "sids_tier2": RAW_DIR / "coords_sids_tier2.csv"}


#%% CELL 1: NOAA Coral Reef Watch degree heating weeks
# DHW, sampled weekly (DHW accumulates over 12 weeks, so weekly sampling catches the
# annual peak) on a 0.5-degree stride matching the project points. Per point: annual max
# DHW. Country-year: mean annual max DHW, share of points with DHW >= 4 (Bleaching
# Alert 1, significant bleaching likely) and >= 8 (Alert 2, mortality likely).
OUT = NC_DIR / "crw_dhw"
OUT.mkdir(exist_ok=True)
co = pd.concat([pd.read_csv(f)[["Country", "latitude", "longitude"]].drop_duplicates().assign(grp=g) for g, f in groups.items()], ignore_index=True)
co["lon360"] = co.longitude % 360
# regions on a 0-360 longitude so the Pacific is one box
co["region"] = np.where(co.lon360.between(260, 320), "atl_carib", np.where(co.lon360.between(320, 360) | (co.lon360 < 15), "atl_africa", np.where(co.lon360.between(40, 80), "indian", "pacific")))
def box(r):
    d = co[co.region == r]
    # CRW centres sit at x.025, x.075, ...; start 0.025 below each point grid so stride 10 hits x.x25 next to x.0/x.5
    la0, la1 = d.latitude.max() + 0.025, d.latitude.min() - 0.025
    lo0, lo1 = d.lon360.min() - 0.025, d.lon360.max() + 0.025
    return la0, la1, lo0, lo1
BASE = "https://coastwatch.pfeg.noaa.gov/erddap/griddap/NOAA_DHW_Lon0360.nc?CRW_DHW"
for y in range(1985, 2024):
    out = OUT / f"dhw_{y}.csv"
    if out.exists(): continue
    t0 = f"{y}-01-01T12:00:00Z" if y > 1985 else "1985-04-01T12:00:00Z"
    parts = []
    for r in sorted(co.region.unique()):
        la0, la1, lo0, lo1 = box(r)
        url = f"{BASE}[({t0}):7:({y}-12-31T12:00:00Z)][({la0}):10:({la1})][({lo0}):10:({lo1})]"
        for a in range(6):
            try:
                resp = requests.get(url, timeout=900); resp.raise_for_status(); break
            except Exception as e:
                print(y, r, "retry", e, flush=True); time.sleep(30 * (a + 1))
        p = OUT / f"tmp_{y}_{r}.nc"; p.write_bytes(resp.content)
        with xr.open_dataset(p) as ds:
            mx = ds["CRW_DHW"].max("time", skipna=True).load()
        p.unlink()
        d = co[co.region == r]
        # nearest 0.5-deg-stride cell to each point (should be ~0.025 deg away)
        v = mx.sel(latitude=xr.DataArray(d.latitude.values, dims="pt"), longitude=xr.DataArray(d.lon360.values, dims="pt"), method="nearest")
        dist = np.maximum(np.abs(v.latitude.values - d.latitude.values), np.abs(v.longitude.values - d.lon360.values))
        parts.append(d.assign(dhw_max=np.where(dist < 0.06, v.values, np.nan)))
    pts = pd.concat(parts)
    pts["year"] = y
    pts[["grp", "Country", "latitude", "longitude", "year", "dhw_max"]].to_csv(out, index=False)
    print(y, "points with data:", int(pts.dhw_max.notna().sum()), "of", len(pts), flush=True)

d = pd.concat([pd.read_csv(f) for f in glob.glob(str(OUT / "dhw_*.csv"))])
cy = (d.groupby(["grp", "Country", "year"])
       .agg(dhw=("dhw_max", "mean"), dhw4=("dhw_max", lambda s: (s >= 4).mean()), dhw8=("dhw_max", lambda s: (s >= 8).mean()))
       .reset_index())
cy.to_csv(RAW_DIR / "dhw_country_year.csv", index=False)


#%% CELL 2: Sargassum, July areal coverage 2011-2018 (peak season)
# NOAA NCEI accession 0190272 (USF Optical Oceanography Lab, MODIS). The July maps are
# palette GeoTIFFs (0.04545 deg pixels from 98W, 40N); values 0-234 map linearly onto the
# 0-10% colour bar, higher values are land/coast/cloud. Country-year value = mean over
# the 0.5-degree square around each project point. The great Atlantic sargassum belt
# began in 2011, so 09 sets sargassum to 0 before 2011.
import tifffile, imagecodecs
SARG = ("https://www.ncei.noaa.gov/data/oceans/archive/arc0139/0190272/2.2/data/0-data/"
        "Sargassum_areal_coverage_July/Sargassum_areal_coverage_July/Year-{y}-07.S_coverage.tiff")


def read_palette_tiff(path):
    t = tifffile.TiffFile(path); p = t.pages[0]; fh = t.filehandle; rows = []
    for off, n in zip(p.tags["StripOffsets"].value, p.tags["StripByteCounts"].value):
        fh.seek(off); rows.append(np.frombuffer(imagecodecs.lzw_decode(fh.read(n)), np.uint8))
    return np.concatenate(rows)[:p.imagewidth * p.imagelength].reshape(p.imagelength, p.imagewidth)


co_s = pd.read_csv(groups["carib"])[["Country", "latitude", "longitude"]].drop_duplicates()
px = 0.04545454680919647
rows = []
for y in range(2011, 2019):
    f = NC_DIR / f"sargassum_july_{y}.tiff"
    if not f.exists():
        f.write_bytes(requests.get(SARG.format(y=y), timeout=300).content)
    a = read_palette_tiff(f).astype(float)
    a[a > 234] = np.nan
    a = a / 234 * 0.1
    for c, la, lo in co_s.itertuples(index=False):
        r0, r1 = int((40 - (la + 0.25)) / px), int((40 - (la - 0.25)) / px)
        c0, c1 = int(((lo - 0.25) + 98) / px), int(((lo + 0.25) + 98) / px)
        blk = a[r0:r1, c0:c1]
        rows.append((c, y, np.nanmean(blk) if np.isfinite(blk).any() else np.nan))
s = pd.DataFrame(rows, columns=["Country", "year", "sarg"]).groupby(["Country", "year"]).sarg.mean().reset_index()
s["sarg_pct"] = 100 * s.sarg
s.to_csv(RAW_DIR / "sargassum_july_country_year.csv", index=False)


#%% CELL 3: Lionfish (Pterois volitans / miles) records by country, GBIF
# first_record = earliest GBIF record; year_3rd_record = year the 3rd record is reached
# (used as "established", which filters out stray early or misdated records).
fao_dir = NC_DIR / "FAO_Capture_2026.1.0"
cg = pd.read_csv(fao_dir / "CL_FI_COUNTRY_GROUPS.csv", usecols=["ISO2_Code", "Name_En"])
carib = pd.read_csv(FINAL_DIR / "fish_total_marine_1980_2023.csv").Country.tolist()
keys = [requests.get("https://api.gbif.org/v1/species/match", params={"name": n}, timeout=60).json()["usageKey"]
        for n in ["Pterois volitans", "Pterois miles"]]
rows = []
for iso, name in cg[cg.Name_En.isin(carib)].itertuples(index=False):
    yrs = {}
    for k in keys:
        r = requests.get("https://api.gbif.org/v1/occurrence/search",
                         params={"taxonKey": k, "country": iso, "limit": 0, "facet": "year",
                                 "facetLimit": 200, "year": "1980,2023"}, timeout=60).json()
        for f in r.get("facets", []):
            for c in f["counts"]:
                yrs[int(c["name"])] = yrs.get(int(c["name"]), 0) + c["count"]
    first = min(yrs) if yrs else None
    third = min([y for y in yrs if sum(v for yy, v in yrs.items() if yy <= y) >= 3], default=None)
    rows.append((name, iso, first, third, sum(yrs.values())))
pd.DataFrame(rows, columns=["Country", "iso2", "first_record", "year_3rd_record", "n_records"]).to_csv(
    RAW_DIR / "lionfish_gbif.csv", index=False)


#%% CELL 4: World Bank: GDP per capita, tourism receipts and share of exports, remittances
inds = {"NY.GDP.PCAP.KD": "gdppc", "ST.INT.RCPT.CD": "tour_rcpt", "ST.INT.ARVL": "tour_arrivals",
        "BX.TRF.PWKR.DT.GD.ZS": "remit_gdp", "ST.INT.RCPT.XP.ZS": "tour_exp_share"}
rows = []
for ind in inds:
    j = requests.get(f"https://api.worldbank.org/v2/country/all/indicator/{ind}",
                     params={"format": "json", "per_page": 20000, "date": "1980:2023"}, timeout=300).json()
    rows += [(r["countryiso3code"], int(r["date"]), inds[ind], r["value"]) for r in j[1]]
wb = pd.DataFrame(rows, columns=["iso3", "year", "ind", "value"]).pivot_table(index=["iso3", "year"], columns="ind", values="value").reset_index()
cg3 = pd.read_csv(fao_dir / "CL_FI_COUNTRY_GROUPS.csv", usecols=["ISO3_Code", "Name_En"])
cg3["Country"] = cg3.Name_En.replace({"Réunion": "Reunion", "Wallis and Futuna Islands": "Wallis and Futuna"})
wb = wb.merge(cg3[["ISO3_Code", "Country"]], left_on="iso3", right_on="ISO3_Code").drop(columns="ISO3_Code")
wb.to_csv(RAW_DIR / "wb_panel.csv", index=False)


#%% CELL 5: Conch share of nearshore catch, 2005-2009 (quota / closure-managed fisheries)
q = pd.read_csv(fao_dir / "Capture_Quantity.csv", dtype={"AREA.CODE": str, "COUNTRY.UN_CODE": str})
q = q[(q.MEASURE == "Q_tlw") & q.PERIOD.between(2005, 2009)]
sp = pd.read_csv(fao_dir / "CL_FI_SPECIES_GROUPS.csv", usecols=["3A_Code", "ISSCAAP_Group_En"])
ar = pd.read_csv(fao_dir / "CL_FI_WATERAREA_GROUPS.csv", dtype={"Code": str}, usecols=["Code", "InlandMarine_Group_En"])
cg2 = pd.read_csv(fao_dir / "CL_FI_COUNTRY_GROUPS.csv", dtype={"UN_Code": str}, usecols=["UN_Code", "Name_En"])
q = (q.merge(sp, left_on="SPECIES.ALPHA_3_CODE", right_on="3A_Code").merge(ar, left_on="AREA.CODE", right_on="Code")
      .merge(cg2, left_on="COUNTRY.UN_CODE", right_on="UN_Code"))
near = ["Abalones, winkles, conchs", "Lobsters, spiny-rock lobsters", "Crabs, sea-spiders", "Miscellaneous coastal fishes",
        "Miscellaneous demersal fishes", "Clams, cockles, arkshells", "Oysters", "Sea-urchins and other echinoderms",
        "Miscellaneous marine crustaceans", "Miscellaneous marine molluscs"]
n = q[(q.InlandMarine_Group_En == "Marine areas") & q.ISSCAAP_Group_En.isin(near) & q.Name_En.isin(carib)]
share = (n[n.ISSCAAP_Group_En == "Abalones, winkles, conchs"].groupby("Name_En").VALUE.sum()
         / n.groupby("Name_En").VALUE.sum()).fillna(0).rename("conch_share").reset_index().rename(columns={"Name_En": "Country"})
share.to_csv(RAW_DIR / "conch_share.csv", index=False)
