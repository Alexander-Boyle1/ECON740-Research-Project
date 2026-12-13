# =============================================================================
# EXTRA DATA FOR THE PAPER'S ROBUSTNESS CHECKS (run after 05 and 17)
# =============================================================================
#   CELL 1  freshwater (inland) catch per country-year: a placebo, since sea heat should not change it
#           Final Data/fish_inland_global_1980_2023.csv
#   CELL 2  the same marine catch outcomes built only from values FAO marks as official (status "A"),
#           and the share of each country-year's catch that FAO estimated or imputed
#           Final Data/fish_<outcome>_official_global_1980_2023.csv, Final Data/fao_imputed_share_global.csv
# Same FAO FishStat capture release (2026.1.0) and species-group split as 05_extensions_data.py cell 1.
# =============================================================================

#%% CELL 0: setup
import zipfile
from pathlib import Path
import pandas as pd

DATA_DIR = Path(r"G:\My Drive\ECON740 Research Project")   # change only this line on a new computer
RAW_DIR = DATA_DIR / "Raw Data"
FINAL_DIR = DATA_DIR / "Final Data"
NC_DIR = Path.home() / "Downloads"
fao_dir = NC_DIR / "FAO_Capture_2026.1.0"                     # unzipped by 05_extensions_data.py cell 1
if not fao_dir.exists():
    zipfile.ZipFile(NC_DIR / "FAO_Capture_2026.1.0.zip").extractall(fao_dir)
GLOBAL = sorted(pd.read_csv(RAW_DIR / "coords_tropical_nearcoast.csv").Country.unique())

near = ["Abalones, winkles, conchs", "Lobsters, spiny-rock lobsters", "Crabs, sea-spiders",
        "Miscellaneous coastal fishes", "Miscellaneous demersal fishes", "Clams, cockles, arkshells",
        "Oysters", "Sea-urchins and other echinoderms", "Miscellaneous marine crustaceans",
        "Miscellaneous marine molluscs"]
off = ["Miscellaneous pelagic fishes", "Herrings, sardines, anchovies", "Tunas, bonitos, billfishes"]
other_marine = ["Marine fishes not identified", "Sharks, rays, chimaeras", "Shrimps, prawns",
                "Squids, cuttlefishes, octopuses", "Flounders, halibuts, soles", "Cods, hakes, haddocks"]
finfish = ["Miscellaneous coastal fishes", "Miscellaneous demersal fishes"]

q = pd.read_csv(fao_dir / "Capture_Quantity.csv", dtype={"COUNTRY.UN_CODE": str, "AREA.CODE": str})
q = q[q.MEASURE == "Q_tlw"]
sp = pd.read_csv(fao_dir / "CL_FI_SPECIES_GROUPS.csv", usecols=["3A_Code", "ISSCAAP_Group_En"])
ar = pd.read_csv(fao_dir / "CL_FI_WATERAREA_GROUPS.csv", dtype={"Code": str}, usecols=["Code", "InlandMarine_Group_En"])
co = pd.read_csv(fao_dir / "CL_FI_COUNTRY_GROUPS.csv", dtype={"UN_Code": str}, usecols=["UN_Code", "Name_En"])
q = (q.merge(sp, left_on="SPECIES.ALPHA_3_CODE", right_on="3A_Code")
      .merge(ar, left_on="AREA.CODE", right_on="Code")
      .merge(co, left_on="COUNTRY.UN_CODE", right_on="UN_Code"))
q["Country"] = q.Name_En.replace({"Réunion": "Reunion", "Wallis and Futuna Islands": "Wallis and Futuna"})
q = q[q.PERIOD.between(1980, 2023) & q.Country.isin(GLOBAL)]
g = q.ISSCAAP_Group_En
marine = q.InlandMarine_Group_En == "Marine areas"
inland_coastal = (~marine) & (g == "Miscellaneous coastal fishes")
outcomes = {
    "nearshore": (marine & g.isin(near)) | inland_coastal,
    "total_ex_tuna": (marine & g.isin(near + off + other_marine) & (g != "Tunas, bonitos, billfishes")) | inland_coastal,
    "nearshore_finfish": (marine & g.isin(finfish)) | inland_coastal,
}


def wide(rows, name):
    w = (rows.groupby(["Country", "PERIOD"]).VALUE.sum().unstack("PERIOD")
         .reindex(index=GLOBAL, columns=range(1980, 2024)).fillna(0))
    w.insert(0, "Unit", "Tonnes - live weight"); w.columns = [str(c) for c in w.columns]; w.index.name = "Country"
    w.reset_index().to_csv(FINAL_DIR / f"fish_{name}_global_1980_2023.csv", index=False)


#%% CELL 1: freshwater catch (inland waters, excluding the coastal fishes that FAO files under inland areas)
wide(q[(~marine) & (g != "Miscellaneous coastal fishes")], "inland")


#%% CELL 2: official values only, and the imputed share
for o, keep in outcomes.items():
    wide(q[keep & (q.STATUS == "A")], f"{o}_official")
k = q[outcomes["total_ex_tuna"]]
share = (k.assign(imp=k.VALUE.where(k.STATUS.isin(["E", "I"]), 0)).groupby(["Country", "PERIOD"])[["imp", "VALUE"]].sum()
         .assign(imputed_share=lambda d: (d.imp / d.VALUE).where(d.VALUE > 0)).reset_index()
         .rename(columns={"PERIOD": "year"})[["Country", "year", "imputed_share"]])
share.to_csv(FINAL_DIR / "fao_imputed_share_global.csv", index=False)
print("inland, official-only and imputed-share files written; mean imputed share",
      round(share.imputed_share.mean(), 3), "| country-years with any imputation", round((share.imputed_share > 0).mean(), 3))
