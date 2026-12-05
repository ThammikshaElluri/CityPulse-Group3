# city pulse analysis
# run: python scripts/analysis.py

import pandas as pd

pd.set_option("display.width", 140)
pd.set_option("display.max_columns", 20)
pd.set_option("display.float_format", "{:,.2f}".format)

df = pd.read_csv("data/cleaned_data.csv")

# only completed orders are actual sales
comp = df[df["Order_Status"] == "Completed"].copy()

# 6. customer segments
print("\n--- 6. Segments ---")
seg = comp.groupby("Customer_Segment").agg(
    Net_Revenue=("Net_Revenue", "sum"),
    Orders=("Transaction_ID", "count"),
    Avg_Discount=("Discount_Pct", "mean")
)
seg["AOV"] = seg["Net_Revenue"] / seg["Orders"]
seg["Avg_Discount"] = seg["Avg_Discount"] * 100

# repeat customer means more than 1 completed order (not counting GUEST)
named = comp[comp["Customer_ID"] != "GUEST"]
count = named.groupby("Customer_ID").size()
repeat = count[count > 1].index

rate = {}
for s in seg.index:
    cust = named[named["Customer_Segment"] == s]["Customer_ID"].unique()
    r = 0
    for c in cust:
        if c in repeat:
            r = r + 1
    rate[s] = r / len(cust) * 100
seg["Repeat_%"] = pd.Series(rate)
print(seg)
print("Overall repeat rate:", round(len(repeat) / len(count) * 100, 1), "%")


# 7. returns and cancellations (all orders)
print("\n--- 7. Order status ---")
print(df["Order_Status"].value_counts(normalize=True) * 100)
print()
print(pd.crosstab(df["Product_Category"], df["Order_Status"], normalize="index") * 100)

ret = df[df["Order_Status"] == "Returned"]["Gross_Revenue"].sum()
canc = df[df["Order_Status"] == "Cancelled"]["Gross_Revenue"].sum()
print("\nLost to returns:", round(ret, 2))
print("Lost to cancellations:", round(canc, 2))
print("Total lost:", round(ret + canc, 2))


# 8. delivery days vs rating (all orders)
print("\n--- 8. Delivery vs Rating ---")
print("Correlation:", round(df["Delivery_Days"].corr(df["Customer_Rating"]), 3))
dl = df.groupby("Delivery_Days").agg(
    Avg_Rating=("Customer_Rating", "mean"),
    Orders=("Transaction_ID", "count")
)
print(dl)


# 9. discount tiers
print("\n--- 9. Discount tiers ---")
def tier(d):
    p = round(d * 100)
    if p == 0:
        return "0%"
    elif p <= 10:
        return "1-10%"
    elif p <= 20:
        return "11-20%"
    else:
        return "above 20%"

comp["Tier"] = comp["Discount_Pct"].apply(tier)
t = comp.groupby("Tier").agg(
    Orders=("Transaction_ID", "count"),
    Avg_Units=("Quantity", "mean"),
    Avg_Revenue=("Net_Revenue", "mean")
)
print(t.reindex(["0%", "1-10%", "11-20%", "above 20%"]))


# 10. payment methods (all orders)
print("\n--- 10. Payment ---")
pay = df.groupby("Payment_Method").agg(
    Net_Revenue=("Net_Revenue", "sum"),
    Orders=("Transaction_ID", "count")
)
pay["AOV"] = pay["Net_Revenue"] / pay["Orders"]
pay["Share_%"] = pay["Net_Revenue"] / pay["Net_Revenue"].sum() * 100
print(pay.sort_values("Orders", ascending=False))
print()
print(pd.crosstab(df["Store_City"], df["Payment_Method"], normalize="index") * 100)
