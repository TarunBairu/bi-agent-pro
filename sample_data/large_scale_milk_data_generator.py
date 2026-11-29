import os
import random
import numpy as np
import pandas as pd
from datetime import datetime, timedelta

def generate_large_scale_milk_sales(num_records=3500):
    np.random.seed(42)
    random.seed(42)

    centers_data = [
        ("Anand Central Chilling Hub", "Gujarat (West)", 0.28),
        ("Warangal Co-op Milk Union", "Telangana (South)", 0.22),
        ("Kolar District Milk Producers", "Karnataka (South)", 0.18),
        ("Vijayawada Krishna Dairy Plant", "Andhra Pradesh (South)", 0.16),
        ("Guntur Bulk Milk Cooling Unit", "Andhra Pradesh (South)", 0.10),
        ("Pune Cooperative Processing Plant", "Maharashtra (West)", 0.06),
    ]

    center_names = [c[0] for c in centers_data]
    center_weights = [c[2] for c in centers_data]
    center_to_region = {c[0]: c[1] for c in centers_data}

    milk_types = ["Cow Milk (Desi & Crossbred)", "Buffalo Milk (High Fat)", "Standardized Full Cream", "Toned Homogenized Milk"]
    milk_type_weights = [0.42, 0.35, 0.15, 0.08]

    supplier_types = ["Village Dairy Cooperative", "Commercial Dairy Farm", "Smallholder Farmer Cluster", "Direct Contract Farm"]
    supplier_weights = [0.45, 0.28, 0.20, 0.07]

    routes = ["Route-A (Express Cold Chain)", "Route-B (Rural Pickup)", "Route-C (Highway Trunk)", "Route-D (Direct Tanker)"]
    payment_statuses = ["Settled (Direct Bank Transfer)", "Settled (Direct Bank Transfer)", "Settled (Direct Bank Transfer)", "Pending Weekly Clearance", "Disputed Quality Hold"]

    start_date = datetime(2025, 11, 1)
    end_date = datetime(2026, 10, 31)
    total_days = (end_date - start_date).days

    records = []

    for i in range(1, num_records + 1):
        record_id = f"MLK-2026-{10000 + i}"

        # Temporal progression
        day_offset = int(np.random.beta(1.8, 1.4) * total_days)
        rec_date = start_date + timedelta(days=day_offset)

        center = random.choices(center_names, weights=center_weights)[0]
        region = center_to_region[center]
        supplier = random.choices(supplier_types, weights=supplier_weights)[0]
        milk_type = random.choices(milk_types, weights=milk_type_weights)[0]
        shift = random.choice(["Morning (06:00 AM)", "Evening (05:30 PM)"])
        route = random.choice(routes)

        # Realistic Quantity in Liters (skewed normal)
        if "Commercial" in supplier:
            liters = round(float(np.random.normal(480, 120)), 1)
        elif "Cooperative" in supplier:
            liters = round(float(np.random.normal(320, 90)), 1)
        else:
            liters = round(float(np.random.normal(140, 45)), 1)
        liters = max(25.0, min(1200.0, liters))

        # Fat and SNF physics based on milk type
        if "Buffalo" in milk_type:
            fat_pct = round(float(np.random.normal(6.8, 0.45)), 2)
            snf_pct = round(float(np.random.normal(9.1, 0.25)), 2)
        elif "Cow" in milk_type:
            fat_pct = round(float(np.random.normal(4.1, 0.35)), 2)
            snf_pct = round(float(np.random.normal(8.5, 0.20)), 2)
        elif "Full Cream" in milk_type:
            fat_pct = round(float(np.random.normal(6.0, 0.20)), 2)
            snf_pct = round(float(np.random.normal(9.0, 0.15)), 2)
        else: # Toned
            fat_pct = round(float(np.random.normal(3.1, 0.15)), 2)
            snf_pct = round(float(np.random.normal(8.6, 0.15)), 2)

        fat_pct = max(2.5, min(9.5, fat_pct))
        snf_pct = max(7.5, min(10.2, snf_pct))

        # Standard dairy TS (Total Solids) formula: Fat + SNF
        total_solids_pct = round(fat_pct + snf_pct, 2)

        # Quality Grade determination
        if fat_pct >= 4.0 and snf_pct >= 8.5:
            quality_grade = "Grade A (Premium Quality)"
        elif fat_pct >= 3.2 and snf_pct >= 8.0:
            quality_grade = "Grade B (Standard Commercial)"
        else:
            quality_grade = "Grade C (Substandard / Penalty)"

        # Two-Axis Pricing Formula (Standard Indian Dairy Procurement Formula):
        # Rate = (Fat * Base_Fat_Rate) + (SNF * Base_SNF_Rate)
        base_fat_rate = 6.80
        base_snf_rate = 3.40
        procurement_rate_per_liter = round((fat_pct * base_fat_rate) + (snf_pct * base_snf_rate), 2)
        gross_farmer_payable = round(liters * procurement_rate_per_liter, 2)

        # Logistics & Cold Chain Costs
        chilling_temp = round(float(np.random.normal(4.2, 0.35)), 1)
        transport_cost = round(liters * np.random.uniform(1.20, 1.85), 2)
        processing_cost = round(liters * np.random.uniform(1.40, 2.10), 2)

        # Wholesale Market Selling Price per liter
        wholesale_markup = np.random.uniform(1.22, 1.34)
        wholesale_rate_per_liter = round(procurement_rate_per_liter * wholesale_markup, 2)
        total_sales_revenue = round(liters * wholesale_rate_per_liter, 2)

        # Total cost & operating profit
        total_operational_cost = round(gross_farmer_payable + transport_cost + processing_cost, 2)
        net_profit = round(total_sales_revenue - total_operational_cost, 2)
        profit_margin_pct = round((net_profit / total_sales_revenue) * 100, 2) if total_sales_revenue > 0 else 0.0

        payment_status = random.choice(payment_statuses)

        records.append({
            "Record_ID": record_id,
            "Date": rec_date.strftime("%Y-%m-%d"),
            "Chilling_Center": center,
            "State_Region": region,
            "Supplier_Type": supplier,
            "Milk_Type": milk_type,
            "Shift": shift,
            "Route": route,
            "Quantity_Liters": liters,
            "Fat_Pct": fat_pct,
            "SNF_Pct": snf_pct,
            "Total_Solids_Pct": total_solids_pct,
            "Quality_Grade": quality_grade,
            "Procurement_Rate_Per_Liter": procurement_rate_per_liter,
            "Gross_Procurement_Payable": gross_farmer_payable,
            "Transport_Cost": transport_cost,
            "Processing_Cost": processing_cost,
            "Wholesale_Rate_Per_Liter": wholesale_rate_per_liter,
            "Total_Sales_Revenue": total_sales_revenue,
            "Net_Profit": net_profit,
            "Profit_Margin_Pct": profit_margin_pct,
            "Chilling_Temperature_Celsius": chilling_temp,
            "Payment_Status": payment_status
        })

    df = pd.DataFrame(records)

    # -------------------------------------------------------------
    # Inject Realistic Operational Edge Cases for Faculty Demo:
    # -------------------------------------------------------------
    # 1. Bulk Tanker Spike (Multivariate Volume Outlier)
    df.loc[42, "Quantity_Liters"] = 4250.0
    df.loc[42, "Gross_Procurement_Payable"] = round(4250.0 * df.loc[42, "Procurement_Rate_Per_Liter"], 2)
    df.loc[42, "Total_Sales_Revenue"] = round(4250.0 * df.loc[42, "Wholesale_Rate_Per_Liter"], 2)
    df.loc[42, "Net_Profit"] = round(df.loc[42, "Total_Sales_Revenue"] * 0.16, 2)

    # 2. Critical Cold-Chain Temperature Failure Anomaly
    df.loc[128, "Chilling_Temperature_Celsius"] = 16.8  # Critical spoilage!
    df.loc[128, "Quality_Grade"] = "Grade C (Substandard / Penalty)"
    df.loc[128, "Wholesale_Rate_Per_Liter"] = round(df.loc[128, "Procurement_Rate_Per_Liter"] * 0.70, 2)
    df.loc[128, "Total_Sales_Revenue"] = round(df.loc[128, "Quantity_Liters"] * df.loc[128, "Wholesale_Rate_Per_Liter"], 2)
    df.loc[128, "Net_Profit"] = round(df.loc[128, "Total_Sales_Revenue"] - (df.loc[128, "Gross_Procurement_Payable"] + df.loc[128, "Transport_Cost"]), 2)
    df.loc[128, "Profit_Margin_Pct"] = round((df.loc[128, "Net_Profit"] / df.loc[128, "Total_Sales_Revenue"]) * 100, 2)

    # 3. Water Adulteration Outlier (Abnormally low Fat/SNF)
    df.loc[315, "Fat_Pct"] = 1.4
    df.loc[315, "SNF_Pct"] = 5.2
    df.loc[315, "Total_Solids_Pct"] = 6.6
    df.loc[315, "Quality_Grade"] = "Grade C (Substandard / Penalty)"
    df.loc[315, "Payment_Status"] = "Disputed Quality Hold"

    # 4. A few null cells for Data Hygiene Profiling & Auto-Cleaning Demo
    df.loc[18, "Supplier_Type"] = np.nan
    df.loc[75, "Route"] = np.nan
    df.loc[210, "Payment_Status"] = np.nan

    # 5. Exactly 4 duplicate rows to demonstrate Deduplication
    dup_rows = df.iloc[[12, 88, 250, 410]].copy()
    df = pd.concat([df, dup_rows], ignore_index=True)

    # Sort chronologically
    df["Date"] = pd.to_datetime(df["Date"])
    df = df.sort_values(by="Date").reset_index(drop=True)
    df["Date"] = df["Date"].dt.strftime("%Y-%m-%d")

    sample_dir = r"d:\DataAnalysisAgents\bi-agent-pro\sample_data"
    excel_path = os.path.join(sample_dir, "large_scale_dairy_milk_sales.xlsx")
    csv_path = os.path.join(sample_dir, "large_scale_dairy_milk_sales.csv")

    with pd.ExcelWriter(excel_path, engine="openpyxl") as writer:
        df.to_excel(writer, sheet_name="Daily_Milk_Operations", index=False)
        summary_df = pd.DataFrame([
            {"Key Metric": "Total Procurement & Sales Transactions", "Value": f"{len(df):,}"},
            {"Key Metric": "Date Coverage", "Value": f"{df['Date'].min()} to {df['Date'].max()} (12 Months)"},
            {"Key Metric": "Total Milk Handled (Liters)", "Value": f"{df['Quantity_Liters'].sum():,.1f} L"},
            {"Key Metric": "Total Sales Revenue (INR)", "Value": f"₹{df['Total_Sales_Revenue'].sum():,.2f}"},
            {"Key Metric": "Total Net Profit (INR)", "Value": f"₹{df['Net_Profit'].sum():,.2f}"},
            {"Key Metric": "Average Fat %", "Value": f"{df['Fat_Pct'].mean():.2f}%"},
            {"Key Metric": "Average SNF %", "Value": f"{df['SNF_Pct'].mean():.2f}%"},
            {"Key Metric": "Highest Volume Center", "Value": "Anand Central Chilling Hub (~28% share)"},
            {"Key Metric": "Injected Audit Edge Cases", "Value": "Tanker bulk spike (4,250L), 16.8°C cold-chain failure, adulteration outlier, 3 nulls, 4 duplicates"}
        ])
        summary_df.to_excel(writer, sheet_name="Operations_Executive_Summary", index=False)

    df.to_csv(csv_path, index=False)

    desktop_dir = os.path.expanduser("~/Desktop")
    if os.path.exists(desktop_dir):
        desktop_excel = os.path.join(desktop_dir, "large_scale_dairy_milk_sales.xlsx")
        try:
            import shutil
            shutil.copy2(excel_path, desktop_excel)
            print(f"Copied to Desktop: {desktop_excel}")
        except Exception:
            pass

    print(f"Successfully created: {excel_path} ({len(df):,} records, {len(df.columns)} columns)")
    print(f"Successfully created: {csv_path} ({len(df):,} records)")

if __name__ == "__main__":
    generate_large_scale_milk_sales(3500)
