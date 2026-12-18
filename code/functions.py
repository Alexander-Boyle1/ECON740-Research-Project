# Shared paths and functions for the data scripts (1_heat_data.py to 4_reef_data.py)

import zipfile
from pathlib import Path

import numpy as np
import pandas as pd
import requests

DATA_DIR = Path(r"G:\My Drive\ECON740 Research Project")
RAW_DIR = DATA_DIR / "Raw Data"
FINAL_DIR = DATA_DIR / "Final Data"
NC_DIR = Path.home() / "Downloads"          # large downloads
SST_DIR = NC_DIR / "oisst_global"           # daily sea temperature at the sample points
RENAME = {"Réunion": "Reunion", "Wallis and Futuna Islands": "Wallis and Futuna"}


def download(url, path, params=None):
    """Download url to path unless the file already exists."""
    path = Path(path)
    if not path.exists():
        print("downloading", url, flush=True)
        with requests.get(url, params=params, stream=True, timeout=3600) as r:
            r.raise_for_status()
            tmp = path.with_suffix(".part")
            with open(tmp, "wb") as f:
                for chunk in r.iter_content(1 << 20):
                    f.write(chunk)
            tmp.rename(path)
    return path


def unzip(zip_path, folder):
    folder = Path(folder)
    if not folder.exists():
        zipfile.ZipFile(zip_path).extractall(folder)
    return folder


def fao_countries():
    """FAO country names with UN and ISO3 codes."""
    folder = unzip(download("https://www.fao.org/fishery/static/Data/FI_Trade_2026.1.0.zip", NC_DIR / "FAO_FI_Trade_2026.1.0.zip"),
                   NC_DIR / "FAO_FI_Trade_2026.1.0")
    co = pd.read_csv(folder / "CL_FI_COUNTRY_GROUPS.csv", dtype={"UN_Code": str}, usecols=["UN_Code", "ISO3_Code", "Name_En"])
    co["Country"] = co.Name_En.replace(RENAME)
    return co


def xyz(lat, lon):
    """Points on the unit sphere, for nearest-neighbour searches."""
    la, lo = np.radians(lat), np.radians(lon)
    return np.c_[np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la)]


def km(chord):
    """Straight-line distance on the unit sphere to great-circle km."""
    return 2 * 6371 * np.arcsin(np.minimum(chord / 2, 1))


def oisst_cells(lats, lons, years, folder, prefix):
    """Daily OISST v2.1 for each point (average of the four 0.25-degree cells around it), one file per year."""
    url = "https://downloads.psl.noaa.gov/Datasets/noaa.oisst.v2.highres/sst.day.mean.{y}.nc"
    import xarray as xr
    folder.mkdir(exist_ok=True)
    for y in years:
        if (folder / f"{prefix}sst_{y}.npy").exists():
            continue
        f = download(url.format(y=y), folder / f"global_{y}.nc")
        with xr.open_dataset(f) as ds:
            glat, glon = ds.lat.values, ds.lon.values
            dates = pd.to_datetime(ds.time.values).normalize()
            arr = ds["sst"].values.astype("float32")
        total = np.zeros((len(dates), len(lats)))
        count = np.zeros_like(total)
        for dla in (-0.125, 0.125):
            for dlo in (-0.125, 0.125):
                i = np.abs(glat[None, :] - (lats + dla)[:, None]).argmin(1)
                j = np.abs(glon[None, :] - ((lons + dlo) % 360)[:, None]).argmin(1)
                v = arr[:, i, j]
                ok = ~np.isnan(v)
                total += np.where(ok, v, 0)
                count += ok
        with np.errstate(invalid="ignore"):
            np.save(folder / f"{prefix}sst_{y}.npy", (total / count).astype("float32"))
        np.save(folder / f"{prefix}dates_{y}.npy", dates.values.astype("datetime64[D]"))
        f.unlink()
        print(y, "done", flush=True)
    sst = np.concatenate([np.load(folder / f"{prefix}sst_{y}.npy") for y in years]).astype("float64")
    dates = pd.DatetimeIndex(np.concatenate([np.load(folder / f"{prefix}dates_{y}.npy") for y in years]))
    return sst, dates


def smooth(a, width=31):
    """31-day moving average around the calendar year."""
    half = width // 2
    padded = np.concatenate([a[-half:], a, a[:half]])
    return np.apply_along_axis(lambda c: np.convolve(c, np.ones(width) / width, mode="valid"), 0, padded)


def runs(above, min_days=5, max_gap=2):
    """Days in runs of at least 5 hot days; runs separated by 2 days or less are joined."""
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
            s0.append(s)
            e0.append(e)
    for s, e in zip(s0, e0):
        out[s:e] = True
    return out


def heatwaves(sst, dates, base=(1982, 2011)):
    """Marine heatwaves (Hobday et al. 2016). sst: days x points. Returns daily heatwave flags and anomalies."""
    doy = dates.dayofyear.values.copy()
    doy[(~dates.is_leap_year) & (dates.month > 2)] += 1
    in_base = np.ones(len(dates), bool) if base is None else (dates.year >= base[0]) & (dates.year <= base[1])
    thresh = np.full((366, sst.shape[1]), np.nan)
    clim = np.full_like(thresh, np.nan)
    for day in range(1, 367):
        dist = np.abs(doy - day)
        dist = np.minimum(dist, 366 - dist)
        window = sst[in_base & (dist <= 5)]
        thresh[day - 1] = np.nanpercentile(window, 90, axis=0)
        clim[day - 1] = np.nanmean(window, axis=0)
    thresh, clim = smooth(thresh), smooth(clim)
    above = sst > thresh[doy - 1]
    flags = np.zeros_like(above)
    for j in range(sst.shape[1]):
        flags[:, j] = runs(above[:, j])
    return flags, sst - clim[doy - 1]
