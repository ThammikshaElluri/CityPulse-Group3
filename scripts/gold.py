from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "data" / "silver_data.csv"
REPORTS = ROOT / "reports"
DAYS = ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"]

def save(df, name):
    path = REPORTS / name
    df.to_csv(path, index=False)
    print(f"\n{name}\n{df.to_string(index=False)}")
    return df

def main():
    if not SRC.exists():
        raise FileNotFoundError("Run scripts/silver.py first.")
    REPORTS.mkdir(exist_ok=True)
    df = pd.read_csv(SRC)
    done = df[df["Order_Status"].str.lower().eq("completed")].copy()

    topline = pd.DataFrame([{
        "Completed_Orders": len(done), "Units_Sold": int(done["Quantity"].sum()),
        "Gross_Revenue": done["Gross_Revenue"].sum(),
        "Discount_Amount": done["Discount_Amount"].sum(),
        "Net_Revenue": done["Net_Revenue"].sum(),
        "AOV": done["Net_Revenue"].mean()
    }])
    save(topline, "gold_topline_kpis.csv")

    city = done.groupby(["Store_Zone","Store_City"], dropna=False).agg(
        Net_Revenue=("Net_Revenue","sum"), Order_Count=("Transaction_ID","count"),
        AOV=("Net_Revenue","mean")).reset_index()
    city["Revenue_Share_Pct"] = city["Net_Revenue"] / city["Net_Revenue"].sum() * 100
    city = city.sort_values("Net_Revenue", ascending=False)
    save(city, "gold_city_leaderboard.csv")

    category = done.groupby("Product_Category").agg(
        Net_Revenue=("Net_Revenue","sum"), Units_Sold=("Quantity","sum"),
        Avg_Discount_Pct=("Discount_Pct","mean")).reset_index().sort_values("Net_Revenue",ascending=False)
    save(category, "gold_category_performance.csv")
    sku = done.groupby("Product_SKU")["Net_Revenue"].sum().nlargest(5).reset_index()
    save(sku, "gold_top5_skus.csv")

    monthly = done.groupby("Order_Month").agg(
        Net_Revenue=("Net_Revenue","sum"), Order_Count=("Transaction_ID","count")).reset_index()
    monthly = monthly.sort_values("Order_Month")
    monthly["MoM_Growth_Pct"] = monthly["Net_Revenue"].pct_change() * 100
    save(monthly, "gold_monthly_trend.csv")

    dow = done.groupby("Order_DayOfWeek").agg(
        Order_Count=("Transaction_ID","count"), Net_Revenue=("Net_Revenue","sum"),
        AOV=("Net_Revenue","mean")).reindex(DAYS).reset_index(names="Day")
    save(dow, "gold_day_of_week.csv")
    weekend = done.groupby("Is_Weekend").agg(
        Order_Count=("Transaction_ID","count"), Net_Revenue=("Net_Revenue","sum"),
        AOV=("Net_Revenue","mean")).reset_index()
    save(weekend, "gold_weekend_weekday.csv")

    segment = done.groupby("Customer_Segment").agg(
        Net_Revenue=("Net_Revenue","sum"), AOV=("Net_Revenue","mean"),
        Avg_Discount_Pct=("Discount_Pct","mean")).reset_index()
    valid = done[done["Customer_ID"] != "GUEST"]
    repeat = valid.groupby("Customer_Segment")["Customer_ID"].nunique().to_frame("Customers")
    repeats = valid.groupby(["Customer_Segment","Customer_ID"])["Transaction_ID"].nunique()
    repeat_rate = repeats.gt(1).groupby(level=0).mean().mul(100).rename("Repeat_Customer_Rate_Pct")
    segment = segment.merge(repeat_rate, on="Customer_Segment", how="left")
    save(segment, "gold_customer_segments.csv")

    status = df["Order_Status"].value_counts(dropna=False).rename_axis("Order_Status").reset_index(name="Count")
    status["Share_Pct"] = status["Count"] / status["Count"].sum() * 100
    save(status, "gold_order_status.csv")
    status_cat = pd.crosstab(df["Product_Category"], df["Order_Status"], normalize="index") * 100
    save(status_cat.reset_index(), "gold_status_by_category.csv")
    lost = df[df["Order_Status"].str.lower().isin(["returned","cancelled"])]["Gross_Revenue"].sum()
    save(pd.DataFrame([{"Gross_Revenue_Lost":lost}]), "gold_revenue_lost.csv")

    corr = df["Delivery_Days"].corr(df["Customer_Rating"])
    delivery = df.groupby("Delivery_Days").agg(
        Mean_Customer_Rating=("Customer_Rating","mean"),
        Order_Count=("Transaction_ID","count")).reset_index()
    save(delivery, "gold_delivery_rating.csv")
    save(pd.DataFrame([{"Delivery_Rating_Pearson_Correlation":corr}]), "gold_delivery_correlation.csv")

    discount = done.groupby("Discount_Tier").agg(
        Avg_Units_Per_Order=("Quantity","mean"),
        Avg_Net_Revenue_Per_Order=("Net_Revenue","mean")).reindex(
        ["0% (Full Price)","1%-10% (Low)","11%-20% (Medium)",">20% (Deep)"]).reset_index()
    save(discount, "gold_discount_tier.csv")

    payment = done.groupby("Payment_Method").agg(
        Transaction_Count=("Transaction_ID","count"),
        Net_Revenue=("Net_Revenue","sum"), AOV=("Net_Revenue","mean")).reset_index()
    payment["Revenue_Share_Pct"] = payment["Net_Revenue"] / payment["Net_Revenue"].sum() * 100
    save(payment, "gold_payment_methods.csv")
    pay_city = pd.crosstab(done["Store_City"], done["Payment_Method"], normalize="index") * 100
    save(pay_city.reset_index(), "gold_payment_by_city.csv")

if __name__ == "__main__":
    main()
