import streamlit as st
import streamlit.components.v1 as components
import sys
import os

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.append(PROJECT_ROOT)
from styles import apply_custom_style, PALETTE, show_image
from results import load as load_results, pct, source_label

apply_custom_style()

# Observations read from the pipeline's CSVs via dashboard/results.py (rewritten 2026-10-11).
R = load_results()
P = R["primary"]

st.markdown("<h1 style='text-align: center;'>INTERACTIVE MAPS &amp; PLOTS</h1>", unsafe_allow_html=True)
st.markdown(
    "<h3 style='text-align: center; color: #1b4332; font-weight: 400;'>Explore the Maps and the Main Charts Yourself</h3>",
    unsafe_allow_html=True,
)
st.markdown("---")

MAP_SERVER_BASE = "https://sakshimaske303-commits.github.io/DOUBLE-JEOPARDY/dashboard/static"

# ============ SLR EXPOSURE ============


def slr_obs(k):
    at, total, _ = R["places_n"][(k, P)]
    return (f"{pct(R['places'][(k, P)])} of named places with a usable elevation ({at:,} of {total:,}) are at or "
            f"below 1 m on {source_label(P)}; {pct(R['people'][(k, P)], 2)} of people "
            f"({R['people_n'][(k, P)]:,.0f}) live at or below 1 m. On the Copernicus surface model the shares "
            f"are {pct(R['places'][(k, 'copernicus')])} and {pct(R['people'][(k, 'copernicus')], 2)}.")


SLR_DATA = {R["label"][k]: {"folder": f"{k}_slr_exposure_webmap", "observation": slr_obs(k)}
            for k in ("maldives", "lakshadweep", "seychelles", "fiji", "canary")}

st.markdown("### Sea-Level-Rise Exposure Maps")

st.markdown(f"""
<div style="background: {PALETTE['card_bg']}; border-radius: 10px; padding: 14px; margin-bottom: 14px;">
    <p style="color: {PALETTE['navy']}; font-weight: 700; font-size: 0.85rem; margin-bottom: 8px;">MAP LEGEND</p>
    <p style="color: {PALETTE['text_dark']}; font-size: 0.9rem; margin: 0;">
        Red: named place at or below 1 m &nbsp;|&nbsp; Yellow: above 1 m &nbsp;|&nbsp;
        Points with no usable elevation are shown separately and left out of the share.
    </p>
</div>
""", unsafe_allow_html=True)

selected_island_slr = st.selectbox("Select Island", list(SLR_DATA.keys()), key="slr_select")
info = SLR_DATA[selected_island_slr]
components.iframe(src=f"{MAP_SERVER_BASE}/{info['folder']}/index.html", height=550, scrolling=True)
st.markdown(f"""
<div style="background: {PALETTE['card_bg']}; border-left: 5px solid {PALETTE['cyan']};
            border-radius: 10px; padding: 14px; margin-top: 12px;">
    <p style="color: {PALETTE['navy']}; font-weight: 700; font-size: 0.85rem; text-transform: uppercase; margin-bottom: 6px;">Key Observation</p>
    <p style="color: {PALETTE['text_dark']}; margin: 0; font-size: 0.95rem;">{info['observation']}</p>
</div>
""", unsafe_allow_html=True)

st.markdown("---")

# ============ ECOSYSTEM BUFFER ============
ECO_DATA = {
    "Maldives": {
        "folder": "maldives_ecosystem_buffer_webmap",
        "observation": "Mangroves, coral reef and the island boundary are shown. The Maldives has a lot of coral reef, a small mangrove area (about 1 km²) and 93 WDPA records, which are counted in the analysis but not drawn here.",
        "layers": ["mangroves", "coral", "boundary"],
    },
    "Fiji": {
        "folder": "fiji_ecosystem_buffer_webmap",
        "observation": "Mangroves, coral reef and the island boundary are shown. Fiji has by far the largest mangrove extent (488 km²) and 126 WDPA records, 102 of them Locally Managed Marine Areas, which are counted in the analysis but not drawn here.",
        "layers": ["mangroves", "coral", "boundary"],
    },
    "Seychelles": {
        "folder": "seychelles_ecosystem_buffer_webmap",
        "observation": "Mangroves, coral reef and the island boundary are shown. Seychelles has the largest rise in reef heat stress of the five groups and the most protected coastal zone. At equal weights it is just ahead of the Maldives on the compound score.",
        "layers": ["mangroves", "coral", "boundary"],
    },
    "Lakshadweep": {
        "folder": "lakshadweep_ecosystem_buffer_webmap",
        "observation": "Only coral reefs are mapped here. There are no mangroves, and I confirmed this in more than one data source. WDPA protected-area data was not available for Lakshadweep, which is not the same as confirming there are no protected areas.",
        "layers": ["coral", "boundary"],
    },
    "Canary Islands": {
        "folder": "canary_ecosystem_buffer_webmap",
        "observation": "Only the island boundary is shown. There are no mangroves or coral reefs, which fits the Canary Islands' subtropical, volcanic Atlantic setting. Protected areas are counted in the analysis but not drawn here.",
        "layers": ["boundary"],
    },
}

LEGEND_ITEMS = {
    "mangroves": ("Pink", "Mangrove Forests (2020)"),
    "coral": ("Bright Yellow", "Coral Reefs"),
    "wdpa": ("Sky Blue Outline", "Protected Areas (WDPA)"),
    "boundary": ("Green Outline", "Island Boundary"),
}

st.markdown("### Ecosystem Buffer Overview Maps")
st.caption("Protected-area outlines (WDPA) are not drawn on these maps, because the WDPA terms of use do not allow the data to be shared publicly. The coverage figures elsewhere in the dashboard still use them.")

selected_island_eco = st.selectbox("Select Island", list(ECO_DATA.keys()), key="eco_select")
info2 = ECO_DATA[selected_island_eco]

present_layers = info2["layers"]
legend_html = " &nbsp;|&nbsp; ".join(
    f"{LEGEND_ITEMS[layer][0]}: {LEGEND_ITEMS[layer][1]}"
    for layer in present_layers
)

st.markdown(f"""
<div style="background: {PALETTE['card_bg']}; border-radius: 10px; padding: 14px; margin-bottom: 14px;">
    <p style="color: {PALETTE['navy']}; font-weight: 700; font-size: 0.85rem; margin-bottom: 8px;">MAP LEGEND: {selected_island_eco}</p>
    <p style="color: {PALETTE['text_dark']}; font-size: 0.9rem; margin: 0;">{legend_html}</p>
</div>
""", unsafe_allow_html=True)

components.iframe(
    src=f"{MAP_SERVER_BASE}/{info2['folder']}/index.html",
    height=550,
    scrolling=True,
)

st.markdown(f"""
<div style="background: {PALETTE['card_bg']}; border-left: 5px solid {PALETTE['mint']};
            border-radius: 10px; padding: 14px; margin-top: 12px;">
    <p style="color: {PALETTE['navy']}; font-weight: 700; font-size: 0.85rem; text-transform: uppercase; margin-bottom: 6px;">Key Observation</p>
    <p style="color: {PALETTE['text_dark']}; margin: 0; font-size: 0.95rem;">{info2['observation']}</p>
</div>
""", unsafe_allow_html=True)

st.markdown("---")

# ============ SETTLEMENT ENCROACHMENT ============
ENCROACH_DATA = {
    "Seychelles": {
        "folder": "seychelles_settlement_encroachment_webmap",
        "observation": "On land pixels only, Seychelles shows no rise in the built-up index between 2016 and 2024 (mean change close to zero). My earlier version reported a large rise, but that came from ocean pixels in the bounding box.",
    },
    "Maldives": {
        "folder": "maldives_settlement_encroachment_webmap",
        "observation": "The only clear rise of the three. The built-up index on land rose a little between 2016 and 2024, mostly around the Malé urban area.",
    },
    "Fiji": {
        "folder": "fiji_settlement_encroachment_webmap",
        "observation": "No rise in the built-up index on land between 2016 and 2024.",
    },
}

st.markdown("### Settlement Encroachment Maps (2016 → 2024)")
st.markdown(f"""
<div style="background: {PALETTE['card_bg']}; border-radius: 10px; padding: 14px; margin-bottom: 14px;">
    <p style="color: {PALETTE['navy']}; font-weight: 700; font-size: 0.85rem; margin-bottom: 8px;">MAP LEGEND</p>
    <p style="color: {PALETTE['text_dark']}; font-size: 0.9rem; margin: 0;">
        Red: strongest relative NDBI increase (top 15% of that island's own pixels) &nbsp;|&nbsp;
        Blue: strongest relative decrease
    </p>
    <p style="color: {PALETTE['text_muted']}; font-size: 0.8rem; margin: 8px 0 0 0; font-style: italic;">
        This map is only for exploring. It shows where the built-up signal shifted most, not a precise area total.
        The measured change on land, with intervals, is in the table on the Governance & Encroachment page.
    </p>
</div>
""", unsafe_allow_html=True)

selected_island_encroach = st.selectbox("Select Island", list(ENCROACH_DATA.keys()), key="encroach_select")
info3 = ENCROACH_DATA[selected_island_encroach]
components.iframe(
    src=f"{MAP_SERVER_BASE}/{info3['folder']}/index.html",
    height=550,
    scrolling=True,
)
st.markdown(f"""
<div style="background: {PALETTE['card_bg']}; border-left: 5px solid {PALETTE['risk']};
            border-radius: 10px; padding: 14px; margin-top: 12px;">
    <p style="color: {PALETTE['navy']}; font-weight: 700; font-size: 0.85rem; text-transform: uppercase; margin-bottom: 6px;">Key Observation</p>
    <p style="color: {PALETTE['text_dark']}; margin: 0; font-size: 0.95rem;">{info3['observation']}</p>
</div>
""", unsafe_allow_html=True)
st.caption("Built from per-pixel Sentinel-2 NDBI rasters (2016 vs. 2024), clipped to my own validated island boundaries. It goes with the table on the Governance & Encroachment page; it does not replace the numbers there.")

st.markdown("---")

# ============ MANGROVE TREND ============
MANGROVE_TREND_IMAGES = {
    "Fiji": "fiji_mangrove_trend.png",
    "Seychelles": "seychelles_mangrove_trend.png",
    "Maldives": "maldives_mangrove_trend.png",
}

st.markdown("### Mangrove Extent Trend Maps (1996 / 2010 / 2020)")

selected_island_mangrove = st.selectbox("Select Island", list(MANGROVE_TREND_IMAGES.keys()), key="mangrove_select")
image_path = os.path.join(PROJECT_ROOT, "dashboard", "static", MANGROVE_TREND_IMAGES[selected_island_mangrove])
show_image(image_path)

st.markdown(f"""
<div style="background: {PALETTE['card_bg']}; border-left: 5px solid {PALETTE['mint']};
            border-radius: 10px; padding: 10px 14px; margin-top: 10px;">
    <p style="color: {PALETTE['text_muted']}; margin: 0; font-size: 0.82rem; font-style: italic;">
        Note: the older polygon datasets are shown here as a static image. You can explore the trend itself
        as an interactive chart on the Explore Trends page.
    </p>
</div>
""", unsafe_allow_html=True)

st.markdown("---")

# ============ INTERACTIVE PLOTS ============
st.markdown("### Interactive Plots")
st.markdown(f"""
<div style="background: {PALETTE['card_bg']}; border-radius: 10px; padding: 14px; margin-bottom: 14px;">
    <p style="color: {PALETTE['text_dark']}; font-size: 0.9rem; margin: 0;">
        The four main charts. You can hover over them and switch lines on and off, instead of looking at a flat image.
    </p>
</div>
""", unsafe_allow_html=True)

PLOTS = {
    "Compound Vulnerability Score": "compound_vulnerability_score.html",
    "Coral Thermal Stress Trends": "coral_thermal_stress_trends.html",
    "Weighting Sensitivity Curve": "weighting_sensitivity_curve.html",
    "Coastal Setback Coverage": "setback_coverage_curve.html",
}

plot_choice = st.selectbox("Select a chart", list(PLOTS.keys()), key="plot_select")
plot_path = os.path.join(PROJECT_ROOT, "outputs", "plots", "interactive", PLOTS[plot_choice])
if os.path.exists(plot_path):
    with open(plot_path, "r", encoding="utf-8") as f:
        plot_html = f.read()
    components.html(plot_html, height=600, scrolling=True)
else:
    st.warning("Chart file not found.")

st.markdown("---")
st.markdown(
    "<p class='caption-text' style='text-align:center;'>DOUBLE JEOPARDY. Ecosystem buffer and sea-level-rise "
    "exposure maps built in Python (folium); plots built with Plotly</p>",
    unsafe_allow_html=True,
)