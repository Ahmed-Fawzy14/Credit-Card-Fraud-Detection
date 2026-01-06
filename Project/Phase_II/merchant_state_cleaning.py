# merchant_state_cleaning.py
import pandas as pd
import numpy as np
import re
from typing import Optional

def clean_merchant_state(df: pd.DataFrame,
                         wb_path: str = "world_bank_country_groups.csv") -> pd.DataFrame:
    """
        Cleans and classifies the 'Merchant State' column into development categories using World Bank FY2025 data.
        Adds:
        - MerchantState_Clean: standardized text version of the original state/country
        - DevCategory: assigned development level (Developed / Developing / UnderDeveloped / Unknown)
        - One-hot columns:
            * DevCat_Developed
            * DevCat_Developing
            * DevCat_UnderDeveloped
            * DevCat_Unknown
    """

    # Load and prepare World Bank reference
    wb = pd.read_csv(wb_path)
    wb["Country"] = wb["Country"].str.strip().str.title()


    #Converting the WB data to bins
    income_to_dev = {
        "High income": "Developed",
        "Upper middle income": "Developing",
        "Lower middle income": "Developing",
        "Low income": "UnderDeveloped"
    }
    wb["DevCategory"] = wb["IncomeGroup"].map(income_to_dev)

    # dicitonary for quick lookup
    COUNTRY_TO_DEV = dict(zip(wb["Country"], wb["DevCategory"]))


    #Defin. State code of the US
    US_STATES = {
        "AL","AK","AZ","AR","CA","CO","CT","DE","FL","GA","HI","ID","IL","IN","IA",
        "KS","KY","LA","ME","MD","MA","MI","MN","MS","MO","MT","NE","NV","NH","NJ",
        "NM","NY","NC","ND","OH","OK","OR","PA","RI","SC","SD","TN","TX","UT","VT",
        "VA","WA","WV","WI","WY","DC"
    }

    #Military areas etc. in the US 
    US_PSEUDO = {"AA","AE","AP"}

    #Put the dicitonary entries into the bins
    def classify(val: Optional[str]) -> str:
        if not isinstance(val, str) or not val.strip():
            return "Unknown"
        v = val.strip()
        # US states
        if re.fullmatch(r"[A-Z]{2}", v):
            #By default US states are developed
            if v in US_STATES:
                return "Developed"
            if v in US_PSEUDO:
                return "Unknown"
        # normalize capitalization
        name = v.title()
        if name in COUNTRY_TO_DEV:
            return COUNTRY_TO_DEV[name]
        # not found then Developing by default
        return "Developing"


    #Turn each entry into a string and remove spaces
    df["MerchantState_Clean"] = df["Merchant State"].astype(str).str.strip()

    #Create the new column for the bine=ned categories
    df["DevCategory"] = df["MerchantState_Clean"].map(classify)

    dev_binned = pd.get_dummies(df["DevCategory"], prefix="DevCat")
    df = pd.concat([df, dev_binned], axis=1)

    print("[Merchant State] DevCategory counts:")
    print(df["DevCategory"].value_counts(dropna=False), "\n")

    return df