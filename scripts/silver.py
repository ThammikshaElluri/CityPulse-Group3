# city pulse - silver layer (adding new columns)
# run: python scripts/silver.py

import pandas as pd

df = pd.read_csv("data/bronze_data.csv")
print("rows:", len(df))


# step 1 - money columns
df["Gross_Revenue"] = (df["Quantity"] * df["Unit_Price"]).round(2)
df["Net_Revenue"] = (df["Gross_Revenue"] * (1 - df["Discount_Pct"])).round(2)
df["Discount_Amount"] = (df["Gross_Revenue"] - df["Net_Revenue"]).round(2)


# step 2 - date columns
df["Order_Date"] = pd.to_datetime(df["Order_Date"])
df["Order_Month"] = df["Order_Date"].dt.strftime("%Y-%m")
df["Order_DayOfWeek"] = df["Order_Date"].dt.day_name()
df["Is_Weekend"] = df["Order_DayOfWeek"].isin(["Saturday", "Sunday"])


# step 3 - discount groups
def discount_tier(x):
    percent = round(x * 100)
    if percent == 0:
        return "0% (Full Price)"
    elif percent <= 10:
        return "1%–10% (Low)"
    elif percent <= 20:
        return "11%–20% (Medium)"
    else:
        return ">20% (Deep)"

df["Discount_Tier"] = df["Discount_Pct"].apply(discount_tier)


# step 4 - is the customer a guest?
df["Is_Guest"] = df["Customer_ID"] == "GUEST"


# step 5 - money lost when the order is returned or cancelled
df["Revenue_Lost"] = 0.0
lost = df["Order_Status"].isin(["Returned", "Cancelled"])
df.loc[lost, "Revenue_Lost"] = df["Gross_Revenue"]


# step 6 - round money, check and save
df["Unit_Price"] = df["Unit_Price"].round(2)

empty = df.isna().sum().sum()
print("empty values:", empty)
assert empty == 0

print("columns:", list(df.columns))
print("shape:", df.shape)

df.to_csv("data/silver_data.csv", index=False)
print("saved data/silver_data.csv")
