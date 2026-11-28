import os
import pandas as pd

def build_datasets():
    sample_dir = r"d:\DataAnalysisAgents\bi-agent-pro\sample_data"
    os.makedirs(sample_dir, exist_ok=True)

    # =========================================================================
    # PART 1: E-COMMERCE RETAIL ORDERS (From User Prompt)
    # =========================================================================
    # 1. Orders Data
    orders_csv_file = os.path.join(sample_dir, "ecommerce_orders_raw.csv")
    orders_excel_file = os.path.join(sample_dir, "ecommerce_orders_workbook.xlsx")
    
    # Raw orders CSV content provided by user
    raw_orders_csv = """Order ID,Order Date,Ship Date,Customer ID,Customer Name,Product,Category,Region,City,Quantity,Unit Price,Discount,Sales,Payment Method,Order Status,Sales Channel,Customer Email,Unnamed: 17,Internal Notes
ORD-10000,2025-04-29 00:00:00,,C1210,Vikram Singh,Smartphone,Electronics,West,Mumbai,6,24692.85,,148157.1,Credit Card,Cancelled,In-store,customer40@example.com,,priority customer
ORD-10001,2026-07-03 00:00:00,2026-07-10 00:00:00,C1317,Divya Nair,Notebook Pack,Stationery,Central,Raipur,3,258.38,,775.14,Credit Card,Delivered,Website,customer452@example.com,,manual review
ORD-10002,2025-04-28 00:00:00,2025-04-29 00:00:00,C1134,Divya Nair,Smartphone,Electronics,West,Mumbai,5,23229.14,0.05,110338.41,Cash on Delivery,Shipped,Mobile App,customer83@example.com,,
ORD-10003,2025-07-06 00:00:00,2025-07-12 00:00:00,C1272,Ananya Iyer,Water Bottle,Home & Kitchen,west ,Surat,6,477.79,5,2723.4,Net Banking,Shipped,Marketplace,customer376@example.com,,
ORD-10004,2025-12-07 00:00:00,2025-12-13 00:00:00,C1202,Mohammed Khan,Smartphone,Electronics,Central,Nagpur,1,22231.63,,22231.63,Cash on Delivery,Delivered,Marketplace,customer230@example.com,,priority customer
ORD-10005,not available,2025-04-09 00:00:00,C1384,Divya Nair,Laptop,Electronics,West,Surat,3,51185.79,5,145879.5,UPI,Delivered,In-store,customer263@example.com,,
ORD-10006,2025-10-12 00:00:00,2025-10-19 00:00:00,C1006,Vikram Singh,Backpack,Accessories,South,Vijayawada,1,1360,10,1224,Cash on Delivery,Delivered,Marketplace,customer233@example.com,,call customer
ORD-10007,2025-04-20 00:00:00,2025-04-22 00:00:00,C1215,Vikram Singh,Backpack,Accessories,East,Kolkata,3,1705.32,15,4348.57,Net Banking,Delivered,Mobile App,customer297@example.com,,manual review
ORD-10008,2025-10-15 00:00:00,2025-10-23 00:00:00,C1095,Priya Reddy,Backpack,Accessories,South,Vijayawada,2,1428.38,,2856.76,Cash on Delivery,Delivered,In-store,customer467@example.com,,call customer
ORD-10009,2025-12-15 00:00:00,2025-12-20 00:00:00,C1093,Divya Nair,Smart Watch,Electronics,North,Chandigarh,6,3753.47,0.05,21394.78,Net Banking,Delivered,In-store,customer173@example.com,,
ORD-10010,2026-09-17 00:00:00,2026-09-22 00:00:00,C1195,Vikram Singh,Jeans,Fashion,West,Surat,3,1429.08,,4287.24,Cash on Delivery,Delivered,Marketplace,customer210@example.com,,call customer
ORD-10011,2025-09-27 00:00:00,2025-10-03 00:00:00,C1185,Aarav Sharma,Backpack,Accessories,West,Pune,6,1322.21,0,7933.26,Net Banking,Returned,In-store,customer157@example.com,,
ORD-10012,2025-06-22 00:00:00,2025-06-26 00:00:00,C1103,Divya Nair,Study Table,Furniture,North,Chandigarh,1,6010.17,0.2,4808.14,Net Banking,Processing,In-store,,,
ORD-10013,2026-02-18 00:00:00,2026-02-20 00:00:00,C1070,,Notebook Pack,Stationery,east,Patna,3,257.11,,771.33,Debit Card,Delivered,Website,customer365@example.com,,call customer
ORD-10014,2025-12-28 00:00:00,2025-12-29 00:00:00,C1168,Divya Nair,Mixer Grinder,Home & Kitchen,Central,Indore,6,4182.83,0.2,20077.58,Cash on Delivery,Processing,In-store,customer180@example.com,,
ORD-10015,2026-07-19 00:00:00,2026-07-23 00:00:00,C1016,Ananya Iyer,Smartphone,Electronics,West,Mumbai,3,28661.03,15,73085.63,Credit Card,Shipped,In-store,customer338@example.com,,
ORD-10016,2026-01-16 00:00:00,2026-01-23 00:00:00,C1001,Priya Reddy,Wireless Mouse,Electronics,East,Kolkata,5,804.85,0,4024.25,Cash on Delivery,Delivered,Website,customer20@example.com,,call customer
ORD-10017,2026-05-12 00:00:00,2026-05-15 00:00:00,C1327,Priya Reddy,T-Shirt,Fashion,North,Delhi,5,722.81,0.15,3071.94,Net Banking,Returned,Marketplace,customer250@example.com,,call customer
ORD-10018,2025-03-03 00:00:00,2025-03-07 00:00:00,C1445,Meera Das,Wireless Mouse,Electronics,South,Vijayawada,2,793.33,5,1507.33,Cash on Delivery,Shipped,Mobile App,customer177@example.com,,
ORD-10019,2026-04-08 00:00:00,2026-04-14 00:00:00,C1331,Meera Das,Bedsheet,Home & Kitchen,North,Jaipur,1,1104.76,15,939.05,Net Banking,Cancelled,Marketplace,customer157@example.com,,manual review
ORD-10020,2026-01-10 00:00:00,2026-01-12 00:00:00,C1348,Rahul Kumar,Smartphone,electronics,East,Patna,3,22291.26,0.1,60186.4,Net Banking,Delivered,Mobile App,customer260@example.com,,call customer
ORD-10021,2026-09-27 00:00:00,2026-10-02 00:00:00,C1134,Aarav Sharma,Bedsheet,Home & Kitchen,North,Delhi,6,1275.45,10,6887.43,Cash on Delivery,Cancelled,Website,customer80@example.com,,manual review
ORD-10022,2026-09-18 00:00:00,2026-09-19 00:00:00,C1134,Aarav Sharma,Backpack,Accessories,West,Mumbai,1,1301.13,5,1236.07,Net Banking,Delivered,Marketplace,customer489@example.com,,
ORD-10023,2025-02-09 00:00:00,2025-02-13 00:00:00,C1039,Divya Nair,Mixer Grinder,Home & Kitchen,West,Surat,2,3141.25,0.05,5968.38,Net Banking,Delivered,Mobile App,customer47@example.com,,call customer
ORD-10024,2025-01-09 00:00:00,2025-01-17 00:00:00,C1221,Sneha Patel,Wireless Mouse,Electronics,Central,Raipur,3,1005.8,,3017.4,Net Banking,Delivered,Mobile App,customer278@example.com,,call customer
ORD-10025,2026-01-13 00:00:00,2026-01-21 00:00:00,C1137,Kiran Rao,Jeans,Fashion,South,Hyderabad,4,1477.92,,5911.68,Credit Card,Shipped,Mobile App,customer459@example.com,,priority customer
ORD-10026,2025-05-05 00:00:00,2025-05-07 00:00:00,C1354,Divya Nair,Laptop,Electronics,Central,Indore,2,44301.08,0,88602.16,Cash on Delivery,Shipped,Website,customer291@example.com,,call customer
ORD-10027,2025-02-15 00:00:00,2025-02-20 00:00:00,C1354,Vikram Singh,Wireless Mouse,Electronics,Central,Indore,4,762.92,0.15,2593.93,Credit Card,Shipped,Mobile App,customer458@example.com,,
ORD-10028,2025-06-03 00:00:00,2025-06-09 00:00:00,C1366,Vikram Singh,Water Bottle,Home & Kitchen,West,Surat,6,352.52,10,1903.61,UPI,Delivered,Mobile App,customer237@example.com,,call customer
ORD-10029,2025-03-30 00:00:00,2025-04-03 00:00:00,C1066,Divya Nair,Study Table,Furniture,North,Chandigarh,1,8085.87,0.2,6468.7,Cash on Delivery,Delivered,Mobile App,customer383@example.com,,call customer
ORD-10030,2025-02-14 00:00:00,2025-02-19 00:00:00,C1385,Divya Nair,Study Table,Furniture,Central,Bhopal,3,5683.47,15,14492.85,Net Banking,Processing,Marketplace,customer181@example.com,,
ORD-10031,2025-01-20 00:00:00,2025-01-26 00:00:00,C1270,Sneha Patel,Backpack,Accessories,South,Hyderabad,4,1558.02,0.15,5297.27,UPI,cancelled,Marketplace,customer169@example.com,,priority customer
ORD-10032,2026-03-18 00:00:00,2026-03-22 00:00:00,C1126,Aarav Sharma,Water Bottle,Home & Kitchen,Central,Nagpur,4,448.03,0.1,1612.91,Credit Card,Delivered,Mobile App,customer167@example.com,,
ORD-10033,2026-09-04 00:00:00,2026-09-09 00:00:00,C1190,Vikram Singh,Smartphone,Electronics,Central,Indore,1,27305.68,0.2,21844.54,Net Banking,Delivered,Marketplace,customer116@example.com,,call customer
ORD-10034,2025-12-07 00:00:00,2025-12-15 00:00:00,C1396,Priya Reddy,Jeans,Fashion,Central,Nagpur,6,1481.63,0.1,8000.8,UPI,Returned,Mobile App,customer371@example.com,,manual review
ORD-10035,2026-07-22 00:00:00,2026-07-25 00:00:00,C1035,Rahul Kumar,Smartphone,Electronics,South,Hyderabad,3,20823.82,5,59347.89,Net Banking,Delivered,Website,customer59@example.com,,manual review
ORD-10036,2026-03-14 00:00:00,2026-03-17 00:00:00,C1213,Mohammed Khan,Office Chair,Furniture,West,Ahmedabad,3,8846.92,0.1,35930.83,UPI,Delivered,Marketplace,customer168@example.com,,
ORD-10037,2026-09-03 00:00:00,2026-09-09 00:00:00,C1239,Priya Reddy,Water Bottle,Home & Kitchen,South,Bengaluru,4,506.11,,2024.44,UPI,Delivered,Website,customer372@example.com,,
ORD-10038,2026-08-11 00:00:00,2026-08-15 00:00:00,C1292,Ananya Iyer,Jeans,Fashion,Central,Raipur,3,1910.53,5,5445.01,Net Banking,Shipped,Website,customer353@example.com,,manual review
ORD-10039,2026-08-28 00:00:00,2026-08-31 00:00:00,C1313,Meera Das,Smart Watch,Electronics,East,Bhubaneswar,5,3021.44,5,14351.84,Net Banking,Delivered,Website,customer344@example.com,,
ORD-10040,2026-02-03 00:00:00,2026-02-05 00:00:00,C1046,Mohammed Khan,Jeans,Fashion,West,Surat,4,1512.2,,6048.8,Debit Card,return,Marketplace,customer2@example.com,,manual review
ORD-10041,2025-06-09 00:00:00,2025-06-11 00:00:00,C1020,Mohammed Khan,Laptop,Electronics,East,Patna,3,63175.74,0,189527.22,Debit Card,Shipped,Website,customer57@example.com,,priority customer
ORD-10042,2025-08-31 00:00:00,2025-09-07 00:00:00,C1120,Meera Das,Office Chair,Furniture,East,Kolkata,4,6473.74,5,24600.21,Net Banking,RETURNED,Mobile App,customer30@example.com,,priority customer
ORD-10043,2025-02-01 00:00:00,2025-02-06 00:00:00,C1126,Rahul Kumar,Bedsheet,Home & Kitchen,South,Vijayawada,6,1107.67,0.05,6313.72,UPI,Delivered,Mobile App,customer120@example.com,,manual review
ORD-10044,2026-03-17 00:00:00,2026-03-19 00:00:00,C1355,Aarav Sharma,Bedsheet,Home & Kitchen,West,Surat,5,1245.58,0.2,4982.32,Net Banking,Delivered,In-store,customer134@example.com,,manual review
ORD-10045,2026-03-16 00:00:00,2026-03-23 00:00:00,C1389,Kiran Rao,Water Bottle,Home & Kitchen,East,Bhubaneswar,3,437.09,0.15,1114.58,Credit Card,Delivered,Website,customer277@example.com,,priority customer
ORD-10046,2025-10-17 00:00:00,2025-10-21 00:00:00,C1351,Kiran Rao,Jeans,Fashion,Central,,2,1325.29,,2650.58,Credit Card,Delivered,Website,customer130@example.com,,priority customer
ORD-10047,2025-12-27 00:00:00,2026-01-04 00:00:00,C1259,Kiran Rao,Office Chair,Furniture,Central,Nagpur,3,8265.02,15,21075.8,Debit Card,Delivered,Website,customer16@example.com,,priority customer
ORD-10048,2025-03-21 00:00:00,2025-03-24 00:00:00,C1094,Aarav Sharma,Backpack,Accessories,North,Lucknow,4,1556.77,,6227.08,Debit Card,Shipped,Marketplace,customer88@example.com,,priority customer
ORD-10049,2026-03-31 00:00:00,2026-04-08 00:00:00,C1015,Divya Nair,Laptop,Electronics,South,Hyderabad,3,46257.22,0.15,117955.91,Credit Card,Shipped,Mobile App,customer468@example.com,,
ORD-10050,2025-02-18 00:00:00,2025-02-21 00:00:00,C1076,Sneha Patel,Smart Watch,Electronics,East,Patna,4,4668.6,5,17740.68,Debit Card,Cancelled,Marketplace,customer151@example.com,,call customer"""

    import io
    df_orders = pd.read_csv(io.StringIO(raw_orders_csv.strip()))
    
    # Save CSV
    df_orders.to_csv(orders_csv_file, index=False)
    print(f"Saved: {orders_csv_file} ({len(df_orders)} rows, {len(df_orders.columns)} cols)")

    # Data Dictionary DataFrame
    data_dict_csv = """Column,Meaning,Expected Type,Practice Notes
Order ID,Unique order reference,Text,Check duplicates and blanks
Order Date,Date when order was placed,Date,Mixed date formats and invalid text included
Ship Date,Date when order was shipped,Date,Missing values included
Customer ID,Customer reference,Text,Can be used for customer-level analysis
Customer Name,Customer name,Text,Missing values included
Customer Email,Customer email,Text,Malformed and blank emails included
Product,Product purchased,Text,Category analysis and product ranking
Category,Product category,Text,Inconsistent spellings/casing included
Region,Sales region,Text,Missing values and inconsistent labels included
City,Customer/order city,Text,Missing values included
Quantity,Units ordered,Number,Negative and non-numeric values included
Unit Price,Price per unit in INR,Number,Some negative values included
Discount,Discount rate; mix of fractions and whole percentages,Number/Text,Mixed formats and missing values included
Sales,Recorded order sales in INR,Number,"Missing, text, and inconsistent values included"
Payment Method,Payment type,Text,Inconsistent labels and missing values included
Order Status,Current order status,Text,Inconsistent labels included
Sales Channel,Channel where order was placed,Text,Useful for channel analysis
Unnamed: 17,Intentionally irrelevant empty column,Empty,Decide whether to drop
Internal Notes,Internal operational notes,Text,Review whether it belongs in analysis"""

    df_dict = pd.read_csv(io.StringIO(data_dict_csv.strip()))

    guide_lines = [
        "This is a synthetic but realistic practice dataset, not live customer transactions.",
        "It intentionally contains data-quality issues for a data analytics workshop.",
        "Suggested workflow: inspect -> profile -> clean -> transform -> validate -> analyze -> visualize -> dashboard.",
        "Do not delete every unusual value blindly. Investigate and document each cleaning decision.",
        "Discount values mix decimal fractions (0.10) and whole percentages (10). Standardize carefully.",
        "Sales is provided but may be incorrect for selected rows. Recalculate from Quantity, Unit Price, and Discount and compare.",
        "Use Order Status carefully: decide whether cancelled/returned orders should be excluded from revenue KPIs.",
        "The dataset covers dates from 2025 into 2026 and contains realistic records with edge-cases."
    ]
    df_guide = pd.DataFrame({"Guidance & Business Rules": guide_lines})

    # Save Multi-sheet Excel
    with pd.ExcelWriter(orders_excel_file, engine="openpyxl") as writer:
        df_orders.to_excel(writer, sheet_name="Orders", index=False)
        df_dict.to_excel(writer, sheet_name="DataDictionary", index=False)
        df_guide.to_excel(writer, sheet_name="WorkbookGuide", index=False)
    print(f"Saved Multi-sheet: {orders_excel_file} (Sheets: Orders, DataDictionary, WorkbookGuide)")

    # =========================================================================
    # PART 2: DAIRY FARM OPERATIONS DATASET (From User Prompt)
    # =========================================================================
    dairy_csv_file = os.path.join(sample_dir, "dairy_collection_raw.csv")
    dairy_excel_file = os.path.join(sample_dir, "dairy_collection_operations.xlsx")

    raw_dairy_csv = """SourceRecord,FarmerID,FarmerName,City,CollectionCentre,MilkType,CollectionDate,QuantityInLitres,FatPercentage,RatePerLitre,TotalAmount,PaymentStatus,FarmerAge,ContactNumber,CollectionShift,MilkQualityGrade,TemperatureC,PaymentMode,Supervisor,RouteNumber
1,F101,,Hyderabad,Uppal,Cow,2026-10-01,,,44.1,551.2,,59,9929897562,Evening,A,7,Bank Transfer,Ravi,2
2,F102,Lakshmi,Secunderabad,Tarnaka,Buffalo,2026-10-01,18,6.8,71.4,1285.2,Paid,29,9349755449,Evening,C,4.7,UPI,Suresh,4
3,F103,Suresh,Vijayawada,Benz Circle,Cow,2026-10-02,9.5,3.9,40.9,388.6,Paid,23,9034643021,Morning,A,6.1,Cash,Suresh,3
4,F104,Anitha,Hyderabad,Uppal,Buffalo,2026-10-02,15,7.1,74.5,1117.5,Paid,50,9742544561,Morning,B,4.8,Cash,Suresh,4
5,F105,Venkat,Vijayawada,Benz Circle,Cow,2026-10-03,11,4,42,462,Paid,38,9179546033,Evening,B,6.3,UPI,Ravi,2
6,F106,Padma,Secunderabad,Bowenpally,Cow,2026-10-03,14,4.3,45.1,631.4,Pending,42,9474840675,Morning,A,6.6,Cash,Ravi,8
7,F107,Kiran,Hyderabad,Uppal,Buffalo,2026-10-04,20,6.5,68.2,1364,Paid,25,9947007857,Evening,B,4.2,Cash,Meena,3
8,F108,Sarita,Vijayawada,Benz Circle,Cow,2026-10-04,8.5,3.8,39.9,339.1,Paid,38,9374301949,Evening,A,7.5,Bank Transfer,Anitha,2
9,F109,,,,Buffalo,,16,7,73.5,1176,Paid,50,9302377733,Morning,C,6.2,Cash,,
10,F110,Rekha,Hyderabad,Kukatpally,Cow,,13,4.1,43,559,Paid,,,Morning,,6.1,Cash,Ravi,5
11,F111,Farmer 111,Vijayawada,Benz Circle,Cow,2026-10-19,15,3.6,37.8,567,Paid,58,9962119200,Morning,C,3.8,Bank Transfer,Ravi,6
12,F112,Farmer 112,Vijayawada,Gunadala,Cow,2026-10-10,13,4.1,43,559,Paid,56,9292160400,Morning,C,4,Cash,Meena,8
13,F113,Farmer 113,Hyderabad,Kukatpally,Cow,2026-10-12,9.2,4.3,45.1,414.9,Paid,52,9308694564,Morning,A,4.9,Bank Transfer,Meena,6
14,F114,Farmer 114,Secunderabad,Tarnaka,Buffalo,2026-10-25,11.8,6.8,71.4,842.5,Pending,61,9558391129,Evening,B,2.7,UPI,Ravi,4
15,F115,Farmer 115,Secunderabad,Bowenpally,,,10.2,,46.2,471.2,,,9275606057,,B,,UPI,Suresh,3
16,F116,Farmer 116,Vijayawada,Benz Circle,Buffalo,2026-10-29,12.1,6.7,70.4,851.8,Paid,29,9992757841,Morning,B,6.5,UPI,Anitha,5
17,F117,Farmer 117,Vijayawada,Gunadala,Buffalo,2026-10-06,17.1,6.4,67.2,1149.1,Pending,59,9761417302,Evening,B,4.4,Bank Transfer,Kiran,8
18,F118,Farmer 118,Hyderabad,Uppal,Cow,2026-10-25,14.7,4.4,46.2,679.1,Pending,50,9658369306,Morning,A,6.8,Cash,Meena,5
19,F119,Farmer 119,Vijayawada,Benz Circle,Buffalo,2026-10-20,-12.5,7.1,74.5,1043,Paid,-5,9635681423,Morning,A,2.9,UPI,Ravi,5
20,F120,Farmer 120,Secunderabad,Tarnaka,Buffalo,2026-10-23,16,6.3,66.1,1057.6,Pending,35,9040954295,Morning,B,6.9,Cash,Ravi,1
21,F121,Farmer 121,Secunderabad,Tarnaka,Buffalo,2026-10-29,16,6.2,65.1,1041.6,Pending,29,9969873738,Morning,A,3.8,UPI,Ravi,4
22,F122,Farmer 122,Hyderabad,Kukatpally,Cow,2026-10-16,8.7,125,46.2,401.9,Paid,64,9301462824,Morning,B,-18,UPI,Anitha,6
23,F123,Farmer 123,Secunderabad,Tarnaka,Buffalo,2026-10-30,18.5,6.3,66.1,1222.8,Pending,54,9351996574,Evening,A,7.9,Bank Transfer,Anitha,7
24,F124,Farmer 124,Vijayawada,Gunadala,Cwo,2026-10-29,9.6,6.7,70.4,675.8,Piad,62,9802467798,Evening,A,6.6,Bank Transfer,Anitha,8
25,F125,Farmer 125,Secunderabad,Bowenpally,Buffalo,32/15/2026,9.8,6.4,67.2,658.6,Paid,34,9936666541,Evening,A,4.9,UPI,Suresh,6
26,F126,,,,Buffalo,,15.1,6.5,,1029.8,Paid,49,9103392201,,B,2.7,UPI,,8
27,F127,Farmer 127,Secunderabad,Bowenpally,Buffalo,2026-10-20,14.8,7.2,75.6,1118.9,Pending,48,9636172093,Morning,A,7.1,Cash,Meena,1
28,F128,Farmer 128,Vijayawada,Gunadala,Buffalo,2026-10-13,12.8,6.3,66.1,846.1,Paid,55,ABC12345,Evening,A,5.9,Bank Transfer,Kiran,5
29,F129,Farmer 129,Hyderabad,Kukatpally,Cow,2026-10-07,13.3,3.7,-44.1,99999,Paid,27,9272411678,Evening,A,3,Bank Transfer,Meena,3
30,F130,Farmer 130,Hyderabad,Kukatpally,Cow,2026-10-18,9.2,4,42,386.4,Paid,44,9524124723,Evening,B,5.9,Cash,Meena,3
31,F131,Farmer 131,Hyderabad,Uppal,Buffalo,2026-10-05,15.6,7.3,76.6,1195,Pending,50,9005950516,Morning,B,2.5,UPI,Ravi,8
32,F132,Farmer 132,Hyderabad,Uppal,Cow,2026-10-28,13.9,4.6,48.3,671.4,Pending,58,9432134569,Nighttt,Z,5.2,Cash,Kiran,6
33,F133,Farmer 133,Secunderabad,Tarnaka,Cow,2026-10-05,9.2,3.9,40.9,376.3,Pending,50,9095088213,Morning,B,6.2,Bank Transfer,Kiran,4
34,F134,Farmer 134,,Gunadala,Cow,2026-10-17,8.3,,,400.9,Paid,41,9892471728,,B,7.3,,,8
35,F135,Farmer 135,Vijayawada,Benz Circle,Cow,2026-10-25,14.3,4.6,48.3,690.7,Pending,Twenty Five,9197286476,Evening,C,4.2,Cash,Suresh,4
36,F136,Farmer 136,Vijayawada,Gunadala,Buffalo,2026-10-30,10,7,73.5,735,Paid,36,9026435195,Evening,A,3.9,UPI,Suresh,8
37,F137,Farmer 137,Vijayawada,Benz Circle,Cow,2026-10-26,ten litres,4,42,457.8,Paid,28,9047556044,Evening,C,4.5,Bank Transfer,Suresh,3
38,F138,Farmer 138,Vijayawada,Gunadala,Buffalo,2026-10-12,16.8,7.3,76.6,1286.9,Pending,34,9951829387,Morning,A,2.9,Cash,Ravi,3
39,F139,Farmer 139,Secunderabad,Tarnaka,Cow,2026-10-23,15.3,3.9,40.9,625.8,Pending,28,9760287476,Morning,C,8.1,UPI/Cash/Card/Other/Unknown,Suresh,6
40,F140,Farmer 140,Hyderabad,Kukatpally,Cow,2026-10-04,10.7,3.8,39.9,426.9,Pending,31,9750428828,Morning,A,7.8,Bank Transfer,Ravi,8
41,F141,Farmer 141,Vijayawada,,Cow,2026-10-16,18.9,,40.9,773,Paid,59,,Morning,A,6.1,,Anitha,
42,F142,Farmer 142,Secunderabad,Tarnaka,Cow,2026-10-16,18.7,4,42,785.4,Paid,45,9002323945,Evening,A,2.9,Bank Transfer,Meena,6
43,F143,,Vijayawada,,Buffalo,2026-10-15,12.8,7.2,75.6,,Paid,26,,Evening,B,3,Bank Transfer,Kiran,4
44,F144,Farmer 144,Hyderabad,Kukatpally,Cow,2026-10-05,15.1,4.1,43,649.3,Pending,40,9584435519,Evening,A,8.1,UPI,Suresh,7
45,F145,Farmer 145,Hyderbad,Benz Circle,Buffalo,2026-10-05,14.6,6.3,66.1,965.1,Paid,33,9153860028,Morning,C,3.2,UPI,Anitha,999
46,F146,Farmer 146,Vijayawada,Benz Circle,Cow,2026-10-14,19.8,3.8,39.9,790,Paid,51,9855645342,Morning,A,3.4,Cash,Meena,2
47,F147,Farmer 147,Secunderabad,Tarnaka,Cow,2026-10-10,14,-2.5,46.2,646.8,Pending,58,9767334670,Evening,C,250,UPI,Meena,6
48,F148,Farmer 148,Vijayawada,Gunadala,Buffalo,2026-10-27,9.6,7.2,75.6,725.8,Pending,22,9989245130,Evening,A,4.3,UPI,Suresh,8
49,F149,Farmer 149,Vijayawada,Benz Circle,Buffalo,2026-10-27,19,6.8,71.4,1356.6,Paid,42,9143081225,Evening,A,5,UPI,Suresh,2
50,F150,Farmer 150,,,Cow,2026-10-20,8,4.4,46.2,,Paid,,9901310926,Evening,,5,,Ravi,7
51,F151,Farmer 151,Secunderabad,Tarnaka,Cow,2026-10-18,8.7,4.3,45.1,392.4,Paid,65,9870309494,Morning,A,6.7,UPI,Kiran,1
52,F152,Farmer 152,,Benz Circle,Cow,2026-10-08,,3.6,,389.3,Pending,38,,Evening,B,5.3,UPI,Suresh,2
53,F153,Farmer 153,Vijayawada,Gunadala,Cow,2026-10-25,18.7,3.7,38.9,727.4,Paid,29,9268275208,Morning,A,7.4,Cash,Suresh,3
54,F154,Farmer 154,Vijayawada,,Buffalo,,14.1,,74.5,1050.5,Pending,30,9805000959,Morning,A,5.5,,Suresh,5
55,F155,Farmer 155,Vijayawada,Gunadala,Cow,2026-10-27,13.4,4,42,562.8,Pending,43,9771455106,Evening,A,4.2,UPI,Ravi,7
56,F156,Farmer 156,Secunderabad,Tarnaka,Cow,2026-10-22,10.9,3.7,38.9,424,Paid,48,9193944781,Morning,A,3.7,UPI,Ravi,1
57,F157,Farmer 157,Hyderabad,Uppal,Buffalo,2026-10-05,11,6.4,67.2,739.2,Paid,36,9417618988,Morning,A,7,UPI,Anitha,1
58,F158,Farmer 158,Vijayawada,Benz Circle,Cow,2026-10-13,18.6,3.8,39.9,742.1,Paid,41,9729357734,Evening,C,3.8,Cash,Anitha,6
59,F159,Farmer 159,Vijayawada,Gunadala,Buffalo,2026-10-17,12.8,6.7,70.4,901.1,Pending,51,9433924178,Morning,B,6.2,Bank Transfer,Suresh,3
60,F160,Farmer 160,Hyderabad,Kukatpally,,2026-10-01,12.1,6.7,,851.8,Pending,,9401212557,Evening,A,6.1,UPI,Kiran,"""

    df_dairy = pd.read_csv(io.StringIO(raw_dairy_csv.strip()))
    df_dairy.to_csv(dairy_csv_file, index=False)
    print(f"Saved: {dairy_csv_file} ({len(df_dairy)} rows, {len(df_dairy.columns)} cols)")

    # Quality Metrics Sheet
    quality_metrics_csv = """Metric,Count,Percentage
Total records,60,100%
Valid records,36,60%
Records with missing values,12,20%
Records with intentional errors,12,20%
Total columns (including SourceRecord),20,"""
    df_metrics = pd.read_csv(io.StringIO(quality_metrics_csv.strip()))

    # Audit Trail Issues Sheet
    audit_trail_csv = """SourceRecord,DataQuality,IssuesIntroduced
1,Missing values,"Blank cells: FarmerName, FatPercentage, QuantityInLitres, PaymentStatus"
2,Valid,None
3,Valid,None
4,Valid,None
5,Valid,None
6,Valid,None
7,Valid,None
8,Valid,None
9,Missing values,"Blank cells: City, Supervisor, FarmerName, CollectionCentre, RouteNumber, CollectionDate"
10,Missing values,"Blank cells: CollectionDate, FarmerAge, ContactNumber, MilkQualityGrade"
11,Valid,None
12,Valid,None
13,Valid,None
14,Valid,None
15,Missing values,"Blank cells: CollectionShift, PaymentStatus, MilkType, FatPercentage, TemperatureC, FarmerAge, CollectionDate"
16,Valid,None
17,Valid,None
18,Valid,None
19,Errors,FarmerAge=-5; QuantityInLitres=-12.5
20,Valid,None
21,Valid,None
22,Errors,FatPercentage=125.0; TemperatureC=-18.0
23,Valid,None
24,Errors,PaymentStatus=Piad; MilkType=Cwo
25,Errors,CollectionDate=32/15/2026
26,Missing values,"Blank cells: City, Supervisor, CollectionCentre, FarmerName, RatePerLitre, CollectionDate, CollectionShift"
27,Valid,None
28,Errors,ContactNumber=ABC12345
29,Errors,RatePerLitre=-44.1; TotalAmount=99999.0
30,Valid,None
31,Valid,None
32,Errors,MilkQualityGrade=Z; CollectionShift=Nighttt
33,Valid,None
34,Missing values,"Blank cells: City, PaymentMode, CollectionShift, FatPercentage, RatePerLitre, Supervisor"
35,Errors,FarmerAge=Twenty Five
36,Valid,None
37,Errors,QuantityInLitres=ten litres
38,Valid,None
39,Errors,PaymentMode=UPI/Cash/Card/Other/Unknown
40,Valid,None
41,Missing values,"Blank cells: RouteNumber, ContactNumber, FatPercentage, PaymentMode, CollectionCentre"
42,Valid,None
43,Missing values,"Blank cells: FarmerName, CollectionCentre, TotalAmount, ContactNumber"
44,Valid,None
45,Errors,RouteNumber=999; City=Hyderbad
46,Valid,None
47,Errors,TemperatureC=250.0; FatPercentage=-2.5
48,Valid,None
49,Valid,None
50,Missing values,"Blank cells: TotalAmount, CollectionCentre, FarmerAge, PaymentMode, MilkQualityGrade, City"
51,Valid,None
52,Missing values,"Blank cells: City, ContactNumber, RatePerLitre, QuantityInLitres"
53,Valid,None
54,Missing values,"Blank cells: PaymentMode, FatPercentage, CollectionDate, CollectionCentre"
55,Valid,None
56,Valid,None
57,Valid,None
58,Valid,None
59,Valid,None
60,Missing values,"Blank cells: RatePerLitre, FarmerAge, RouteNumber, MilkType" """
    df_audit = pd.read_csv(io.StringIO(audit_trail_csv.strip()))

    with pd.ExcelWriter(dairy_excel_file, engine="openpyxl") as writer:
        df_dairy.to_excel(writer, sheet_name="DailyCollection", index=False)
        df_metrics.to_excel(writer, sheet_name="QualityMetricsSummary", index=False)
        df_audit.to_excel(writer, sheet_name="AuditTrailIssues", index=False)
    print(f"Saved Multi-sheet: {dairy_excel_file} (Sheets: DailyCollection, QualityMetricsSummary, AuditTrailIssues)")

if __name__ == "__main__":
    build_datasets()
