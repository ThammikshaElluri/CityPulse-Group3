# city pulse - gold layer (business answers)
# run: python scripts/gold.py

import pandas as pd

pd.set_option("display.width", 140)
pd.set_option("display.max_columns", 20)

df = pd.read_csv("data/silver_data.csv")

# only completed orders are real sales
done = df[df["Order_Status"] == "Completed"]
total_revenue = done["Net_Revenue"].sum()


# saves the answer, with the question written in the first line
def save(table, name, question):
    commas = "," * (len(table.columns) - 1)
    with open("reports/" + name, "w", encoding="utf-8") as file:
        file.write('"' + question + '"' + commas + "\n")
        table.to_csv(file, index=False, lineterminator="\n")


# 1 - main numbers
question = "Question 1: What are the overall sales numbers? We count the completed orders and add up the units, revenue and discount."
print("\n" + question)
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
save(kpi, "gold_01_kpis.csv", question)


# 2 - which city earns the most
question = "Question 2: Which city and zone earns the most? We add up the revenue of completed orders for each city."
print("\n" + question)
city = done.groupby(["Store_Zone", "Store_City"]).agg(
    Net_Revenue=("Net_Revenue", "sum"),
    Orders=("Transaction_ID", "count")
)
city["AOV"] = city["Net_Revenue"] / city["Orders"]
city["Share_%"] = city["Net_Revenue"] / total_revenue * 100
city = city.sort_values("Net_Revenue", ascending=False).round(2)
print(city)
save(city.reset_index(), "gold_02_city_leaderboard.csv", question)


# 3 - which category and products sell the most
question = "Question 3: Which categories and products sell the most? We add up the revenue for each category and find the top 5 products."
print("\n" + question)
category = done.groupby("Product_Category").agg(
    Net_Revenue=("Net_Revenue", "sum"),
    Units=("Quantity", "sum"),
    Avg_Discount=("Discount_Pct", "mean")
)
category["Avg_Discount"] = category["Avg_Discount"] * 100
category = category.sort_values("Net_Revenue", ascending=False).round(2)
print(category)
save(category.reset_index(), "gold_03a_category.csv", question)

top5 = done.groupby("Product_SKU")["Net_Revenue"].sum()
top5 = top5.sort_values(ascending=False).head(5).round(2)
print(top5)
save(top5.reset_index(), "gold_03b_top5_skus.csv", question)


# 4 - revenue for every month
question = "Question 4: How does revenue change every month? We add up the revenue for each month and compare it with the month before."
print("\n" + question)
month = done.groupby("Order_Month").agg(
    Net_Revenue=("Net_Revenue", "sum"),
    Orders=("Transaction_ID", "count")
)
month["Growth_%"] = month["Net_Revenue"].pct_change() * 100
month = month.round(2)
print(month)
save(month.reset_index(), "gold_04_monthly.csv", question)


# 5 - which day is best
question = "Question 5: Which day is best, and are weekdays better than weekends? We compare the orders and revenue of each day."
print("\n" + question)
days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
day = done.groupby("Order_DayOfWeek").agg(
    Orders=("Transaction_ID", "count"),
    Net_Revenue=("Net_Revenue", "sum")
)
day["AOV"] = day["Net_Revenue"] / day["Orders"]
day = day.reindex(days).round(2)
print(day)
save(day.reset_index(), "gold_05a_day_of_week.csv", question)

weekend = done.groupby("Is_Weekend").agg(
    Orders=("Transaction_ID", "count"),
    Net_Revenue=("Net_Revenue", "sum")
)
weekend["AOV"] = weekend["Net_Revenue"] / weekend["Orders"]
weekend = weekend.round(2)
print(weekend)
print("Busiest day:", day["Orders"].idxmax())
save(weekend.reset_index(), "gold_05b_weekend.csv", question)


# 6 - customer segments
question = "Question 6: How do customer segments compare, and do customers come back? We compare the revenue of each segment and find customers with more than 1 order."
print("\n" + question)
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
save(segment.reset_index(), "gold_06_segments.csv", question)


# 7 - returned and cancelled orders (all orders)
question = "Question 7: How many orders are returned or cancelled, and how much money is lost? We find the % of each order status and add up the lost revenue."
print("\n" + question)
status = df.groupby("Order_Status").agg(
    Orders=("Transaction_ID", "count"),
    Revenue_Lost=("Revenue_Lost", "sum")
)
status["Share_%"] = status["Orders"] / len(df) * 100
status = status.round(2)
print(status)
print("Total lost:", round(df["Revenue_Lost"].sum(), 2))
save(status.reset_index(), "gold_07a_order_status.csv", question)

status_category = pd.crosstab(df["Product_Category"], df["Order_Status"], normalize="index") * 100
status_category["Revenue_Lost"] = df.groupby("Product_Category")["Revenue_Lost"].sum()
status_category = status_category.round(2)
print(status_category)
save(status_category.reset_index(), "gold_07b_status_by_category.csv", question)


# 8 - does late delivery give a low rating (all orders)
question = "Question 8: Does slow delivery give lower ratings? We find the average rating for each number of delivery days."
print("\n" + question)
corr = df["Delivery_Days"].corr(df["Customer_Rating"])
print("Correlation:", round(corr, 2))

delivery = df.groupby("Delivery_Days").agg(
    Avg_Rating=("Customer_Rating", "mean"),
    Orders=("Transaction_ID", "count")
)
delivery = delivery.round(2)
print(delivery)
save(delivery.reset_index(), "gold_08_delivery_rating.csv", question)


# 9 - do discounts make people buy more
question = "Question 9: Do discounts make people buy more? We compare the units and revenue per order for each discount group."
print("\n" + question)
tiers = ["0% (Full Price)", "1%–10% (Low)", "11%–20% (Medium)", ">20% (Deep)"]
discount = done.groupby("Discount_Tier").agg(
    Orders=("Transaction_ID", "count"),
    Avg_Units=("Quantity", "mean"),
    Avg_Net_Revenue=("Net_Revenue", "mean")
)
discount = discount.reindex(tiers).round(2)
print(discount)
save(discount.reset_index(), "gold_09_discount_tiers.csv", question)


# 10 - payment methods (all orders)
question = "Question 10: Which payment methods are used the most? We compare the payment methods, overall and in each city."
print("\n" + question)
payment = df.groupby("Payment_Method").agg(
    Orders=("Transaction_ID", "count"),
    Net_Revenue=("Net_Revenue", "sum")
)
payment["AOV"] = payment["Net_Revenue"] / payment["Orders"]
payment["Share_%"] = payment["Net_Revenue"] / payment["Net_Revenue"].sum() * 100
payment = payment.sort_values("Orders", ascending=False).round(2)
print(payment)
save(payment.reset_index(), "gold_10a_payment.csv", question)

payment_city = pd.crosstab(df["Store_City"], df["Payment_Method"], normalize="index") * 100
payment_city = payment_city.round(2)
print(payment_city)
save(payment_city.reset_index(), "gold_10b_payment_by_city.csv", question)
