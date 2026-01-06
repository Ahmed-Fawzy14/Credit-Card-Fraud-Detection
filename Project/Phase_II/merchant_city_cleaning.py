# ===============================
# merchant_city_cleaning.py
# ===============================
import numpy as np
import pandas as pd
import re
from typing import Optional

def clean_merchant_city(df: pd.DataFrame) -> pd.DataFrame:
    """
    Normalizes 'Merchant City' and derives a binary Online/Offline channel.
    Rules:
      - If value (case-insensitive, trimmed) equals 'ONLINE' -> Online
      - Any other non-empty city name -> Offline
      - Empty/NaN -> treated as Offline (can be changed if needed)

    Adds:
      - MerchantCity_Clean : normalized string
      - OnlineFlag         : 1 if Online, 0 if Offline
      - MerchantChannel    : {'Online','Offline'}
    """

    def _norm_city(x: Optional[str]) -> str:
        #If empty or NaN return empty
        if x is None or (isinstance(x, float) and pd.isna(x)):
            return ""
        #Remove spaces
        s = str(x).strip()
        #Collapse inner whitespace
        s = re.sub(r"\s+", " ", s)
        return s

    #Create a column with the normalized data
    df["MerchantCity_Clean"] = df["Merchant City"].map(_norm_city)

    #Detect ONLINE (case-insensitive)
    is_online = df["MerchantCity_Clean"].str.lower().eq("online")

    #Derive flags/categories
    df["OnlineFlag"] = is_online.astype(int)
    df["MerchantChannel"] = np.where(df["OnlineFlag"] == 1, "Online", "Offline")

    #Quick summaries
    print("[Merchant City] examples (normalized):",
          df["MerchantCity_Clean"].drop_duplicates().head(10).to_list())
    print("[Merchant City] Channel value counts:")
    print(df["MerchantChannel"].value_counts(dropna=False), "\n")

    return df
