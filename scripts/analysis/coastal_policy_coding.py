"""Coastal policy density and intensity for the five jurisdictions, set next to where the
low-lying buildings stand relative to each setback, plus a timeline of rule changes.

The share of low buildings within a setback is a measure of design fit (does a rule written as a
distance from the shore cover the places where land is low?), not a policy outcome. All five
jurisdictions have a distance setback (Maldives 20 m and Fiji 30 m were added in December 2026, after
first being coded "not found"). The share is reported at each statutory width and at the same 20 m and
100 m widths on every island, so that island geometry and the width of the rule can be told apart.
Items starting with H (height rules) are read but kept out of the density count.

Run from the repository root:
    python scripts/analysis/coastal_policy_coding.py
Reads data/policy_coding/*.csv, data/setback_calibration_summary.csv and, if present,
data/regime/vdem_electoral_democracy.csv (scripts/acquisition/download_vdem_owid.py).
"""
import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

D = "data"
PLOTS = os.path.join("outputs", "plots")
ORDER = ["canary", "lakshadweep", "seychelles", "fiji", "maldives"]
LABEL = {"maldives": "Maldives", "lakshadweep": "Lakshadweep", "seychelles": "Seychelles",
         "fiji": "Fiji", "canary": "Canary Islands"}
COLOR = {"maldives": "#2c7fb8", "seychelles": "#e34a33", "fiji": "#31a354",
         "canary": "#756bb1", "lakshadweep": "#fd8d3c"}
SUMMARY_NAME = {"Canary Islands": "canary", "Lakshadweep": "lakshadweep", "Seychelles": "seychelles",
                "Maldives": "maldives", "Fiji": "fiji"}

code = pd.read_csv(os.path.join(D, "policy_coding", "coastal_policy_coding.csv"))
code["value"] = pd.to_numeric(code["value"])
dens = code[code["item"].str.startswith("D")].pivot(index="jurisdiction", columns="item", values="value")
inten = code[code["item"].str.startswith("I")].pivot(index="jurisdiction", columns="item", values="value")

out = pd.DataFrame(index=ORDER)
out["density"] = dens.sum(axis=1)
out["density_max"] = dens.shape[1]
out["setback_inhabited_m"] = inten["I1_setback_inhabited_m"]
out["setback_general_m"] = inten["I2_setback_general_m"]
out["intensity"] = ((inten["I1_setback_inhabited_m"] + inten["I2_setback_general_m"]) / 2 / 100).round(3)
scored = code[code["item"].str[0].isin(["D", "I"])]
out["items_not_primary"] = scored[scored["verification"] != "primary"].groupby("jurisdiction").size()
out["items_not_primary"] = out["items_not_primary"].fillna(0).astype(int)

sb = pd.read_csv(os.path.join(D, "setback_calibration_summary.csv"))
sb = sb[sb["variant"] == "all"].copy()
sb["jurisdiction"] = sb["island"].map(SUMMARY_NAME)
sb = sb.set_index("jurisdiction").reindex(ORDER)
has_rule = out["setback_general_m"] > 0
out["low_buildings"] = sb["low_buildings"]
out["low_within_statutory_setback_pct"] = (100 - sb["low_outside_every_setback_pct"]).round(1).where(has_rule)
out["low_within_20m_pct"] = sb["low_within_20m_pct"].round(1)
out["low_within_100m_pct"] = sb["low_within_100m_pct"].round(1)
out["setback_for_75pct_low_m"] = sb["setback_covering_75pct_low_m"]

tl = pd.read_csv(os.path.join(D, "policy_coding", "coastal_policy_timeline.csv"))
tl["year"] = tl["date"].astype(str).str[:4].astype(int)
counts = tl.pivot_table(index="jurisdiction", columns="direction", values="instrument", aggfunc="count").reindex(ORDER).fillna(0).astype(int)
for c in ["expansion", "dismantling", "reallocation", "annulment"]:
    out[f"changes_{c}"] = counts[c] if c in counts else 0

vdem_path = os.path.join(D, "regime", "vdem_electoral_democracy.csv")
vdem = None
if os.path.exists(vdem_path):
    vdem = pd.read_csv(vdem_path)
    last = vdem.sort_values("year").groupby("jurisdiction").tail(1).set_index("jurisdiction")
    out["vdem_year"] = last["year"]
    out["electoral_democracy_vdem"] = last["electoral_democracy_vdem"].round(3)

    def at(j, y):
        s = vdem[(vdem["jurisdiction"] == j) & (vdem["year"] <= y)]
        return round(float(s.iloc[-1]["electoral_democracy_vdem"]), 3) if len(s) else np.nan
    tl["electoral_democracy_at_change"] = [at(j, y) for j, y in zip(tl["jurisdiction"], tl["year"])]
    tl.to_csv(os.path.join(D, "coastal_policy_timeline_with_regime.csv"), index=False)
else:
    print("V-Dem file not found; run scripts/acquisition/download_vdem_owid.py to add regime scores.")

out.index.name = "jurisdiction"
out.insert(0, "label", [LABEL[j] for j in out.index])
out.to_csv(os.path.join(D, "coastal_policy_scores.csv"))
print(out.to_string())

# ---------- Figure 11: density, intensity, and the same 20 m width on every island ----------
os.makedirs(PLOTS, exist_ok=True)
panels = [("density", "Policy density\n(instrument types in force, of 6)", 6, "{:.0f}"),
          ("intensity", "Setback intensity\n(mean width / 100 m)", 1, "{:.2f}"),
          ("low_within_20m_pct", "Low-lying buildings within 20 m\nof the shore, same width everywhere (%)", 100, "{:.1f}")]
RULE = {"canary": "rule: 100 m / 20 m", "lakshadweep": "rule: 20 m", "seychelles": "rule: 25 m",
        "fiji": "rule: 30 m", "maldives": "rule: 20 m"}
fig, axes = plt.subplots(1, 3, figsize=(11, 3.9), sharey=True)
y = np.arange(len(ORDER))[::-1]
for ax, (col, title, xmax, fmt) in zip(axes, panels):
    vals = out.loc[ORDER, col].values
    ax.barh(y, vals, color=[COLOR[j] for j in ORDER], height=0.62)
    for yi, v, j in zip(y, vals, ORDER):
        lab = fmt.format(v) + (f"  (its {RULE[j]})" if col == "low_within_20m_pct" else "")
        ax.text(v + xmax * 0.02, yi, lab, va="center", fontsize=8.5)
    ax.set_xlim(0, xmax * 1.18); ax.set_title(title, fontsize=10)
    ax.spines[["top", "right"]].set_visible(False)
axes[0].set_yticks(y); axes[0].set_yticklabels([LABEL[j] for j in ORDER])
plt.figtext(0.5, 0.01, "Coding: data/policy_coding (rules in force, October 2026). Right panel: share of buildings at or below 1 m "
            "within 20 m of the island outline, the same width on every island. Maldives and Fiji setbacks corrected December 2026.\nLow buildings (n): Canary 192, "
            "Lakshadweep 444, Seychelles 2,440, Fiji 1,397, Maldives 15,392.", ha="center", fontsize=6.5, color="gray")
plt.tight_layout(rect=(0, 0.08, 1, 1))
plt.savefig(os.path.join(PLOTS, "fig11_policy_density_intensity.png"), dpi=200); plt.close()

# ---------- Figure 12: timeline ----------
MARK = {"expansion": ("^", "#2b8cbe"), "dismantling": ("v", "#d7301f"), "reallocation": ("D", "#6a51a3"),
        "reform": ("o", "#969696"), "implementation": ("o", "#d9d9d9"), "annulment": ("X", "#000000")}
fig, ax = plt.subplots(figsize=(11, 4.4))
rows = {j: i for i, j in enumerate(ORDER[::-1])}
for _, r in tl.iterrows():
    m, c = MARK[r["direction"]]
    ax.scatter(r["year"], rows[r["jurisdiction"]], marker=m, s=90, color=c, edgecolor="white", zorder=3)
for j, i in rows.items():
    ax.axhline(i, color="#eeeeee", lw=1, zorder=1)
ax.set_yticks(list(rows.values())); ax.set_yticklabels([LABEL[j] for j in rows])
ax.set_xlim(1986, 2027); ax.set_ylim(-0.6, len(ORDER) - 0.4)
for k in ["expansion", "dismantling", "reallocation", "reform", "implementation", "annulment"]:
    m, c = MARK[k]; ax.scatter([], [], marker=m, color=c, s=70, label=k)
ax.legend(loc="upper left", fontsize=8, frameon=False, ncol=6, bbox_to_anchor=(0, 1.12))
ax.spines[["top", "right", "left"]].set_visible(False)
plt.figtext(0.5, 0.01, "Source: data/policy_coding/coastal_policy_timeline.csv. Direction coded as in the codebook. "
            "Spain's Real Decreto 668/2022 (expansion, 2022) was annulled by the Supreme Court in 2024 (black cross).",
            ha="center", fontsize=7, color="gray")
plt.tight_layout(rect=(0, 0.04, 1, 1))
plt.savefig(os.path.join(PLOTS, "fig12_coastal_policy_timeline.png"), dpi=200); plt.close()
print("Saved fig11_policy_density_intensity.png and fig12_coastal_policy_timeline.png")
