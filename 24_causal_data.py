# =============================================================================
# DATA FOR THE CAUSAL DESIGNS (run after 05 and 17)
# =============================================================================
#   CELL 1  catch by country x fish family x year, reef vs non-reef families   Final Data/family_catch_global.csv
#   CELL 2  El Nino index (Nino 3.4, NOAA PSL), annual calendar and Dec-Feb    Raw Data/nino34_annual.csv
# Families from the FAO ASFIS species list (2026.1). Reef-associated finfish families vs.
# comparison families (offshore pelagic, small pelagic, soft-bottom coastal); ambiguous
# families (jacks, barracudas, filefish, lizardfish) and unidentified fish are excluded.
# =============================================================================

#%% CELL 0: setup
import io, zipfile
from pathlib import Path
import numpy as np
import pandas as pd
import requests

DATA_DIR = Path(r"G:\My Drive\ECON740 Research Project")   # change only this line on a new computer
RAW_DIR = DATA_DIR / "Raw Data"
FINAL_DIR = DATA_DIR / "Final Data"
NC_DIR = Path.home() / "Downloads"

REEF = ["LUTJANIDAE", "EPINEPHELIDAE", "SERRANIDAE", "HAEMULIDAE", "LETHRINIDAE", "SIGANIDAE", "SCARIDAE", "ACANTHURIDAE",
        "LABRIDAE", "MULLIDAE", "BALISTIDAE", "HOLOCENTRIDAE", "KYPHOSIDAE", "CAESIONIDAE", "PRIACANTHIDAE", "POMACENTRIDAE",
        "CHAETODONTIDAE", "POMACANTHIDAE", "MURAENIDAE"]
OFFSHORE_PELAGIC = ["SCOMBRIDAE", "EXOCOETIDAE", "CORYPHAENIDAE", "ISTIOPHORIDAE", "XIPHIIDAE", "SCOMBERESOCIDAE"]
SMALL_PELAGIC = ["ENGRAULIDAE", "CLUPEIDAE", "DOROSOMATIDAE", "ALOSIDAE", "DUSSUMIERIIDAE", "PRISTIGASTERIDAE", "CHIROCENTRIDAE"]
SOFT_BOTTOM = ["SCIAENIDAE", "ARIIDAE", "POLYNEMIDAE", "CYNOGLOSSIDAE", "STROMATEIDAE", "LEIOGNATHIDAE", "NEMIPTERIDAE",
               "MUGILIDAE", "TRICHIURIDAE"]


#%% CELL 1: family-level catch for the tropical sample
asfis = zipfile.ZipFile(io.BytesIO(requests.get("https://www.fao.org/fishery/static/ASFIS/ASFIS_sp.zip", timeout=300).content))
name = [n for n in asfis.namelist() if n.endswith(".csv")][0]
fam = pd.read_csv(asfis.open(name), encoding="latin-1")[["Alpha3_Code", "Family"]]
cap = NC_DIR / "FAO_Capture_2026.1.0"                     # unpacked by 05_extensions_data.py
q = pd.read_csv(cap / "Capture_Quantity.csv", dtype={"COUNTRY.UN_CODE": str, "AREA.CODE": str})
q = q[(q.MEASURE == "Q_tlw") & q.PERIOD.between(1980, 2023)]
ar = pd.read_csv(cap / "CL_FI_WATERAREA_GROUPS.csv", dtype={"Code": str}, usecols=["Code", "InlandMarine_Group_En"])
co = pd.read_csv(cap / "CL_FI_COUNTRY_GROUPS.csv", dtype={"UN_Code": str}, usecols=["UN_Code", "Name_En"])
q = (q.merge(ar, left_on="AREA.CODE", right_on="Code").merge(co, left_on="COUNTRY.UN_CODE", right_on="UN_Code")
      .merge(fam, left_on="SPECIES.ALPHA_3_CODE", right_on="Alpha3_Code", how="left"))
q["Country"] = q.Name_En.replace({"Réunion": "Reunion", "Wallis and Futuna Islands": "Wallis and Futuna"})
trop = set(pd.read_csv(RAW_DIR / "coords_tropical_nearcoast.csv").Country)
q = q[q.Country.isin(trop) & (q.InlandMarine_Group_En == "Marine areas") & q.Family.isin(REEF + OFFSHORE_PELAGIC + SMALL_PELAGIC + SOFT_BOTTOM)]
f = q.groupby(["Country", "Family", "PERIOD"], as_index=False).VALUE.sum().rename(columns={"PERIOD": "year", "VALUE": "catch"})
f["reef"] = f.Family.isin(REEF).astype(int)
f["group"] = np.select([f.Family.isin(REEF), f.Family.isin(OFFSHORE_PELAGIC), f.Family.isin(SMALL_PELAGIC)],
                       ["reef", "offshore_pelagic", "small_pelagic"], "soft_bottom_coastal")
f.to_csv(FINAL_DIR / "family_catch_global.csv", index=False)


#%% CELL 2: El Nino index
txt = requests.get("https://psl.noaa.gov/data/correlation/nina34.anom.data", timeout=120).text.splitlines()
rows = [[int(p[0])] + [float(x) for x in p[1:]] for p in (l.split() for l in txt[1:]) if len(p) == 13 and p[0].isdigit()]
n = pd.DataFrame(rows, columns=["year"] + list(range(1, 13))).replace(-99.99, np.nan)
n["nino_cal"] = n[list(range(1, 13))].mean(axis=1)
n["nino_djf"] = (n[12].shift(1) + n[1] + n[2]) / 3          # Dec(y-1) to Feb(y)
n[["year", "nino_cal", "nino_djf"]].to_csv(RAW_DIR / "nino34_annual.csv", index=False)


#%% CELL 3: Indian Ocean Dipole index (DMI, HadISST, NOAA PSL), annual calendar and Sep-Nov
txt = requests.get("https://psl.noaa.gov/gcos_wgsp/Timeseries/Data/dmi.had.long.data", timeout=120).text.splitlines()
rows = [[int(p[0])] + [float(x) for x in p[1:]] for p in (l.split() for l in txt[1:]) if len(p) == 13 and p[0].isdigit()]
d = pd.DataFrame(rows, columns=["year"] + list(range(1, 13))).replace(-9999.0, np.nan)
d = d.mask(d < -90)
d["dmi_cal"] = d[list(range(1, 13))].mean(axis=1)
d["dmi_son"] = d[[9, 10, 11]].mean(axis=1)
d[["year", "dmi_cal", "dmi_son"]].to_csv(RAW_DIR / "dmi_annual.csv", index=False)
