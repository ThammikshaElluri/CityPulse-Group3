# city pulse analysis
# run: python scripts/analysis.py

import pandas as pd

pd.set_option("display.width", 140)
pd.set_option("display.max_columns", 20)
pd.set_option("display.float_format", "{:,.2f}".format)

df = pd.read_csv("data/cleaned_data.csv")

# only completed orders are actual sales
comp = df[df["Order_Status"] == "Completed"].copy()


# 1. kpis
print("\n--- 1. KPIs (completed orders) ---")
orders = len(comp)
units = comp["Quantity"].sum()
gross = comp["Gross_Revenue"].sum()
net = comp["Net_Revenue"].sum()
discount = gross - net
aov = net / orders

print("Orders:", orders)
print("Units sold:", units)
print("Gross revenue:", round(gross, 2))
print("Discount:", round(discount, 2))
print("Net revenue:", round(net, 2))
print("AOV:", round(aov, 2))


# 2. city and zone
print("\n--- 2. City and Zone ---")
city = comp.groupby(["Store_Zone", "Store_City"]).agg(
    Net_Revenue=("Net_Revenue", "sum"),
    Orders=("Transaction_ID", "count")
)
city["AOV"] = city["Net_Revenue"] / city["Orders"]
city["Share_%"] = city["Net_Revenue"] / net * 100
print(city.sort_values("Net_Revenue", ascending=False))


# 3. category and top 5 products
print("\n--- 3. Category ---")
cat = comp.groupby("Product_Category").agg(
    Net_Revenue=("Net_Revenue", "sum"),
    Units=("Quantity", "sum"),
    Avg_Discount=("Discount_Pct", "mean")
)
cat["Avg_Discount"] = cat["Avg_Discount"] * 100
print(cat.sort_values("Net_Revenue", ascending=False))

print("\nTop 5 SKUs:")
sku = comp.groupby("Product_SKU")["Net_Revenue"].sum()
print(sku.sort_values(ascending=False).head(5))


# 4. monthly
print("\n--- 4. Monthly ---")
month = comp.groupby("Order_Month").agg(
    Net_Revenue=("Net_Revenue", "sum"),
    Orders=("Transaction_ID", "count")
)
month["Growth_%"] = month["Net_Revenue"].pct_change() * 100
print(month)


# 5. day of week
print("\n--- 5. Day of week ---")
days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
day = comp.groupby("Order_DayOfWeek").agg(
    Net_Revenue=("Net_Revenue", "sum"),
    Orders=("Transaction_ID", "count")
)
day["AOV"] = day["Net_Revenue"] / day["Orders"]
day = day.reindex(days)
print(day)

comp["Day_Type"] = "Weekday"
comp.loc[comp["Order_DayOfWeek"].isin(["Saturday", "Sunday"]), "Day_Type"] = "Weekend"
wk = comp.groupby("Day_Type").agg(
    Net_Revenue=("Net_Revenue", "sum"),
    Orders=("Transaction_ID", "count")
)
wk["AOV"] = wk["Net_Revenue"] / wk["Orders"]
print(wk)
print("Most orders on:", day["Orders"].idxmax())
print("Most revenue on:", day["Net_Revenue"].idxmax())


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
