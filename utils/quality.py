import pandas as pd
from datetime import datetime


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
# Missing Values
# ---------------------------------------------------------

def missing_values(df):

    report = pd.DataFrame()

    report["Column"] = df.columns

    report["Missing Values"] = df.isna().sum().values

    report["Missing %"] = (
        df.isna().mean() * 100
    ).round(2).values

    return report.sort_values(
        "Missing %",
        ascending=False
    )


# ---------------------------------------------------------
# Duplicate Rows
# ---------------------------------------------------------

def duplicate_rows(df):

    return df.duplicated().sum()


# ---------------------------------------------------------
# Duplicate Candidate IDs
# ---------------------------------------------------------

def duplicate_candidates(df):

    candidate_col = find_column(
        df,
        [
            "candidate_id",
            "candidate",
            "applicant"
        ]
    )

    if candidate_col is None:
        return 0

    return df[candidate_col].duplicated().sum()


# ---------------------------------------------------------
# Duplicate Offer IDs
# ---------------------------------------------------------

def duplicate_offers(df):

    offer_col = find_column(
        df,
        [
            "offer_id",
            "offer"
        ]
    )

    if offer_col is None:
        return 0

    return df[offer_col].duplicated().sum()


# ---------------------------------------------------------
# Negative Salary
# ---------------------------------------------------------

def negative_salary(df):

    salary_col = find_column(
        df,
        [
            "salary",
            "package",
            "ctc"
        ]
    )

    if salary_col is None:
        return 0

    salary = pd.to_numeric(
        df[salary_col],
        errors="coerce"
    )

    return (salary < 0).sum()


# ---------------------------------------------------------
# Future Dates
# ---------------------------------------------------------

def future_dates(df):

    today = datetime.today()

    count = 0

    for col in df.columns:

        if "date" in col.lower():

            try:

                dates = pd.to_datetime(
                    df[col],
                    errors="coerce"
                )

                count += (dates > today).sum()

            except Exception:
                pass

    return count


# ---------------------------------------------------------
# Invalid Dates
# ---------------------------------------------------------

def invalid_dates(df):

    invalid = 0

    for col in df.columns:

        if "date" in col.lower():

            try:

                converted = pd.to_datetime(
                    df[col],
                    errors="coerce"
                )

                invalid += (
                    converted.isna()
                    &
                    df[col].notna()
                ).sum()

            except Exception:
                pass

    return invalid


# ---------------------------------------------------------
# Missing Candidate IDs
# ---------------------------------------------------------

def missing_candidate_ids(df):

    candidate_col = find_column(
        df,
        [
            "candidate_id",
            "candidate",
            "applicant"
        ]
    )

    if candidate_col is None:
        return 0

    return df[candidate_col].isna().sum()


# ---------------------------------------------------------
# Missing Departments
# ---------------------------------------------------------

def missing_departments(df):

    dept_col = find_column(
        df,
        [
            "department",
            "team"
        ]
    )

    if dept_col is None:
        return 0

    return df[dept_col].isna().sum()


# ---------------------------------------------------------
# Freshness Check
# ---------------------------------------------------------

def freshness(df):

    latest = None

    for col in df.columns:

        if "date" in col.lower():

            try:

                dates = pd.to_datetime(
                    df[col],
                    errors="coerce"
                )

                value = dates.max()

                if latest is None:

                    latest = value

                elif value > latest:

                    latest = value

            except Exception:
                pass

    if latest is None:

        return "Unknown"

    difference = (
        datetime.today() - latest
    ).days

    if difference <= 1:

        return "Fresh"

    elif difference <= 7:

        return "Needs Review"

    else:

        return "Outdated"


# ---------------------------------------------------------
# Data Quality Score
# ---------------------------------------------------------

def quality_score(df):

    score = 100

    score -= duplicate_rows(df)

    score -= duplicate_candidates(df)

    score -= duplicate_offers(df)

    score -= negative_salary(df)

    score -= future_dates(df)

    score -= invalid_dates(df)

    score -= missing_candidate_ids(df)

    score -= missing_departments(df)

    return max(score, 0)


# ---------------------------------------------------------
# Complete Quality Report
# ---------------------------------------------------------

def quality_report(df):

    return {

        "Duplicate Rows":
            duplicate_rows(df),

        "Duplicate Candidates":
            duplicate_candidates(df),

        "Duplicate Offers":
            duplicate_offers(df),

        "Negative Salary":
            negative_salary(df),

        "Future Dates":
            future_dates(df),

        "Invalid Dates":
            invalid_dates(df),

        "Missing Candidate IDs":
            missing_candidate_ids(df),

        "Missing Departments":
            missing_departments(df),

        "Freshness":
            freshness(df),

        "Quality Score":
            quality_score(df)

    }