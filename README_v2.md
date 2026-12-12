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

### How the files are connected

Each script saves a file, and the next script reads it. So they must run in this order:

```
data/raw_data.csv        1,235 messy rows
        |
        v
scripts/bronze.py        cleans the data
        |
        v
data/bronze_data.csv     1,116 clean rows, 15 columns
        |
        v
scripts/silver.py        adds 9 new columns (revenue, month, day ...)
        |
        v
data/silver_data.csv     1,116 rows, 24 columns
        |
        v
scripts/gold.py          answers the 10 business questions
        |
        v
reports/gold_*.csv       14 answer files
        |
        v
scripts/bi.py            draws the answers (chart 8 also reads silver_data.csv)
        |
        v
reports/*.png            11 charts
```

**Example, the city question:** `silver.py` makes the `Net_Revenue` column for every order → `gold.py` adds it up for each city and saves `gold_02_city_leaderboard.csv` → `bi.py` reads that file and draws `02_city_revenue.png`.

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

### Output of `python scripts/bronze.py`

```
rows at start: 1235
after step 1 (duplicates): 1205
after step 2 (spaces and capitals): 1205
after step 3 (cities): 1205
after step 4 (dates): 1158
after step 5 (numbers): 1158
after step 6 (discounts): 1158
after step 7 (empty values): 1158
after step 8 (quantity): 1121
after step 9 (ratings): 1121
after removing repeated IDs: 1116
empty values: 0
saved data/bronze_data.csv
```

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

### Output of `python scripts/silver.py`

It also prints the names of all 24 columns.

```
rows: 1116
empty values: 0
shape: (1116, 24)
saved data/silver_data.csv
```

## 5. Questions, Outputs and Answers

Numbers are for **completed** orders, unless the question says all orders.

Each question shows the columns it uses from `silver_data.csv`, the file `gold.py` saves, the chart `bi.py` draws, the output we got and the answer.

The number in the answer file name is the question number. If a question has two files, they are marked `a` and `b`. The first line of each file is the question and how we answer it.

| # | Question | Columns used | Answer file | Chart |
|---|---|---|---|---|
| 1 | What are the overall sales numbers? | `Quantity`, `Gross_Revenue`, `Discount_Amount`, `Net_Revenue` | `gold_01_kpis.csv` | `01_kpi_summary.png` |
| 2 | Which city and zone earns the most? | `Store_Zone`, `Store_City`, `Net_Revenue` | `gold_02_city_leaderboard.csv` | `02_city_revenue.png` |
| 3 | Which categories and products sell the most? | `Product_Category`, `Product_SKU`, `Net_Revenue`, `Quantity`, `Discount_Pct` | `gold_03a_category.csv`, `gold_03b_top5_skus.csv` | `03_category_revenue.png`, `04_top5_skus.png` |
| 4 | How does revenue change every month? | `Order_Month`, `Net_Revenue` | `gold_04_monthly.csv` | `05_monthly_trend.png` |
| 5 | Which day is best, and are weekdays better than weekends? | `Order_DayOfWeek`, `Is_Weekend`, `Net_Revenue` | `gold_05a_day_of_week.csv`, `gold_05b_weekend.csv` | `06_day_of_week.png` |
| 6 | How do customer segments compare, and do customers come back? | `Customer_Segment`, `Customer_ID`, `Net_Revenue`, `Discount_Pct` | `gold_06_segments.csv` | `07_segment_value.png` |
| 7 | How many orders are returned or cancelled, and how much money is lost? (all orders) | `Order_Status`, `Product_Category`, `Revenue_Lost` | `gold_07a_order_status.csv`, `gold_07b_status_by_category.csv` | `08_order_status.png` (from `silver_data.csv`) |
| 8 | Does slow delivery give lower ratings? (all orders) | `Delivery_Days`, `Customer_Rating` | `gold_08_delivery_rating.csv` | `09_delivery_vs_rating.png` |
| 9 | Do discounts make people buy more? | `Discount_Tier`, `Quantity`, `Net_Revenue` | `gold_09_discount_tiers.csv` | `10_discount_tier.png` |
| 10 | Which payment methods are used the most, overall and in each city? (all orders) | `Payment_Method`, `Store_City`, `Net_Revenue` | `gold_10a_payment.csv`, `gold_10b_payment_by_city.csv` | `11_payment_by_city.png` |

`gold_05b_weekend.csv`, `gold_07b_status_by_category.csv` and `gold_10a_payment.csv` have no chart. Their numbers are in the outputs below.

### 1. What are the overall sales numbers?

**Connection:** `Quantity`, `Gross_Revenue`, `Discount_Amount`, `Net_Revenue` → `gold_01_kpis.csv` → `01_kpi_summary.png`

**Output:**

```
   Orders  Units_Sold  Gross_Revenue  Discount_Amount  Net_Revenue     AOV
0     870        2361      360767.85         29806.91    330960.94  380.41
```

**Answer:** 870 orders, 2,361 units and **$330,961 net revenue**. The average order (AOV) is **$380**.

![Main numbers](reports/01_kpi_summary.png)

### 2. Which city and zone earns the most?

**Connection:** `Store_Zone`, `Store_City`, `Net_Revenue` → `gold_02_city_leaderboard.csv` → `02_city_revenue.png`

**Output:**

```
                       Net_Revenue  Orders     AOV  Share_%
Store_Zone Store_City                                      
South      Bengaluru      86032.80     214  402.02    25.99
West       Mumbai         78486.61     245  320.35    23.71
North      Delhi          69217.32     160  432.61    20.91
West       Pune           53574.23     154  347.88    16.19
South      Hyderabad      43649.98      97  450.00    13.19
```

**Answer:** **Bengaluru earns the most (26%)**, then Mumbai (24%) and Delhi (21%).

![Revenue by city](reports/02_city_revenue.png)

### 3. Which categories and products sell the most?

**Connection:** `Product_Category`, `Product_SKU`, `Net_Revenue`, `Quantity`, `Discount_Pct` → `gold_03a_category.csv`, `gold_03b_top5_skus.csv` → `03_category_revenue.png`, `04_top5_skus.png`

**Output:**

```
                        Net_Revenue  Units  Avg_Discount
Product_Category                                        
Electronics               208406.78    506          7.55
Home & Kitchen             54229.17    389          9.08
Apparel                    44333.03    638          7.55
Beauty & Personal Care     12884.83    364          8.52
Groceries                  11107.13    464          7.00
Product_SKU
SKU-EL-102    106781.90
SKU-EL-101     60392.99
SKU-HK-403     28628.46
SKU-EL-104     27614.93
SKU-AP-204     19475.73
Name: Net_Revenue, dtype: float64
```

**Answer:** **Electronics brings 63% of the revenue.** One product, SKU-EL-102, earned $107K.

![Revenue by category](reports/03_category_revenue.png)
![Top 5 products](reports/04_top5_skus.png)

### 4. How does revenue change every month?

**Connection:** `Order_Month`, `Net_Revenue` → `gold_04_monthly.csv` → `05_monthly_trend.png`

**Output:**

```
             Net_Revenue  Orders  Growth_%
Order_Month                               
2025-01         42248.54      89       NaN
2025-02         29436.34      67    -30.33
2025-03         30649.07      72      4.12
2025-04         23423.08      65    -23.58
2025-05         18579.91      67    -20.68
2025-06         25024.99      82     34.69
2025-07         29730.46      67     18.80
2025-08         28635.51      79     -3.68
2025-09         21588.91      73    -24.61
2025-10         28930.39      69     34.01
2025-11         25228.25      74    -12.80
2025-12         27485.49      66      8.95
```

**Answer:** January was the best month ($42K) and May was the lowest ($19K). There is no steady growth.

![Monthly revenue](reports/05_monthly_trend.png)

### 5. Which day is best, and are weekdays better than weekends?

**Connection:** `Order_DayOfWeek`, `Is_Weekend`, `Net_Revenue` → `gold_05a_day_of_week.csv`, `gold_05b_weekend.csv` → `06_day_of_week.png`

**Output:**

```
                 Orders  Net_Revenue     AOV
Order_DayOfWeek                             
Monday              140     62393.35  445.67
Tuesday             153     52764.52  344.87
Wednesday           132     44171.15  334.63
Thursday             93     43465.25  467.37
Friday              120     62047.50  517.06
Saturday            113     34020.44  301.07
Sunday              119     32098.73  269.74
            Orders  Net_Revenue     AOV
Is_Weekend                             
False          638    264841.77  415.11
True           232     66119.17  285.00
Busiest day: Tuesday
```

**Answer:** Tuesday has the most orders (153), but Monday earns the most ($62K). Weekdays bring 80% of the revenue.

![Orders by day](reports/06_day_of_week.png)

### 6. How do customer segments compare, and do customers come back?

**Connection:** `Customer_Segment`, `Customer_ID`, `Net_Revenue`, `Discount_Pct` → `gold_06_segments.csv` → `07_segment_value.png`

**Output:**

```
                  Net_Revenue  Orders  Avg_Discount     AOV  Repeat_%
Customer_Segment                                                     
Loyalty             113289.58     268          7.78  422.72     85.71
New                  58349.88     142          7.82  410.91     89.57
Regular             109087.01     337          7.60  323.70     89.95
VIP                  50234.47     123          8.90  408.41     86.14
All repeat customers %: 76.9
```

**Answer:** Loyalty and Regular customers bring the most revenue. 77% of named customers ordered more than once.

Revenue and average order value are very different in size, so the chart shows each one as a % of its highest segment, with the real value on top.

![Customer segments](reports/07_segment_value.png)

### 7. How many orders are returned or cancelled, and how much money is lost? (all orders)

**Connection:** `Order_Status`, `Product_Category`, `Revenue_Lost` → `gold_07a_order_status.csv`, `gold_07b_status_by_category.csv`. The chart `08_order_status.png` is drawn straight from `silver_data.csv`.

**Output:**

```
              Orders  Revenue_Lost  Share_%
Order_Status                               
Cancelled         94      40641.31     8.42
Completed        870          0.00    77.96
Pending           48          0.00     4.30
Returned         104      50194.59     9.32
Total lost: 90835.9
Order_Status            Cancelled  Completed  Pending  Returned  Revenue_Lost
Product_Category                                                             
Apparel                      6.72      83.00     3.56      6.72       4241.72
Beauty & Personal Care       7.03      78.38     3.24     11.35       3793.45
Electronics                  8.49      76.45     5.02     10.04      65878.45
Groceries                    8.92      77.46     4.23      9.39       2291.20
Home & Kitchen              11.17      73.79     5.34      9.71      14631.08
```

**Answer:** 9.3% of orders were returned and 8.4% were cancelled. This cost **$90,836**.

![Order status](reports/08_order_status.png)

### 8. Does slow delivery give lower ratings? (all orders)

**Connection:** `Delivery_Days`, `Customer_Rating` → `gold_08_delivery_rating.csv` → `09_delivery_vs_rating.png`

**Output:**

```
Correlation: -0.6
               Avg_Rating  Orders
Delivery_Days                    
0                    4.57     225
1                    4.36     169
2                    4.25     283
3                    4.06     165
4                    3.86     108
5                    3.61      77
6                    3.54      55
7                    3.42      34
```

**Answer:** **Yes, slower delivery goes with lower ratings** (correlation −0.60). Same-day orders get 4.57 and 7-day orders get 3.42.

![Delivery and rating](reports/09_delivery_vs_rating.png)

### 9. Do discounts make people buy more?

**Connection:** `Discount_Tier`, `Quantity`, `Net_Revenue` → `gold_09_discount_tiers.csv` → `10_discount_tier.png`

**Output:**

```
                  Orders  Avg_Units  Avg_Net_Revenue
Discount_Tier                                       
0% (Full Price)      351       2.65           395.67
1%–10% (Low)         277       2.70           411.89
11%–20% (Medium)     186       2.78           295.12
>20% (Deep)           56       2.96           412.41
```

**Answer:** **Not much.** Units per order only go from 2.65 to 2.96. Orders with 11–20% discount earn the least ($295).

![Discount groups](reports/10_discount_tier.png)

### 10. Which payment methods are used the most, overall and in each city? (all orders)

**Connection:** `Payment_Method`, `Store_City`, `Net_Revenue` → `gold_10a_payment.csv`, `gold_10b_payment_by_city.csv` → `11_payment_by_city.png`

**Output:**

```
                Orders  Net_Revenue     AOV  Share_%
Payment_Method                                      
UPI                371    142803.21  384.91    33.09
Credit Card        277    119276.88  430.60    27.64
Debit Card         191     76029.70  398.06    17.62
Digital Wallet     142     51026.26  359.34    11.83
Cash                96     32289.07  336.34     7.48
Unknown             39     10081.07  258.49     2.34
Payment_Method   Cash  Credit Card  Debit Card  Digital Wallet    UPI  Unknown
Store_City                                                                    
Bengaluru        9.57        23.76       18.44           11.70  33.69     2.84
Delhi            6.34        21.46       12.20           15.12  42.44     2.44
Hyderabad       12.21        27.48       19.08           10.69  29.01     1.53
Mumbai           7.97        25.91       18.27           13.95  28.90     4.98
Pune             8.12        26.40       17.26           11.17  32.49     4.57
```

**Answer:** **UPI is used the most** (33% of revenue). Delhi uses it the most (42% of its orders).

![Payment by city](reports/11_payment_by_city.png)
