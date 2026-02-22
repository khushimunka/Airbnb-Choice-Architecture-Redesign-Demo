
import streamlit as st
import pandas as pd

st.set_page_config(page_title="Airbnb Choice Architecture Redesign", layout="wide")

st.title("Airbnb Choice Architecture Redesign")
st.write("This prototype demonstrates how choice architecture affects consumer decisions.")

# -----------------------------
# Helpers
# -----------------------------
def compute_total(nightly, nights, cleaning, service, tax_pct):
    base = nightly * nights
    subtotal = base + cleaning + service
    tax = subtotal * (tax_pct / 100.0)
    total = subtotal + tax
    eff_per_night = total / nights if nights else 0.0
    fee_share = ((cleaning + service + tax) / total) * 100 if total else 0.0
    return {
        "base": base,
        "cleaning": cleaning,
        "service": service,
        "tax": tax,
        "total": total,
        "eff_per_night": eff_per_night,
        "fee_share": fee_share,
    }

def money(x):
    return f"{x:,.0f}"

BADGE_EXPLAINERS = {
    "Guest favourite": "High ratings and reliability signals. Helpful shortcut, but not a guarantee of fit.",
    "Superhost": "Host reliability cue. Builds trust quickly, but still verify rules and cancellation terms.",
    "Rare find": "High-demand cue. Can create urgency and shorten deliberation time.",
}

CXL_EXPLAINERS = {
    "Flexible": "Lower perceived risk. Easy to reverse later.",
    "Moderate": "Some constraints. Users should check deadlines carefully.",
    "Strict": "High downside if plans change. Needs stronger attention before committing.",
}

# -----------------------------
# Sidebar controls
# -----------------------------
with st.sidebar:
    st.header("Stay parameters")
    currency = st.selectbox("Currency", ["₹", "$", "€", "£"], index=0)
    nights = st.slider("Nights", 1, 14, 3)
    tax_pct = st.slider("Tax percent", 0, 28, 12)

    st.divider()
    st.header("Listings (editable)")

    st.subheader("Option A")
    a_title = st.text_input("A title", "Cozy Studio in Central Area")
    a_badge = st.selectbox("A badge", list(BADGE_EXPLAINERS.keys()), index=0)
    a_scarcity = st.toggle("A show scarcity cue (Typical Flow)", value=True)
    a_instant = st.selectbox("A booking path", ["Instant Book", "Request to Book"], index=0)
    a_cxl = st.selectbox("A cancellation policy", ["Flexible", "Moderate", "Strict"], index=0)
    a_nightly = st.number_input("A nightly price", min_value=0.0, value=4500.0, step=100.0)
    a_clean = st.number_input("A cleaning fee", min_value=0.0, value=900.0, step=50.0)
    a_service = st.number_input("A service fee", min_value=0.0, value=700.0, step=50.0)

    st.subheader("Option B")
    b_title = st.text_input("B title", "Spacious 1BHK in Quiet Neighbourhood")
    b_badge = st.selectbox("B badge", list(BADGE_EXPLAINERS.keys()), index=1)
    b_scarcity = st.toggle("B show scarcity cue (Typical Flow)", value=False)
    b_instant = st.selectbox("B booking path", ["Instant Book", "Request to Book"], index=1)
    b_cxl = st.selectbox("B cancellation policy", ["Flexible", "Moderate", "Strict"], index=1)
    b_nightly = st.number_input("B nightly price", min_value=0.0, value=4200.0, step=100.0)
    b_clean = st.number_input("B cleaning fee", min_value=0.0, value=1300.0, step=50.0)
    b_service = st.number_input("B service fee", min_value=0.0, value=800.0, step=50.0)

    st.subheader("Option C")
    c_title = st.text_input("C title", "Premium Apartment with View")
    c_badge = st.selectbox("C badge", list(BADGE_EXPLAINERS.keys()), index=2)
    c_scarcity = st.toggle("C show scarcity cue (Typical Flow)", value=True)
    c_instant = st.selectbox("C booking path", ["Instant Book", "Request to Book"], index=0)
    c_cxl = st.selectbox("C cancellation policy", ["Flexible", "Moderate", "Strict"], index=2)
    c_nightly = st.number_input("C nightly price", min_value=0.0, value=4800.0, step=100.0)
    c_clean = st.number_input("C cleaning fee", min_value=0.0, value=500.0, step=50.0)
    c_service = st.number_input("C service fee", min_value=0.0, value=650.0, step=50.0)

# -----------------------------
# Compute totals for each option
# -----------------------------
A = compute_total(a_nightly, nights, a_clean, a_service, tax_pct)
B = compute_total(b_nightly, nights, b_clean, b_service, tax_pct)
C = compute_total(c_nightly, nights, c_clean, c_service, tax_pct)

options = {
    "A": {
        "title": a_title, "badge": a_badge, "scarcity": a_scarcity,
        "booking": a_instant, "cxl": a_cxl, **A,
        "nightly": a_nightly
    },
    "B": {
        "title": b_title, "badge": b_badge, "scarcity": b_scarcity,
        "booking": b_instant, "cxl": b_cxl, **B,
        "nightly": b_nightly
    },
    "C": {
        "title": c_title, "badge": c_badge, "scarcity": c_scarcity,
        "booking": c_instant, "cxl": c_cxl, **C,
        "nightly": c_nightly
    }
}

def render_listing_card(key, mode="typical"):
    """
    mode = "typical" or "redesign"
    Typical: badge + possible scarcity, nightly highlighted, booking friction not explained, totals can be hidden until reveal
    Redesign: totals default, badge explained, scarcity neutralised, booking path explained neutrally
    """
    o = options[key]
    st.markdown(f"### {key}. {o['title']}")

    # Badge
    st.write(f"Badge: **{o['badge']}**")
    if mode == "redesign":
        st.caption(BADGE_EXPLAINERS.get(o["badge"], ""))

    # Scarcity cue
    if mode == "typical" and o["scarcity"]:
        st.warning("High demand. Limited availability for your dates.")
    if mode == "redesign" and o["scarcity"]:
        st.info("Demand note: This listing often books quickly. Consider comparing at least one alternative before confirming.")

    # Booking path
    if mode == "typical":
        if o["booking"] == "Instant Book":
            st.write("Booking: Instant Book")
        else:
            st.write("Booking: Request to Book")
    else:
        if o["booking"] == "Instant Book":
            st.write("Booking path: **Instant Book** (immediate confirmation, lower friction)")
        else:
            st.write("Booking path: **Request to Book** (host review, waiting time, possible rejection)")

    # Cancellation policy
    st.write(f"Cancellation: **{o['cxl']}**")
    if mode == "redesign":
        st.caption(CXL_EXPLAINERS.get(o["cxl"], ""))

    # Price display
    if mode == "typical":
        st.info(f"Displayed price: {currency}{money(o['nightly'])} per night")
    else:
        st.success(
            f"Total for {nights} nights: {currency}{money(o['total'])}  "
            f"(effective {currency}{money(o['eff_per_night'])}/night, fee share {o['fee_share']:.1f}%)"
        )
        st.write(
            f"Breakdown: base {currency}{money(o['base'])}, "
            f"cleaning {currency}{money(o['cleaning'])}, "
            f"service {currency}{money(o['service'])}, "
            f"tax {currency}{money(o['tax'])}"
        )

# -----------------------------
# Tabs
# -----------------------------
tab1, tab2 = st.tabs(["Typical Booking Flow", "Redesigned Booking Flow"])

# -----------------------------
# Tab 1: Typical flow
# -----------------------------
with tab1:
    st.header("Typical Booking Flow")
    st.write(
        "This simulates a decision environment where attention is drawn to badges, scarcity cues, and nightly prices. "
        "Full comparability arrives later, after the user already forms preference."
    )

    col1, col2, col3 = st.columns(3)
    with col1:
        render_listing_card("A", mode="typical")
    with col2:
        render_listing_card("B", mode="typical")
    with col3:
        render_listing_card("C", mode="typical")

    st.subheader("Choice under typical architecture")
    pick_typical = st.radio(
        "Which option would you pick based on what is most salient here (badges, scarcity cues, nightly price)?",
        ["A", "B", "C"],
        horizontal=True,
        key="pick_typical",
    )

    reveal = st.checkbox("Reveal full totals now (simulates later disclosure)", value=False)
    if reveal:
        chosen = options[pick_typical]
        st.warning(
            f"Full total for {pick_typical}: {currency}{money(chosen['total'])}. "
            f"Fee share: {chosen['fee_share']:.1f}%."
        )
        st.caption(
            "Behavioural point: users often notice trade-offs later, when switching feels costly due to effort and commitment."
        )

    st.subheader("Bias lens (what likely drove the choice?)")
    st.write(
        "Social proof and authority can make badges substitute for evaluation. "
        "Scarcity cues can compress deliberation time. "
        "Nightly price anchoring can dominate comparison even when totals differ. "
        "Friction differences (Instant Book vs Request) can make ease feel like value."
    )

# -----------------------------
# Tab 2: Redesigned flow
# -----------------------------
with tab2:
    st.header("Redesigned Booking Flow")
    st.write(
        "This redesign improves decision quality by making total cost comparable by default, explaining platform signals, "
        "presenting booking paths neutrally, and adding an optional reflection checkpoint without blocking autonomy."
    )

    st.subheader("Step 1: Default comparison table (total price first)")
    df = pd.DataFrame(
        [
            {
                "Option": k,
                "Title": options[k]["title"],
                "Total": options[k]["total"],
                "Effective per night": options[k]["eff_per_night"],
                "Fee share %": options[k]["fee_share"],
                "Booking path": options[k]["booking"],
                "Cancellation": options[k]["cxl"],
                "Badge": options[k]["badge"],
            }
            for k in ["A", "B", "C"]
        ]
    )

    df_show = df.copy()
    df_show["Total"] = df_show["Total"].map(lambda x: f"{currency}{money(x)}")
    df_show["Effective per night"] = df_show["Effective per night"].map(lambda x: f"{currency}{money(x)}")
    df_show["Fee share %"] = df_show["Fee share %"].map(lambda x: f"{x:.1f}%")
    st.table(df_show)

    st.subheader("Step 2: Listing cards with interpretable signals")
    c1, c2, c3 = st.columns(3)
    with c1:
        render_listing_card("A", mode="redesign")
    with c2:
        render_listing_card("B", mode="redesign")
    with c3:
        render_listing_card("C", mode="redesign")

    st.subheader("Step 3: Choose under redesigned architecture")
    pick_redesign = st.radio(
        "Which option would you choose now, with total price and policy details made salient by default?",
        ["A", "B", "C"],
        horizontal=True,
        key="pick_redesign",
    )

    st.subheader("Optional decision-quality checkpoint (autonomy-preserving)")
    st.caption("These prompts improve reflection but do not block booking.")
    checks = [
        "I saw the total price for my dates.",
        "I compared at least two options.",
        "I understand fee share and what drives it.",
        "I checked cancellation terms for my chosen option.",
    ]
    checked = 0
    for c in checks:
        if st.checkbox(c, value=False, key=f"chk_{c}"):
            checked += 1

    st.progress(checked / 4.0)
    st.write(f"Decision-quality score: {checked}/4")

    st.info(
        "Support cues should not create overconfidence. Protections may help in serious issues, "
        "but users should still verify listing fit and policies."
    )

    totals = {k: options[k]["total"] for k in options}
    lowest_total = min(totals, key=totals.get)

    st.subheader("Outcome check")
    st.write(f"Lowest total option in this simulation: **{lowest_total}**")
    st.write(f"Your typical-flow pick: **{st.session_state.get('pick_typical', '—')}**")
    st.write(f"Your redesigned-flow pick: **{pick_redesign}**")

    if st.session_state.get("pick_typical") and st.session_state.get("pick_typical") != lowest_total:
        st.caption("In the typical flow, weaker comparability can lead to choices that are not cost-efficient.")
    st.caption(
        "In the redesigned flow, it is acceptable to choose a higher-cost option if preferences justify it. "
        "The objective is informed, comparable choice rather than forced cheapest-choice behaviour."
    )



