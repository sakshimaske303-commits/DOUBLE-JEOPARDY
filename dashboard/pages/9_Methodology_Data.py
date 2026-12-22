import streamlit as st
import pandas as pd
import sys
import os

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.append(PROJECT_ROOT)
from styles import apply_custom_style, PALETTE, show_image
from results import load as load_results, pct, source_label

apply_custom_style()

# Limitations text reads its numbers from the pipeline's CSVs (rewritten 2026-10-11).
R = load_results()
G = R["gov"]

st.markdown("<h1 style='text-align: center;'>METHODOLOGY & DATA</h1>", unsafe_allow_html=True)
st.markdown(
    "<h3 style='text-align: center; color: #67E8F9; font-weight: 400;'>Data, Reproducibility and Limitations</h3>",
    unsafe_allow_html=True,
)
st.markdown("---")

# Proof-of-work popovers: pulsing buttons that reveal a screenshot inline.
# Falls back to a quiet note if the PNG isn't in outputs/proof_screenshots/ yet.
st.markdown(f"""
<style>
    div[data-testid="stPopover"] button {{
        animation: proof-blink 1.8s ease-in-out infinite;
        border: 3px solid {PALETTE['navy']} !important;
        width: 32px !important;
        height: 32px !important;
        border-radius: 50% !important;
        padding: 0 !important;
        min-height: unset !important;
        min-width: unset !important;
        display: flex !important;
        align-items: center !important;
        justify-content: center !important;
    }}
    div[data-testid="stPopover"] button p {{
        margin: 0 !important;
        font-size: 0.95rem !important;
        line-height: 1 !important;
    }}
    @keyframes proof-blink {{
        0%, 100% {{ box-shadow: 0 0 0px rgba(34, 211, 238, 0); }}
        50% {{ box-shadow: 0 0 12px rgba(34, 211, 238, 0.85); }}
    }}
</style>
""", unsafe_allow_html=True)

PROOF_DIR = os.path.join(PROJECT_ROOT, "outputs", "proof_screenshots")

# Code screenshots (*_vscode.png) show an earlier version of the scripts and are not displayed.
def proof_popover(filename, caption):
    if filename.endswith("_vscode.png"):
        return
    path = os.path.join(PROOF_DIR, filename)
    with st.popover("Proof"):
        if os.path.exists(path):
            show_image(path, caption=caption)
        else:
            st.caption(f"Screenshot not added yet. Save it as `outputs/proof_screenshots/{filename}`.")

st.markdown("### Data Sources")

col1, col2 = st.columns(2)
with col1:
    r1a, r1b = st.columns([0.88, 0.12])
    with r1a:
        st.markdown("- **Named places**: OpenStreetMap")
    with r1b:
        proof_popover("04_canary_settlements_qgis.png", "Canary Islands OpenStreetMap settlement points in QGIS with the attribute table open. These named places (Santa Cruz de La Palma, San Telmo, El Muelle and others) are used for the named-places exposure measure.")
    st.markdown("- **Mangrove extent (1996/2010/2020)**: Global Mangrove Watch")
    r2a, r2b = st.columns([0.88, 0.12])
    with r2a:
        st.markdown("- **Coral reef extent**: WCMC / OpenStreetMap")
    with r2b:
        proof_popover("03_fiji_coral_qgis.png", "Fiji's cleaned coral reef layer in QGIS with the attribute table open: 196 reef features (Albert Reef, Cakaulevu and others). The same cleaning step caught the problem with the Maldives coral file described below.")
    st.markdown("- **Coral heat stress (1996–2020)**: NOAA Coral Reef Watch")
with col2:
    r3a, r3b = st.columns([0.88, 0.12])
    with r3a:
        st.markdown("- **Elevation**: DeltaDTM v1.1 bare-earth model (main), Copernicus DEM GLO-30 (comparison)")
    with r3b:
        proof_popover("02_seychelles_elevation_qgis.png", "Seychelles elevation (Copernicus DEM) in QGIS, in pseudocolor, with the Seychelles WDPA boundary on top. This is the surface model the bare-earth DeltaDTM results are compared with.")
    r5a, r5b = st.columns([0.88, 0.12])
    with r5a:
        st.markdown("- **Population**: WorldPop 2020")
        st.markdown("- **Buildings**: Overture Maps 2026-08-19.0 (OpenStreetMap, Google, Microsoft, Esri, IGN España)")
        st.markdown("- **Coastal setbacks**: Ley 22/1988 de Costas; Seychelles S.I. 91 of 2023; ICRZ Notification 2019; Maldivian island Land Use Plans (Gussmann and Hinkel 2021); Fijian regional plans (TLTB Greater West Regional Plan)")
        st.markdown("- **Coastal policy coding**: legal texts, official summaries and secondary sources for the five governments, coded by hand (data/policy_coding/, with codebook, sources and verification levels)")
    with r5b:
        proof_popover("05_population_exposure_vscode.png", "population_weighted_exposure.py open in VS Code — computes what % of each island's population (not just settlements) lives at or below the 1m sea-level-rise threshold.")
    r4a, r4b = st.columns([0.88, 0.12])
    with r4a:
        st.markdown("- **Protected areas**: World Database on Protected Areas (WDPA)")
    with r4b:
        proof_popover("01_canary_wdpa_qgis.png", "Canary Islands WDPA protected areas in QGIS over a satellite basemap (La Resbala, Las Lagunetas, Montes y Cumbre de Tenerife and others). This is the layer behind the coastal protected-area coverage.")

st.markdown("---")

st.markdown("### Mistakes I Caught Along the Way (click each one to open it)")

with st.expander("**Counting mangrove polygons is not measuring mangrove area**"):
    st.markdown("""
    My first comparison counted mangrove polygons, and it showed a 14.2% fall in Fiji between
    1996 and 2020. Before using it, I measured the area instead, in an equal-area projection, for
    all three years. The fall was not real. The classification had split the mangroves into polygons
    differently each year, but the mangroves themselves had not shrunk. The area stayed about the same.
    """)

with st.expander("**The Maldives coral file was not coral data**"):
    st.markdown("""
    My first coral reef file for the Maldives had 4,230 rows. When I opened it, I found columns like
    `cuisine`, `spa` and `payment:visa`. It was a general OpenStreetMap export that had never been
    filtered, not a reef layer. Keeping only features tagged `natural=reef` left 2,921 coral reef features.
    """)

rga, rgb = st.columns([0.94, 0.06])
with rga:
    with st.expander("**Protected area divided by land area did not work**"):
        st.markdown("""
        My first ratio of protected area to land area came out at 1,005.69 for Seychelles, which makes
        no sense. It happened because the calculation included the country's Exclusive Economic Zone,
        over a million km² of ocean. I now measure the share of a 10 km coastal zone around each island
        that is inside a protected area, with overlapping sites merged so nothing is counted twice.
        """)
with rgb:
    st.markdown("<div style='margin-top: 0.5rem;'></div>", unsafe_allow_html=True)
    proof_popover("06_wdpa_coastal_buffer_vscode.png", "wdpa_coastal_buffer.py open in VS Code — the fix for the Seychelles 1,005.69 EEZ bug, restricting WDPA area to a 10km coastal buffer per island.")

with st.expander("**Finding population data for Lakshadweep**"):
    st.markdown("""
    At first I had no population data for Lakshadweep. The only way I found to get it meant
    downloading a population raster for the whole of India. Later I found a smaller file, WorldPop's
    constrained, UN-adjusted 2020 dataset for India (~470MB rather than several gigabytes). I clipped
    it to Lakshadweep's boundary and added it to the population-weighted exposure analysis, alongside
    the other four islands.
    """)

st.markdown("---")

st.markdown("### Limitations")

hl1, hl2 = st.columns([0.94, 0.06])
with hl1:
    st.warning(f"""
    **Small sample size.** Four island groups have a usable protected-area record (Lakshadweep has none in the
    WDPA extract). A correlation across them would be r = {G['r']:.2f}, but removing Seychelles alone moves it to
    {G['loo_no_sey']:.2f}, so I report only the four values. They describe these islands; they are not a test that could generalise. My first version
    reported r = 0.965, p = 0.035. That came from counting overlapping sites twice and dividing by land area.
    """)
with hl2:
    proof_popover("07_governance_correlation_vscode.png", "governance_correlation_test.py open in VS Code — the correlation (r, interval, leave-one-out) behind the descriptive H3 governance comparison.")

st.warning("""
**Setbacks are measured from the island outline, not the legal line.** I measured distances to the edge of the
island polygons, not to the high water mark or vegetation line, so they can be off by some tens of metres, and the
coverage shares move with that: with the line 10 m inland they roughly double on the atolls. I did not observe permits
or enforcement. The Lakshadweep and Maldivian widths come from secondary sources,
Fiji's buildings come from OpenStreetMap only, and many low buildings in Seychelles and Fiji sit on DeltaDTM cells
below 0 m, so every setback number is also reported without them.
""")

st.warning("""
**I coded the policies alone.** Every coded value has its legal basis, source and verification level, so anyone
can recheck it. "Not found" is coded 0, but that does not prove a rule does not exist: I first coded the Maldivian
and Fijian setbacks as "not found", and both were later found in published sources. The Lakshadweep and Maldivian
setbacks and the Maldivian changes of 2024–2025 come from secondary sources, and the legal force of Fiji's 30 m line
is unclear.
""")

st.info("""
**Uneven data depth.** The Canary Islands have no coral or mangrove data, and I checked that this is real.
They are subtropical volcanic islands in the Atlantic, outside the usual range of corals and mangroves. I
recorded the gap instead of filling it with a substitute or an estimate. Lakshadweep population data, missing
at first for the reason described above, was found later and is now included in the population-weighted
exposure analysis.
""")

_pop = pd.read_csv(os.path.join(PROJECT_ROOT, "data", "population_weighted_exposure_by_source.csv"))
_cov = _pop[_pop["elevation_source"] == R["primary"]].set_index("island")["pct_pop_covered"]
st.error(f"""
**Elevation is an approximation, not a flood model.** Heights from {source_label(R['primary'])} are above the
EGM2008 geoid, which I treat as mean sea level. DeltaDTM's error against airborne lidar is about 0.4–0.5 m. Tides,
surge and waves are not modelled. Population with a usable elevation ranges from {_cov.min():.1f}% ({_cov.idxmin()})
to {_cov.max():.1f}% ({_cov.idxmax()}). People on cells with no elevation are reported, not assumed safe.
""")

st.markdown("---")

dd1, dd2 = st.columns([0.94, 0.06])
with dd1:
    st.markdown("### Download the Data")
with dd2:
    st.markdown("<div style='margin-top: 1.6rem;'></div>", unsafe_allow_html=True)
    proof_popover("08_compound_vulnerability_score_vscode.png", "compound_vulnerability_score.py open in VS Code — the script that computes the compound score (people at or below 1 m + change in reef heat stress) and produces this CSV.")

try:
    df = pd.read_csv(os.path.join(PROJECT_ROOT, "data", "compound_vulnerability_scores.csv"))
    st.dataframe(df, use_container_width=True)
    csv = df.to_csv(index=False).encode("utf-8")
    st.download_button("Download Compound Vulnerability Scores (CSV)", csv,
                        "double_jeopardy_vulnerability_scores.csv", "text/csv")
except FileNotFoundError:
    st.markdown("*(Data file not found. Check the path.)*")

st.markdown("---")
st.markdown(
    "<p class='caption-text' style='text-align:center;'>DOUBLE JEOPARDY: Are Coastal Setbacks Drawn Where Low-Lying Buildings Stand? Comparing Five Island Jurisdictions</p>",
    unsafe_allow_html=True,
)