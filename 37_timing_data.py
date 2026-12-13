# =============================================================================
# TIMING DIAGNOSTICS: why catch falls in the El Nino year but reef fish counts fall "the year after"
# (run after 17_global_data.py cell 3 and 28_reef_fish_data.py)
# =============================================================================
#   CELL 1  daily marine heatwave days at every near-coast point (same Hobday definition as 17 cell 4)
#           -> monthly heatwave days per point          Raw Data/mhw_point_month_global.npz
#   CELL 2  heat in the 12, 12-24 and 24-36 months before each dated reef survey (Reef Life Survey)
#           -> Raw Data/reef_survey_heat_windows.csv
#   CELL 3  when in the calendar year El Nino-driven heat arrives: monthly heatwave days in strong
#           El Nino years vs other years, for the most El Nino-exposed countries
#           -> Raw Data/elnino_heat_by_month.csv
# =============================================================================

#%% CELL 0: setup
from pathlib import Path
import numpy as np
import pandas as pd

DATA_DIR = Path(r"G:\My Drive\ECON740 Research Project")   # change only this line on a new computer
RAW_DIR = DATA_DIR / "Raw Data"
NC_DIR = Path.home() / "Downloads"
OUT = NC_DIR / "oisst_global"                                # daily SST saved by 17_global_data.py cell 3
trop = pd.read_csv(RAW_DIR / "coords_tropical_nearcoast.csv").reset_index(drop=True)


#%% CELL 1: daily heatwave flags (identical steps to 17 cell 4), summarised by month
def leap_doy(dates):
    doy = dates.dayofyear.values.copy()
    doy[(~dates.is_leap_year) & (dates.month > 2)] += 1
    return doy


def circular_smooth(arr, width=31):
    half = width // 2
    padded = np.concatenate([arr[-half:], arr, arr[:half]])
    return np.apply_along_axis(lambda c: np.convolve(c, np.ones(width) / width, mode="valid"), 0, padded)


def mhw_mask(above, min_days=5, max_gap=2):
    d = np.diff(np.concatenate([[0], above.astype(np.int8), [0]]))
    starts, ends = np.flatnonzero(d == 1), np.flatnonzero(d == -1)
    keep = (ends - starts) >= min_days
    starts, ends = starts[keep], ends[keep]
    out = np.zeros(len(above), bool)
    if len(starts) == 0:
        return out
    s0, e0 = [starts[0]], [ends[0]]
    for s, e in zip(starts[1:], ends[1:]):
        if s - e0[-1] <= max_gap:
            e0[-1] = e
        else:
            s0.append(s); e0.append(e)
    for s, e in zip(s0, e0):
        out[s:e] = True
    return out


vals = np.concatenate([np.load(OUT / f"sst_{y}.npy") for y in range(1982, 2024)]).astype("float32")
dates = pd.DatetimeIndex(np.concatenate([np.load(OUT / f"dates_{y}.npy") for y in range(1982, 2024)]))
doy = leap_doy(dates)
base = (dates.year >= 1982) & (dates.year <= 2011)
thresh = np.full((366, vals.shape[1]), np.nan, dtype="float32")
for dd in range(1, 367):
    dist = np.abs(doy - dd); dist = np.minimum(dist, 366 - dist)
    thresh[dd - 1] = np.nanpercentile(vals[base & (dist <= 5)], 90, axis=0)
thresh = circular_smooth(thresh)
above = vals > thresh[doy - 1]
del vals
in_mhw = np.zeros_like(above)
for j in range(above.shape[1]):
    in_mhw[:, j] = mhw_mask(above[:, j])
del above
# check: yearly totals must equal the published country-year file's point values
ym = (dates.year - 1982) * 12 + (dates.month - 1)                          # month index 0..503
monthly = np.zeros((42 * 12, in_mhw.shape[1]), dtype="int16")
np.add.at(monthly, ym, in_mhw.astype("int16"))
np.savez_compressed(RAW_DIR / "mhw_point_month_global.npz", monthly=monthly, start="1982-01")
np.save(NC_DIR / "mhw_daily_flags.npy", np.packbits(in_mhw, axis=0))     # daily flags, packed (large; local only)
np.save(NC_DIR / "mhw_daily_dates.npy", dates.values.astype("datetime64[D]"))
print("monthly heatwave days saved", monthly.shape)
chk = pd.read_csv(RAW_DIR / "mhw_point_year_global.csv") if (RAW_DIR / "mhw_point_year_global.csv").exists() else None
if chk is not None:                                                       # same definition => same yearly totals
    yearly = monthly.reshape(42, 12, -1).sum(1)
    mine = pd.DataFrame(yearly, index=np.arange(1982, 2024)).stack().rename("mine").reset_index().rename(columns={"level_0": "year", "level_1": "pt"})
    m = chk.merge(mine, on=["pt", "year"])
    print("check vs published point-year heatwave days: mean abs diff", round((m.mhw_days - m.mine).abs().mean(), 3), "days; corr", round(m.mhw_days.corr(m.mine), 4))


#%% CELL 2: heat windows before each dated reef survey
s = pd.read_csv(RAW_DIR / "reef_fish_surveys.csv")
s["survey_date"] = pd.to_datetime(s["survey_date"], errors="coerce")
s = s[s.survey_date.notna() & (s.pt < len(trop))].copy()                 # dated surveys on the main heat grid
day_index = pd.Series(np.arange(len(dates)), index=dates)
idx = day_index.reindex(s.survey_date.dt.normalize()).values
s = s[~np.isnan(idx)].copy(); idx = idx[~np.isnan(idx)].astype(int)
cum = np.vstack([np.zeros((1, in_mhw.shape[1]), "int32"), np.cumsum(in_mhw, axis=0, dtype="int32")])
pts = s.pt.astype(int).values
def window(a, b):                                                         # heatwave days from (survey - a) to (survey - b) days
    lo, hi = np.clip(idx - a, 0, None), np.clip(idx - b, 0, None)
    return cum[hi, pts] - cum[lo, pts]
s["hw_0_12"], s["hw_12_24"], s["hw_24_36"] = window(365, 0), window(730, 365), window(1095, 730)
s["hw_next_12"] = cum[np.clip(idx + 365, None, len(dates)), pts] - cum[idx, pts]   # placebo: the 12 months after
s["month"] = s.survey_date.dt.month
s.to_csv(RAW_DIR / "reef_survey_heat_windows.csv", index=False)
print("dated surveys with heat windows:", len(s), "| survey months:", s.month.value_counts().sort_index().to_dict())


#%% CELL 3: in which months does El Nino-driven heat arrive?
nino = pd.read_csv(RAW_DIR / "nino34_annual.csv")
mhw = pd.read_csv(RAW_DIR / "mhw_country_year_global.csv").merge(nino, on="year")
sens = (mhw[mhw.year <= 2000].groupby("Country")
        .apply(lambda g: np.linalg.lstsq(np.column_stack([np.ones(len(g)), g.nino_djf, g.nino_cal]), g.mhw_days.values, rcond=None)[0][1:])
        .apply(pd.Series).rename(columns={0: "b_djf", 1: "b_cal"}))
n16 = nino.set_index("year").loc[[1983, 1998, 2016]].mean()
sens["exposure"] = sens.b_djf * n16.nino_djf + sens.b_cal * n16.nino_cal  # predicted extra days in a strong El Nino year
top = sens[sens.exposure >= sens.exposure.quantile(0.75)].index
strong = [1983, 1998, 2016]                                              # years after the three strongest Dec-Feb peaks
cm = pd.DataFrame(monthly, columns=trop.Country.values).T.groupby(level=0).mean().T   # months x countries
cm["year"] = np.repeat(np.arange(1982, 2024), 12); cm["month"] = np.tile(np.arange(1, 13), 42)
rows = []
for c in top:
    for m in range(1, 13):
        x = cm[cm.month == m].set_index("year")[c]
        normal = x[~x.index.isin(strong + [y - 1 for y in strong] + [y + 1 for y in strong])].mean()
        rows.append({"Country": c, "month": m, "year_before_strong": x.loc[[y - 1 for y in strong]].mean() - normal,
                     "strong_year": x.loc[strong].mean() - normal, "year_after_strong": x.loc[[y + 1 for y in strong if y + 1 <= 2023]].mean() - normal})
out = pd.DataFrame(rows).groupby("month")[["year_before_strong", "strong_year", "year_after_strong"]].mean().round(2)
out.to_csv(RAW_DIR / "elnino_heat_by_month.csv")
print(f"Extra heatwave days per month vs normal years, {len(top)} most El Nino-exposed countries:")
print(out)
