"""Most of the figures for the research paper, matching map1_vulnerability_score.py's
style; pulls from data/ CSVs where available. Needs matplotlib, pandas, numpy, scipy.
"""

import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy import stats

OUT_DIR = "outputs/plots"
os.makedirs(OUT_DIR, exist_ok=True)

BLUE = "#2c7fb8"
RED = "#e34a33"
GREEN = "#31a354"
PURPLE = "#756bb1"
ORANGE = "#fd8d3c"
EDGE = "#333333"

ISLAND_ORDER = ["Seychelles", "Maldives", "Lakshadweep", "Fiji", "Canary Islands"]
ISLAND_COLOR = {
    "Maldives": BLUE, "Seychelles": RED, "Fiji": GREEN,
    "Canary Islands": PURPLE, "Lakshadweep": ORANGE,
}
ISLAND_FILE_MAP = {
    "Maldives": "maldives", "Seychelles": "seychelles", "Fiji": "fiji",
    "Canary Islands": "canary", "Lakshadweep": "lakshadweep",
}


def source_caption(ax_fig, text):
    plt.figtext(0.5, 0.01, text, ha="center", fontsize=8, color="gray")


# ------------------------------------------------------------------
# Makes the paper's Figure 1 — Physical Exposure by Island (settlement-based)
# ------------------------------------------------------------------
def fig2_physical_exposure():
    """Main exposure measure: share of PEOPLE at or below
    1 m, for each elevation model available. Updated 2026-10-11."""
    path = "data/population_weighted_exposure_by_source.csv"
    if not os.path.exists(path):
        path = "data/population_weighted_exposure.csv"
    df = pd.read_csv(path)
    if "elevation_source" not in df:
        df["elevation_source"] = "copernicus"
    sources = [s for s in ("copernicus", "deltadtm") if s in set(df["elevation_source"])]
    label = {"copernicus": "Copernicus GLO-30 (surface: includes trees and roofs)",
             "deltadtm": "DeltaDTM (bare earth, lidar-corrected)"}
    color = {"copernicus": "#9e9e9e", "deltadtm": BLUE}
    piv = df.pivot(index="island", columns="elevation_source", values="pct_at_risk").reindex(ISLAND_ORDER)
    main = "deltadtm" if "deltadtm" in sources else "copernicus"
    piv = piv.sort_values(main, ascending=True)

    fig, ax = plt.subplots(figsize=(11, 7))
    y = np.arange(len(piv))
    h = 0.8 / len(sources)
    for k, src in enumerate(sources):
        vals = piv[src].to_numpy()
        bars = ax.barh(y + (k - (len(sources) - 1) / 2) * h, vals, h, color=color[src],
                       edgecolor=EDGE, linewidth=0.6, label=label[src])
        for bar, v in zip(bars, vals):
            ax.text(bar.get_width() + 0.15, bar.get_y() + bar.get_height() / 2, f"{v:.1f}%",
                    va="center", fontsize=9, fontweight="bold" if src == main else "normal")
    ax.set_yticks(y)
    ax.set_yticklabels(piv.index)
    ax.set_xlabel("% of population living on land at or below 1 m (heights above EGM2008)", fontsize=11)
    ax.set_xlim(0, max(1.0, np.nanmax(piv.to_numpy())) * 1.25)
    ax.set_title("Physical Exposure by Island\nShare of people at or below 1 m, by elevation model",
                 fontsize=13, fontweight="bold", pad=15)
    ax.legend(loc="lower right", fontsize=9.5, frameon=True)
    ax.grid(axis="x", alpha=0.3)
    if len(sources) == 1:
        ax.text(0.99, 0.96, "DeltaDTM not prepared: Copernicus only", transform=ax.transAxes,
                ha="right", va="top", fontsize=9, color="#b00")
    source_caption(fig, "DOUBLE JEOPARDY — WorldPop 2020 (100 m); Copernicus DEM GLO-30; "
                        "DeltaDTM v1.1 (Pronk et al. 2024)")
    plt.tight_layout()
    out = os.path.join(OUT_DIR, "fig2_physical_exposure_by_island.png")
    plt.savefig(out, dpi=200)
    plt.close(fig)
    print(f"Saved: {out}")


# ------------------------------------------------------------------
# Makes the paper's Figure 2 — Settlement-based vs Population-weighted Exposure
# ------------------------------------------------------------------
def fig3_settlement_vs_population():
    settlement_df = pd.read_csv("data/slr_exposure_summary.csv")
    settlement_df["island"] = settlement_df["island"].str.title().replace({"Canary": "Canary Islands"})
    settlement_pct = dict(zip(settlement_df["island"], settlement_df["pct_at_risk"]))

    # Read from population_weighted_exposure.py's output; the hard-coded values are a fallback only.
    pop_csv = "data/population_weighted_exposure.csv"
    if os.path.exists(pop_csv):
        pdf = pd.read_csv(pop_csv)
        population_pct = dict(zip(pdf["island"], pdf["pct_at_risk"]))
    else:
        print("  WARNING: data/population_weighted_exposure.csv not found; using PRE-FIX hard-coded values. "
              "Run scripts/analysis/population_weighted_exposure.py first.")
        population_pct = {
            "Maldives": 14.9, "Seychelles": 14.2, "Lakshadweep": 2.1,
            "Fiji": 1.6, "Canary Islands": 1.4,
        }

    islands = ISLAND_ORDER
    x = np.arange(len(islands))
    width = 0.35

    fig, ax = plt.subplots(figsize=(11, 7))
    bars1 = ax.bar(x - width / 2, [settlement_pct[i] for i in islands], width,
                    label="Named places (OSM points)", color=BLUE, edgecolor=EDGE, linewidth=0.8)
    bars2 = ax.bar(x + width / 2, [population_pct[i] for i in islands], width,
                    label="People (WorldPop 100 m), main measure", color=RED, edgecolor=EDGE, linewidth=0.8)

    for bars in (bars1, bars2):
        for bar in bars:
            h = bar.get_height()
            ax.text(bar.get_x() + bar.get_width() / 2, h + 0.15, f"{h:.1f}%",
                     ha="center", fontsize=9, fontweight="bold")

    ax.set_xticks(x)
    ax.set_xticklabels(islands, fontsize=10)
    ax.set_ylabel("% at or below 1 m (heights above EGM2008)", fontsize=11)
    ax.set_ylim(0, max(max(settlement_pct.values()), max(population_pct.values())) * 1.25)
    ax.set_title(
        "Named Places vs. People: Two Ways to Count Exposure\n"
        "Share of mapped places and of population at or below 1 m (same elevation model)",
        fontsize=13, fontweight="bold", pad=15
    )
    ax.legend(loc="upper right", fontsize=10, frameon=True)
    ax.grid(axis="y", alpha=0.3)

    src = str(pd.read_csv("data/slr_exposure_summary.csv").get("elevation_source", pd.Series(["copernicus"])).iloc[0])
    source_caption(fig, f"DOUBLE JEOPARDY — OpenStreetMap places (mostly island and islet names), WorldPop 2020; "
                        f"elevation: {'DeltaDTM v1.1' if src == 'deltadtm' else 'Copernicus GLO-30'}")
    plt.tight_layout()
    out = os.path.join(OUT_DIR, "fig3_settlement_vs_population_weighted.png")
    plt.savefig(out, dpi=200)
    plt.close(fig)
    print(f"Saved: {out}")


# ------------------------------------------------------------------
# Makes the paper's Figure 4 — Coral Thermal Stress Time Series with trend lines
# ------------------------------------------------------------------
def fig4_coral_trends():
    """Small multiples, one panel per island: the
    mean DHW over every 5 km cell of mapped reef (data/coral_bleaching_v3); the
    Canary Islands have no mapped reef and show their single offshore cell.
    Panel titles give the correlated seasonal Mann-Kendall p (main test) and the
    2016-20 vs 1996-2000 change, read from data/coral_trend_results.csv."""
    res_path = "data/coral_trend_results.csv"
    res = pd.read_csv(res_path) if os.path.exists(res_path) else None
    if res is None:
        print("  WARNING: data/coral_trend_results.csv not found; run scripts/analysis/coral_trend_test.py first.")

    fig, axes = plt.subplots(len(ISLAND_ORDER), 1, figsize=(12, 13), sharex=True, sharey=True)
    for ax, island in zip(axes, ISLAND_ORDER):
        key = ISLAND_FILE_MAP[island]
        v3 = f"data/coral_bleaching_v3/{key}_dhw_reefcells_mean.csv"
        if os.path.exists(v3):
            df, col, series = pd.read_csv(v3), "dhw_mean", "reef_cells"
        else:
            df, col, series = (pd.read_csv(f"data/coral_bleaching/{key}_dhw_timeseries.csv", skiprows=[1]),
                               "degree_heating_week", "single_cell")
        df["time"] = pd.to_datetime(df["time"], utc=True).dt.tz_convert(None)
        df = df.sort_values("time")
        color = ISLAND_COLOR[island]
        ax.plot(df["time"], df[col], color=color, linewidth=1.0, alpha=0.85)
        idx = df.groupby(df["time"].dt.year)[col].idxmax().dropna()
        amax = df.loc[idx]
        ax.scatter(amax["time"], amax[col], s=14, color=EDGE, zorder=3)
        ax.axhline(4, color="orange", linestyle=":", linewidth=1)
        ax.axhline(8, color="darkred", linestyle=":", linewidth=1)
        for y0, y1 in ((1996, 2000), (2016, 2020)):
            ax.axvspan(pd.Timestamp(f"{y0}-01-01"), pd.Timestamp(f"{y1}-12-31"), color="#000", alpha=0.04)

        label = island + (" (mean of all mapped-reef cells)" if series == "reef_cells"
                          else " (no mapped reef; one offshore cell)")
        if res is not None:
            r = res[(res["island"] == key) & (res["series"] == series)]
            if len(r):
                r = r.iloc[0]
                pcol = "csmk_p" if "csmk_p" in r and pd.notna(r.get("csmk_p")) else "smk_calendar_p"
                label += (f"   |   trend p = {r[pcol]:.2f} (corrected for serial correlation)"
                          f"   |   2016–20 vs 1996–2000: {r['period_change_2016_20_vs_1996_2000']:+.2f} °C-wk")
        ax.set_title(label, fontsize=10, loc="left")
        ax.grid(alpha=0.3)
        ax.set_ylabel("DHW (°C-wk)", fontsize=9)
    axes[0].text(0.995, 0.92, "dots: annual maximum; dotted lines: NOAA alert levels 4 and 8 °C-weeks; "
                 "shaded: the two comparison periods", transform=axes[0].transAxes, ha="right", fontsize=8, color="gray")
    axes[-1].set_xlabel("Date", fontsize=11)
    fig.suptitle("Reef Heat Stress (Degree Heating Weeks), 1996–2020", fontsize=13, fontweight="bold")
    source_caption(fig, "DOUBLE JEOPARDY — NOAA Coral Reef Watch daily 5 km DHW v3.1, sampled every 30 days; "
                        "test: correlated seasonal Mann-Kendall (Hirsch and Slack 1984) on calendar-month means")
    plt.tight_layout(rect=(0, 0.02, 1, 0.97))
    out = os.path.join(OUT_DIR, "fig4_coral_thermal_stress_trends.png")
    plt.savefig(out, dpi=200)
    plt.close(fig)
    print(f"Saved: {out}")


# ------------------------------------------------------------------
# Makes the paper's Figure 3 (NOT Figure 5 — see the module note up top)
# — Mangrove Extent Over Three Time Points
# ------------------------------------------------------------------
def fig5_mangrove_extent():
    # From mangrove_3point_comparison.py's validated output (area in an
    # equal-area projection, EPSG:6933). Only islands with mangroves present.
    mangrove_data = {
        "Maldives": [0.97, 0.97, 0.97],
        "Seychelles": [3.83, 3.84, 3.83],
        "Fiji": [485.72, 487.97, 488.41],
    }
    years = [1996, 2010, 2020]

    fig, ax = plt.subplots(figsize=(10, 6.5))
    for island, values in mangrove_data.items():
        ax.plot(years, values, marker="o", markersize=9, linewidth=2.6,
                color=ISLAND_COLOR[island], label=island)
        for yr, v in zip(years, values):
            ax.text(yr, v, f"  {v:.2f}", fontsize=8.5, va="bottom", color=ISLAND_COLOR[island])

    ax.set_xticks(years)
    ax.set_xlabel("Year", fontsize=11)
    ax.set_ylabel("Mangrove Area (km²)", fontsize=11)
    ax.set_yscale("log")
    ax.set_title(
        "Mangrove Extent Over Time (1996, 2010, 2020)\n"
        "Log scale. No change detected in Global Mangrove Watch v3\n(1996 and 2020 epochs are derived from the 2010 baseline)",
        fontsize=13, fontweight="bold", pad=15
    )
    ax.grid(alpha=0.3, which="both")
    ax.legend(loc="center left", fontsize=10, frameon=True)

    source_caption(fig, "DOUBLE JEOPARDY — Source: Global Mangrove Watch (GMW), area computed in EPSG:6933")
    plt.tight_layout()
    out = os.path.join(OUT_DIR, "fig5_mangrove_extent_over_time.png")
    plt.savefig(out, dpi=200)
    plt.close(fig)
    print(f"Saved: {out}")


# ------------------------------------------------------------------
# Makes the paper's Figure 6 — Governance Alignment (Vulnerability vs WDPA coverage)
# ------------------------------------------------------------------
def fig6_governance_alignment():
    """Paper Figure 7: the four island groups with a WDPA record, shown side by side as two bar
    panels (compound score and protected share of the coastal zone). With n = 4 no correlation is
    reported and no scatter is drawn, so the figure cannot suggest a trend."""
    df = pd.read_csv("data/governance_alignment_test.csv")
    is_excluded = df.get("excluded_from_correlation", pd.Series([False] * len(df))).astype(bool)
    inc = df[~is_excluded].copy()
    inc["label"] = inc["island"].str.title().replace({"Canary": "Canary Islands"})
    inc = inc.sort_values("vulnerability_score", ascending=True)
    colors = [ISLAND_COLOR[l] for l in inc["label"]]
    ycol = "pct_coastal_zone_protected" if "pct_coastal_zone_protected" in inc.columns else "wdpa_ratio"

    fig, (a1, a2) = plt.subplots(1, 2, figsize=(11, 4.6), sharey=True)
    y = np.arange(len(inc))
    a1.barh(y, inc["vulnerability_score"], color=colors, height=0.6)
    a2.barh(y, inc[ycol], color=colors, height=0.6)
    for yi, (v, w) in enumerate(zip(inc["vulnerability_score"], inc[ycol])):
        a1.text(v + 0.015, yi, f"{v:.2f}", va="center", fontsize=10)
        a2.text(w + 1.5, yi, f"{w:.1f}%", va="center", fontsize=10)
    a1.set_yticks(y); a1.set_yticklabels(inc["label"], fontsize=11)
    a1.set_xlim(0, 0.75); a2.set_xlim(0, 90)
    a1.set_title("Compound score (exposure and reef heat stress, 0–1)", fontsize=11, loc="left")
    a2.set_title("Share of 10 km coastal zone protected (%)", fontsize=11, loc="left")
    for a in (a1, a2):
        a.spines[["top", "right"]].set_visible(False); a.grid(axis="x", alpha=0.3)
    names = ", ".join(i.title() for i in df[is_excluded]["island"])
    fig.suptitle("Protected-area coverage next to the compound score: four island groups, described only",
                 fontsize=12.5, fontweight="bold", x=0.01, ha="left")
    source_caption(fig, "Source: World Database on Protected Areas (June 2026), 10 km coastal zone, overlaps merged; "
                        f"compound score (this study). Not shown (no WDPA record): {names}. No correlation is reported for n = 4.")
    plt.tight_layout(rect=(0, 0.05, 1, 0.95))
    out = os.path.join(OUT_DIR, "fig6_governance_alignment.png")
    plt.savefig(out, dpi=200)
    plt.close(fig)
    print(f"Saved: {out}")


# ------------------------------------------------------------------
# Makes the paper's Figure 7 — Compound Vulnerability Score: Weighting Sensitivity Curve
# ------------------------------------------------------------------
def fig7_weighting_sensitivity():
    # Scaled inputs read from compound_vulnerability_score.py's output.
    _cvs = pd.read_csv("data/compound_vulnerability_scores.csv").set_index("island")
    slr_norm = {label: _cvs.loc[key, "slr_norm"] for label, key in ISLAND_FILE_MAP.items()}
    coral_norm = {label: _cvs.loc[key, "coral_norm"] for label, key in ISLAND_FILE_MAP.items()}
    measure = str(_cvs["exposure_measure"].iloc[0]) if "exposure_measure" in _cvs else "places"

    weights = np.linspace(0, 1, 101)  # physical-exposure weight, 0% to 100%
    fig, ax = plt.subplots(figsize=(11, 7))

    for island in ISLAND_ORDER:
        scores = [slr_norm[island] * w + coral_norm[island] * (1 - w) for w in weights]
        ax.plot(weights * 100, scores, color=ISLAND_COLOR[island], linewidth=2.4, label=island)

    ax.axvline(50, color=EDGE, linestyle=":", linewidth=1.3)
    ax.text(51, 0.97, "Weighting used in this study (50/50)", fontsize=8.5, color=EDGE)

    ax.set_xlabel(f"Exposure weight (%), share of {'people' if measure == 'people' else 'named places'} at or below 1 m"
                  "  —  remainder: change in reef heat stress", fontsize=10.5)
    ax.set_ylabel("Compound score: exposure and reef heat stress (0–1)", fontsize=11)
    tops = []
    for w in weights:
        sc = {i: slr_norm[i] * w + coral_norm[i] * (1 - w) for i in ISLAND_ORDER}
        tops.append(max(sc, key=sc.get))
    changes = [f"{tops[k - 1]} \u2192 {tops[k]} at {weights[k] * 100:.0f}%" for k in range(1, len(tops)) if tops[k] != tops[k - 1]]
    subtitle = ("Top-ranked island changes: " + "; ".join(changes)) if changes else \
        f"{tops[0]} is top at every weight (expected if it is highest on both inputs)"
    ax.set_title(
        "Compound Score (Exposure and Reef Heat Stress): Weighting Sensitivity\n" + subtitle,
        fontsize=13, fontweight="bold", pad=15
    )
    ax.set_xlim(0, 100)
    ax.set_ylim(-0.05, 1.05)
    ax.grid(alpha=0.3)
    ax.legend(loc="upper left", bbox_to_anchor=(1.01, 1), fontsize=10, frameon=False)

    source_caption(fig, "DOUBLE JEOPARDY — compound_vulnerability_scores.csv (this study); each input min-max scaled "
                        "across the five islands; Canary Islands: no mapped reef, coral input 0")
    plt.tight_layout(rect=(0, 0.03, 1, 1))
    out = os.path.join(OUT_DIR, "fig7_weighting_sensitivity_curve.png")
    plt.savefig(out, dpi=200)
    plt.close(fig)
    print(f"Saved: {out}")


if __name__ == "__main__":
    print("Generating additional DOUBLE JEOPARDY figures...\n")
    fig2_physical_exposure()
    fig3_settlement_vs_population()
    fig4_coral_trends()
    fig5_mangrove_extent()
    fig6_governance_alignment()
    fig7_weighting_sensitivity()
    print(f"\nDone. All figures saved in: {OUT_DIR}/")
