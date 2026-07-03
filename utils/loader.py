import pandas as pd


# -------------------------------------------------
# Load Recruitment Dataset
# -------------------------------------------------

def load_recruitment_data(path):
    """
    Loads candidate recruitment dataset.
    """

    df = pd.read_csv(path)

    # Standardize column names
    df.columns = (
        df.columns
        .str.strip()
        .str.lower()
        .str.replace(" ", "_")
    )

    return df


# -------------------------------------------------
# Load Offer Dataset
# -------------------------------------------------

def load_offer_data(path):
    """
    Loads offer acceptance dataset.
    """

    df = pd.read_csv(path)

    df.columns = (
        df.columns
        .str.strip()
        .str.lower()
        .str.replace(" ", "_")
    )

    return df


# -------------------------------------------------
# Convert Dates
# -------------------------------------------------

def convert_dates(df):

    for column in df.columns:

        if "date" in column or "time" in column:

            try:
                df[column] = pd.to_datetime(
                    df[column],
                    errors="coerce"
                )
            except Exception:
                pass

    return df


# -------------------------------------------------
# Clean Missing Values
# -------------------------------------------------

def clean_dataframe(df):

    # Remove duplicate rows
    df = df.drop_duplicates()

    # Remove completely empty rows
    df = df.dropna(how="all")

    return df


# -------------------------------------------------
# Merge Both Datasets
# -------------------------------------------------

def merge_datasets(recruitment_df, offer_df):

    """
    Automatically finds common column and merges.
    """

    common_columns = list(
        set(recruitment_df.columns).intersection(
            set(offer_df.columns)
        )
    )

    if len(common_columns) == 0:
        raise Exception(
            "No common column found between datasets."
        )

    merge_key = common_columns[0]

    merged = recruitment_df.merge(
        offer_df,
        on=merge_key,
        how="left"
    )

    return merged


# -------------------------------------------------
# Complete Pipeline
# -------------------------------------------------

def load_data():

    recruitment = load_recruitment_data(
        "data/dataset-2.csv"
    )

    offers = load_offer_data(
        "data/offer_acceptance_events.csv"
    )

    recruitment = convert_dates(recruitment)
    offers = convert_dates(offers)

    recruitment = clean_dataframe(recruitment)
    offers = clean_dataframe(offers)

    merged = merge_datasets(
        recruitment,
        offers
    )

    return merged