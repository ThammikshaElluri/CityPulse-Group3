# CityPulse-Group3

## Team Members

| S.No | Name       | Roll No        | Role  |
|------|------------|----------------|-------|
| 1    | Thamiksha | AU25UG015      | Owner |
| 2    | Monica   | AU25UG037     | Member |
| 3    | Poojitha   | AU25UG043      | Member |
| 4    | Fayaz     | AU25UG027     | Member |
| 5    | Abhishek    | AU25UG___      | Member |

## 1. Project Overview
City Pulse is a retail chain with stores and rapid-delivery hubs in **Mumbai, Pune, Bengaluru, Delhi and Hyderabad**. Leadership exported a year (2025) of POS and e-commerce orders (`data/raw_data.csv`, 1,235 rows), but manual entry and legacy systems left it full of errors.

This project is a pandas pipeline: `scripts/clean.py` cleans the raw data and saves `data/cleaned_data.csv`, then `scripts/analysis.py` reads the clean data and prints the business insights.

## 2. Setup Steps
Requirements: Windows, Python 3.10+ and Git Bash.

1. Open the `CityPulse-Group3` folder in VS Code and open a Git Bash terminal (`` Ctrl+` ``).
2. Create the virtual environment and install pandas and numpy:
   ```bash
   bash setup.sh
   source .venv/Scripts/activate
   ```
3. Press `Ctrl+Shift+P` → **Python: Select Interpreter** → choose the one inside `.venv`.
4. Run the pipeline from the project folder:
   ```bash
   python scripts/clean.py
   python scripts/analysis.py
   ```

## 3. Cleaning Rules (`scripts/clean.py`)
| # | What the rule says | Result |
|---|---|---|
| 1 | Remove rows that are copied twice. If the same Transaction ID appears twice, keep only the first good one. | 30 duplicate rows + 5 repeated IDs removed |
| 2 | Remove extra spaces, write words the same way ("loyalty" and "LOYALTY" become "Loyalty"), and use full payment names (CC → Credit Card, DC → Debit Card, Wallet → Digital Wallet, empty → Unknown). | Each value is written only one way |
| 3 | Fix wrong city spellings (Mumabi → Mumbai, Bangalore → Bengaluru, New Delhi → Delhi, hyd → Hyderabad). | 19 different spellings became 5 cities |
| 4 | Convert dates written in 4 styles into one format, and remove rows with wrong dates like 30 Feb. Dates starting with the year are handled separately, because `dayfirst=True` would read 2025-01-03 as 1 March. | 47 rows removed |
| 5 | Turn text into numbers: "two" → 2, "$1,203.50" → 1203.50, "5 days" → 5. | All number columns are real numbers |
| 6 | Make every discount a number between 0 and 0.80 (15% → 0.15, 10 → 0.10, empty → 0). Impossible discounts like -0.1 or 150 become 0. | 75 wrong discounts reset to 0 |
| 7 | Fill empty values: zone comes from the city, an empty customer becomes GUEST, an empty segment becomes Regular, and a price of 0 or missing gets the median price of that product. | No empty values left |
| 8 | Remove quantities that are 0, negative or above 100. Negative delivery days become the median. | 37 rows removed |
| 9 | Ratings outside 1–5 get the median rating of that category. | All ratings are between 1 and 5 |
| 10 | Add the new columns (Gross Revenue, Net Revenue, Month, Day of Week), check there are 0 empty values, and save the clean file. | **1,116 clean rows** |

Rows: 1,235 − 30 (duplicates) − 47 (bad dates) − 37 (bad quantities) − 5 (repeated IDs) = **1,116**.

## 4. Key Analytical Findings (`scripts/analysis.py`)
Revenue figures are for **Completed** orders unless stated.

1. **Topline:** 870 completed orders, 2,361 units, **$330,961 net revenue** after $29,807 of discounts. Average order value **$380**.
2. **Cities:** **Bengaluru leads with 26% of revenue** ($86K), then Mumbai (24%) and Delhi (21%). Hyderabad has the highest order value ($450).
3. **Categories:** **Electronics brings in 63% of net revenue**. Apparel sells the most units. **SKU-EL-102 alone made $107K**.
4. **Monthly trend:** January was the best month ($42K) and May the lowest ($18.6K). There is no steady growth.
5. **Days:** **weekdays bring in 80% of revenue**. Monday and Friday are the strongest days.
6. **Segments:** Loyalty and Regular customers bring in the most revenue. VIPs get the biggest discount (8.9%) but bring in the least revenue. 77% of named customers ordered more than once.
7. **Returns & cancellations (all orders):** 9.3% of orders are returned and 8.4% cancelled, **costing $90,836**.
8. **Delivery vs rating (all orders):** **r = −0.60**. Same-day delivery averages a rating of 4.57, and 7-day delivery 3.42.
9. **Discounts:** discounts barely change basket size. Medium discounts (11–20%) have the lowest revenue per order ($295).
10. **Payments (all orders):** **UPI is #1 (33% of revenue)**, then credit cards (28%). Delhi uses UPI the most (42% of orders).

## 5. How to Run and Output

Open a Git Bash terminal in the project folder and run these commands in order:

```bash
bash setup.sh                    # create .venv and install pandas, numpy
source .venv/Scripts/activate    # activate the virtual environment
python scripts/clean.py          # clean raw_data.csv -> data/cleaned_data.csv
python scripts/analysis.py       # print the 10 analysis reports
```

### Output of `python scripts/clean.py`

```
rows at start: 1235
after duplicates: 1205
after dates: 1158
after quantity: 1121
after repeated ids: 1116
missing values: 0
rows at end: 1116
saved cleaned_data.csv
```

### Output of `python scripts/analysis.py`

#### 1. What are the overall sales numbers (orders, units, revenue, discount, AOV)?

```
Orders: 870
Units sold: 2361
Gross revenue: 360767.85
Discount: 29806.91
Net revenue: 330960.94
AOV: 380.41
```

#### 2. Which city and zone earns the most?

```
Net_Revenue  Orders    AOV  Share_%
Store_Zone Store_City                                     
South      Bengaluru     86,032.80     214 402.02    25.99
West       Mumbai        78,486.61     245 320.35    23.71
North      Delhi         69,217.32     160 432.61    20.91
West       Pune          53,574.23     154 347.88    16.19
South      Hyderabad     43,649.98      97 450.00    13.19
```

#### 3. Which product category and which products (SKUs) sell the most?

```
Net_Revenue  Units  Avg_Discount
Product_Category                                        
Electronics              208,406.78    506          7.55
Home & Kitchen            54,229.17    389          9.08
Apparel                   44,333.03    638          7.55
Beauty & Personal Care    12,884.83    364          8.52
Groceries                 11,107.13    464          7.00

Top 5 SKUs:
Product_SKU
SKU-EL-102   106,781.90
SKU-EL-101    60,392.99
SKU-HK-403    28,628.46
SKU-EL-104    27,614.93
SKU-AP-204    19,475.73
Name: Net_Revenue, dtype: float64
```

#### 4. How does revenue change month by month?

```
Net_Revenue  Orders  Growth_%
Order_Month                               
2025-01        42,248.54      89       NaN
2025-02        29,436.34      67    -30.33
2025-03        30,649.07      72      4.12
2025-04        23,423.08      65    -23.58
2025-05        18,579.91      67    -20.68
2025-06        25,024.99      82     34.69
2025-07        29,730.46      67     18.80
2025-08        28,635.51      79     -3.68
2025-09        21,588.91      73    -24.61
2025-10        28,930.39      69     34.01
2025-11        25,228.25      74    -12.80
2025-12        27,485.49      66      8.95
```

#### 5. Which day of the week is best? Weekday vs weekend?

```
Net_Revenue  Orders    AOV
Order_DayOfWeek                            
Monday             62,393.35     140 445.67
Tuesday            52,764.52     153 344.87
Wednesday          44,171.15     132 334.63
Thursday           43,465.25      93 467.37
Friday             62,047.50     120 517.06
Saturday           34,020.44     113 301.07
Sunday             32,098.73     119 269.74
          Net_Revenue  Orders    AOV
Day_Type                            
Weekday    264,841.77     638 415.11
Weekend     66,119.17     232 285.00
Most orders on: Tuesday
Most revenue on: Monday
```

#### 6. How do customer segments compare, and how many customers come back?

```
Net_Revenue  Orders  Avg_Discount    AOV  Repeat_%
Customer_Segment                                                    
Loyalty            113,289.58     268          7.78 422.72     85.71
New                 58,349.88     142          7.82 410.91     89.57
Regular            109,087.01     337          7.60 323.70     89.95
VIP                 50,234.47     123          8.90 408.41     86.14
Overall repeat rate: 76.9 %
```

#### 7. How many orders are returned or cancelled, and how much money is lost?

```
Order_Status
Completed   77.96
Returned     9.32
Cancelled    8.42
Pending      4.30
Name: proportion, dtype: float64

Order_Status            Cancelled  Completed  Pending  Returned
Product_Category                                               
Apparel                      6.72      83.00     3.56      6.72
Beauty & Personal Care       7.03      78.38     3.24     11.35
Electronics                  8.49      76.45     5.02     10.04
Groceries                    8.92      77.46     4.23      9.39
Home & Kitchen              11.17      73.79     5.34      9.71

Lost to returns: 50194.59
Lost to cancellations: 40641.31
Total lost: 90835.9
```

#### 8. Does slow delivery lead to lower ratings?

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

#### 9. Do bigger discounts make people buy more?

```
Orders  Avg_Units  Avg_Revenue
Tier                                     
0%            351       2.65       395.67
1-10%         277       2.70       411.89
11-20%        186       2.78       295.12
above 20%      56       2.96       412.41
```

#### 10. Which payment methods are used most, overall and in each city?

```
Net_Revenue  Orders    AOV  Share_%
Payment_Method                                     
UPI              142,803.21     371 384.91    33.09
Credit Card      119,276.88     277 430.60    27.64
Debit Card        76,029.70     191 398.06    17.62
Digital Wallet    51,026.26     142 359.34    11.83
Cash              32,289.07      96 336.34     7.48
Unknown           10,081.07      39 258.49     2.34

Payment_Method  Cash  Credit Card  Debit Card  Digital Wallet   UPI  Unknown
Store_City                                                                  
Bengaluru       9.57        23.76       18.44           11.70 33.69     2.84
Delhi           6.34        21.46       12.20           15.12 42.44     2.44
Hyderabad      12.21        27.48       19.08           10.69 29.01     1.53
Mumbai          7.97        25.91       18.27           13.95 28.90     4.98
Pune            8.12        26.40       17.26           11.17 32.49     4.57
```
