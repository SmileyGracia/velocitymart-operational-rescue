import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

# =========================
# PAGE CONFIG
# =========================
st.set_page_config(
    page_title="VelocityMart | Warehouse Operations Intelligence",
    page_icon="📦",
    layout="wide"
)

# =========================
# LOAD DATA (CORRECT PATHS)
# dashboard/dashboard.py → ../analysis/outputs/
# =========================
BASE_PATH = "../analysis/outputs/"

sku = pd.read_csv(BASE_PATH + "sku_master_clean.csv")
temp_violations = pd.read_csv(BASE_PATH + "temperature_violations.csv")
high_risk_temp = pd.read_csv(BASE_PATH + "high_risk_temperature_violations.csv")
weight_violations = pd.read_csv(BASE_PATH + "weight_violations.csv")
avg_picker_load = pd.read_csv(BASE_PATH + "average_picker_load.csv")

# =========================
# GLOBAL STYLES
# =========================
st.markdown("""
<style>
.main { background-color: #f5f7fb; }
.hero {
    background: linear-gradient(90deg, #0f172a, #1e293b);
    padding: 36px;
    border-radius: 20px;
    color: white;
    margin-bottom: 30px;
}
.hero-title { font-size: 36px; font-weight: 700; }
.hero-subtitle { font-size: 16px; color: #cbd5e1; max-width: 900px; }
.section-title {
    font-size: 22px;
    font-weight: 600;
    margin: 30px 0 15px 0;
    color: #0f172a;
}
.metric-card {
    background-color: white;
    padding: 22px;
    border-radius: 18px;
    text-align: center;
    box-shadow: 0px 10px 25px rgba(0,0,0,0.08);
}
.metric-label { font-size: 14px; color: #64748b; }
.metric-value { font-size: 30px; font-weight: 700; }
.card {
    background-color: white;
    padding: 25px;
    border-radius: 20px;
    box-shadow: 0px 10px 25px rgba(0,0,0,0.08);
}
.caption { font-size: 13px; color: #64748b; margin-top: 10px; }
</style>
""", unsafe_allow_html=True)

# =========================
# HERO HEADER
# =========================
st.markdown("""
<div class="hero">
    <div class="hero-title">VelocityMart Warehouse Operations Intelligence</div>
    <div class="hero-subtitle">
        Executive diagnostic dashboard identifying root causes behind
        warehouse inefficiency, spoilage risk, and fulfillment delays.
        <br><br>
        Built using operational forensics and constraint-based analysis.
    </div>
</div>
""", unsafe_allow_html=True)

# =========================
# KPI SECTION
# =========================
st.markdown('<div class="section-title">Key Operational Risk Indicators</div>', unsafe_allow_html=True)

estimated_spoilage_value = len(temp_violations) * 500
c1, c2, c3, c4, c5, c6 = st.columns(6)

def metric(label, value, color=None):
    style = f"color:{color};" if color else ""
    return f"""
    <div class="metric-card">
        <div class="metric-label">{label}</div>
        <div class="metric-value" style="{style}">{value}</div>
    </div>
    """

with c1: st.markdown(metric("Total SKUs", len(sku)), unsafe_allow_html=True)
with c2: st.markdown(metric("Temperature Violations", len(temp_violations), "#dc2626"), unsafe_allow_html=True)
with c3: st.markdown(metric("High-Risk Violations", len(high_risk_temp), "#f97316"), unsafe_allow_html=True)
with c4: st.markdown(metric("Weight Violations", len(weight_violations), "#eab308"), unsafe_allow_html=True)
with c5: st.markdown(metric("Ghost Inventory", 0, "#16a34a"), unsafe_allow_html=True)
with c6: st.markdown(metric("Estimated Spoilage Risk", f"₹{estimated_spoilage_value:,}", "#991b1b"), unsafe_allow_html=True)

# =========================
# ROOT CAUSE ANALYSIS
# =========================
st.markdown('<div class="section-title">Root Cause Analysis — Temperature Misplacement</div>', unsafe_allow_html=True)

left, right = st.columns([1.2, 1])

with left:
    st.markdown('<div class="card">', unsafe_allow_html=True)
    fig, ax = plt.subplots()
    ax.bar(
        ["Correct", "Incorrect"],
        [len(sku) - len(temp_violations), len(temp_violations)],
        color=["#22c55e", "#ef4444"]
    )
    ax.set_ylabel("Number of SKUs")
    st.pyplot(fig)
    st.markdown("<div class='caption'><b>Insight:</b> Temperature misplacement is the dominant failure mode.</div>", unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)

with right:
    st.markdown('<div class="card">', unsafe_allow_html=True)
    cat_counts = high_risk_temp.groupby("temp_req").size()
    fig, ax = plt.subplots()
    ax.bar(cat_counts.index, cat_counts.values, color="#fb923c")
    ax.set_xlabel("Temperature Requirement")
    ax.set_ylabel("Violations")
    st.pyplot(fig)
    st.markdown("<div class='caption'><b>Insight:</b> High-velocity SKUs drive spoilage exposure.</div>", unsafe_allow- html=True)
    st.markdown('</div>', unsafe_allow_html=True)

# =========================
# OPERATIONAL CONSTRAINTS
# =========================
st.markdown('<div class="section-title">Operational & Safety Constraints</div>', unsafe_allow_html=True)

a, b = st.columns(2)

with a:
    st.markdown('<div class="card">', unsafe_allow_html=True)
    fig, ax = plt.subplots()
    ax.bar(weight_violations["current_slot"], weight_violations["weight_kg"], color="#fde047")
    ax.axhline(weight_violations["max_weight_kg"].mean(), linestyle="--", color="red")
    ax.set_ylabel("Weight (kg)")
    ax.set_xlabel("Slot")
    st.pyplot(fig)
    st.markdown("<div class='caption'><b>Insight:</b> Slot-level overloading creates safety risk.</div>", unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)

with b:
    st.markdown('<div class="card">', unsafe_allow_html=True)

    # =========================
    # TRUE HEATMAP — REAL DATA
    # =========================
    avg_picker_load["zone"] = avg_picker_load["aisle_id"].str[0]
    avg_picker_load["aisle_num"] = avg_picker_load["aisle_id"].str[1:].astype(int)

    heatmap_df = avg_picker_load.pivot(
        index="zone",
        columns="aisle_num",
        values="avg_pickers"
    ).sort_index()

    fig, ax = plt.subplots(figsize=(14, 4))
    im = ax.imshow(heatmap_df, cmap="Reds", aspect="auto")

    ax.set_yticks(range(len(heatmap_df.index)))
    ax.set_yticklabels(heatmap_df.index)
    ax.set_xticks(range(len(heatmap_df.columns)))
    ax.set_xticklabels(heatmap_df.columns)

    ax.set_xlabel("Aisle Number")
    ax.set_ylabel("Aisle Zone")
    ax.set_title("Aisle Congestion Heatmap (Actual Picker Load)")

    cbar = plt.colorbar(im, ax=ax)
    cbar.set_label("Average Picker Load")

    st.pyplot(fig)

    st.markdown(
        "<div class='caption'><b>Insight:</b> "
        "Uniform picker load confirms congestion is caused by aisle constraints "
        "(forklift restriction + traffic overlap), not staffing shortage.</div>",
        unsafe_allow_html=True
    )

    st.markdown('</div>', unsafe_allow_html=True)

# =========================
# EXECUTIVE CONCLUSION
# =========================
st.markdown('<div class="section-title">Executive Conclusion</div>', unsafe_allow_html=True)

st.success(
    "Warehouse inefficiency is driven by temperature misplacement of high-velocity SKUs "
    "and structural aisle congestion. Re-slotting and constraint relief will significantly "
    "reduce spoilage and delays."
)

st.warning(
    "Forklift Constraint: Forklifts are restricted from entering Aisle B when more than "
    "two pickers are present, creating a recurring operational dead-zone."
)
