"""How much the setback coverage figures depend on choices made in setback_calibration.py.

Reads the building tables written by setback_calibration.py (data/buildings/*_buildings_setback.csv.gz),
so it needs no elevation tiles. Each island is tested at its own statutory setback width
(Canary Islands 100 m, Seychelles 25 m, Lakshadweep 20 m, Maldives 20 m, Fiji 30 m) and at 20 m.

Checks
  1. Reference line: the legal line (high water mark, vegetation line, ribera del mar) is not the
     island outline used here. The line is moved 20 m and 10 m seaward and 10 m and 20 m inland.
  2. Nearest wall: a setback applies to the wall nearest the sea, not to a point inside the building.
     Approximated by subtracting the building's equivalent radius, sqrt(area / pi), from its distance.
  3. Height threshold: "low" at 0.5, 1.0, 1.5 and 2.0 m.
  4. Base rate: the same widths for buildings that are not low.
  5. Missing heights: buildings near the shore with no usable elevation, counted all low or none low.
  6. Offshore points: buildings up to 50 m seaward of the outline are counted in the main figures;
     here they are dropped.
  7. Sampling uncertainty: 95% interval from 2,000 resamples of 0.1 degree cells.

Run from the repository root:
    python scripts/analysis/setback_sensitivity.py
Writes data/setback_sensitivity.csv and data/setback_base_rate.csv.
"""
import os
import numpy as np
import pandas as pd

D = "data"
ISLANDS = ["maldives", "lakshadweep", "seychelles", "fiji", "canary"]
LABEL = {"maldives": "Maldives", "lakshadweep": "Lakshadweep", "seychelles": "Seychelles",
         "fiji": "Fiji", "canary": "Canary Islands"}
WIDTH = {"maldives": 20, "lakshadweep": 20, "seychelles": 25, "fiji": 30, "canary": 100}
THR = 1.0
rng = np.random.default_rng(42)


def pct(x):
    return round(100 * float(np.mean(x)), 2) if len(x) else np.nan


def cell_interval(d, lon, lat, w, n=2000):
    """95% interval of the share within w, resampling 0.1 degree cells with replacement."""
    cell = (np.floor(lon * 10).astype(int) * 100000 + np.floor(lat * 10).astype(int))
    codes, inv = np.unique(cell, return_inverse=True)
    hit = np.bincount(inv, weights=(d <= w).astype(float), minlength=len(codes))
    tot = np.bincount(inv, minlength=len(codes)).astype(float)
    draws = rng.integers(0, len(codes), size=(n, len(codes)))
    share = 100 * hit[draws].sum(1) / tot[draws].sum(1)
    return round(float(np.percentile(share, 2.5)), 1), round(float(np.percentile(share, 97.5)), 1), len(codes)


rows, base = [], []
for isl in ISLANDS:
    f = os.path.join(D, f"buildings/{isl}_buildings_setback.csv.gz")
    if not os.path.exists(f):
        print(f"{isl}: {f} missing - run setback_calibration.py first")
        continue
    b = pd.read_csv(f)
    dist = b.dist_coast_m.values
    near = b.on_land.values.astype(bool) | (np.abs(dist) <= 50)
    s = b[near & np.isfinite(b.elev_m)]
    miss = b[near & ~np.isfinite(b.elev_m)]
    low = s[s.elev_m <= THR]
    w = WIDTH[isl]
    d = low.dist_coast_m.values

    def add(check, setting, value, n=len(low)):
        rows.append(dict(island=LABEL[isl], width_m=w, check=check, setting=setting,
                         pct_low_within_setback=value, n_low=n))

    add("main", "as reported", pct(d <= w))
    for shift in (-20, -10, 10, 20):
        where = f"{abs(shift)} m {'inland' if shift > 0 else 'seaward'}"
        add("reference line", f"legal line {where} of the outline", pct(d <= w + shift))
    r_eq = np.sqrt(low.area_m2.clip(lower=0).values / np.pi)
    add("nearest wall", "distance minus equivalent radius", pct(d - r_eq <= w))
    for t in (0.5, 1.5, 2.0):
        lt = s[s.elev_m <= t]
        add("height threshold", f"low = at or below {t} m", pct(lt.dist_coast_m.values <= w), len(lt))
    in_w = (miss.dist_coast_m.values <= w).sum()
    add("missing heights", "none of the missing buildings low", pct(d <= w))
    hi = 100 * ((d <= w).sum() + in_w) / (len(d) + in_w) if len(d) + in_w else np.nan
    add("missing heights", "missing buildings within the setback all low", round(hi, 2), len(d) + in_w)
    on = low[low.dist_coast_m >= 0]
    add("offshore points", "buildings seaward of the outline dropped", pct(on.dist_coast_m.values <= w), len(on))
    lo95, hi95, ncell = cell_interval(d, low.lon.values, low.lat.values, w)
    add("sampling", f"95% interval, {ncell} cells of 0.1 degree", f"{lo95}-{hi95}")

    notlow = s[s.elev_m > THR]
    for width in sorted({20, w}):
        a = pct(low.dist_coast_m.values <= width); c = pct(notlow.dist_coast_m.values <= width)
        base.append(dict(island=LABEL[isl], width_m=width, pct_low_within=a, pct_not_low_within=c,
                         ratio=round(a / c, 1) if c else np.nan, n_low=len(low), n_not_low=len(notlow),
                         pct_near_shore_no_elevation=round(100 * (miss.dist_coast_m.values <= width).sum()
                                                           / max((np.r_[s.dist_coast_m.values, miss.dist_coast_m.values] <= width).sum(), 1), 1),
                         pct_all_no_elevation=round(100 * len(miss) / (len(s) + len(miss)), 1)))
    print(f"{LABEL[isl]:15s} {w:3d} m  main {pct(d <= w):5.1f}%  10 m inland {pct(d <= w + 10):5.1f}%  "
          f"nearest wall {pct(d - r_eq <= w):5.1f}%  95% {lo95}-{hi95}")

out = pd.DataFrame(rows)
out.to_csv(os.path.join(D, "setback_sensitivity.csv"), index=False)
pd.DataFrame(base).to_csv(os.path.join(D, "setback_base_rate.csv"), index=False)
print(pd.DataFrame(base).to_string(index=False))
print("wrote data/setback_sensitivity.csv and data/setback_base_rate.csv")
