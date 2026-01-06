# ===============================
# amount_cleaning.py
# ===============================
import re
import numpy as np
import pandas as pd

def clean_amount(df: pd.DataFrame) -> pd.DataFrame:
    """
    Cleans and standardizes the 'Amount' column.
    Adds:
      - Amount_orig: original string version
      - Amount_float: parsed numeric value
      - Amount_IsRefund: 1 if refund (negative)
      - Amount_Abs: absolute transaction amount
      - Amount_zscore: z-score normalized version (mean=0, std=1)
    """

    # Keep original string version
    df["Amount_orig"] = df["Amount"].astype(str)

    #Normalize string and parse currency to float
    def parse_currency(x: str):
        if x is None or (isinstance(x, float) and np.isnan(x)):
            return np.nan
        s = str(x).strip()
        # handle parentheses -> negative
        neg = s.startswith('(') and s.endswith(')')
        s = s.replace('(', '').replace(')', '')
        # remove $ and commas and spaces
        s = s.replace('$', '').replace(',', '').strip()
        # some rows may be like '$-99.00' or ' - 99.00 '
        s = re.sub(r'\s+', '', s)
        try:
            val = float(s)
        except:
            return np.nan
        return -abs(val) if neg else val

    #Create the "Amount_float" column which stores the cleaned amount
    df["Amount_float"] = df["Amount"].map(parse_currency)

    #Create the Refund flag (negative after parsing)
    df["Amount_IsRefund"] = (df["Amount_float"] < 0).astype(int)

    #Create the Magnitude column (always >= 0)
    df["Amount_Abs"] = df["Amount_float"].abs()

    #Z-score normalization (using only non NaN values)
    mean_val = df["Amount_float"].mean()
    std_val = df["Amount_float"].std()
    if std_val == 0 or np.isnan(std_val):
        df["Amount_zscore"] = np.nan
    else:
        df["Amount_zscore"] = (df["Amount_float"] - mean_val) / std_val

    #Summary prints 
    amt_nulls = df["Amount_float"].isna().sum()
    unique_examples = df["Amount_orig"].head(5).tolist()
    print(f"[Amount] parsed; NaNs={amt_nulls}. Examples: {unique_examples}")
    print(f"[Amount] mean={mean_val:.2f}, std={std_val:.2f}")

    return df