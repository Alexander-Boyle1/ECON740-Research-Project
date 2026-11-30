# =============================================================================
# TRADE AND FISH SUPPLY DATA (run after 05_extensions_data.py)
# =============================================================================
# Builds the outcome panels for the second stage of the project (imports, exports,
# fish consumption), for the same three country groups as 05 (carib, sids_tier1,
# sids_tier2).
#
#   CELL  WHAT IT DOES                                          WRITES (Final Data/)
#   1     FAO FishStat trade: imports and exports by product    trade_panel.csv
#         type and species group (tonnes product weight, USD)
#   2     FAOSTAT Food Balance Sheets: fish supply per person,  fish_supply_panel.csv
#         production, imports, exports (live-weight equivalent)
#
# Notes
# * Trade quantities are product weight (a tonne of salted cod or fillets is 2-4 t of
#   whole fish); the Food Balance Sheets convert everything to live weight.
# * Only food fish is counted in trade: ISSCFC 034 (fresh/frozen fish), 035 (dried,
#   salted, smoked), 036 (crustaceans, molluscs), 037 (prepared/preserved). Fishmeal
#   (081), oils (411) and non-food products are excluded.
# * Guadeloupe, Martinique and French Guiana are reported under France after 1995.
# * Food Balance Sheets: historic series (old method) to 2013, new method from 2010.
#   The panel uses the historic series to 2009 and the new one from 2010 (column
#   `fbs_method`); models should let each country's level differ by method.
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
FINAL_DIR = DATA_DIR / "Final Data"
NC_DIR = Path.home() / "Downloads"

groups = {
    "carib": pd.read_csv(FINAL_DIR / "fish_total_marine_1980_2023.csv").Country.tolist(),
    "sids_tier1": pd.read_csv(RAW_DIR / "coords_sids_tier1.csv").Country.unique().tolist(),
    "sids_tier2": pd.read_csv(RAW_DIR / "coords_sids_tier2.csv").Country.unique().tolist(),
}
RENAME = {"Réunion": "Reunion", "Wallis and Futuna Islands": "Wallis and Futuna"}


def download(url, path):
    path = Path(path)
    if not path.exists():
        print("downloading", url, flush=True)
        with requests.get(url, stream=True, timeout=900) as r:
            r.raise_for_status()
            with open(path, "wb") as f:
                for chunk in r.iter_content(1 << 20):
                    f.write(chunk)
    return path


def unzip(zip_path, folder):
    folder = Path(folder)
    if not folder.exists():
        zipfile.ZipFile(zip_path).extractall(folder)
    return folder


#%% CELL 1: FAO FishStat trade (imports and exports)
tr_dir = unzip(download("https://www.fao.org/fishery/static/Data/FI_Trade_2026.1.0.zip", NC_DIR / "FAO_FI_Trade_2026.1.0.zip"),
               NC_DIR / "FAO_FI_Trade_2026.1.0")
co = pd.read_csv(tr_dir / "CL_FI_COUNTRY_GROUPS.csv", dtype={"UN_Code": str}, usecols=["UN_Code", "Name_En"])
co["Country"] = co.Name_En.replace(RENAME)
cm = pd.read_csv(tr_dir / "CL_FI_COMMODITY_ISSCFC.csv", dtype=str, usecols=["Code", "ISSCAAP"])

# product types (by ISSCFC code prefix)
PRODUCT = {"fresh": ("034.1", "034.3"), "frozen": ("034.2", "034.4", "034.5"), "dried_salted": ("035",),
           "preserved": ("037.1",), "shellfish": ("036", "037.2")}
# species groups (by ISSCAAP code of the traded commodity)
SPECIES = {
    "nearshore": ["33", "34", "42", "43", "44", "47", "52", "53", "54", "55", "56", "58", "74", "75", "76", "77"],
    #           coastal & demersal fish, crabs, lobsters, other crustaceans, conch, oysters, mussels,
    #           scallops, clams, other molluscs, sea urchins and other invertebrates
    "tuna_pelagic": ["35", "36", "37"],   # herrings/sardines, tunas, other pelagic fish
    "shrimp": ["45"],
}
rows = []
for measure, fname in [("t", "TRADE_QUANTITY.csv"), ("usd1000", "TRADE_VALUE.csv")]:
    d = pd.read_csv(tr_dir / fname, dtype={"COUNTRY_REPORTER.UN_CODE": str, "COMMODITY.FAO_CODE": str})
    d = d[d["TRADE_FLOW.ALPHA_CODE"].isin(["I", "E"])]
    d = (d.merge(co[["UN_Code", "Country"]], left_on="COUNTRY_REPORTER.UN_CODE", right_on="UN_Code")
          .merge(cm, left_on="COMMODITY.FAO_CODE", right_on="Code", how="left"))
    code = d["COMMODITY.FAO_CODE"]
    d["product"] = None
    for k, pre in PRODUCT.items():
        d.loc[code.str.startswith(pre), "product"] = k
    d = d[d["product"].notna()]
    d["species"] = "other"
    for k, isscaap in SPECIES.items():
        d.loc[d.ISSCAAP.isin(isscaap), "species"] = k
    d["estimated"] = np.where(d.STATUS.isin(["A", "N", "X"]), 0.0, d.VALUE)   # E, I, ... = estimated / imputed
    for grp, countries in groups.items():
        x = d[d.Country.isin(countries)].rename(columns={"PERIOD": "year", "TRADE_FLOW.ALPHA_CODE": "flow"})
        for split in ["product", "species"]:
            a = x.groupby(["Country", "year", "flow", split]).agg(v=("VALUE", "sum"), est=("estimated", "sum")).reset_index()
            a = a.rename(columns={split: "cat"}).assign(measure=measure, grp=grp)
            rows.append(a)
        a = x.groupby(["Country", "year", "flow"]).agg(v=("VALUE", "sum"), est=("estimated", "sum")).reset_index()
        rows.append(a.assign(cat="food", measure=measure, grp=grp))
p = pd.concat(rows)
w = p.pivot_table(index=["grp", "Country", "year"], columns=["flow", "measure", "cat"], values="v", aggfunc="sum", fill_value=0)
w.columns = ["_".join(c) for c in w.columns]
w = w.reset_index()
for m in ["t", "usd1000"]:
    w[f"I_{m}_freshfrozen"] = w[f"I_{m}_fresh"] + w[f"I_{m}_frozen"]
    w[f"I_{m}_staples"] = w[f"I_{m}_dried_salted"] + w[f"I_{m}_preserved"]
est = p[(p.cat == "food") & (p.measure == "t")]
est = est.assign(share=est.est / est.v.where(est.v > 0)).pivot_table(index=["grp", "Country", "year"], columns="flow", values="share")
est.columns = [f"{c}_est_share" for c in est.columns]
w = w.merge(est.reset_index(), on=["grp", "Country", "year"], how="left")
w.to_csv(FINAL_DIR / "trade_panel.csv", index=False)
print("trade panel", w.shape)


#%% CELL 2: FAOSTAT Food Balance Sheets (fish and seafood)
FB = "https://bulks-faostat.fao.org/production/{}.zip"
new_dir = unzip(download(FB.format("FoodBalanceSheets_E_All_Data_(Normalized)"), NC_DIR / "FBS_new.zip"), NC_DIR / "FBS_new")
old_dir = unzip(download(FB.format("FoodBalanceSheetsHistoric_E_All_Data_(Normalized)"), NC_DIR / "FBS_historic.zip"), NC_DIR / "FBS_historic")
ITEMS = {2960: "aquatic", 2762: "demersal", 2763: "pelagic", 2764: "marine_other", 2765: "crustaceans",
         2766: "cephalopods", 2767: "molluscs", 2761: "freshwater"}
ELEMENTS = {645: "kgcap", 674: "protein_gcapd", 5511: "prod_kt", 5611: "imp_kt", 5911: "exp_kt", 5301: "supply_kt"}
parts = []
for method, folder, fname in [("historic", old_dir, "FoodBalanceSheetsHistoric_E_All_Data_(Normalized).csv"),
                              ("new", new_dir, "FoodBalanceSheets_E_All_Data_(Normalized).csv")]:
    d = pd.read_csv(folder / fname, encoding="latin-1", low_memory=False,
                    usecols=["Area Code (M49)", "Item Code", "Element Code", "Year", "Value"])
    d = d[d["Item Code"].isin(ITEMS) & d["Element Code"].isin(ELEMENTS)]
    d["m49"] = d["Area Code (M49)"].astype(str).str.strip("'").str.zfill(3)
    d = d.merge(co.rename(columns={"UN_Code": "m49"})[["m49", "Country"]], on="m49")
    d = d[(d.Year <= 2009) if method == "historic" else (d.Year >= 2010)]
    d["var"] = d["Item Code"].map(ITEMS) + "_" + d["Element Code"].map(ELEMENTS)
    parts.append(d.assign(fbs_method=method))
fb = pd.concat(parts)
fb = fb.pivot_table(index=["Country", "Year", "fbs_method"], columns="var", values="Value").reset_index().rename(columns={"Year": "year"})
marine = ["demersal", "pelagic", "marine_other", "crustaceans", "cephalopods", "molluscs"]
fb["marine_kgcap"] = fb[[f"{m}_kgcap" for m in marine if f"{m}_kgcap" in fb]].sum(axis=1, min_count=1)
fb["grp"] = None
for grp, countries in groups.items():
    fb.loc[fb.Country.isin(countries), "grp"] = grp
fb = fb[fb.grp.notna()]
fb.to_csv(FINAL_DIR / "fish_supply_panel.csv", index=False)
print("fish supply panel", fb.shape, fb.groupby("grp").Country.nunique().to_dict())


#%% CELL 3: FAOSTAT Food Balance Sheets, total diet (food security beyond fish)
# kcal per person per day, protein g per person per day, kg per person per year for the
# grand total, animal and vegetal products, meat, fish (aquatic animals), milk and eggs.
DIET_ITEMS = {2901: "total", 2941: "animal", 2903: "vegetal", 2943: "meat", 2960: "fish", 2948: "milk", 2949: "eggs"}
DIET_ELEMENTS = {664: "kcal", 674: "protein", 645: "kgcap"}
parts = []
for method, folder, fname in [("historic", old_dir, "FoodBalanceSheetsHistoric_E_All_Data_(Normalized).csv"),
                              ("new", new_dir, "FoodBalanceSheets_E_All_Data_(Normalized).csv")]:
    d = pd.read_csv(folder / fname, encoding="latin-1", low_memory=False,
                    usecols=["Area Code (M49)", "Item Code", "Element Code", "Year", "Value"])
    d = d[d["Item Code"].isin(DIET_ITEMS) & d["Element Code"].isin(DIET_ELEMENTS)]
    d["m49"] = d["Area Code (M49)"].astype(str).str.strip("'").str.zfill(3)
    d = d.merge(co.rename(columns={"UN_Code": "m49"})[["m49", "Country"]], on="m49")
    d = d[(d.Year <= 2009) if method == "historic" else (d.Year >= 2010)]
    d["var"] = d["Item Code"].map(DIET_ITEMS) + "_" + d["Element Code"].map(DIET_ELEMENTS)
    parts.append(d.assign(fbs_method=method))
diet = (pd.concat(parts).pivot_table(index=["Country", "Year", "fbs_method"], columns="var", values="Value")
          .reset_index().rename(columns={"Year": "year"}))
diet["fish_share_animal_protein"] = diet.fish_protein / diet.animal_protein
diet.to_csv(FINAL_DIR / "food_total_panel.csv", index=False)
print("food total panel", diet.shape)


#%% CELL 4: FAOSTAT consumer prices (food and general CPI, monthly, 2000+)
# Annual means of the monthly food and general CPI (2015 = 100); the relative food price
# (food / general) shows whether food gets dearer compared with everything else.
cpi_dir = unzip(download(FB.format("ConsumerPriceIndices_E_All_Data_(Normalized)"), NC_DIR / "FAOSTAT_CPI.zip"), NC_DIR / "FAOSTAT_CPI")
c = pd.read_csv(cpi_dir / "ConsumerPriceIndices_E_All_Data_(Normalized).csv", encoding="latin-1", low_memory=False,
                usecols=["Area Code (M49)", "Item Code", "Year", "Value"])
c = c[c["Item Code"].isin([23013, 23012])]
c["m49"] = c["Area Code (M49)"].astype(str).str.strip("'").str.zfill(3)
c = c.merge(co.rename(columns={"UN_Code": "m49"})[["m49", "Country"]], on="m49")
c["var"] = c["Item Code"].map({23013: "cpi_food", 23012: "cpi_general"})
cpi = c.groupby(["Country", "Year", "var"]).Value.agg(["mean", "count"]).reset_index()
cpi = cpi[cpi["count"] >= 6].pivot_table(index=["Country", "Year"], columns="var", values="mean").reset_index().rename(columns={"Year": "year"})
cpi["food_rel_price"] = cpi.cpi_food / cpi.cpi_general
cpi.to_csv(FINAL_DIR / "food_prices_panel.csv", index=False)
print("food prices panel", cpi.shape)
