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


# 6 - customer segments
print("\n--- 6. Customer segments ---")
segment = done.groupby("Customer_Segment").agg(
    Net_Revenue=("Net_Revenue", "sum"),
    Orders=("Transaction_ID", "count"),
    Avg_Discount=("Discount_Pct", "mean")
)
segment["AOV"] = segment["Net_Revenue"] / segment["Orders"]
segment["Avg_Discount"] = segment["Avg_Discount"] * 100

# repeat customer = a customer (not guest) with more than 1 completed order
named = done[done["Customer_ID"] != "GUEST"].copy()
order_count = named["Customer_ID"].value_counts()
named["Repeat"] = named["Customer_ID"].map(order_count) > 1

# count every customer only one time in each segment
customers = named.drop_duplicates(["Customer_Segment", "Customer_ID"])
segment["Repeat_%"] = customers.groupby("Customer_Segment")["Repeat"].mean() * 100
segment = segment.round(2)
print(segment)
print("All repeat customers %:", round((order_count > 1).mean() * 100, 2))
segment.to_csv("reports/gold_segments.csv")


# 7 - returned and cancelled orders (all orders)
print("\n--- 7. Order status ---")
status = df.groupby("Order_Status").agg(
    Orders=("Transaction_ID", "count"),
    Revenue_Lost=("Revenue_Lost", "sum")
)
status["Share_%"] = status["Orders"] / len(df) * 100
status = status.round(2)
print(status)
print("Total lost:", round(df["Revenue_Lost"].sum(), 2))
status.to_csv("reports/gold_order_status.csv")

status_category = pd.crosstab(df["Product_Category"], df["Order_Status"], normalize="index") * 100
status_category["Revenue_Lost"] = df.groupby("Product_Category")["Revenue_Lost"].sum()
status_category = status_category.round(2)
print(status_category)
status_category.to_csv("reports/gold_status_by_category.csv")


# 8 - does late delivery give a low rating (all orders)
print("\n--- 8. Delivery and rating ---")
corr = df["Delivery_Days"].corr(df["Customer_Rating"])
print("Correlation:", round(corr, 2))

delivery = df.groupby("Delivery_Days").agg(
    Avg_Rating=("Customer_Rating", "mean"),
    Orders=("Transaction_ID", "count")
)
delivery = delivery.round(2)
print(delivery)
delivery.to_csv("reports/gold_delivery_rating.csv")


# 9 - do discounts make people buy more
print("\n--- 9. Discount groups ---")
tiers = ["0% (Full Price)", "1%–10% (Low)", "11%–20% (Medium)", ">20% (Deep)"]
discount = done.groupby("Discount_Tier").agg(
    Orders=("Transaction_ID", "count"),
    Avg_Units=("Quantity", "mean"),
    Avg_Net_Revenue=("Net_Revenue", "mean")
)
discount = discount.reindex(tiers).round(2)
print(discount)
discount.to_csv("reports/gold_discount_tiers.csv")


# 10 - payment methods (all orders)
print("\n--- 10. Payment methods ---")
payment = df.groupby("Payment_Method").agg(
    Orders=("Transaction_ID", "count"),
    Net_Revenue=("Net_Revenue", "sum")
)
payment["AOV"] = payment["Net_Revenue"] / payment["Orders"]
payment["Share_%"] = payment["Net_Revenue"] / payment["Net_Revenue"].sum() * 100
payment = payment.sort_values("Orders", ascending=False).round(2)
print(payment)
payment.to_csv("reports/gold_payment.csv")

payment_city = pd.crosstab(df["Store_City"], df["Payment_Method"], normalize="index") * 100
payment_city = payment_city.round(2)
print(payment_city)
payment_city.to_csv("reports/gold_payment_by_city.csv")
