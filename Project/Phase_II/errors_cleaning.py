# ===============================
# errors_cleaning.py
# ===============================
import numpy as np
import pandas as pd
import re
from typing import List, Set

def clean_errors(df: pd.DataFrame) -> pd.DataFrame:
    """
    Cleans and groups the 'Errors?' column into semantic bins, then one-hot encodes.
    
    Binning logic (case-insensitive, comma-separated tokens supported):
      - Authentication Error  -> any of: Bad PIN, Bad CVV, Bad Expiration, Bad Zipcode
      - Insufficient Balance  -> 'Insufficient Balance'
      - Card Error            -> 'Bad Card Number'
      - Technical Error       -> 'Technical Glitch'
      - Multiple Errors       -> if tokens map to >1 distinct bins
      - NoError               -> empty / NaN / blank
    Adds:
      - Errors_Bin (string categorical)
      - ErrBin_* one-hot columns
      - HasError (1 if Errors_Bin != 'NoError')
    """

    # Normalize a cell into list of comma seperated tokens 
    def _split_tokens(cell: str) -> List[str]:
        
        #If empty or NAN
        if cell is None or (isinstance(cell, float) and np.isnan(cell)):
            return []
        s = str(cell).strip()
        if not s:
            return []
        
        # normalize commas and spaces
        s = re.sub(r'\s*,\s*', ',', s.strip())

        # title-case tokens to normalize variants like "bad pin" to "Bad Pin"
        return [tok.strip().title() for tok in s.split(",") if tok.strip()]

    #  keyword dictionaries per bin (bin split)
    AUTH_TOKENS = {"Bad Pin", "Bad Cvv", "Bad Expiration", "Bad Zipcode"}
    INSUFF_TOKENS = {"Insufficient Balance"}
    CARD_TOKENS = {"Bad Card Number"}
    TECH_TOKENS = {"Technical Glitch"}

    def _map_tokens_to_bin(tokens: List[str]) -> str:
        if not tokens:
            return "NoError"

        matched_bins: Set[str] = set()
        for t in tokens:
            if t in AUTH_TOKENS:
                matched_bins.add("Authentication Error")
            elif t in INSUFF_TOKENS:
                matched_bins.add("Insufficient Balance")
            elif t in CARD_TOKENS:
                matched_bins.add("Card Error")
            elif t in TECH_TOKENS:
                matched_bins.add("Technical Error")
            else:
                # If any  unknown token appears, treat it conservatively as Technical Error.
                matched_bins.add("Technical Error")

        if len(matched_bins) == 0:
            return "NoError"
        if len(matched_bins) == 1:
            return next(iter(matched_bins))
        return "Multiple Errors"

    #  Create the coulmns for the binned category 
    df["Errors_raw"] = df["Errors?"].astype(str) 
    df["Errors_tokens"] = df["Errors?"].map(_split_tokens)
    df["Errors_Bin"] = df["Errors_tokens"].map(_map_tokens_to_bin)

    #  Creates the coulmn for a flag if any error exists
    df["HasError"] = (df["Errors_Bin"] != "NoError").astype(int)

    #  one-hot encode the bin 
    err_dummies = pd.get_dummies(df["Errors_Bin"], prefix="ErrBin")
    df = pd.concat([df, err_dummies], axis=1)

    #  quick summaries 
    print("[Errors] value counts after binning:")
    print(df["Errors_Bin"].value_counts(dropna=False), "\n")
    print("[Errors] One-hot columns added:", list(err_dummies.columns))

    return df