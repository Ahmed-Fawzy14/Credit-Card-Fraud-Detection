# ===============================
# select_feature_columns.py
# ===============================
import re
import pandas as pd
from typing import List, Optional


input_csv_2 = "cleaned_dataset.csv"      
input_csv   = "final_encoded_data.csv"   
output_csv  = "final_dataset.csv"        

# -------------------
# CONFIG
# -------------------
TARGET_CANDIDATES = ["Is Fraud", "Is Fraud?", "Is_Fraud"]

# Phase-3 features (final list we keep)
PHASE3_NUMERIC = [
    "Amount_float",
    "Time_Minutes",  # keep if present (desc TBD in report)
]
PHASE3_BINARY = [
    # Channel
    "OnlineFlag",
    "UseChip_ChipTransaction",
    "UseChip_SwipeTransaction",
    # Errors
    "HasError",
    "ErrBin_AuthenticationError",
    "ErrBin_CardError",
    "ErrBin_InsufficientBalance",
    "ErrBin_TechnicalError",
    # Geography
    "DevCat_Developing",
    "DevCat_UnderDeveloped",
    "DevCat_Developed",
    # Amount flag
    "Amount_IsRefund",
]

# Extra features you requested
EXTRA_FEATURES = [
    "avg_transaction_per_user_norm",
    "avg_transaction_per_card_norm",
    "seconds",
    "seconds_1990",
    "Amount_zscore",  # will be attached from input_csv_2 if missing
]

# MCC one-hots are dynamic: MCC_XXXX
MCC_REGEX = re.compile(r"^MCC_\d{3,5}$")


def _find_target(df: pd.DataFrame) -> str:
    for c in TARGET_CANDIDATES:
        if c in df.columns:
            return c
    raise ValueError(f"Target column not found. Expected one of: {TARGET_CANDIDATES}")


def maybe_attach_amount_zscore(df_main: pd.DataFrame, zscore_csv: Optional[str]) -> pd.DataFrame:
    """
    If zscore_csv is provided and 'Amount_zscore' not already in df_main,
    read it from zscore_csv (row-aligned) and attach.
    Assumes both CSVs represent the same rows in the same order.
    """
    if "Amount_zscore" in df_main.columns or not zscore_csv:
        return df_main

    # read only the needed column to save memory
    try:
        df_z = pd.read_csv(zscore_csv, usecols=["Amount_zscore"], low_memory=False)
    except ValueError:
        raise ValueError(f"'Amount_zscore' not found in {zscore_csv}. Ensure that file contains the column.")

    if len(df_z) != len(df_main):
        raise ValueError(
            f"Row count mismatch: main CSV has {len(df_main)} rows, "
            f"but {zscore_csv} has {len(df_z)} rows. "
            "Both must align by row order for this simple attach."
        )

    df_main = df_main.copy()
    df_main["Amount_zscore"] = df_z["Amount_zscore"].values
    return df_main


def build_keep_list(df: pd.DataFrame) -> List[str]:
    """
    Build the ordered list of columns to keep:
      [extras] + [numeric] + [binary] + [MCC_*] + [target]
    Only includes columns that actually exist in df.
    """
    target_col = _find_target(df)

    # MCC_* columns present
    mcc_cols = sorted([c for c in df.columns if MCC_REGEX.match(c)])

    extras_present  = [c for c in EXTRA_FEATURES if c in df.columns]
    numeric_present = [c for c in PHASE3_NUMERIC if c in df.columns]
    binary_present  = [c for c in PHASE3_BINARY if c in df.columns]

    keep_ordered = extras_present + numeric_present + binary_present + mcc_cols + [target_col]
    if not keep_ordered:
        raise ValueError("No matching features found to keep. Check your column names.")
    return keep_ordered


def filter_csv(input_csv: str, output_csv: str, zscore_csv: Optional[str] = None) -> None:
    """
    Read the 'everything' CSV, optionally attach Amount_zscore from zscore_csv,
    drop any columns not in our final feature list, and write a compact CSV.
    """
    # Read main CSV
    df = pd.read_csv(input_csv, low_memory=False)

    # Optionally attach Amount_zscore from second CSV (row-aligned)
    df = maybe_attach_amount_zscore(df, zscore_csv)

    # Build list to keep
    keep_cols = build_keep_list(df)

    # Compute drops (for logging)
    drop_cols = [c for c in df.columns if c not in keep_cols]

    # Filter & save
    df_filtered = df[keep_cols].copy()
    df_filtered.to_csv(output_csv, index=False)

    # Console summary
    print("=== Feature selection summary ===")
    print(f"Input main:     {input_csv}")
    if zscore_csv:
        print(f"Z-score source: {zscore_csv} (attached Amount_zscore if missing)")
    print(f"Output:         {output_csv}")
    print(f"Rows:           {len(df_filtered)}")
    print(f"Kept ({len(keep_cols)} cols): {keep_cols}")
    print(f"Dropped ({len(drop_cols)} cols): {drop_cols}")


# -------------------
# RUN
# -------------------
if __name__ == "__main__":
    filter_csv(input_csv=input_csv, output_csv=output_csv, zscore_csv=input_csv_2)