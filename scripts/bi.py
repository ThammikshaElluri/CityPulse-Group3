# city pulse - BI layer (charts)
# run: python scripts/bi.py

import pandas as pd
import matplotlib.pyplot as plt

df = pd.read_csv("data/silver_data.csv")

# the first line of every gold file is the question, so we skip it with skiprows=1

blue = "#257de0"
orange = "#f47230"

# hide the top and right border of every chart
plt.rcParams["axes.spines.top"] = False
plt.rcParams["axes.spines.right"] = False


# saves the chart and closes it
def save(name):
    plt.tight_layout()
    plt.savefig("reports/" + name, dpi=150)
    plt.close()
    print("saved reports/" + name)


# 1 - main numbers as a table
kpi = pd.read_csv("reports/gold_01_kpis.csv", skiprows=1).iloc[0]
rows = [
    ["Completed Orders", f"{kpi['Orders']:,.0f}"],
    ["Units Sold", f"{kpi['Units_Sold']:,.0f}"],
    ["Gross Revenue", f"${kpi['Gross_Revenue']:,.2f}"],
    ["Total Discount", f"${kpi['Discount_Amount']:,.2f}"],
    ["Net Revenue", f"${kpi['Net_Revenue']:,.2f}"],
    ["Average Order Value", f"${kpi['AOV']:,.2f}"]
]
plt.figure(figsize=(8, 5))
plt.axis("off")
plt.title("City Pulse 2025: Main Numbers (Completed Orders)")
table = plt.table(cellText=rows, colLabels=["KPI", "Value"], loc="center", cellLoc="center")
table.set_fontsize(14)
table.scale(1, 2.5)
save("01_kpi_summary.png")


# 2 - revenue by city
city = pd.read_csv("reports/gold_02_city_leaderboard.csv", skiprows=1)
plt.figure(figsize=(8, 5))
bars = plt.bar(city["Store_City"], city["Net_Revenue"], color=blue, width=0.6)
plt.bar_label(bars, labels=[f"{x:.1f}%" for x in city["Share_%"]])
plt.title("Net Revenue by City (label = share of total)")
plt.xlabel("City")
plt.ylabel("Net Revenue ($)")
save("02_city_revenue.png")


# 3 - revenue by category
category = pd.read_csv("reports/gold_03a_category.csv", skiprows=1).sort_values("Net_Revenue")
plt.figure(figsize=(9, 5))
bars = plt.barh(category["Product_Category"], category["Net_Revenue"], color=blue, height=0.6)
plt.bar_label(bars, labels=[f"${x:,.0f}" for x in category["Net_Revenue"]], padding=3)
plt.title("Net Revenue by Product Category")
plt.xlabel("Net Revenue ($)")
plt.ylabel("Category")
plt.xlim(0, category["Net_Revenue"].max() * 1.15)
save("03_category_revenue.png")


# 4 - top 5 products
top5 = pd.read_csv("reports/gold_03b_top5_skus.csv", skiprows=1)
plt.figure(figsize=(8, 5))
bars = plt.bar(top5["Product_SKU"], top5["Net_Revenue"], color=blue, width=0.6)
plt.bar_label(bars, labels=[f"${x:,.0f}" for x in top5["Net_Revenue"]])
plt.title("Top 5 Products by Net Revenue")
plt.xlabel("Product SKU")
plt.ylabel("Net Revenue ($)")
save("04_top5_skus.png")


# 5 - revenue by month
month = pd.read_csv("reports/gold_04_monthly.csv", skiprows=1)
plt.figure(figsize=(11, 5))
plt.plot(month["Order_Month"], month["Net_Revenue"], color=blue, marker="o", linewidth=2)
# write the growth above the point if it went up, below if it went down
# (January has no month before it, so we start from 1)
for i in range(1, len(month)):
    growth = month["Growth_%"][i]
    if growth > 0:
        height = month["Net_Revenue"][i] + 1800
    else:
        height = month["Net_Revenue"][i] - 3200
    plt.text(i, height, f"{growth:+.1f}%", ha="center")
plt.title("Monthly Net Revenue (label = growth from last month)")
plt.xlabel("Month")
plt.ylabel("Net Revenue ($)")
plt.ylim(0, month["Net_Revenue"].max() * 1.15)
save("05_monthly_trend.png")


# 6 - orders by day
day = pd.read_csv("reports/gold_05a_day_of_week.csv", skiprows=1)
plt.figure(figsize=(9, 5))
bars = plt.bar(day["Order_DayOfWeek"], day["Orders"], color=blue, width=0.6)
plt.bar_label(bars)
plt.title("Completed Orders by Day of Week")
plt.xlabel("Day")
plt.ylabel("Number of Orders")
save("06_day_of_week.png")


# 7 - customer segments
# revenue is in thousands and AOV is in hundreds, so AOV bars would be too small to see
# we show both as % of the highest segment and write the real value on top
segment = pd.read_csv("reports/gold_06_segments.csv", skiprows=1)
revenue = segment["Net_Revenue"] / segment["Net_Revenue"].max() * 100
aov = segment["AOV"] / segment["AOV"].max() * 100
x = range(len(segment))
plt.figure(figsize=(10, 5.5))
bars1 = plt.bar([i - 0.2 for i in x], revenue, width=0.38, color=blue, label="Net Revenue")
bars2 = plt.bar([i + 0.2 for i in x], aov, width=0.38, color=orange, label="AOV")
plt.bar_label(bars1, labels=[f"${v:,.0f}" for v in segment["Net_Revenue"]])
plt.bar_label(bars2, labels=[f"${v:,.0f}" for v in segment["AOV"]])
plt.xticks(x, segment["Customer_Segment"])
plt.title("Net Revenue and AOV by Customer Segment")
plt.xlabel("Customer Segment")
plt.ylabel("% of the Highest Segment")
plt.ylim(0, 125)
plt.legend(loc="upper right", ncol=2)
save("07_segment_value.png")


# 8 - order status
status = df["Order_Status"].value_counts(normalize=True) * 100
plt.figure(figsize=(8, 5))
bars = plt.bar(status.index, status, color=blue, width=0.6)
plt.bar_label(bars, fmt="%.1f%%")
plt.title("Order Status (All Orders)")
plt.xlabel("Order Status")
plt.ylabel("% of Orders")
save("08_order_status.png")


# 9 - delivery days and rating
delivery = pd.read_csv("reports/gold_08_delivery_rating.csv", skiprows=1)
plt.figure(figsize=(8, 5))
plt.plot(delivery["Delivery_Days"], delivery["Avg_Rating"], color=blue, marker="o", linewidth=2)
for i in range(len(delivery)):
    plt.text(i, delivery["Avg_Rating"][i] + 0.1, delivery["Avg_Rating"][i], ha="center")
plt.title("Average Customer Rating by Delivery Days")
plt.xlabel("Delivery Days")
plt.ylabel("Average Rating (1 to 5)")
plt.ylim(1, 5)
save("09_delivery_vs_rating.png")


# 10 - discount groups
discount = pd.read_csv("reports/gold_09_discount_tiers.csv", skiprows=1)
plt.figure(figsize=(8, 5))
bars = plt.bar(discount["Discount_Tier"], discount["Avg_Net_Revenue"], color=blue, width=0.6)
plt.bar_label(bars, labels=[f"${x:,.0f}" for x in discount["Avg_Net_Revenue"]])
plt.title("Average Net Revenue per Order by Discount")
plt.xlabel("Discount")
plt.ylabel("Average Net Revenue ($)")
save("10_discount_tier.png")


# 11 - payment methods in every city
payment = pd.read_csv("reports/gold_10b_payment_by_city.csv", skiprows=1, index_col="Store_City")
payment = payment[["UPI", "Credit Card", "Debit Card", "Digital Wallet", "Cash", "Unknown"]]
colors = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#b5b5b5"]
chart = payment.plot(kind="bar", stacked=True, color=colors, edgecolor="white", figsize=(10, 6), rot=0)
for bars in chart.containers:
    plt.bar_label(bars, fmt="%.0f", label_type="center")
plt.title("Payment Method Share by City (All Orders)")
plt.xlabel("City")
plt.ylabel("% of Orders")
plt.legend(title="Payment Method", bbox_to_anchor=(1, 1))
save("11_payment_by_city.png")
