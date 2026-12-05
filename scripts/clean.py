<<<<<<< HEAD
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

=======
# step 6 - discount should be between 0 and 0.80
def fix_discount(x):
    if pd.isna(x):
        return 0.0
    if x.endswith("%"):
        x = float(x.replace("%", "")) / 100
    else:
        x = float(x)
        if x > 1:
            x = x / 100
    if x < 0 or x > 0.80:
        return 0.0
    return x

df["Discount_Pct"] = df["Discount_Pct"].apply(fix_discount)

# step 7 - filling missing values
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

# price 0 or negative is wrong, filling with median price of that sku
df.loc[df["Unit_Price"] <= 0, "Unit_Price"] = np.nan
df["Unit_Price"] = df["Unit_Price"].fillna(df.groupby("Product_SKU")["Unit_Price"].transform("median"))

# step 8 - quantity and delivery days
df = df[(df["Quantity"] > 0) & (df["Quantity"] <= 100)]
df["Quantity"] = df["Quantity"].astype(int)
print("after quantity:", len(df))

df.loc[df["Delivery_Days"] < 0, "Delivery_Days"] = np.nan
df["Delivery_Days"] = df["Delivery_Days"].fillna(df["Delivery_Days"].median())
df["Delivery_Days"] = df["Delivery_Days"].astype(int)

# step 9 - rating should be 1 to 5
df["Customer_Rating"] = pd.to_numeric(df["Customer_Rating"], errors="coerce")
df.loc[(df["Customer_Rating"] < 1) | (df["Customer_Rating"] > 5), "Customer_Rating"] = np.nan
med_rating = df.groupby("Product_Category")["Customer_Rating"].transform("median").round(1)
df["Customer_Rating"] = df["Customer_Rating"].fillna(med_rating)

# same transaction id coming twice, keeping first one
# doing this at the end so the row we keep is already cleaned
df = df.drop_duplicates(subset="Transaction_ID", keep="first")
print("after repeated ids:", len(df))

# step 10 - new columns
df["Gross_Revenue"] = (df["Quantity"] * df["Unit_Price"]).round(2)
df["Net_Revenue"] = (df["Gross_Revenue"] * (1 - df["Discount_Pct"])).round(2)
df["Order_Month"] = df["Order_Date"].dt.strftime("%Y-%m")
df["Order_DayOfWeek"] = df["Order_Date"].dt.day_name()

# checking no missing values
print("missing values:", df.isna().sum().sum())
assert df.isna().sum().sum() == 0

df["Order_Date"] = df["Order_Date"].dt.strftime("%Y-%m-%d")
df.to_csv("data/cleaned_data.csv", index=False)
print("rows at end:", len(df))
print("saved cleaned_data.csv")
>>>>>>> origin/Thammiksha
