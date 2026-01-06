# ===============================
# main_cleaning.py
# ===============================
import pandas as pd
from amount_cleaning import clean_amount
from use_chip_cleaning import clean_use_chip
from errors_cleaning import clean_errors
from merchant_state_cleaning import clean_merchant_state
from merchant_city_cleaning import clean_merchant_city

def main():
    # --------------------------------------------
    # 1. Load dataset
    # --------------------------------------------
    df = pd.read_csv("sampled_dataset.csv")
    print(f"Loaded dataset with {len(df)} rows")

    # --------------------------------------------
    # 2. Apply feature-specific cleaning steps
    # --------------------------------------------

    # Each function modifies df and returns it back
    df = clean_amount(df)  # Clean Amount feature
    df = clean_use_chip(df) #Clean and bin use chip feature
    df = clean_errors(df) #Clean and bin errors
    df = clean_merchant_state(df) #clean and bin merchant states
    df = clean_merchant_city(df)

    # --------------------------------------------
    # 3. Save final cleaned dataset
    # --------------------------------------------
    df.to_csv("cleaned_dataset.csv", index=False)
    print("Cleaned dataset saved as cleaned_dataset.csv")

if __name__ == "__main__":
    main()