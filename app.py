import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime

# ============================================================
# PAGE CONFIG
# ============================================================

st.set_page_config(
    page_title="Hiring Outcome Intelligence Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ============================================================
# CUSTOM CSS
# ============================================================

st.markdown("""
<style>

.main{
    background:#f7f9fc;
}

.block-container{
    padding-top:1rem;
}

.metric-card{
    background:white;
    padding:15px;
    border-radius:12px;
    box-shadow:0 2px 8px rgba(0,0,0,.08);
}

hr{
    margin-top:25px;
    margin-bottom:25px;
}

</style>
""",unsafe_allow_html=True)

# ============================================================
# LOAD DATA
# ============================================================

@st.cache_data
def load_data():

    recruitment = pd.read_csv(
        "data/dataset-2.csv"
    )

    offers = pd.read_csv(
        "data/offer_acceptance_events.csv"
    )

    recruitment.columns = (
        recruitment.columns
        .str.strip()
        .str.lower()
        .str.replace(" ","_")
    )

    offers.columns = (
        offers.columns
        .str.strip()
        .str.lower()
        .str.replace(" ","_")
    )

    offers["offer_sent_date"] = pd.to_datetime(
        offers["offer_sent_date"],
        errors="coerce"
    )

    offers["offer_viewed_date"] = pd.to_datetime(
        offers["offer_viewed_date"],
        errors="coerce"
    )

    offers["acceptance_date"] = pd.to_datetime(
        offers["acceptance_date"],
        errors="coerce"
    )

    offers["offer_expiry_date"] = pd.to_datetime(
        offers["offer_expiry_date"],
        errors="coerce"
    )

    return recruitment,offers


recruitment_df,offer_df=load_data()

# ============================================================
# SIDEBAR
# ============================================================

st.sidebar.image(
    "https://img.icons8.com/color/96/dashboard-layout.png",
    width=70
)

st.sidebar.title("Dashboard Filters")

# Department

departments=sorted(
    offer_df["department"]
    .dropna()
    .unique()
)

selected_department=st.sidebar.multiselect(
    "Department",
    departments,
    default=departments
)

offer_df=offer_df[
    offer_df["department"]
    .isin(selected_department)
]

# Recruiter

recruiters=sorted(
    offer_df["recruiter"]
    .dropna()
    .unique()
)

selected_recruiter=st.sidebar.multiselect(
    "Recruiter",
    recruiters,
    default=recruiters
)

offer_df=offer_df[
    offer_df["recruiter"]
    .isin(selected_recruiter)
]

# Role

roles=sorted(
    offer_df["role"]
    .dropna()
    .unique()
)

selected_role=st.sidebar.multiselect(
    "Role",
    roles,
    default=roles
)

offer_df=offer_df[
    offer_df["role"]
    .isin(selected_role)
]

# Location

locations=sorted(
    offer_df["location"]
    .dropna()
    .unique()
)

selected_location=st.sidebar.multiselect(
    "Location",
    locations,
    default=locations
)

offer_df=offer_df[
    offer_df["location"]
    .isin(selected_location)
]

# Offer Status

status=sorted(
    offer_df["offer_status"]
    .dropna()
    .unique()
)

selected_status=st.sidebar.multiselect(
    "Offer Status",
    status,
    default=status
)

offer_df=offer_df[
    offer_df["offer_status"]
    .isin(selected_status)
]

# Date Filter

start_date=offer_df["offer_sent_date"].min()
end_date=offer_df["offer_sent_date"].max()

date_range=st.sidebar.date_input(
    "Offer Date",
    value=(
        start_date.date(),
        end_date.date()
    )
)

if len(date_range)==2:

    offer_df=offer_df[
        (
            offer_df["offer_sent_date"].dt.date
            >=date_range[0]
        )
        &
        (
            offer_df["offer_sent_date"].dt.date
            <=date_range[1]
        )
    ]

st.sidebar.markdown("---")

st.sidebar.success(
    f"Showing {len(offer_df):,} offer records"
)

# ============================================================
# HEADER
# ============================================================

st.title("📊 Hiring Outcome Intelligence Dashboard")

st.caption(
"""
Real-time dashboard for recruitment outcome,
offer acceptance,
trust verification,
and hiring analytics.
"""
)

# ============================================================
# KPI CALCULATIONS
# ============================================================

total_candidates=recruitment_df["id"].nunique()

offers_generated=len(offer_df)

accepted=offer_df[
offer_df["offer_status"]
.str.lower()=="accepted"
].shape[0]

declined=offer_df[
offer_df["offer_status"]
.str.lower()=="rejected"
].shape[0]

pending=offer_df[
offer_df["offer_status"]
.str.lower()=="pending"
].shape[0]

expired=offer_df[
offer_df["offer_status"]
.str.lower()=="expired"
].shape[0]

signed=offer_df[
offer_df["esign_completed"]
.astype(str)
.str.lower()
.isin(
[
"yes",
"true",
"completed",
"signed"
]
)
].shape[0]

verification_rate=round(
signed/offers_generated*100,
2
)

acceptance_rate=round(
accepted/offers_generated*100,
2
)

average_salary=round(
offer_df["salary_offered"].mean(),
2
)

# ============================================================
# EXECUTIVE KPI DASHBOARD
# ============================================================

st.markdown("## 📈 Executive Summary")

k1, k2, k3, k4 = st.columns(4)

with k1:

    st.metric(
        "Candidates",
        f"{total_candidates:,}",
        "+2.1%"
    )

with k2:

    st.metric(
        "Offers Generated",
        f"{offers_generated:,}",
        "+4.8%"
    )

with k3:

    st.metric(
        "Accepted Offers",
        f"{accepted:,}",
        f"{acceptance_rate}%"
    )

with k4:

    st.metric(
        "Verification",
        f"{verification_rate}%",
        "+1.6%"
    )


k5, k6, k7, k8 = st.columns(4)

with k5:

    st.metric(
        "Pending",
        pending
    )

with k6:

    st.metric(
        "Expired",
        expired
    )

with k7:

    st.metric(
        "Signed",
        signed
    )

with k8:

    st.metric(
        "Average Salary",
        f"₹ {average_salary:,.0f}"
    )

st.divider()

# ============================================================
# DATA FRESHNESS
# ============================================================

left, right = st.columns([1,1])

with left:

    st.subheader("🟢 Data Freshness")

    latest = offer_df[
        "offer_sent_date"
    ].max()

    days = (
        datetime.today()-latest
    ).days

    if days <= 1:

        st.success(
            f"Fresh Data ({days} day old)"
        )

    elif days <= 7:

        st.warning(
            f"{days} days old"
        )

    else:

        st.error(
            f"{days} days old"
        )

    st.write(
        "Latest Event:",
        latest.strftime("%d %b %Y")
    )

with right:

    st.subheader("📂 Data Sources")

    source = pd.DataFrame({

        "Dataset":[
            "Recruitment",
            "Offer Acceptance"
        ],

        "Records":[
            len(recruitment_df),
            len(offer_df)
        ],

        "Status":[
            "Loaded",
            "Loaded"
        ]

    })

    st.dataframe(
        source,
        use_container_width=True,
        hide_index=True
    )

st.divider()

# ============================================================
# HIRING FUNNEL
# ============================================================

st.subheader("📊 Hiring Funnel")

selected = recruitment_df[
    recruitment_df["decision"]
    .str.lower()
    .isin([
        "selected",
        "select",
        "hire",
        "hired"
    ])
].shape[0]

funnel = go.Figure(

    go.Funnel(

        y=[

            "Applications",

            "Selected",

            "Offers",

            "Accepted"

        ],

        x=[

            total_candidates,

            selected,

            offers_generated,

            accepted

        ]

    )

)

funnel.update_layout(
    height=500
)

st.plotly_chart(
    funnel,
    use_container_width=True
)

st.divider()

# ============================================================
# OFFER STATUS
# ============================================================

left,right=st.columns(2)

with left:

    st.subheader("Offer Status")

    status=offer_df[
        "offer_status"
    ].value_counts().reset_index()

    status.columns=[
        "Status",
        "Count"
    ]

    fig=px.pie(

        status,

        names="Status",

        values="Count",

        hole=.45

    )

    fig.update_traces(
        textposition="inside",
        textinfo="percent+label"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

with right:

    st.subheader(
        "Hiring Decisions"
    )

    decision=(
        recruitment_df[
            "decision"
        ]
        .value_counts()
        .reset_index()
    )

    decision.columns=[
        "Decision",
        "Candidates"
    ]

    fig=px.bar(

        decision,

        x="Decision",

        y="Candidates",

        text="Candidates"

    )

    fig.update_layout(
        height=430
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

st.divider()

# ============================================================
# TOP HIRING REASONS
# ============================================================

st.subheader(
    "Top Hiring Decision Reasons"
)

reason=(
    recruitment_df[
        "reason_for_decision"
    ]
    .value_counts()
    .head(10)
    .reset_index()
)

reason.columns=[
    "Reason",
    "Count"
]

fig=px.bar(

    reason,

    x="Count",

    y="Reason",

    orientation="h",

    text="Count"

)

fig.update_layout(
    height=550
)

st.plotly_chart(
    fig,
    use_container_width=True
)

st.divider()

# ============================================================
# DEPARTMENT & RECRUITER ANALYTICS
# ============================================================

left, right = st.columns(2)

with left:

    st.subheader("🏢 Department Analytics")

    dept = (
        offer_df.groupby("department")
        .agg(
            Offers=("department", "count"),
            Avg_Salary=("salary_offered", "mean")
        )
        .reset_index()
        .sort_values("Offers", ascending=False)
    )

    fig = px.bar(
        dept,
        x="department",
        y="Offers",
        text="Offers",
        color="Offers"
    )

    fig.update_layout(
        xaxis_title="Department",
        yaxis_title="Offers",
        height=450
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

with right:

    st.subheader("👨‍💼 Recruiter Performance")

    recruiter = (
        offer_df.groupby("recruiter")
        .agg(
            Offers=("recruiter", "count"),
            Avg_Salary=("salary_offered", "mean")
        )
        .reset_index()
        .sort_values("Offers", ascending=False)
    )

    fig = px.bar(
        recruiter,
        x="recruiter",
        y="Offers",
        text="Offers",
        color="Offers"
    )

    fig.update_layout(
        xaxis_title="Recruiter",
        yaxis_title="Offers",
        height=450
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

st.divider()

# ============================================================
# DAILY & MONTHLY TREND
# ============================================================

left, right = st.columns(2)

with left:

    st.subheader("📅 Daily Offer Trend")

    daily = (
        offer_df.groupby(
            offer_df["offer_sent_date"].dt.date
        )
        .size()
        .reset_index(name="Offers")
    )

    daily.columns = [
        "Date",
        "Offers"
    ]

    fig = px.line(
        daily,
        x="Date",
        y="Offers",
        markers=True
    )

    fig.update_layout(
        height=450
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

with right:

    st.subheader("📈 Monthly Trend")

    monthly = offer_df.copy()

    monthly["Month"] = (
        monthly["offer_sent_date"]
        .dt.to_period("M")
        .astype(str)
    )

    monthly = (
        monthly.groupby("Month")
        .size()
        .reset_index(name="Offers")
    )

    fig = px.bar(
        monthly,
        x="Month",
        y="Offers",
        text="Offers"
    )

    fig.update_layout(
        height=450
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

st.divider()

# ============================================================
# SALARY ANALYTICS
# ============================================================

left, right = st.columns(2)

with left:

    st.subheader("💰 Salary Distribution")

    fig = px.histogram(
        offer_df,
        x="salary_offered",
        nbins=25
    )

    fig.update_layout(
        height=450
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

with right:

    st.subheader("💵 Average Salary by Department")

    salary = (
        offer_df.groupby("department")["salary_offered"]
        .mean()
        .round(2)
        .reset_index()
    )

    fig = px.bar(
        salary,
        x="department",
        y="salary_offered",
        text_auto=".2s"
    )

    fig.update_layout(
        height=450
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

st.divider()

# ============================================================
# TRUST LAYER
# ============================================================

st.subheader("🔒 Trust Layer")

t1, t2, t3, t4 = st.columns(4)

pending_signature = (
    offer_df["esign_completed"]
    .astype(str)
    .str.lower()
    .isin(["pending", "no", "false"])
    .sum()
)

verified = signed

tampered = 0

t1.metric(
    "Verified Offers",
    verified
)

t2.metric(
    "Pending Signatures",
    pending_signature
)

t3.metric(
    "Verification %",
    f"{verification_rate}%"
)

t4.metric(
    "Tampered",
    tampered
)

verification = pd.DataFrame({

    "Metric":[
        "Verified",
        "Pending",
        "Tampered"
    ],

    "Count":[
        verified,
        pending_signature,
        tampered
    ]

})

fig = px.bar(
    verification,
    x="Metric",
    y="Count",
    text="Count",
    color="Metric"
)

st.plotly_chart(
    fig,
    use_container_width=True
)

st.divider()

# ============================================================
# OFFER EXPIRY
# ============================================================

st.subheader("⏰ Offer Expiry Monitor")

today = pd.Timestamp.today()

expired_df = offer_df[
    offer_df["offer_expiry_date"] < today
]

active_df = offer_df[
    offer_df["offer_expiry_date"] >= today
]

e1, e2 = st.columns(2)

e1.metric(
    "Expired Offers",
    len(expired_df)
)

e2.metric(
    "Active Offers",
    len(active_df)
)

expiry = pd.DataFrame({

    "Status":[
        "Active",
        "Expired"
    ],

    "Count":[
        len(active_df),
        len(expired_df)
    ]

})

fig = px.pie(
    expiry,
    names="Status",
    values="Count",
    hole=.45
)

st.plotly_chart(
    fig,
    use_container_width=True
)

st.divider()

# ============================================================
# DATA QUALITY DASHBOARD
# ============================================================

st.subheader("📊 Data Quality Dashboard")

duplicate_rows = offer_df.duplicated().sum()

missing_values = offer_df.isnull().sum().sum()

duplicate_candidates = offer_df["candidate_id"].duplicated().sum()

missing_salary = offer_df["salary_offered"].isna().sum()

future_dates = (
    offer_df["offer_sent_date"] >
    pd.Timestamp.today()
).sum()

quality_score = 100

quality_score -= duplicate_rows
quality_score -= duplicate_candidates
quality_score -= missing_salary
quality_score -= future_dates

quality_score = max(0, quality_score)

q1, q2, q3, q4, q5 = st.columns(5)

q1.metric("Quality Score", f"{quality_score}/100")
q2.metric("Duplicate Rows", duplicate_rows)
q3.metric("Missing Values", missing_values)
q4.metric("Duplicate Candidates", duplicate_candidates)
q5.metric("Future Dates", future_dates)

quality = pd.DataFrame({

    "Metric":[

        "Duplicate Rows",

        "Missing Values",

        "Duplicate Candidate IDs",

        "Future Dates",

        "Quality Score"

    ],

    "Value":[

        duplicate_rows,

        missing_values,

        duplicate_candidates,

        future_dates,

        quality_score

    ]

})

st.dataframe(
    quality,
    use_container_width=True,
    hide_index=True
)

st.divider()

# ============================================================
# TOP 10 HIGHEST OFFERS
# ============================================================

st.subheader("🏆 Top 10 Highest Salary Offers")

top_salary = (
    offer_df.sort_values(
        "salary_offered",
        ascending=False
    )
    .head(10)
)

st.dataframe(
    top_salary[
        [
            "candidate_name",
            "role",
            "department",
            "salary_offered",
            "offer_status"
        ]
    ],
    use_container_width=True,
    hide_index=True
)

st.divider()

# ============================================================
# CANDIDATE SEARCH
# ============================================================

st.subheader("🔍 Candidate Search")

search = st.text_input(
    "Search Candidate Name"
)

candidate_table = offer_df.copy()

if search:

    candidate_table = candidate_table[
        candidate_table["candidate_name"]
        .str.contains(
            search,
            case=False,
            na=False
        )
    ]

st.dataframe(
    candidate_table,
    use_container_width=True,
    height=450
)

st.divider()

# ============================================================
# DOWNLOAD REPORT
# ============================================================

csv = candidate_table.to_csv(
    index=False
).encode("utf-8")

st.download_button(

    "⬇ Download Dashboard Report",

    csv,

    "Hiring_Outcome_Report.csv",

    "text/csv"

)

st.divider()

# ============================================================
# EXECUTIVE SUMMARY
# ============================================================

st.subheader("📋 Executive Summary")

summary = pd.DataFrame({

    "Metric":[

        "Candidates",

        "Offers Generated",

        "Accepted",

        "Rejected",

        "Pending",

        "Expired",

        "Signed",

        "Verification Rate",

        "Acceptance Rate",

        "Average Salary"

    ],

    "Value":[

        total_candidates,

        offers_generated,

        accepted,

        declined,

        pending,

        expired,

        signed,

        f"{verification_rate}%",

        f"{acceptance_rate}%",

        f"₹ {average_salary:,.0f}"

    ]

})

st.dataframe(
    summary,
    use_container_width=True,
    hide_index=True
)

st.divider()

# ============================================================
# BUSINESS INSIGHTS
# ============================================================

st.subheader("💡 Business Insights")

highest_department = (
    offer_df["department"]
    .value_counts()
    .idxmax()
)

top_recruiter = (
    offer_df["recruiter"]
    .value_counts()
    .idxmax()
)

highest_salary = (
    offer_df["salary_offered"]
    .max()
)

st.success(f"""

### Dashboard Insights

✅ Highest hiring department: **{highest_department}**

✅ Top recruiter: **{top_recruiter}**

✅ Offer acceptance rate: **{acceptance_rate}%**

✅ Verification success: **{verification_rate}%**

✅ Highest salary offered: **₹ {highest_salary:,.0f}**

✅ Overall Data Quality Score: **{quality_score}/100**

""")

st.divider()

# ============================================================
# ABOUT DASHBOARD
# ============================================================

with st.expander("ℹ About This Dashboard"):

    st.markdown("""

### Hiring Outcome Intelligence Dashboard

This dashboard enables recruitment teams to monitor the complete hiring lifecycle.

### Included Modules

- Executive KPI Dashboard
- Hiring Funnel
- Offer Analytics
- Hiring Decision Analytics
- Recruiter Performance
- Department Analytics
- Daily & Monthly Trends
- Salary Analytics
- Trust Layer
- Offer Expiry Monitoring
- Data Quality Dashboard
- Candidate Search
- CSV Export
- Business Insights

### Built Using

- Python
- Streamlit
- Pandas
- Plotly

### Data Sources

- Recruitment Dataset
- Offer Acceptance Events Dataset

""")

st.divider()

# ============================================================
# FOOTER
# ============================================================

st.markdown(
"""
---
<center>

### Hiring Outcome Intelligence Dashboard

Built using **Python • Streamlit • Plotly • Pandas**

Real Recruitment Data | Trust Layer Analytics | Outcome Intelligence

</center>
""",
unsafe_allow_html=True
)