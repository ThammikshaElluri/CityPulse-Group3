# city pulse data cleaning
# run: python scripts/clean.py

import pandas as pd
import numpy as np

# reading everything as string first
df = pd.read_csv("data/raw_data.csv", dtype=str)
print("rows at start:", len(df))

# step 1 - remove duplicate rows
df = df.drop_duplicates()
print("after duplicates:", len(df))

# step 2 - remove spaces and fix capital letters
for col in df.columns:
    df[col] = df[col].str.strip()
df = df.replace("", np.nan)

df["Customer_Segment"] = df["Customer_Segment"].str.title()
df["Product_Category"] = df["Product_Category"].str.title()
df["Order_Status"] = df["Order_Status"].str.title()
# title() makes VIP as Vip so changing it back
df["Customer_Segment"] = df["Customer_Segment"].replace("Vip", "VIP")

payment = {
    "cc": "Credit Card",
    "credit card": "Credit Card",
    "dc": "Debit Card",
    "debit card": "Debit Card",
    "wallet": "Digital Wallet",
    "digital wallet": "Digital Wallet",
    "upi": "UPI",
    "cash": "Cash"
}
df["Payment_Method"] = df["Payment_Method"].str.lower().map(payment)
df["Payment_Method"] = df["Payment_Method"].fillna("Unknown")

# step 3 - city names
cities = {
    "mumbai": "Mumbai",
    "mumabi": "Mumbai",
    "pune": "Pune",
    "bengaluru": "Bengaluru",
    "bangalore": "Bengaluru",
    "delhi": "Delhi",
    "new delhi": "Delhi",
    "hyderabad": "Hyderabad",
    "hyd": "Hyderabad"
}
df["Store_City"] = df["Store_City"].str.lower().map(cities)

# step 4 - dates
# dates starting with year (2025-01-03) get changed wrongly if we use dayfirst=True
# so doing them separately
year_first = df["Order_Date"].str.match(r"^\d{4}", na=False)
d1 = pd.to_datetime(df["Order_Date"][year_first], format="mixed", errors="coerce")
d2 = pd.to_datetime(df["Order_Date"][~year_first], format="mixed", dayfirst=True, errors="coerce")
df["Order_Date"] = pd.concat([d1, d2])

# removing rows where date is wrong or missing
df = df.dropna(subset=["Order_Date"])
print("after dates:", len(df))

# step 5 - converting to numbers
df["Quantity"] = df["Quantity"].replace({"two": "2", "three": "3"})
df["Quantity"] = pd.to_numeric(df["Quantity"], errors="coerce")

df["Unit_Price"] = df["Unit_Price"].str.replace("$", "").str.replace(",", "")
df["Unit_Price"] = pd.to_numeric(df["Unit_Price"], errors="coerce")

df["Delivery_Days"] = df["Delivery_Days"].str.replace(" days", "")
df["Delivery_Days"] = pd.to_numeric(df["Delivery_Days"], errors="coerce")

