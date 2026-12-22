"""Study-area figure built from the project's own data (added 2026-10-10)."""
import os

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Polygon as MplPolygon
from matplotlib.collections import PatchCollection

OUT = "outputs/plots/study_area_map.png"
ISLANDS = [("maldives", "Maldives", "Indian Ocean"), ("lakshadweep", "Lakshadweep (India)", "Arabian Sea"),
           ("seychelles", "Seychelles", "Western Indian Ocean"), ("fiji", "Fiji", "South Pacific"),
           ("canary", "Canary Islands (Spain)", "Eastern Atlantic")]
LAYERS = {
    "land": "data/boundaries_v2/{}_islands_v2.gpkg",
    "coral": "data/ecosystem_buffers/{}_coral_clean.gpkg",
    "mangrove": "data/mangroves/gmw_2020_by_island/{}_mangroves_2020.gpkg",
}
STYLE = {"land": dict(facecolor="#e8e2d0", edgecolor="#333333", linewidth=0.6),
         "coral": dict(facecolor="#f08080", edgecolor="#c0392b", linewidth=0.5, alpha=0.9),
         # mangrove patches are small at this scale, so a thick outline keeps them visible
         "mangrove": dict(facecolor="#2e8b57", edgecolor="#145a32", linewidth=1.6)}
# a few main islands or capitals, to orient readers
PLACES = {"maldives": [(73.51, 4.18, "Malé")], "lakshadweep": [(72.64, 10.57, "Kavaratti")],
          "seychelles": [(55.47, -4.68, "Mahé")], "fiji": [(178.0, -17.85, "Viti Levu"), (179.2, -16.55, "Vanua Levu")],
          "canary": [(-16.6, 28.27, "Tenerife"), (-15.6, 27.95, "Gran Canaria"), (-13.65, 29.0, "Lanzarote", (-62, 6))]}


def load_rings(path):
    """List of polygons, each a list of (N, 2) lon/lat arrays (exterior first)."""
    import geopandas as gpd
    if not os.path.exists(path):
        return []
    gdf = gpd.read_file(path).to_crs(epsg=4326)
    out = []
    for geom in gdf.geometry:
        if geom is None or geom.is_empty:
            continue
        for poly in getattr(geom, "geoms", [geom]):
            if poly.geom_type != "Polygon":
                continue
            out.append([np.asarray(poly.exterior.coords)[:, :2]] + [np.asarray(i.coords)[:, :2] for i in poly.interiors])
    return out


def load_points(path):
    import geopandas as gpd
    gdf = gpd.read_file(path).to_crs(epsg=4326)
    pts = np.array([(g.centroid.x, g.centroid.y) for g in gdf.geometry if g is not None])
    if "fiji" in path:  # 6 points stored at ~0 deg longitude; see dem_sampling.fix_antimeridian_lon
        bad = np.abs(pts[:, 0]) < 10
        pts[bad, 0] = np.where(pts[bad, 0] + 180 > 180, pts[bad, 0] - 180, pts[bad, 0] + 180)
    return pts


def wrap(arr, island):
    if island == "fiji":
        arr = arr.copy()
        arr[:, 0] = np.where(arr[:, 0] < 0, arr[:, 0] + 360, arr[:, 0])
    return arr


def nice_step(span, max_ticks=5):
    for s in [0.1, 0.25, 0.5, 1, 2, 2.5, 5]:
        if span / s <= max_ticks:
            return s
    return 10


def lon_label(v):
    v = ((v + 180) % 360) - 180
    if abs(abs(v) - 180) < 1e-9:
        return "180°"
    return f"{abs(v):g}°{'E' if v >= 0 else 'W'}"


def lat_label(v):
    return f"{abs(v):g}°{'N' if v >= 0 else 'S'}"


def draw_panel(ax, island, title, basin, loaders):
    rings_by_layer = {k: [[wrap(r, island) for r in poly] for poly in loaders["rings"](p.format(island))]
                      for k, p in LAYERS.items()}
    for k in ["land", "mangrove", "coral"]:
        patches = [MplPolygon(poly[0], closed=True) for poly in rings_by_layer[k]]
        if patches:
            ax.add_collection(PatchCollection(patches, **STYLE[k]))
    pts = wrap(loaders["points"](f"data/settlements/{island}_settlements_clean.gpkg"), island)
    ax.scatter(pts[:, 0], pts[:, 1], s=0.5, color="#1f3b73", alpha=0.35, zorder=3, linewidths=0)
    for lon, lat, name, *off in PLACES.get(island, []):
        x = lon + 360 if (island == "fiji" and lon < 0) else lon
        ax.annotate(name, (x, lat), xytext=off[0] if off else (6, 4), textcoords="offset points", fontsize=8, fontstyle="italic", zorder=5,
                    bbox=dict(fc="white", ec="none", alpha=0.7, pad=0.5))

    # Extent from the settlement points (land files can contain large clipping
    # polygons, e.g. OSM land polygons around the antimeridian for Fiji).
    (x0, y0), (x1, y1) = pts.min(0), pts.max(0)
    padx, pady = (x1 - x0) * 0.06 + 0.05, (y1 - y0) * 0.06 + 0.05
    ax.set_xlim(x0 - padx, x1 + padx)
    ax.set_ylim(y0 - pady, y1 + pady)
    lat_mid = (y0 + y1) / 2
    ax.set_aspect(1 / np.cos(np.radians(lat_mid)))
    ax.set_facecolor("#d9eaf5")

    xs, ys = nice_step(x1 - x0 + 2 * padx, 2), nice_step(y1 - y0 + 2 * pady, 6)
    xt = np.arange(np.ceil((x0 - padx) / xs) * xs, x1 + padx, xs)
    yt = np.arange(np.ceil((y0 - pady) / ys) * ys, y1 + pady, ys)
    ax.set_xticks(xt)
    ax.set_xticklabels([lon_label(v) for v in xt], fontsize=7)
    ax.set_yticks(yt)
    ax.set_yticklabels([lat_label(v) for v in yt], fontsize=7)
    ax.grid(color="white", linewidth=0.5)

    # scale bar (km), placed bottom-left
    km_per_deg = 111.32 * np.cos(np.radians(lat_mid))
    span_km = (x1 - x0 + 2 * padx) * km_per_deg
    bar_km = [v for v in [5, 10, 20, 25, 50, 100, 200, 250, 500] if v <= span_km / 4][-1]
    # scale bar and north arrow in axes fraction, inside the frame, bottom right
    (ax0, ax1), (ay0, ay1) = ax.get_xlim(), ax.get_ylim()
    bw = bar_km / km_per_deg
    bx, by = ax1 - (ax1 - ax0) * 0.06 - bw, ay0 + (ay1 - ay0) * 0.05
    ax.plot([bx, bx + bw], [by, by], color="black", linewidth=2.5, zorder=6)
    ax.text(bx + bw / 2, by + (ay1 - ay0) * 0.02, f"{bar_km} km", ha="center", fontsize=7, zorder=6,
            bbox=dict(fc="white", ec="none", alpha=0.7, pad=0.5))
    ax.annotate("N", xy=(0.06, 0.95), xytext=(0.06, 0.83), xycoords="axes fraction",
                ha="center", fontsize=9, fontweight="bold", arrowprops=dict(arrowstyle="-|>", color="black"))
    ax.set_title(f"{title}\n{basin} · {len(pts)} OSM named places", fontsize=9.5)


def make_figure(loaders):
    fig, axes = plt.subplots(2, 3, figsize=(15, 10))
    for ax, (island, title, basin) in zip(axes.flat, ISLANDS):
        draw_panel(ax, island, title, basin, loaders)
    leg = axes.flat[-1]
    leg.axis("off")
    for label, key in [("Land (OSM coastline, validated)", "land"), ("Coral reef (mapped)", "coral"),
                       ("Mangrove (GMW 2020)", "mangrove")]:
        leg.add_patch(plt.Rectangle((0, 0), 0, 0, label=label, **{k: v for k, v in STYLE[key].items() if k != "linewidth"}))
    leg.scatter([], [], s=12, color="#1f3b73", alpha=0.5, label="Named place (OpenStreetMap)")
    leg.legend(loc="center", fontsize=10, frameon=False, title="Study areas, WGS84", title_fontsize=11)
    fig.suptitle("DOUBLE JEOPARDY study areas: five island groups in three ocean basins", fontsize=14, fontweight="bold")
    fig.text(0.5, 0.01, "Sources: OpenStreetMap contributors (ODbL); Global Mangrove Watch v3 (Bunting et al. 2022); "
             "coral layers as listed in DATA_SOURCES_AND_LICENSES.md. Scale bars differ between panels.", ha="center", fontsize=8, color="gray")
    plt.tight_layout(rect=(0, 0.02, 1, 0.96))
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    fig.savefig(OUT, dpi=200)
    plt.close(fig)
    print(f"Saved: {OUT}")


if __name__ == "__main__":
    make_figure({"rings": load_rings, "points": load_points})
