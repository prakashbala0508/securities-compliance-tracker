import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
from datetime import datetime, timedelta
import random
from faker import Faker

st.set_page_config(
    page_title="Securities Compliance Tracker",
    page_icon="🏦",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
    html, body, [class*="css"] { font-family: 'Inter', sans-serif; }
    .main-header {
        background: linear-gradient(135deg, #1B3A6B 0%, #2C5F9E 100%);
        padding: 2rem 2.5rem;
        border-radius: 12px;
        margin-bottom: 1.5rem;
        color: white;
    }
    .main-header h1 { margin: 0; font-size: 1.9rem; font-weight: 700; }
    .main-header p  { margin: 0.4rem 0 0; opacity: 0.85; font-size: 0.9rem; }
    .kpi-card {
        background: white;
        border-radius: 10px;
        padding: 1.25rem 1.5rem;
        border-left: 5px solid;
        box-shadow: 0 2px 8px rgba(0,0,0,0.07);
        margin-bottom: 0.5rem;
    }
    .kpi-card .metric { font-size: 2rem; font-weight: 700; line-height: 1; }
    .kpi-card .label  { font-size: 0.8rem; color: #666; margin-top: 0.25rem; font-weight: 500; }
    .section-title {
        font-size: 1rem; font-weight: 600; color: #1B3A6B;
        border-bottom: 2px solid #C9A84C;
        padding-bottom: 0.4rem; margin: 1.2rem 0 1rem;
    }
    footer { visibility: hidden; }
</style>
""", unsafe_allow_html=True)

@st.cache_data
def generate_data():
    fake = Faker()
    random.seed(42)
    np.random.seed(42)
    TODAY = datetime.today()

    LICENSES = {
        "Series 6":  {"full_name": "Investment Company Products/Variable Contracts", "regulator": "FINRA"},
        "Series 7":  {"full_name": "General Securities Representative",              "regulator": "FINRA"},
        "Series 24": {"full_name": "General Securities Principal",                   "regulator": "FINRA"},
        "Series 63": {"full_name": "Uniform Securities Agent State Law",             "regulator": "NASAA"},
        "Series 65": {"full_name": "Uniform Investment Adviser Law",                 "regulator": "NASAA"},
        "Series 66": {"full_name": "Uniform Combined State Law",                     "regulator": "NASAA"},
        "Series 79": {"full_name": "Investment Banking Representative",              "regulator": "FINRA"},
        "Series 99": {"full_name": "Operations Professional",                        "regulator": "FINRA"},
        "SIE":       {"full_name": "Securities Industry Essentials",                 "regulator": "FINRA"},
    }
    DEPARTMENTS = [
        "Retail Brokerage", "Institutional Sales", "Investment Banking",
        "Wealth Management", "Compliance", "Operations", "Research", "Trading"
    ]
    STATES = ["NY", "CA", "TX", "FL", "IL", "MA", "NJ", "CT", "PA", "OH"]
    LICENSE_COMBOS = [
        ["SIE", "Series 7", "Series 63"],
        ["SIE", "Series 7", "Series 66"],
        ["SIE", "Series 6", "Series 63"],
        ["SIE", "Series 7", "Series 24", "Series 63"],
        ["SIE", "Series 79", "Series 63"],
        ["SIE", "Series 65"],
        ["SIE", "Series 99"],
    ]

    records = []
    for emp_id in range(1, 201):
        first, last = fake.first_name(), fake.last_name()
        dept  = random.choice(DEPARTMENTS)
        state = random.choice(STATES)
        hire  = fake.date_between(start_date="-10y", end_date="-6m")
        for lic in random.choice(LICENSE_COMBOS):
            issue = hire + timedelta(days=random.randint(30, 365 * 3))
            scenario = random.choices(
                ["expired", "critical", "warning", "ok"],
                weights=[0.07, 0.10, 0.18, 0.65]
            )[0]
            if scenario == "expired":
                exp = TODAY - timedelta(days=random.randint(1, 180))
            elif scenario == "critical":
                exp = TODAY + timedelta(days=random.randint(1, 30))
            elif scenario == "warning":
                exp = TODAY + timedelta(days=random.randint(31, 90))
            else:
                exp = TODAY + timedelta(days=random.randint(91, 730))

            days = (exp - TODAY).days
            if days < 0:
                status = "EXPIRED"
            elif days <= 30:
                status = "CRITICAL (<=30 days)"
            elif days <= 60:
                status = "WARNING (31-60 days)"
            elif days <= 90:
                status = "CAUTION (61-90 days)"
            else:
                status = "ACTIVE"

            records.append({
                "Employee_ID":         f"EMP-{emp_id:04d}",
                "CRD_Number":          f"CRD-{random.randint(1000000, 9999999)}",
                "Full_Name":           f"{first} {last}",
                "Department":          dept,
                "State":               state,
                "Hire_Date":           hire,
                "License_Type":        lic,
                "License_Full_Name":   LICENSES[lic]["full_name"],
                "Regulator":           LICENSES[lic]["regulator"],
                "Issue_Date":          issue,
                "Expiration_Date":     exp.date(),
                "Days_Until_Expiry":   days,
                "Renewal_Status":      status,
                "CE_Credits_Complete": random.choices(["Yes", "No"], weights=[75, 25])[0],
                "Disclosure_Pending":  random.choices(["No", "Yes"], weights=[92, 8])[0],
            })
    return pd.DataFrame(records), TODAY

df, TODAY = generate_data()

STATUS_COLORS = {
    "EXPIRED":              "#C0392B",
    "CRITICAL (<=30 days)": "#E67E22",
    "WARNING (31-60 days)": "#F39C12",
    "CAUTION (61-90 days)": "#2980B9",
    "ACTIVE":               "#27AE60",
}

# ── Sidebar ───────────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("### Securities Compliance Tracker")
    st.markdown(f"*As of {TODAY.strftime('%b %d, %Y')}*")
    st.divider()
    st.markdown("**Filter Records**")
    dept_opts   = ["All"] + sorted(df["Department"].unique().tolist())
    sel_dept    = st.selectbox("Department", dept_opts)
    status_opts = ["All"] + list(STATUS_COLORS.keys())
    sel_status  = st.selectbox("Renewal Status", status_opts)
    lic_opts    = ["All"] + sorted(df["License_Type"].unique().tolist())
    sel_lic     = st.selectbox("License Type", lic_opts)
    show_disclosures = st.toggle("Disclosures Only", value=False)
    show_ce_gap      = st.toggle("CE Gaps Only",     value=False)
    st.divider()
    csv_data = df.to_csv(index=False).encode("utf-8")
    st.download_button("Download Full Dataset (CSV)", csv_data, "compliance_data.csv", "text/csv")

# ── Filter Logic ──────────────────────────────────────────────────────────────────
fdf = df.copy()
if sel_dept   != "All": fdf = fdf[fdf["Department"]    == sel_dept]
if sel_status != "All": fdf = fdf[fdf["Renewal_Status"] == sel_status]
if sel_lic    != "All": fdf = fdf[fdf["License_Type"]   == sel_lic]
if show_disclosures:    fdf = fdf[fdf["Disclosure_Pending"]  == "Yes"]
if show_ce_gap:         fdf = fdf[fdf["CE_Credits_Complete"] == "No"]

# ── Header ────────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="main-header">
    <h1>Securities Licensing Compliance Tracker</h1>
    <p>FINRA Form U4/U5 &nbsp;|&nbsp; Registered Workforce Management &nbsp;|&nbsp; Real-Time Renewal Alerts</p>
</div>
""", unsafe_allow_html=True)

# ── KPI Row ───────────────────────────────────────────────────────────────────────
total_emp   = df["Employee_ID"].nunique()
total_lic   = len(df)
expired_n   = len(df[df["Renewal_Status"] == "EXPIRED"])
critical_n  = len(df[df["Renewal_Status"] == "CRITICAL (<=30 days)"])
active_rate = round(len(df[df["Renewal_Status"] == "ACTIVE"]) / total_lic * 100, 1)
disc_n      = len(df[df["Disclosure_Pending"] == "Yes"])

k1, k2, k3, k4, k5, k6 = st.columns(6)
kpi_data = [
    (k1, total_emp,         "Registered Employees",  "#1B3A6B"),
    (k2, total_lic,         "Total License Records", "#2C5F9E"),
    (k3, expired_n,         "Expired - Act Now",     "#C0392B"),
    (k4, critical_n,        "Critical (<=30 Days)",  "#E67E22"),
    (k5, f"{active_rate}%", "Compliance Rate",       "#27AE60"),
    (k6, disc_n,            "Pending Disclosures",   "#8E44AD"),
]
for col, val, label, color in kpi_data:
    with col:
        st.markdown(f"""
        <div class="kpi-card" style="border-color:{color}">
            <div class="metric" style="color:{color}">{val}</div>
            <div class="label">{label}</div>
        </div>""", unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# ── Charts Row 1 ──────────────────────────────────────────────────────────────────
col_a, col_b = st.columns([1, 2])

with col_a:
    st.markdown('<div class="section-title">License Status Breakdown</div>', unsafe_allow_html=True)
    status_counts = df["Renewal_Status"].value_counts().reset_index()
    status_counts.columns = ["Status", "Count"]
    fig1 = px.pie(
        status_counts, values="Count", names="Status",
        color="Status", color_discrete_map=STATUS_COLORS, hole=0.55
    )
    fig1.update_traces(textposition="outside", textinfo="percent+label", textfont_size=10)
    fig1.update_layout(showlegend=False, margin=dict(t=10, b=10, l=10, r=10), height=300)
    st.plotly_chart(fig1, use_container_width=True)

with col_b:
    st.markdown('<div class="section-title">Expiration Forecast - Next 6 Months</div>', unsafe_allow_html=True)
    df_exp = df.copy()
    df_exp["Expiration_Date"] = pd.to_datetime(df_exp["Expiration_Date"])
    upcoming = df_exp[
        (df_exp["Days_Until_Expiry"] >= 0) & (df_exp["Days_Until_Expiry"] <= 180)
    ].copy()
    upcoming["Month"] = upcoming["Expiration_Date"].dt.to_period("M").astype(str)
    monthly = upcoming.groupby(["Month", "Renewal_Status"]).size().reset_index(name="Count")
    fig2 = px.bar(
        monthly, x="Month", y="Count", color="Renewal_Status",
        color_discrete_map=STATUS_COLORS, barmode="stack",
        labels={"Count": "Licenses", "Month": "Month"}
    )
    fig2.update_layout(
        legend_title="Status", height=300,
        margin=dict(t=10, b=10, l=10, r=10),
        plot_bgcolor="#F7F9FC", paper_bgcolor="white"
    )
    st.plotly_chart(fig2, use_container_width=True)

# ── Charts Row 2 ──────────────────────────────────────────────────────────────────
col_c, col_d = st.columns([2, 1])

with col_c:
    st.markdown('<div class="section-title">Department Risk Heatmap</div>', unsafe_allow_html=True)
    pivot = (
        df.groupby(["Department", "Renewal_Status"])
          .size().unstack(fill_value=0)
          .reindex(columns=list(STATUS_COLORS.keys()), fill_value=0)
    )
    fig3 = px.imshow(
        pivot, color_continuous_scale="YlOrRd",
        labels=dict(color="Licenses"), aspect="auto", text_auto=True
    )
    fig3.update_layout(height=300, margin=dict(t=10, b=10, l=10, r=10))
    st.plotly_chart(fig3, use_container_width=True)

with col_d:
    st.markdown('<div class="section-title">License Type Distribution</div>', unsafe_allow_html=True)
    lic_counts = df["License_Type"].value_counts().reset_index()
    lic_counts.columns = ["License", "Count"]
    fig4 = px.bar(
        lic_counts, x="Count", y="License", orientation="h",
        color="Count", color_continuous_scale=["#2C5F9E", "#1B3A6B"]
    )
    fig4.update_layout(
        showlegend=False, height=300,
        margin=dict(t=10, b=10, l=10, r=10),
        plot_bgcolor="#F7F9FC", paper_bgcolor="white",
        yaxis=dict(categoryorder="total ascending")
    )
    st.plotly_chart(fig4, use_container_width=True)

# ── Action Required Table ─────────────────────────────────────────────────────────
st.markdown('<div class="section-title">Action Required - Licenses Needing Immediate Attention</div>',
            unsafe_allow_html=True)

display_cols = [
    "Employee_ID", "Full_Name", "Department", "License_Type",
    "Expiration_Date", "Days_Until_Expiry", "Renewal_Status",
    "CE_Credits_Complete", "Disclosure_Pending"
]

action_df = fdf[fdf["Renewal_Status"] != "ACTIVE"].sort_values("Days_Until_Expiry")

def color_status(val):
    c_map = {
        "EXPIRED":              "background-color:#fde8e8; color:#C0392B; font-weight:600",
        "CRITICAL (<=30 days)": "background-color:#fef0e6; color:#E67E22; font-weight:600",
        "WARNING (31-60 days)": "background-color:#fef9e7; color:#d68910; font-weight:600",
        "CAUTION (61-90 days)": "background-color:#eaf4fb; color:#1A5276; font-weight:600",
        "ACTIVE":               "background-color:#eafaf1; color:#1E8449; font-weight:600",
        "Yes":                  "background-color:#fde8e8; color:#C0392B; font-weight:600",
        "No":                   "",
    }
    return c_map.get(val, "")

styled_action = (
    action_df[display_cols].style
    .map(color_status, subset=["Renewal_Status", "Disclosure_Pending", "CE_Credits_Complete"])
    .format({"Days_Until_Expiry": lambda x: f"{x:+d} days"})
)
st.dataframe(styled_action, use_container_width=True, height=350)

# ── Full Register Tabs ────────────────────────────────────────────────────────────
st.markdown('<div class="section-title">Full License Register</div>', unsafe_allow_html=True)
tab1, tab2, tab3 = st.tabs(["All Records", "Disclosures Pending", "CE Incomplete"])

with tab1:
    styled_full = (
        fdf[display_cols].style
        .map(color_status, subset=["Renewal_Status"])
    )
    st.dataframe(styled_full, use_container_width=True, height=400)

with tab2:
    disc_df = fdf[fdf["Disclosure_Pending"] == "Yes"][display_cols]
    st.warning(f"{len(disc_df)} employees have a pending U4 disclosure amendment required.")
    st.dataframe(disc_df, use_container_width=True, height=350)

with tab3:
    ce_df = fdf[fdf["CE_Credits_Complete"] == "No"][display_cols]
    st.warning(f"{len(ce_df)} employees have not completed required CE credits.")
    st.dataframe(ce_df, use_container_width=True, height=350)

# ── Employee Lookup ───────────────────────────────────────────────────────────────
st.markdown('<div class="section-title">Employee License Lookup</div>', unsafe_allow_html=True)
search = st.text_input("Search by name or Employee ID", placeholder="e.g. Smith or EMP-0042")
if search:
    result = df[
        df["Full_Name"].str.contains(search, case=False) |
        df["Employee_ID"].str.contains(search, case=False)
    ]
    if len(result):
        st.dataframe(result[display_cols], use_container_width=True)
    else:
        st.info("No matching records found.")

# ── Footer ────────────────────────────────────────────────────────────────────────
st.divider()
st.markdown(f"""
<div style="text-align:center; color:#888; font-size:0.8rem; padding:0.5rem 0">
    Securities Licensing Compliance Tracker &nbsp;|&nbsp;
    Simulated FINRA Form U4/U5 Data &nbsp;|&nbsp;
    Generated {TODAY.strftime('%B %d, %Y')} &nbsp;|&nbsp;
    Built with Python and Streamlit
</div>
""", unsafe_allow_html=True)
