# CityPulse-Group3

## Team Members

| S.No | Name       | Roll No        | Role  |
|------|------------|----------------|-------|
| 1    | Thamiksha | AU25UG015      | Owner |
| 2    | Monica   | AU25UG037     | Member |
| 3    | Poojitha   | AU25UG043      | Member |
| 4    | Fayaz     | AU25UG027     | Member |
| 5    | Abhishek    | AU25UG088     | Member |

## Work Division

Each script reads the file made by the one before it.

| Member | File | Work |
|---|---|---|
| Monica | `setup.sh`, `requirement.txt`, `scripts/bronze.py` | Project setup and all 10 cleaning steps |
| Thamiksha | `scripts/silver.py`, `README_v2.md` | All 6 new column steps, merging and readme |
| Poojitha | `scripts/gold.py` (1 to 5) | Main numbers, city, category, monthly, day of week |
| Fayaz | `scripts/gold.py` (6 to 10) | Segments, order status, delivery, discounts, payment |
| Abhishek | `scripts/bi.py` | All 11 charts |

## 1. Project Overview
City Pulse is a retail chain in **Mumbai, Pune, Bengaluru, Delhi and Hyderabad**. The company gave us one year (2025) of orders in `data/raw_data.csv` (1,235 rows), but the data has many mistakes.

We clean the data, add new columns, find the business answers and draw charts:

| Layer | Script | What it does | Reads | Saves |
|---|---|---|---|---|
| Bronze | `scripts/bronze.py` | Cleans the data | `data/raw_data.csv` | `data/bronze_data.csv` |
| Silver | `scripts/silver.py` | Adds new columns | `data/bronze_data.csv` | `data/silver_data.csv` |
| Gold | `scripts/gold.py` | Finds the business answers | `data/silver_data.csv` | `reports/gold_*.csv` |
| BI | `scripts/bi.py` | Draws the charts | `data/silver_data.csv`, `reports/gold_*.csv` | `reports/*.png` |

## 2. Setup and Run (Windows)
You need Python 3.10 or newer and Git Bash. Open the project folder in VS Code, open a Git Bash terminal and run:

```bash
bash setup.sh
source .venv/Scripts/activate
python scripts/bronze.py
python scripts/silver.py
python scripts/gold.py
python scripts/bi.py
```

## 3. Cleaning Rules (`bronze.py`)
| # | Rule | Result |
|---|---|---|
| 1 | Remove copied rows. If a Transaction ID is there twice, keep the first good one. | 30 copied rows and 5 repeated IDs removed |
| 2 | Remove extra spaces, fix capital letters and use full payment names (CC → Credit Card). | Each value is written only one way |
| 3 | Fix city names (Mumabi → Mumbai, Bangalore → Bengaluru, hyd → Hyderabad). | Only 5 city names |
| 4 | Change all dates to one style and remove wrong or empty dates. | 47 rows removed |
| 5 | Change text to numbers ("two" → 2, "$18.01" → 18.01, "5 days" → 5). | Real number columns |
| 6 | Make every discount a number from 0 to 0.80 (15% → 0.15). Wrong ones become 0. | All discounts are correct |
| 7 | Fill empty values: zone from the city, customer as GUEST, segment as Regular, price from the median price of that product. | Nothing left empty |
| 8 | Keep quantity from 1 to 100. Negative or empty delivery days become the median. | 37 rows removed |
| 9 | Ratings outside 1 to 5 get the median rating of that category. | All ratings are from 1 to 5 |
| 10 | Check that nothing is empty and save the file. | **1,116 clean rows** |

## 4. New Columns (`silver.py`)
| Column | Meaning |
|---|---|
| `Gross_Revenue` | Quantity × Unit Price |
| `Net_Revenue` | Gross revenue after the discount |
| `Discount_Amount` | Gross revenue − net revenue |
| `Order_Month`, `Order_DayOfWeek`, `Is_Weekend` | Month, day name, and True for Saturday and Sunday |
| `Discount_Tier` | 0%, 1–10%, 11–20% or above 20% |
| `Is_Guest` | True if the customer is GUEST |
| `Revenue_Lost` | Gross revenue of returned and cancelled orders, 0 for others |

## 5. Key Findings
Numbers are for **completed** orders, unless it says all orders.

### Main numbers
870 orders, 2,361 units and **$330,961 net revenue**. The average order is **$380**.

![Main numbers](reports/01_kpi_summary.png)

### Cities
**Bengaluru earns the most (26%)**, then Mumbai (24%) and Delhi (21%).

![Revenue by city](reports/02_city_revenue.png)

### Categories and products
**Electronics brings 63% of the revenue.** One product, SKU-EL-102, earned $107K.

![Revenue by category](reports/03_category_revenue.png)
![Top 5 products](reports/04_top5_skus.png)

### Months
January was the best month ($42K) and May was the lowest ($19K). There is no steady growth.

![Monthly revenue](reports/05_monthly_trend.png)

### Days
Tuesday has the most orders (153). Weekdays bring 80% of the revenue.

![Orders by day](reports/06_day_of_week.png)

### Customer segments
Loyalty and Regular customers bring the most revenue. 77% of named customers ordered more than once.
Revenue and average order value are very different in size, so the chart shows each one as a % of its highest segment, with the real value on top.

![Customer segments](reports/07_segment_value.png)

### Returned and cancelled orders (all orders)
9.3% of orders were returned and 8.4% were cancelled. This cost **$90,836**.

![Order status](reports/08_order_status.png)

### Delivery and rating (all orders)
**Slower delivery goes with lower ratings** (correlation −0.60). Same-day orders get 4.57 and 7-day orders get 3.42.

![Delivery and rating](reports/09_delivery_vs_rating.png)

### Discounts
Discounts do not change how many units people buy very much (2.65 to 2.96 units). Orders with 11–20% discount earn the least ($295).

![Discount groups](reports/10_discount_tier.png)

### Payment methods (all orders)
**UPI is used the most** (33% of revenue). Delhi uses it the most (42% of its orders).

![Payment by city](reports/11_payment_by_city.png)
