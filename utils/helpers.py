import pandas as pd
import streamlit as st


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
# Currency Formatter
# ---------------------------------------------------------

def format_currency(value):

    try:
        return f"₹ {float(value):,.2f}"
    except:
        return "₹ 0"


# ---------------------------------------------------------
# Percentage Formatter
# ---------------------------------------------------------

def format_percentage(value):

    try:
        return f"{float(value):.2f}%"
    except:
        return "0%"


# ---------------------------------------------------------
# Date Formatter
# ---------------------------------------------------------

def format_date(date):

    try:
        return pd.to_datetime(date).strftime("%d-%m-%Y")
    except:
        return ""


# ---------------------------------------------------------
# DataFrame Search
# ---------------------------------------------------------

def search_dataframe(df, text):

    if text == "":
        return df

    mask = df.astype(str).apply(
        lambda x: x.str.contains(
            text,
            case=False,
            na=False
        )
    ).any(axis=1)

    return df[mask]


# ---------------------------------------------------------
# Department Filter
# ---------------------------------------------------------

def filter_department(df):

    dept_col = find_column(
        df,
        [
            "department",
            "team"
        ]
    )

    if dept_col is None:
        return df

    departments = sorted(
        df[dept_col]
        .dropna()
        .unique()
    )

    selected = st.sidebar.multiselect(

        "Department",

        departments,

        default=departments

    )

    return df[
        df[dept_col].isin(selected)
    ]


# ---------------------------------------------------------
# Recruiter Filter
# ---------------------------------------------------------

def filter_recruiter(df):

    recruiter_col = find_column(
        df,
        [
            "recruiter",
            "owner",
            "hr"
        ]
    )

    if recruiter_col is None:
        return df

    recruiters = sorted(
        df[recruiter_col]
        .dropna()
        .unique()
    )

    selected = st.sidebar.multiselect(

        "Recruiter",

        recruiters,

        default=recruiters

    )

    return df[
        df[recruiter_col].isin(selected)
    ]


# ---------------------------------------------------------
# Offer Status Filter
# ---------------------------------------------------------

def filter_status(df):

    status_col = find_column(
        df,
        [
            "offer_status",
            "status"
        ]
    )

    if status_col is None:
        return df

    status = sorted(
        df[status_col]
        .dropna()
        .unique()
    )

    selected = st.sidebar.multiselect(

        "Offer Status",

        status,

        default=status

    )

    return df[
        df[status_col].isin(selected)
    ]


# ---------------------------------------------------------
# Date Filter
# ---------------------------------------------------------

def filter_date(df):

    date_col = find_column(
        df,
        [
            "offer_date",
            "acceptance_date",
            "date"
        ]
    )

    if date_col is None:
        return df

    df[date_col] = pd.to_datetime(
        df[date_col],
        errors="coerce"
    )

    minimum = df[date_col].min()
    maximum = df[date_col].max()

    if pd.isna(minimum) or pd.isna(maximum):
        return df

    start, end = st.sidebar.date_input(

        "Date Range",

        value=(
            minimum.date(),
            maximum.date()
        )

    )

    return df[
        (df[date_col].dt.date >= start)
        &
        (df[date_col].dt.date <= end)
    ]


# ---------------------------------------------------------
# Apply All Filters
# ---------------------------------------------------------

def apply_filters(df):

    df = filter_department(df)

    df = filter_recruiter(df)

    df = filter_status(df)

    df = filter_date(df)

    return df


# ---------------------------------------------------------
# Download CSV
# ---------------------------------------------------------

def download_csv(df):

    csv = df.to_csv(
        index=False
    ).encode("utf-8")

    st.download_button(

        "⬇ Download CSV",

        csv,

        "Hiring_Outcome_Report.csv",

        "text/csv"

    )


# ---------------------------------------------------------
# KPI Card
# ---------------------------------------------------------

def metric_card(title, value):

    st.metric(

        label=title,

        value=value

    )


# ---------------------------------------------------------
# Display DataFrame
# ---------------------------------------------------------

def show_table(df):

    st.dataframe(

        df,

        use_container_width=True,

        height=500

    )