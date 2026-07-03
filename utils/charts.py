import pandas as pd
import plotly.express as px
import plotly.graph_objects as go


# ---------------------------------------------------------
# Find Column
# ---------------------------------------------------------

def find_column(df, keywords):

    for key in keywords:
        for col in df.columns:
            if key.lower() in col.lower():
                return col

    return None


# ---------------------------------------------------------
# Hiring Funnel
# ---------------------------------------------------------

def hiring_funnel(df):

    applied = len(df)

    selected_col = find_column(
        df,
        ["decision", "selection", "status"]
    )

    offer_col = find_column(
        df,
        ["offer_status", "offer"]
    )

    signed_col = find_column(
        df,
        ["esign", "signed", "signature"]
    )

    shortlisted = applied

    interviewed = applied

    if selected_col:

        selected = df[selected_col].astype(str).str.lower() \
            .str.contains("select|hire|accept").sum()

    else:

        selected = 0

    if offer_col:

        offers = df[offer_col].notna().sum()

    else:

        offers = 0

    if signed_col:

        signed = df[signed_col].astype(str).str.lower() \
            .isin(["yes", "true", "completed", "signed"]).sum()

    else:

        signed = 0

    fig = go.Figure(go.Funnel(

        y=[
            "Applied",
            "Shortlisted",
            "Interviewed",
            "Selected",
            "Offers",
            "Signed"
        ],

        x=[
            applied,
            shortlisted,
            interviewed,
            selected,
            offers,
            signed
        ]

    ))

    fig.update_layout(
        height=500,
        title="Hiring Funnel"
    )

    return fig


# ---------------------------------------------------------
# Offer Status Pie
# ---------------------------------------------------------

def offer_status_chart(df):

    status_col = find_column(
        df,
        ["offer_status", "status"]
    )

    if status_col is None:
        return go.Figure()

    counts = (
        df[status_col]
        .fillna("Unknown")
        .value_counts()
        .reset_index()
    )

    counts.columns = [
        "Status",
        "Count"
    ]

    fig = px.pie(

        counts,

        names="Status",

        values="Count",

        hole=0.45,

        title="Offer Status"

    )

    return fig


# ---------------------------------------------------------
# Department Chart
# ---------------------------------------------------------

def department_chart(df):

    dept_col = find_column(
        df,
        ["department", "team"]
    )

    if dept_col is None:
        return go.Figure()

    summary = (

        df.groupby(dept_col)

        .size()

        .reset_index(name="Candidates")

        .sort_values(
            "Candidates",
            ascending=False
        )

    )

    fig = px.bar(

        summary,

        x=dept_col,

        y="Candidates",

        title="Department Analytics"

    )

    return fig


# ---------------------------------------------------------
# Recruiter Chart
# ---------------------------------------------------------

def recruiter_chart(df):

    recruiter_col = find_column(
        df,
        ["recruiter", "owner", "hr"]
    )

    if recruiter_col is None:
        return go.Figure()

    summary = (

        df.groupby(recruiter_col)

        .size()

        .reset_index(name="Offers")

        .sort_values(
            "Offers",
            ascending=False
        )

    )

    fig = px.bar(

        summary,

        x=recruiter_col,

        y="Offers",

        title="Recruiter Performance"

    )

    return fig


# ---------------------------------------------------------
# Salary Distribution
# ---------------------------------------------------------

def salary_distribution(df):

    salary_col = find_column(
        df,
        ["salary", "package", "ctc"]
    )

    if salary_col is None:
        return go.Figure()

    fig = px.histogram(

        df,

        x=salary_col,

        nbins=20,

        title="Salary Distribution"

    )

    return fig


# ---------------------------------------------------------
# Hiring Trend
# ---------------------------------------------------------

def hiring_trend(df):

    date_col = find_column(
        df,
        ["offer_date", "acceptance_date", "date"]
    )

    if date_col is None:
        return go.Figure()

    temp = df.copy()

    temp[date_col] = pd.to_datetime(
        temp[date_col],
        errors="coerce"
    )

    trend = (

        temp.groupby(
            temp[date_col].dt.date
        )

        .size()

        .reset_index(name="Count")

    )

    fig = px.line(

        trend,

        x=date_col,

        y="Count",

        markers=True,

        title="Daily Hiring Trend"

    )

    return fig


# ---------------------------------------------------------
# Monthly Hiring Trend
# ---------------------------------------------------------

def monthly_trend(df):

    date_col = find_column(
        df,
        ["offer_date", "acceptance_date", "date"]
    )

    if date_col is None:
        return go.Figure()

    temp = df.copy()

    temp[date_col] = pd.to_datetime(
        temp[date_col],
        errors="coerce"
    )

    trend = (

        temp.groupby(
            temp[date_col].dt.to_period("M")
        )

        .size()

        .reset_index(name="Offers")

    )

    trend[date_col] = trend[date_col].astype(str)

    fig = px.bar(

        trend,

        x=date_col,

        y="Offers",

        title="Monthly Hiring Trend"

    )

    return fig


# ---------------------------------------------------------
# Offer Status by Department
# ---------------------------------------------------------

def department_status(df):

    dept_col = find_column(
        df,
        ["department", "team"]
    )

    status_col = find_column(
        df,
        ["offer_status", "status"]
    )

    if dept_col is None or status_col is None:
        return go.Figure()

    summary = (

        df.groupby(
            [dept_col, status_col]
        )

        .size()

        .reset_index(name="Count")

    )

    fig = px.bar(

        summary,

        x=dept_col,

        y="Count",

        color=status_col,

        barmode="group",

        title="Department vs Offer Status"

    )

    return fig


# ---------------------------------------------------------
# Acceptance Rate Gauge
# ---------------------------------------------------------

def acceptance_gauge(rate):

    fig = go.Figure(

        go.Indicator(

            mode="gauge+number",

            value=rate,

            title={"text": "Acceptance Rate %"},

            gauge={

                "axis": {
                    "range": [0, 100]
                }

            }

        )

    )

    fig.update_layout(height=350)

    return fig