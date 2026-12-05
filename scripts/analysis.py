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


