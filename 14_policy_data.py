# =============================================================================
# POLICY / RESILIENCE DATA (run after 05_extensions_data.py and 10_trade_data.py)
# =============================================================================
# Inputs for 15_policy_models.Rmd:
#   CELL 1  catch portfolio 2000-2009 by country (FAO FishStat capture)   Raw Data/diversification_2000_2009.csv
#   CELL 2  marine fishers by country-year (FAO FishStat employment)       Raw Data/fishers_panel.csv
#   CELL 3  parrotfish bans / regulations (hand-coded, in this repo)       Raw Data/parrotfish_policy.csv
#
# Parrotfish table: FAO Fisheries and Aquaculture Circular No. 1240 (Harms-Tuohy 2021,
# "Parrotfishes in the Caribbean: a regional review with recommendations for management"),
# Table A2, coded for the project's Caribbean countries. See data/parrotfish_policy.csv.
# =============================================================================

#%% CELL 0: setup
import shutil, zipfile
from pathlib import Path

import numpy as np
import pandas as pd
import requests

DATA_DIR = Path(r"G:\My Drive\ECON740 Research Project")   # change only this line on a new computer
RAW_DIR = DATA_DIR / "Raw Data"
NC_DIR = Path.home() / "Downloads"
REPO_DIR = Path(__file__).resolve().parent if "__file__" in globals() else Path.cwd()
RENAME = {"Réunion": "Reunion", "Wallis and Futuna Islands": "Wallis and Futuna"}


#%% CELL 1: catch portfolio, 2000-2009 (before the big heatwaves)
#   near_share      nearshore groups / total marine (same groups as the catch files)
#   unident_share   "marine fishes not identified" / total (mostly reef fish in the Caribbean)
#   offshore_share  tunas + herrings/sardines + misc. pelagic fishes / total
#   misc_pelagic_share  "miscellaneous pelagic fishes" (dolphinfish, flyingfish: FAD-type fisheries)
#   diversity       1 - Herfindahl index across ISSCAAP groups
cap = NC_DIR / "FAO_Capture_2026.1.0"                     # unpacked by 05_extensions_data.py
q = pd.read_csv(cap / "Capture_Quantity.csv", dtype={"COUNTRY.UN_CODE": str, "AREA.CODE": str})
q = q[(q.MEASURE == "Q_tlw") & q.PERIOD.between(2000, 2009)]
sp = pd.read_csv(cap / "CL_FI_SPECIES_GROUPS.csv", usecols=["3A_Code", "ISSCAAP_Group_En"])
ar = pd.read_csv(cap / "CL_FI_WATERAREA_GROUPS.csv", dtype={"Code": str}, usecols=["Code", "InlandMarine_Group_En"])
co = pd.read_csv(cap / "CL_FI_COUNTRY_GROUPS.csv", dtype={"UN_Code": str}, usecols=["UN_Code", "Name_En"])
q = (q.merge(sp, left_on="SPECIES.ALPHA_3_CODE", right_on="3A_Code").merge(ar, left_on="AREA.CODE", right_on="Code")
      .merge(co, left_on="COUNTRY.UN_CODE", right_on="UN_Code"))
q = q[q.InlandMarine_Group_En == "Marine areas"]
near = ["Abalones, winkles, conchs", "Lobsters, spiny-rock lobsters", "Crabs, sea-spiders", "Miscellaneous coastal fishes",
        "Miscellaneous demersal fishes", "Clams, cockles, arkshells", "Oysters", "Sea-urchins and other echinoderms",
        "Miscellaneous marine crustaceans", "Miscellaneous marine molluscs"]
off = ["Miscellaneous pelagic fishes", "Herrings, sardines, anchovies", "Tunas, bonitos, billfishes"]
other = ["Marine fishes not identified", "Sharks, rays, chimaeras", "Shrimps, prawns", "Squids, cuttlefishes, octopuses",
         "Flounders, halibuts, soles", "Cods, hakes, haddocks"]
q = q[q.ISSCAAP_Group_En.isin(near + off + other)]
q["Country"] = q.Name_En.replace(RENAME)
g = q.groupby(["Country", "ISSCAAP_Group_En"]).VALUE.sum().unstack(fill_value=0)
tot = g.sum(axis=1)
div = pd.DataFrame({
    "total_t_yr": tot / 10,
    "near_share": g[[c for c in near if c in g]].sum(axis=1) / tot,
    "unident_share": g.get("Marine fishes not identified", 0) / tot,
    "offshore_share": g[[c for c in off if c in g]].sum(axis=1) / tot,
    "misc_pelagic_share": g.get("Miscellaneous pelagic fishes", 0) / tot,
    "diversity": 1 - (g.div(tot, axis=0) ** 2).sum(axis=1),
}).reset_index()
div.to_csv(RAW_DIR / "diversification_2000_2009.csv", index=False)


#%% CELL 2: marine fishers by country and year (FAO FishStat employment, 1995+)
# Marine fishers = "Marine fishing" if reported, else coastal + deep-sea, else "unspecified".
# official_share = share of the number reported as an official value (status A).
emp_zip = NC_DIR / "FAO_FI_Employment_2026.1.0.zip"
if not emp_zip.exists():
    emp_zip.write_bytes(requests.get("https://www.fao.org/fishery/static/Data/FI_Employment_2026.1.0.zip", timeout=600).content)
emp_dir = NC_DIR / "FAO_FI_Employment_2026.1.0"
if not emp_dir.exists():
    zipfile.ZipFile(emp_zip).extractall(emp_dir)
e = pd.read_csv(emp_dir / "EMPLOY_NUMBER.csv", dtype={"COUNTRY.UN_CODE": str})
ec = pd.read_csv(emp_dir / "CL_FI_COUNTRY_GROUPS.csv", dtype={"UN_Code": str}, usecols=["UN_Code", "Name_En"])
ec["Country"] = ec.Name_En.replace(RENAME)
e = e.merge(ec[["UN_Code", "Country"]], left_on="COUNTRY.UN_CODE", right_on="UN_Code")
e = e[e["WORKAREA.CODE"].isin(["C", "D", "M", "U"])]
p = e.pivot_table(index=["Country", "PERIOD"], columns="WORKAREA.CODE", values="VALUE", aggfunc="sum", fill_value=0)
for c in "CDMU":
    if c not in p:
        p[c] = 0
p["marine"] = np.where(p.M > 0, p.M, np.where(p.C + p.D > 0, p.C + p.D, p.U))
offi = (e.assign(a=(e.STATUS == "A") * e.VALUE).groupby(["Country", "PERIOD"])
         .apply(lambda x: x.a.sum() / max(x.VALUE.sum(), 1e-9)).rename("official_share"))
p = p.join(offi).reset_index().rename(columns={"PERIOD": "year"})[["Country", "year", "marine", "official_share"]]
p.to_csv(RAW_DIR / "fishers_panel.csv", index=False)


#%% CELL 3: parrotfish bans and regulations (hand-coded table kept in the repo)
shutil.copy(REPO_DIR / "data" / "parrotfish_policy.csv", RAW_DIR / "parrotfish_policy.csv")
