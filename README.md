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

1. Open the `city-pulse-project` folder in VS Code and open a Git Bash terminal (`` Ctrl+` ``).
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
| # | Rule | Result |
|---|------|--------|
| 1 | Drop exact duplicate rows; keep the first valid row per `Transaction_ID` | 30 duplicates + 5 repeated IDs removed |
| 2 | Strip spaces; Title Case for segment, category and status; fix payment names (`CC` → Credit Card, `DC` → Debit Card, `Wallet` → Digital Wallet, missing → Unknown) | One spelling per value |
| 3 | Map city variants (`Mumabi`, `Bangalore`, `New Delhi`, `hyd`) to 5 cities | 19 variants → 5 cities |
| 4 | Parse 4 date formats; drop missing or impossible dates. Year-first dates are parsed without `dayfirst`, because `dayfirst=True` would turn `2025-01-03` into 1 March | 47 rows dropped |
| 5 | `two`/`three` → numbers; remove `$` and `,` from prices; remove `" days"` | All numeric |
| 6 | Discounts to a 0–0.80 fraction (`15%` → 0.15, `10` → 0.10, missing → 0); invalid values (`-0.1`, `150`) → 0 | 75 invalid reset |
| 7 | Missing zone from city; missing customer → `GUEST`; missing segment → `Regular`; price ≤ 0 or missing → median price of that SKU | No gaps left |
| 8 | Drop quantity ≤ 0 or > 100; negative delivery days → median | 37 rows dropped |
| 9 | Ratings outside 1–5 → median rating of that category | All ratings 1–5 |
| 10 | Add `Gross_Revenue`, `Net_Revenue`, `Order_Month`, `Order_DayOfWeek`; check 0 missing values; save CSV | **1,116 clean rows** |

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
