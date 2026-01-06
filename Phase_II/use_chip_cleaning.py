# ===============================
# use_chip_cleaning.py
# ===============================
import numpy as np
import pandas as pd

def clean_use_chip(df: pd.DataFrame) -> pd.DataFrame:
    """
    Cleans and one-hot encodes the 'Use Chip' column.
    Adds:
      - Cleaned 'Use Chip' text (standardized)
      - One-hot columns:
          * UseChip_ChipTransaction
          * UseChip_SwipeTransaction
          * UseChip_OnlineTransaction
    """

    #  Convert to string and clean
    df["Use Chip"] = (
        df["Use Chip"]
        .astype(str)
        .str.strip()   #remove spaces
        .str.title()   # normalize capitalization
    )

    #  Map expected categories and handle typos/missing 
    mapping = {
        "Chip Transaction": "Chip Transaction",
        "Swipe Transaction": "Swipe Transaction",
        "Online Transaction": "Online Transaction",
        "Nan": np.nan,   # handle string 'nan'
    }
    df["Use Chip"] = df["Use Chip"].map(mapping).fillna("Unknown")

    # Quick summary print
    print("[Use Chip] unique values after cleaning:")
    print(df["Use Chip"].value_counts(dropna=False), "\n")

    #  One-hot encode the cleaned column 
    use_chip_encoded = pd.get_dummies(df["Use Chip"], prefix="UseChip")

    #  Concatenate encoded columns back to df 
    df = pd.concat([df, use_chip_encoded], axis=1)

    #  Print resulting columns for check 
    print("[Use Chip] One-hot columns added:", list(use_chip_encoded.columns))

    return df