# city pulse - bronze layer (cleaning)
# run: python scripts/bronze.py

import pandas as pd
import numpy as np

# read everything as text first
df = pd.read_csv("data/raw_data.csv", dtype=str)
print("rows at start:", len(df))


# step 1 - remove duplicate rows
df = df.drop_duplicates()
print("after step 1 (duplicates):", len(df))


# step 2 - remove extra spaces and fix capital letters
for col in df.columns:
    df[col] = df[col].str.strip()

df["Customer_Segment"] = df["Customer_Segment"].str.title()
df["Product_Category"] = df["Product_Category"].str.title()
df["Order_Status"] = df["Order_Status"].str.title()

# title() changes VIP to Vip, so change it back
df["Customer_Segment"] = df["Customer_Segment"].replace("Vip", "VIP")

payments = {
    "cc": "Credit Card",
    "credit card": "Credit Card",
    "dc": "Debit Card",
    "debit card": "Debit Card",
    "wallet": "Digital Wallet",
    "digital wallet": "Digital Wallet",
    "upi": "UPI",
    "cash": "Cash"
}
df["Payment_Method"] = df["Payment_Method"].str.lower().map(payments)
df["Payment_Method"] = df["Payment_Method"].fillna("Unknown")
print("after step 2 (spaces and capitals):", len(df))


# step 3 - fix city names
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
print("after step 3 (cities):", len(df))


# step 4 - fix dates
# some dates start with the year (2025-01-03) and some start with the day (03/01/2025)
# dayfirst=True reads the first type wrongly, so we do them separately
year_first = df["Order_Date"].str.startswith("2025", na=False)
dates1 = pd.to_datetime(df["Order_Date"][year_first], format="mixed", errors="coerce")
dates2 = pd.to_datetime(df["Order_Date"][~year_first], format="mixed", dayfirst=True, errors="coerce")
df["Order_Date"] = pd.concat([dates1, dates2])

# remove rows with a wrong or empty date
df = df.dropna(subset=["Order_Date"])
print("after step 4 (dates):", len(df))


# step 5 - change text to numbers
df["Quantity"] = df["Quantity"].replace({"two": "2", "three": "3"})
df["Quantity"] = pd.to_numeric(df["Quantity"], errors="coerce")

df["Unit_Price"] = df["Unit_Price"].str.replace("$", "").str.replace(",", "")
df["Unit_Price"] = pd.to_numeric(df["Unit_Price"], errors="coerce")

df["Delivery_Days"] = df["Delivery_Days"].str.replace(" days", "")
df["Delivery_Days"] = pd.to_numeric(df["Delivery_Days"], errors="coerce")
print("after step 5 (numbers):", len(df))


# step 6 - make every discount a number from 0 to 0.80
def fix_discount(x):
    if pd.isna(x):              # empty
        return 0.0
    x = float(x.replace("%", ""))
    if x >= 1:                  # 15 or 15% means 0.15
        x = x / 100
    if x < 0 or x > 0.80:       # not possible
        return 0.0
    return x

df["Discount_Pct"] = df["Discount_Pct"].apply(fix_discount)
print("after step 6 (discounts):", len(df))


# step 7 - fill empty values
zones = {
    "Mumbai": "West",
    "Pune": "West",
    "Bengaluru": "South",
    "Hyderabad": "South",
    "Delhi": "North"
}
df["Store_Zone"] = df["Store_Zone"].fillna(df["Store_City"].map(zones))
df["Customer_ID"] = df["Customer_ID"].fillna("GUEST")
df["Customer_Segment"] = df["Customer_Segment"].fillna("Regular")

# a price of 0 or less is wrong, use the middle (median) price of that product
df.loc[df["Unit_Price"] <= 0, "Unit_Price"] = np.nan
middle_price = df.groupby("Product_SKU")["Unit_Price"].transform("median")
df["Unit_Price"] = df["Unit_Price"].fillna(middle_price)
print("after step 7 (empty values):", len(df))


# step 8 - keep quantity from 1 to 100 and fix delivery days
df = df[(df["Quantity"] > 0) & (df["Quantity"] <= 100)]
df["Quantity"] = df["Quantity"].astype(int)

df.loc[df["Delivery_Days"] < 0, "Delivery_Days"] = np.nan
df["Delivery_Days"] = df["Delivery_Days"].fillna(df["Delivery_Days"].median())
df["Delivery_Days"] = df["Delivery_Days"].astype(int)
print("after step 8 (quantity):", len(df))


# step 9 - rating must be from 1 to 5
df["Customer_Rating"] = pd.to_numeric(df["Customer_Rating"])
df.loc[df["Customer_Rating"] < 1, "Customer_Rating"] = np.nan
df.loc[df["Customer_Rating"] > 5, "Customer_Rating"] = np.nan
middle_rating = df.groupby("Product_Category")["Customer_Rating"].transform("median").round(1)
df["Customer_Rating"] = df["Customer_Rating"].fillna(middle_rating)
print("after step 9 (ratings):", len(df))


# step 1 again - if the same Transaction_ID is there twice, keep the first one
# we do it here because the wrong rows are already removed, so the first one is a good row
df = df.drop_duplicates(subset="Transaction_ID")
print("after removing repeated IDs:", len(df))


# step 10 - check and save
empty = df.isna().sum().sum()
print("empty values:", empty)
assert empty == 0

df.to_csv("data/bronze_data.csv", index=False)
print("saved data/bronze_data.csv")
