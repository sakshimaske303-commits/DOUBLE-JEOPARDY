import streamlit as st
import sys
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # .../dashboard
ROOT_DIR = os.path.dirname(BASE_DIR)                                     # repo root
sys.path.append(BASE_DIR)
from styles import apply_custom_style, PALETTE, show_image
from results import load as load_results, pct

R = load_results()
_P = R["primary"]

st.set_page_config(page_title="Ocean Physics & Reef Biogeography — DOUBLE JEOPARDY", layout="wide")
apply_custom_style()

st.markdown("<h1 style='text-align: center;'>DOUBLE JEOPARDY: THE PHYSICS AND THE BIOGEOGRAPHY</h1>", unsafe_allow_html=True)
st.markdown(
    f"<h3 style='text-align: center; color: {PALETTE['navy']}; font-weight: 400;'>"
    "How Sea Level Exposure and Coastal Ecosystems Interact</h3>",
    unsafe_allow_html=True,
)
st.markdown("---")

# ============================================================
# DIAGRAM
# ============================================================
IMG_PATH = os.path.join(ROOT_DIR, "outputs", "plots", "imgg1.png")
col_a, col_b, col_c = st.columns([0.2, 5.9, 0.2])
with col_b:
    if os.path.exists(IMG_PATH):
        show_image(IMG_PATH)
    else:
        st.warning("Diagram not found at outputs/plots/imgg1.png")
    st.markdown(
        f"<p style='text-align:center; color:{PALETTE['text_muted']}; font-size:0.85rem; margin-top:6px;'>"
        "A concept sketch of the two threats, not a result. The \"risk reversal\" panel shows an idea I started with. "
        "What I found is a near tie between Seychelles and the Maldives at equal weights, with the top island depending on the weighting, "
        "and I measured reef heat stress, not reef decline or wave energy.</p>",
        unsafe_allow_html=True,
    )

st.markdown("---")

# ============================================================
# SECTION 1 — TWO PHYSICAL DRIVERS OF SEA-LEVEL RISE
# ============================================================
st.markdown("### Sea Level Rises for Two Separate Physical Reasons")

st.markdown("""
The exposure half of Double Jeopardy's risk score comes from global sea-level rise. That rise is
not one process. It is two, and they are physically independent. The first is **thermal expansion
(the steric component)**. When ocean water warms, it takes up more space, because a fluid's volume
grows with temperature while its mass stays the same:
""")

st.latex(r"\frac{\Delta V}{V} = \alpha \, \Delta T")

st.markdown(f"""
where **α** is seawater's coefficient of thermal expansion, how much it expands for each degree of
warming. The second is **land-ice melt (the eustatic component)**. When glaciers and ice sheets on
land lose mass, they add new water to the ocean instead of expanding the water already there. Both
raise the level that the Physical Exposure page measures against. On a bare-earth elevation model,
{pct(R['people'][('maldives', _P)])} of the Maldives' people and {pct(R['people'][('lakshadweep', _P)])}
of Lakshadweep's live on land at or below 1 m, against {pct(R['people'][('canary', _P)])} in the
volcanic, high-relief Canary Islands.
""")

st.markdown("---")

# ============================================================
# SECTION 2 — CORAL REEFS AS BIOGEOGRAPHIC BUFFERS
# ============================================================
st.markdown("### A Reef Protects the Coast Only While It Stays Healthy")

st.markdown("""
A coral reef is split into zones, its **biogeographic zonation**: the fore-reef, the reef crest and
the lagoon. Each zone has its own corals and other species, suited to the waves and light there. This
complex structure is why a healthy reef crest is so good at **breaking up incoming wave energy** before
the waves reach the shore. In the diagram above, the waves behind a healthy reef look different from the
smoother waves reaching a bleached reef whose structure has broken down. Long heat stress causes coral
bleaching, when the coral loses the algae that give it its color and much of its energy. If it lasts,
the living structure that breaks the waves can break down, and the shore behind it loses a natural
defense. This project measures the heat stress only, not bleaching, reef structure or wave energy.
""")

st.markdown("---")

# ============================================================
# SECTION 3 — WHY BOTH HALVES OF THE SCORE MATTER
# ============================================================
st.markdown("### Why the Score Needs Both Halves")

st.markdown(f"""
The two halves do not have to point the same way, and here they mostly do not. The **Maldives** has
by far the largest share of people at or below 1 m ({pct(R['people'][('maldives', _P)])}), but one of the
smallest rises in reef heat stress of the four reef groups
(+{R['coral_change'][('maldives', 'reef_cells')]:.2f} °C-weeks between 1996–2000 and 2016–2020).
**Seychelles** has the largest rise (+{R['coral_change'][('seychelles', 'reef_cells')]:.2f} °C-weeks) but far fewer
people at or below 1 m ({pct(R['people'][('seychelles', _P)])}). So which of them counts as "most vulnerable"
depends on how the two halves are weighted. The Compound Vulnerability page shows this. Risk does not
come from ocean physics alone. It depends on physical exposure *and* on the state of the reef that
stands between that exposure and the shore.
""")

st.markdown("---")
st.markdown(
    f"<p style='text-align:center; color:{PALETTE['text_muted']}; font-size:0.85rem;'>DOUBLE JEOPARDY: the ocean physics and reef biogeography behind the risk score</p>",
    unsafe_allow_html=True,
)
