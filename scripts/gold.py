# city pulse - gold layer (business answers)
# run: python scripts/gold.py

import pandas as pd

pd.set_option("display.width", 140)
pd.set_option("display.max_columns", 20)

df = pd.read_csv("data/silver_data.csv")

# only completed orders are real sales
done = df[df["Order_Status"] == "Completed"]
total_revenue = done["Net_Revenue"].sum()


# 1 - main numbers
print("\n--- 1. Main numbers (completed orders) ---")
kpi = pd.DataFrame({
    "Orders": [len(done)],
    "Units_Sold": [done["Quantity"].sum()],
    "Gross_Revenue": [done["Gross_Revenue"].sum()],
    "Discount_Amount": [done["Discount_Amount"].sum()],
    "Net_Revenue": [total_revenue],
    "AOV": [total_revenue / len(done)]
})
kpi = kpi.round(2)
print(kpi)
kpi.to_csv("reports/gold_kpis.csv", index=False)


# 2 - which city earns the most
print("\n--- 2. City and zone ---")
city = done.groupby(["Store_Zone", "Store_City"]).agg(
    Net_Revenue=("Net_Revenue", "sum"),
    Orders=("Transaction_ID", "count")
)
city["AOV"] = city["Net_Revenue"] / city["Orders"]
city["Share_%"] = city["Net_Revenue"] / total_revenue * 100
city = city.sort_values("Net_Revenue", ascending=False).round(2)
print(city)
city.to_csv("reports/gold_city_leaderboard.csv")


# 3 - which category and products sell the most
print("\n--- 3. Category and top 5 products ---")
category = done.groupby("Product_Category").agg(
    Net_Revenue=("Net_Revenue", "sum"),
    Units=("Quantity", "sum"),
    Avg_Discount=("Discount_Pct", "mean")
)
category["Avg_Discount"] = category["Avg_Discount"] * 100
category = category.sort_values("Net_Revenue", ascending=False).round(2)
print(category)
category.to_csv("reports/gold_category.csv")

top5 = done.groupby("Product_SKU")["Net_Revenue"].sum()
top5 = top5.sort_values(ascending=False).head(5).round(2)
print(top5)
top5.to_csv("reports/gold_top5_skus.csv")


# 4 - revenue for every month
print("\n--- 4. Monthly ---")
month = done.groupby("Order_Month").agg(
    Net_Revenue=("Net_Revenue", "sum"),
    Orders=("Transaction_ID", "count")
)
month["Growth_%"] = month["Net_Revenue"].pct_change() * 100
month = month.round(2)
print(month)
month.to_csv("reports/gold_monthly.csv")


# 5 - which day is best
print("\n--- 5. Day of week ---")
days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
day = done.groupby("Order_DayOfWeek").agg(
    Orders=("Transaction_ID", "count"),
    Net_Revenue=("Net_Revenue", "sum")
)
day["AOV"] = day["Net_Revenue"] / day["Orders"]
day = day.reindex(days).round(2)
print(day)
day.to_csv("reports/gold_day_of_week.csv")

weekend = done.groupby("Is_Weekend").agg(
    Orders=("Transaction_ID", "count"),
    Net_Revenue=("Net_Revenue", "sum")
)
weekend["AOV"] = weekend["Net_Revenue"] / weekend["Orders"]
weekend = weekend.round(2)
print(weekend)
print("Busiest day:", day["Orders"].idxmax())
weekend.to_csv("reports/gold_weekend.csv")
