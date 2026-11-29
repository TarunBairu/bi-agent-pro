import os
import random
import numpy as np
import pandas as pd
from datetime import datetime, timedelta

def generate_demo_sales():
    np.random.seed(42)
    random.seed(42)
    
    cities_regions = [
        ("Hyderabad", "South", 0.40),
        ("Bangalore", "South", 0.22),
        ("Mumbai", "West", 0.14),
        ("Delhi NCR", "North", 0.12),
        ("Chennai", "South", 0.07),
        ("Pune", "West", 0.05),
    ]
    
    categories_products = {
        "Cloud & AI Infrastructure": [
            ("Cloud GPU Compute Unit", 45000),
            ("Enterprise AI Storage 20TB", 68000),
            ("Dedicated Edge Server", 115000),
            ("Kubernetes Cluster Node", 32000),
        ],
        "Workplace Hardware": [
            ("Dual 4K Pro Monitor", 38000),
            ("Executive Ergonomic Chair", 18500),
            ("Enterprise Network Switch", 26000),
            ("Smart Conference Hub", 42000),
        ],
        "Software Subscriptions": [
            ("BI Analytics Enterprise License", 12500),
            ("Cybersecurity Defense Suite", 22000),
            ("DevOps Pipeline Pro", 16000),
        ]
    }
    
    segments = ["Corporate Enterprise", "High-Growth SME", "Government / PSU", "Consumer Tech"]
    segment_weights = [0.45, 0.35, 0.12, 0.08]
    
    payment_methods = ["Corporate RTGS/NEFT", "Corporate UPI", "Direct Invoicing (30-Day)", "Company Credit Card"]
    delivery_status = ["Delivered", "Delivered", "Delivered", "Shipped", "Processing"]
    
    start_date = datetime(2026, 1, 5)
    end_date = datetime(2026, 10, 28)
    total_days = (end_date - start_date).days
    
    records = []
    num_rows = 360
    
    city_choices = [c[0] for c in cities_regions]
    city_weights = [c[2] for c in cities_regions]
    city_to_region = {c[0]: c[1] for c in cities_regions}
    
    for i in range(1, num_rows + 1):
        order_id = f"ORD-2026-{1000 + i}"
        
        # Date with natural positive quarterly growth
        day_offset = int(np.random.beta(2, 1.5) * total_days)
        order_date = start_date + timedelta(days=day_offset)
        
        city = random.choices(city_choices, weights=city_weights)[0]
        region = city_to_region[city]
        
        segment = random.choices(segments, weights=segment_weights)[0]
        category = random.choice(list(categories_products.keys()))
        product, base_price = random.choice(categories_products[category])
        
        # Quantity
        quantity = int(np.random.choice([1, 2, 3, 4, 5, 6, 8, 10, 12], p=[0.25, 0.22, 0.18, 0.12, 0.08, 0.06, 0.04, 0.03, 0.02]))
        unit_price = round(base_price * np.random.uniform(0.95, 1.05), 2)
        
        discount_rate = round(float(np.random.choice([0.0, 0.05, 0.08, 0.10, 0.15, 0.20], p=[0.35, 0.25, 0.15, 0.12, 0.08, 0.05])), 2)
        gross_revenue = round(quantity * unit_price, 2)
        discount_amount = round(gross_revenue * discount_rate, 2)
        net_revenue = round(gross_revenue - discount_amount, 2)
        
        # Cost structure (approx 62% - 70% of gross)
        cost_ratio = np.random.uniform(0.60, 0.72)
        cogs = round(gross_revenue * cost_ratio, 2)
        profit = round(net_revenue - cogs, 2)
        profit_margin_pct = round((profit / net_revenue) * 100, 2) if net_revenue > 0 else 0.0
        
        payment = random.choice(payment_methods)
        status = random.choice(delivery_status)
        
        records.append({
            "Order_ID": order_id,
            "Order_Date": order_date.strftime("%Y-%m-%d"),
            "Region": region,
            "City": city,
            "Customer_Segment": segment,
            "Product_Category": category,
            "Product_Name": product,
            "Quantity": quantity,
            "Unit_Price": unit_price,
            "Discount_Rate": discount_rate,
            "Gross_Revenue": gross_revenue,
            "Net_Revenue": net_revenue,
            "COGS": cogs,
            "Profit": profit,
            "Profit_Margin_Pct": profit_margin_pct,
            "Payment_Method": payment,
            "Delivery_Status": status
        })
    
    df = pd.DataFrame(records)
    
    # -------------------------------------------------------------
    # Inject Deliberate Real-World Nuances for Faculty Demonstration:
    # -------------------------------------------------------------
    # 1. Extreme Outlier Bulk Order (Multivariate Anomaly)
    df.loc[14, "Quantity"] = 85
    df.loc[14, "Gross_Revenue"] = round(df.loc[14, "Quantity"] * df.loc[14, "Unit_Price"], 2)
    df.loc[14, "Net_Revenue"] = round(df.loc[14, "Gross_Revenue"] * 0.90, 2)
    df.loc[14, "Profit"] = round(df.loc[14, "Net_Revenue"] * 0.35, 2)
    
    # 2. Heavy Discount Loss Outlier
    df.loc[52, "Discount_Rate"] = 0.55
    df.loc[52, "Net_Revenue"] = round(df.loc[52, "Gross_Revenue"] * 0.45, 2)
    df.loc[52, "Profit"] = round(df.loc[52, "Net_Revenue"] - df.loc[52, "COGS"], 2) # Negative profit!
    df.loc[52, "Profit_Margin_Pct"] = round((df.loc[52, "Profit"] / df.loc[52, "Net_Revenue"]) * 100, 2)
    
    # 3. Massive Server Cluster Contract
    df.loc[188, "Quantity"] = 45
    df.loc[188, "Unit_Price"] = 120000.0
    df.loc[188, "Gross_Revenue"] = 45 * 120000.0
    df.loc[188, "Net_Revenue"] = round(df.loc[188, "Gross_Revenue"] * 0.92, 2)
    df.loc[188, "Profit"] = round(df.loc[188, "Net_Revenue"] * 0.30, 2)
    
    # 4. A few null cells (to demonstrate Data Profiling Hygiene Audit & Auto-Cleaning)
    df.loc[25, "Customer_Segment"] = np.nan
    df.loc[80, "Payment_Method"] = np.nan
    df.loc[140, "Delivery_Status"] = np.nan
    
    # 5. Exactly 2 Duplicate Rows (to demonstrate Deduplication)
    dup_row1 = df.iloc[10:11].copy()
    dup_row2 = df.iloc[45:46].copy()
    df = pd.concat([df, dup_row1, dup_row2], ignore_index=True)
    
    # Sort chronologically
    df["Order_Date"] = pd.to_datetime(df["Order_Date"])
    df = df.sort_values(by="Order_Date").reset_index(drop=True)
    df["Order_Date"] = df["Order_Date"].dt.strftime("%Y-%m-%d")
    
    # Save Excel and CSV
    sample_dir = r"d:\DataAnalysisAgents\bi-agent-pro\sample_data"
    excel_path = os.path.join(sample_dir, "realtime_enterprise_sales_2026.xlsx")
    csv_path = os.path.join(sample_dir, "realtime_enterprise_sales_2026.csv")
    
    # Also save with multi-tab metadata in Excel
    with pd.ExcelWriter(excel_path, engine="openpyxl") as writer:
        df.to_excel(writer, sheet_name="Transactions_2026", index=False)
        
        # Meta summary tab for quick reference
        summary_df = pd.DataFrame([
            {"Metric": "Total Orders", "Value": len(df)},
            {"Metric": "Date Range", "Value": f"{df['Order_Date'].min()} to {df['Order_Date'].max()}"},
            {"Metric": "Total Net Revenue (INR)", "Value": f"₹{df['Net_Revenue'].sum():,.2f}"},
            {"Metric": "Average Margin", "Value": f"{df['Profit_Margin_Pct'].mean():.2f}%"},
            {"Metric": "Top Volume City", "Value": "Hyderabad (approx 40%)"},
            {"Metric": "Outlier Records Injected", "Value": "Rows with extreme quantity (85, 45) and 55% discount loss"},
            {"Metric": "Hygiene Status", "Value": "3 missing cells + 2 duplicate rows for auto-cleaning demonstration"}
        ])
        summary_df.to_excel(writer, sheet_name="Executive_Summary", index=False)
        
    df.to_csv(csv_path, index=False)
    
    # Also copy to Desktop so user has immediate access for demo
    desktop_dir = os.path.expanduser("~/Desktop")
    if os.path.exists(desktop_dir):
        desktop_excel = os.path.join(desktop_dir, "realtime_enterprise_sales_2026.xlsx")
        try:
            import shutil
            shutil.copy2(excel_path, desktop_excel)
            print(f"Copied to Desktop: {desktop_excel}")
        except Exception:
            pass
            
    print(f"Generated Excel: {excel_path} ({len(df)} rows)")
    print(f"Generated CSV: {csv_path} ({len(df)} rows)")

if __name__ == "__main__":
    generate_demo_sales()
