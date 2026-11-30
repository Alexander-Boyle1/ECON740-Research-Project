# =============================================================================
# MARINE PROTECTED AREAS AND GOVERNANCE (run after 05_extensions_data.py)
# =============================================================================
# Country-year measures of marine protection from the World Database on Protected
# Areas (WDPA, Protected Planet, Nov 2026 release, attribute table) and World Bank
# government effectiveness (WGI), for 13_mpa_models.Rmd.
#
# WRITES (Raw Data/): mpa_country_year.csv, gov_eff.csv
#
# MPA definition: REALM Coastal or Marine; STATUS Designated / Established / Inscribed /
# Adopted; STATUS_YR > 0; international designations (Ramsar, UNESCO, ...) excluded
# because they mostly overlap national sites. Each site counted once per country.
#   n_mpa        number of MPAs established by that year
#   n_notake     number that are fully or partly no-take
#   plan_share   share of MPAs with a reported management plan
#   mpa_share    MPA marine area / EEZ area (capped at 1). EEZ area approximated from the
#                project's 0.5-degree EEZ grid points. Dominated by large offshore reserves,
#                so it says little about reef protection.
# Caveats: no-take AREA is mostly unreported in WDPA (counts are better); overlapping
# national sites can double-count area; "management plan" says nothing about enforcement.
# =============================================================================

#pip install pandas numpy requests

#%% CELL 0: setup
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd
import requests

DATA_DIR = Path(r"G:\My Drive\ECON740 Research Project")   # change only this line on a new computer
RAW_DIR = DATA_DIR / "Raw Data"
NC_DIR = Path.home() / "Downloads"
WDPA_RELEASE = "Nov2026"      # Protected Planet monthly release; update if this one is no longer online

fao_dir = NC_DIR / "FAO_FI_Trade_2026.1.0"          # country codes, unpacked by 10_trade_data.py
co = pd.read_csv(fao_dir / "CL_FI_COUNTRY_GROUPS.csv", usecols=["ISO3_Code", "Name_En"])
co["Country"] = co.Name_En.replace({"Réunion": "Reunion", "Wallis and Futuna Islands": "Wallis and Futuna"})


#%% CELL 1: WDPA attribute table -> MPA measures by country and year
zip_path = NC_DIR / f"WDPA_{WDPA_RELEASE}_Public_csv.zip"
if not zip_path.exists():
    url = f"https://d1gam3xoknrgr2.cloudfront.net/current/WDPA_{WDPA_RELEASE}_Public_csv.zip"
    zip_path.write_bytes(requests.get(url, timeout=900).content)
wdpa_dir = NC_DIR / f"WDPA_{WDPA_RELEASE}_csv"
if not wdpa_dir.exists():
    zipfile.ZipFile(zip_path).extractall(wdpa_dir)
d = pd.read_csv(wdpa_dir / f"WDPA_{WDPA_RELEASE}_Public_csv.csv", low_memory=False)
d = d[d.REALM.isin(["Coastal", "Marine"]) & d.STATUS.isin(["Designated", "Established", "Inscribed", "Adopted"])
      & (d.STATUS_YR > 0) & (d.DESIG_TYPE != "International")]
d["has_plan"] = ~d.MANG_PLAN.astype(str).str.strip().str.lower().isin(["not reported", "none", "nan", ""])
d["notake"] = d.NO_TAKE.isin(["All", "Part"])
d["iso3"] = d.ISO3.astype(str).str.split(";")
d = d.explode("iso3").merge(co[["ISO3_Code", "Country"]], left_on="iso3", right_on="ISO3_Code")
d = d.groupby(["Country", "SITE_ID"], as_index=False).agg(
    STATUS_YR=("STATUS_YR", "min"), GIS_M_AREA=("GIS_M_AREA", "max"), NO_TK_AREA=("NO_TK_AREA", "max"),
    has_plan=("has_plan", "max"), notake=("notake", "max"))

pts = pd.concat([pd.read_csv(RAW_DIR / "swh_coordinates.csv").assign(grp="carib"),
                 pd.read_csv(RAW_DIR / "coords_sids_tier1.csv").assign(grp="sids_tier1"),
                 pd.read_csv(RAW_DIR / "coords_sids_tier2.csv").assign(grp="sids_tier2")])
pts["a"] = (0.5 * 111.32) ** 2 * np.cos(np.radians(pts.latitude))
eez = pts.groupby(["grp", "Country"]).a.sum().rename("eez_km2").reset_index()

rows = []
for y in range(1980, 2024):
    x = d[d.STATUS_YR <= y]
    rows.append(x.groupby("Country").agg(mpa_km2=("GIS_M_AREA", "sum"), notake_km2=("NO_TK_AREA", "sum"),
                                         n_mpa=("SITE_ID", "nunique"), n_plan=("has_plan", "sum"),
                                         n_notake=("notake", "sum")).reset_index().assign(year=y))
m = pd.concat(rows)
full = (eez.merge(pd.DataFrame({"year": range(1980, 2024)}), how="cross")
           .merge(m, on=["Country", "year"], how="left")
           .fillna({"mpa_km2": 0, "notake_km2": 0, "n_mpa": 0, "n_plan": 0, "n_notake": 0}))
full["mpa_share"] = np.minimum(1, full.mpa_km2 / full.eez_km2)
full["notake_share"] = np.minimum(1, full.notake_km2 / full.eez_km2)
full["plan_share"] = np.where(full.n_mpa > 0, full.n_plan / full.n_mpa, 0)
full.to_csv(RAW_DIR / "mpa_country_year.csv", index=False)


#%% CELL 2: World Bank government effectiveness (WGI estimate, about -2.5 to 2.5)
j = requests.get("https://api.worldbank.org/v2/country/all/indicator/GOV_WGI_GE.EST",
                 params={"source": 3, "format": "json", "per_page": 20000, "date": "1996:2023"}, timeout=300).json()
ge = pd.DataFrame([(r["countryiso3code"], int(r["date"]), r["value"]) for r in j[1]], columns=["iso3", "year", "gov_eff"])
ge = ge.merge(co[["ISO3_Code", "Country"]], left_on="iso3", right_on="ISO3_Code")[["Country", "year", "gov_eff"]]
ge.to_csv(RAW_DIR / "gov_eff.csv", index=False)
