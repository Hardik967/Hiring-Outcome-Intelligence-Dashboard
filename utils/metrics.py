import pandas as pd
import numpy as np


# -------------------------------------------------
# Safe Column Finder
# -------------------------------------------------

def find_column(df, keywords):
    """
    Finds the first column containing any keyword.
    """

    for key in keywords:
        for col in df.columns:
            if key.lower() in col.lower():
                return col
    return None


# -------------------------------------------------
# Total Candidates
# -------------------------------------------------

def total_candidates(df):

    candidate_col = find_column(
        df,
        ["candidate_id", "candidate", "applicant"]
    )

    if candidate_col:
        return df[candidate_col].nunique()

    return len(df)


# -------------------------------------------------
# Offers Generated
# -------------------------------------------------

def offers_generated(df):

    offer_col = find_column(
        df,
        ["offer_status", "offer"]
    )

    if offer_col:
        return df[offer_col].notna().sum()

    return 0


# -------------------------------------------------
# Accepted Offers
# -------------------------------------------------

def accepted_offers(df):

    status_col = find_column(
        df,
        ["offer_status", "status"]
    )

    if status_col is None:
        return 0

    return (
        df[status_col]
        .astype(str)
        .str.lower()
        .str.contains("accept")
        .sum()
    )


# -------------------------------------------------
# Declined Offers
# -------------------------------------------------

def declined_offers(df):

    status_col = find_column(
        df,
        ["offer_status", "status"]
    )

    if status_col is None:
        return 0

    return (
        df[status_col]
        .astype(str)
        .str.lower()
        .str.contains("declin|reject")
        .sum()
    )


# -------------------------------------------------
# Pending Offers
# -------------------------------------------------

def pending_offers(df):

    status_col = find_column(
        df,
        ["offer_status", "status"]
    )

    if status_col is None:
        return 0

    return (
        df[status_col]
        .astype(str)
        .str.lower()
        .str.contains("pending")
        .sum()
    )


# -------------------------------------------------
# Expired Offers
# -------------------------------------------------

def expired_offers(df):

    status_col = find_column(
        df,
        ["offer_status", "status"]
    )

    if status_col is None:
        return 0

    return (
        df[status_col]
        .astype(str)
        .str.lower()
        .str.contains("expire")
        .sum()
    )


# -------------------------------------------------
# Offer Acceptance Rate
# -------------------------------------------------

def acceptance_rate(df):

    generated = offers_generated(df)

    if generated == 0:
        return 0

    accepted = accepted_offers(df)

    return round((accepted / generated) * 100, 2)


# -------------------------------------------------
# eSign Completion
# -------------------------------------------------

def esign_completion(df):

    sign_col = find_column(
        df,
        ["esign", "signature", "signed"]
    )

    if sign_col is None:
        return 0

    return (
        df[sign_col]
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
        .sum()
    )


# -------------------------------------------------
# eSign Completion Rate
# -------------------------------------------------

def esign_rate(df):

    generated = offers_generated(df)

    if generated == 0:
        return 0

    completed = esign_completion(df)

    return round(
        completed / generated * 100,
        2
    )


# -------------------------------------------------
# Average Salary
# -------------------------------------------------

def average_salary(df):

    salary_col = find_column(
        df,
        ["salary", "package", "ctc"]
    )

    if salary_col is None:
        return 0

    return round(
        pd.to_numeric(
            df[salary_col],
            errors="coerce"
        ).mean(),
        2
    )


# -------------------------------------------------
# Department Summary
# -------------------------------------------------

def department_summary(df):

    dept_col = find_column(
        df,
        ["department", "team"]
    )

    if dept_col is None:
        return pd.DataFrame()

    return (
        df.groupby(dept_col)
        .size()
        .reset_index(name="Candidates")
        .sort_values(
            "Candidates",
            ascending=False
        )
    )


# -------------------------------------------------
# Recruiter Summary
# -------------------------------------------------

def recruiter_summary(df):

    recruiter_col = find_column(
        df,
        ["recruiter", "owner", "hr"]
    )

    if recruiter_col is None:
        return pd.DataFrame()

    return (
        df.groupby(recruiter_col)
        .size()
        .reset_index(name="Offers")
        .sort_values(
            "Offers",
            ascending=False
        )
    )


# -------------------------------------------------
# KPI Dictionary
# -------------------------------------------------

def get_kpis(df):

    return {

        "Total Candidates": total_candidates(df),

        "Offers Generated": offers_generated(df),

        "Accepted": accepted_offers(df),

        "Pending": pending_offers(df),

        "Declined": declined_offers(df),

        "Expired": expired_offers(df),

        "Acceptance Rate": acceptance_rate(df),

        "eSign Completed": esign_completion(df),

        "eSign Rate": esign_rate(df),

        "Average Salary": average_salary(df)

    }