# Fish catch, trade, food supply, food prices, fishers and country controls

#%% Setup
import numpy as np
import pandas as pd
import requests

from functions import FINAL_DIR, NC_DIR, RAW_DIR, download, fao_countries, unzip

SAMPLE = sorted(pd.read_csv(RAW_DIR / "coords_tropical_nearcoast.csv").Country.unique())
co = fao_countries()


def save_wide(rows, name):
    w = (rows.groupby(["Country", "PERIOD"]).VALUE.sum().unstack("PERIOD")
         .reindex(index=SAMPLE, columns=range(1980, 2024)).fillna(0))
    w.insert(0, "Unit", "Tonnes - live weight")
    w.columns = [str(c) for c in w.columns]
    w.index.name = "Country"
    w.reset_index().to_csv(FINAL_DIR / f"fish_{name}_global_1980_2023.csv", index=False)


#%% Catch by species group (FAO capture production)
fao_dir = unzip(download("https://www.fao.org/fishery/static/Data/Capture_2026.1.0.zip", NC_DIR / "FAO_Capture_2026.1.0.zip"),
                NC_DIR / "FAO_Capture_2026.1.0")
q = pd.read_csv(fao_dir / "Capture_Quantity.csv", dtype={"COUNTRY.UN_CODE": str, "AREA.CODE": str})
q = q[q.MEASURE == "Q_tlw"]
sp = pd.read_csv(fao_dir / "CL_FI_SPECIES_GROUPS.csv", usecols=["3A_Code", "ISSCAAP_Group_En"])
ar = pd.read_csv(fao_dir / "CL_FI_WATERAREA_GROUPS.csv", dtype={"Code": str}, usecols=["Code", "InlandMarine_Group_En"])
q = (q.merge(sp, left_on="SPECIES.ALPHA_3_CODE", right_on="3A_Code")
      .merge(ar, left_on="AREA.CODE", right_on="Code")
      .merge(co[["UN_Code", "Country"]], left_on="COUNTRY.UN_CODE", right_on="UN_Code"))
q = q[q.PERIOD.between(1980, 2023) & q.Country.isin(SAMPLE)]

coastal_fish = ["Miscellaneous coastal fishes", "Miscellaneous demersal fishes"]
coastal_shellfish = ["Abalones, winkles, conchs", "Lobsters, spiny-rock lobsters", "Crabs, sea-spiders", "Clams, cockles, arkshells",
                     "Oysters", "Sea-urchins and other echinoderms", "Miscellaneous marine crustaceans", "Miscellaneous marine molluscs"]
open_water = ["Miscellaneous pelagic fishes", "Herrings, sardines, anchovies", "Marine fishes not identified", "Sharks, rays, chimaeras",
              "Shrimps, prawns", "Squids, cuttlefishes, octopuses", "Flounders, halibuts, soles", "Cods, hakes, haddocks"]
tuna = ["Tunas, bonitos, billfishes"]
g = q.ISSCAAP_Group_En
marine = q.InlandMarine_Group_En == "Marine areas"
coastal_inland = ~marine & (g == "Miscellaneous coastal fishes")       # coastal fish that FAO files under inland areas
outcomes = {
    "nearshore": (marine & g.isin(coastal_fish + coastal_shellfish)) | coastal_inland,
    "nearshore_finfish": (marine & g.isin(coastal_fish)) | coastal_inland,
    "nearshore_shellfish": marine & g.isin(coastal_shellfish),
    "total_ex_tuna": (marine & g.isin(coastal_fish + coastal_shellfish + open_water)) | coastal_inland,
    "total_marine": (marine & g.isin(coastal_fish + coastal_shellfish + open_water + tuna)) | coastal_inland,
}
for o, keep in outcomes.items():
    save_wide(q[keep], o)
for o in ["nearshore", "nearshore_finfish", "total_ex_tuna"]:
    save_wide(q[outcomes[o] & (q.STATUS == "A")], f"{o}_official")       # official values only
save_wide(q[~marine & ~coastal_inland], "inland")                         # freshwater catch

k = q[outcomes["total_ex_tuna"]]
imp = (k.assign(imp=k.VALUE.where(k.STATUS.isin(["E", "I"]), 0)).groupby(["Country", "PERIOD"])[["imp", "VALUE"]].sum()
       .assign(imputed_share=lambda d: (d.imp / d.VALUE).where(d.VALUE > 0)).reset_index()
       .rename(columns={"PERIOD": "year"})[["Country", "year", "imputed_share"]])
imp.to_csv(FINAL_DIR / "fao_imputed_share_global.csv", index=False)


#%% Fish trade (FAO FishStat): export and import volume and value
tr_dir = NC_DIR / "FAO_FI_Trade_2026.1.0"
food = ("034.1", "034.2", "034.3", "034.4", "034.5", "035", "036", "037.1", "037.2")   # fish and shellfish: fresh, frozen, dried, salted, preserved
rows = []
for measure, fname in [("t", "TRADE_QUANTITY.csv"), ("usd1000", "TRADE_VALUE.csv")]:
    d = pd.read_csv(tr_dir / fname, dtype={"COUNTRY_REPORTER.UN_CODE": str, "COMMODITY.FAO_CODE": str})
    d = d[d["TRADE_FLOW.ALPHA_CODE"].isin(["I", "E"]) & d["COMMODITY.FAO_CODE"].str.startswith(food)]
    d = d.merge(co[["UN_Code", "Country"]], left_on="COUNTRY_REPORTER.UN_CODE", right_on="UN_Code")
    d = d[d.Country.isin(SAMPLE)]
    a = d.groupby(["Country", "PERIOD", "TRADE_FLOW.ALPHA_CODE"]).VALUE.sum().reset_index()
    rows.append(a.assign(var=a["TRADE_FLOW.ALPHA_CODE"] + f"_{measure}_food"))
trade = pd.concat(rows).pivot_table(index=["Country", "PERIOD"], columns="var", values="VALUE", fill_value=0)
trade.reset_index().rename(columns={"PERIOD": "year"}).to_csv(FINAL_DIR / "trade_panel_global.csv", index=False)


#%% Food balance sheets: fish production, trade and supply per person; protein and calories
FB = "https://bulks-faostat.fao.org/production/{}.zip"
FILES = [("historic", "FoodBalanceSheetsHistoric_E_All_Data_(Normalized)"), ("new", "FoodBalanceSheets_E_All_Data_(Normalized)")]


def food_balance(items, elements):
    parts = []
    for method, name in FILES:
        folder = unzip(download(FB.format(name), NC_DIR / f"{name}.zip"), NC_DIR / name)
        d = pd.read_csv(folder / f"{name}.csv", encoding="latin-1", low_memory=False,
                        usecols=["Area Code (M49)", "Item Code", "Element Code", "Year", "Value"])
        d = d[d["Item Code"].isin(items) & d["Element Code"].isin(elements)]
        d = d[(d.Year <= 2009) if method == "historic" else (d.Year >= 2010)]      # FAO changed method in 2010
        d["m49"] = d["Area Code (M49)"].astype(str).str.strip("'").str.zfill(3)
        d = d.merge(co.rename(columns={"UN_Code": "m49"})[["m49", "Country"]], on="m49")
        d["var"] = d["Item Code"].map(items) + "_" + d["Element Code"].map(elements)
        parts.append(d.assign(fbs_method=method))
    return (pd.concat(parts).pivot_table(index=["Country", "Year", "fbs_method"], columns="var", values="Value")
            .reset_index().rename(columns={"Year": "year"}))


fb = food_balance({2960: "aquatic"}, {645: "kgcap", 5511: "prod_kt", 5611: "imp_kt", 5911: "exp_kt"})
fb[fb.Country.isin(SAMPLE)].to_csv(FINAL_DIR / "fish_supply_panel_global.csv", index=False)
food_balance({2901: "total", 2960: "fish"}, {664: "kcal", 674: "protein"}).to_csv(FINAL_DIR / "food_total_panel.csv", index=False)


#%% Food prices relative to all prices (FAOSTAT consumer price indices)
name = "ConsumerPriceIndices_E_All_Data_(Normalized)"
folder = unzip(download(FB.format(name), NC_DIR / f"{name}.zip"), NC_DIR / name)
c = pd.read_csv(folder / f"{name}.csv", encoding="latin-1", low_memory=False, usecols=["Area Code (M49)", "Item Code", "Year", "Value"])
c = c[c["Item Code"].isin([23013, 23012])]
c["m49"] = c["Area Code (M49)"].astype(str).str.strip("'").str.zfill(3)
c = c.merge(co.rename(columns={"UN_Code": "m49"})[["m49", "Country"]], on="m49")
c["var"] = c["Item Code"].map({23013: "cpi_food", 23012: "cpi_general"})
cpi = c.groupby(["Country", "Year", "var"]).Value.agg(["mean", "count"]).reset_index()
cpi = cpi[cpi["count"] >= 6].pivot_table(index=["Country", "Year"], columns="var", values="mean").reset_index().rename(columns={"Year": "year"})
cpi["food_rel_price"] = cpi.cpi_food / cpi.cpi_general
cpi.to_csv(FINAL_DIR / "food_prices_panel.csv", index=False)


#%% Marine fishers (FAO employment)
emp_dir = unzip(download("https://www.fao.org/fishery/static/Data/FI_Employment_2026.1.0.zip", NC_DIR / "FAO_FI_Employment_2026.1.0.zip"),
                NC_DIR / "FAO_FI_Employment_2026.1.0")
e = pd.read_csv(emp_dir / "EMPLOY_NUMBER.csv", dtype={"COUNTRY.UN_CODE": str})
e = e.merge(co[["UN_Code", "Country"]], left_on="COUNTRY.UN_CODE", right_on="UN_Code")
e = e[e["WORKAREA.CODE"].isin(["C", "D", "M", "U"])]
p = e.pivot_table(index=["Country", "PERIOD"], columns="WORKAREA.CODE", values="VALUE", aggfunc="sum", fill_value=0)
p = p.reindex(columns=list("CDMU"), fill_value=0)
p["marine"] = np.where(p.M > 0, p.M, np.where(p.C + p.D > 0, p.C + p.D, p.U))    # marine, else coastal + deep sea, else unspecified
p.reset_index().rename(columns={"PERIOD": "year"})[["Country", "year", "marine"]].to_csv(RAW_DIR / "fishers_panel.csv", index=False)


#%% World Bank: GDP per capita, tourist arrivals, population and government effectiveness
def world_bank(indicator, years, **params):
    j = requests.get(f"https://api.worldbank.org/v2/country/all/indicator/{indicator}",
                     params={"format": "json", "per_page": 20000, "date": years, **params}, timeout=300).json()
    return pd.DataFrame([(r["countryiso3code"], int(r["date"]), r["value"]) for r in j[1]], columns=["iso3", "year", "value"])


wb = pd.concat([world_bank(i, "1980:2023").assign(ind=n) for i, n in [("NY.GDP.PCAP.KD", "gdppc"), ("ST.INT.ARVL", "tour_arrivals")]])
wb = wb.pivot_table(index=["iso3", "year"], columns="ind", values="value").reset_index()
wb.merge(co[["ISO3_Code", "Country"]], left_on="iso3", right_on="ISO3_Code").drop(columns="ISO3_Code").to_csv(RAW_DIR / "wb_panel.csv", index=False)
world_bank("SP.POP.TOTL", "1980:2023").rename(columns={"value": "pop"}).dropna().to_csv(RAW_DIR / "wb_population.csv", index=False)
ge = world_bank("GOV_WGI_GE.EST", "1996:2023", source=3).rename(columns={"value": "gov_eff"})
ge.merge(co[["ISO3_Code", "Country"]], left_on="iso3", right_on="ISO3_Code")[["Country", "year", "gov_eff"]].to_csv(RAW_DIR / "gov_eff.csv", index=False)
