import os
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

def create_sample_datasets():
    output_dir = "d:/DataAnalysisAgents/bi-agent-pro/sample_data"
    os.makedirs(output_dir, exist_ok=True)
    np.random.seed(42)

    # 1. Sales Dataset (500 rows)
    n_sales = 500
    regions = ["North", "South", "East", "West", "Central"]
    categories = ["Technology", "Furniture", "Office Supplies"]
    subcategories = {
        "Technology": ["Phones", "Laptops", "Accessories", "Printers"],
        "Furniture": ["Chairs", "Tables", "Bookcases", "Furnishings"],
        "Office Supplies": ["Paper", "Binders", "Storage", "Art", "Fasteners"]
    }
    segments = ["Consumer", "Corporate", "Home Office"]
    ship_modes = ["Standard Class", "Second Class", "First Class", "Same Day"]

    base_date = datetime(2025, 1, 1)
    sales_rows = []
    for i in range(1, n_sales + 1):
        order_date = base_date + timedelta(days=int(np.random.randint(0, 365)))
        ship_date = order_date + timedelta(days=int(np.random.randint(1, 7)))
        cat = np.random.choice(categories, p=[0.35, 0.25, 0.40])
        subcat = np.random.choice(subcategories[cat])
        qty = int(np.random.randint(1, 15))
        unit_price = round(float(np.random.uniform(10, 500)), 2)
        discount = round(float(np.random.choice([0.0, 0.05, 0.1, 0.15, 0.2, 0.3])), 2)
        total_sales = round(qty * unit_price * (1 - discount), 2)
        profit_margin = np.random.uniform(-0.1, 0.4)
        profit = round(total_sales * profit_margin, 2)
        region = np.random.choice(regions)
        segment = np.random.choice(segments)
        ship_mode = np.random.choice(ship_modes)

        sales_rows.append({
            "OrderID": f"ORD-{2025000 + i}",
            "OrderDate": order_date.strftime("%Y-%m-%d"),
            "ShipDate": ship_date.strftime("%Y-%m-%d"),
            "Region": region,
            "Segment": segment,
            "Category": cat,
            "SubCategory": subcat,
            "Quantity": qty,
            "UnitPrice": unit_price,
            "Discount": discount,
            "Sales": total_sales,
            "Profit": profit,
            "ShipMode": ship_mode
        })

    df_sales = pd.DataFrame(sales_rows)
    # Inject a few missing values and outliers for profiling & cleaning demonstration
    df_sales.loc[10, "Sales"] = None
    df_sales.loc[25, "Profit"] = None
    df_sales.loc[40, "Region"] = None
    df_sales.loc[50, "Sales"] = 45000.0  # Outlier
    df_sales.loc[51] = df_sales.loc[50]   # Duplicate record

    sales_csv_path = os.path.join(output_dir, "sales_data.csv")
    sales_excel_path = os.path.join(output_dir, "sales_data.xlsx")
    df_sales.to_csv(sales_csv_path, index=False)

    # Multi-sheet Excel workbook
    targets_data = pd.DataFrame({
        "Region": regions,
        "AnnualTargetSales": [150000, 120000, 180000, 220000, 130000],
        "TargetMargin": [0.25, 0.22, 0.28, 0.30, 0.24]
    })
    with pd.ExcelWriter(sales_excel_path, engine="openpyxl") as writer:
        df_sales.to_excel(writer, sheet_name="Transactions", index=False)
        targets_data.to_excel(writer, sheet_name="RegionalTargets", index=False)

    print(f"Created: {sales_csv_path} ({len(df_sales)} rows)")
    print(f"Created: {sales_excel_path} (2 sheets)")

    # 2. Student Performance Dataset (350 rows)
    n_students = 350
    majors = ["Computer Science", "Business Analytics", "Mathematics", "Economics", "Engineering"]
    study_hours = np.random.normal(20, 6, n_students).clip(5, 45)
    attendance_rate = np.random.normal(85, 10, n_students).clip(45, 100)
    gpa = (study_hours * 0.05 + (attendance_rate / 100) * 1.5 + np.random.normal(0.5, 0.25, n_students)).clip(1.5, 4.0)

    student_rows = []
    for i in range(n_students):
        exam_score = int(min(100, max(30, gpa[i] * 22 + np.random.normal(5, 5))))
        student_rows.append({
            "StudentID": f"STU-{1000 + i}",
            "Gender": np.random.choice(["Male", "Female", "Non-Binary"], p=[0.48, 0.48, 0.04]),
            "Major": np.random.choice(majors),
            "StudyHoursWeekly": round(float(study_hours[i]), 1),
            "AttendanceRate": round(float(attendance_rate[i]), 1),
            "AssignmentsCompleted": int(np.random.randint(5, 16)),
            "MidtermScore": int(min(100, max(20, exam_score + np.random.randint(-10, 10)))),
            "FinalExamScore": exam_score,
            "GPA": round(float(gpa[i]), 2),
            "Passed": "Yes" if exam_score >= 60 else "No"
        })
    df_students = pd.DataFrame(student_rows)
    df_students.loc[5, "FinalExamScore"] = None
    df_students.loc[12, "GPA"] = None
    df_students.loc[15] = df_students.loc[14] # Duplicate
    students_csv_path = os.path.join(output_dir, "student_performance.csv")
    df_students.to_csv(students_csv_path, index=False)
    print(f"Created: {students_csv_path} ({len(df_students)} rows)")

    # 3. Employee Analytics Dataset (400 rows)
    n_emp = 400
    departments = ["Engineering", "Sales", "Marketing", "HR", "Finance", "Product"]
    education_levels = ["Bachelor", "Master", "PhD", "Associate"]
    job_roles = {
        "Engineering": ["Software Engineer", "Senior Dev", "QA Engineer", "DevOps"],
        "Sales": ["Sales Rep", "Account Exec", "Sales Lead"],
        "Marketing": ["Content Strategist", "SEO Specialist", "Marketing Mgr"],
        "HR": ["HR Coordinator", "Recruiter", "HRBP"],
        "Finance": ["Financial Analyst", "Accountant", "Finance Mgr"],
        "Product": ["Product Manager", "UX Designer", "Product Lead"]
    }

    emp_rows = []
    for i in range(n_emp):
        dept = np.random.choice(departments)
        role = np.random.choice(job_roles[dept])
        exp_years = round(float(np.random.exponential(4) + 1), 1)
        base_salary = 45000 + (exp_years * 5200) + np.random.uniform(0, 15000)
        perf_rating = int(np.random.choice([1, 2, 3, 4, 5], p=[0.05, 0.15, 0.50, 0.20, 0.10]))
        satisfaction = round(float(np.random.uniform(1.0, 5.0)), 2)
        monthly_hours = int(np.clip(np.random.normal(160, 20), 100, 240))
        attrition = "Yes" if (satisfaction < 2.5 and perf_rating < 3) or (monthly_hours > 210 and satisfaction < 3.0) else "No"

        hire_date = datetime(2020, 1, 1) + timedelta(days=int(np.random.randint(0, 1800)))

        emp_rows.append({
            "EmployeeID": f"EMP-{5000 + i}",
            "Department": dept,
            "Role": role,
            "Education": np.random.choice(education_levels, p=[0.55, 0.30, 0.05, 0.10]),
            "YearsExperience": exp_years,
            "Salary": round(base_salary, 2),
            "PerformanceRating": perf_rating,
            "JobSatisfaction": satisfaction,
            "MonthlyHours": monthly_hours,
            "HireDate": hire_date.strftime("%Y-%m-%d"),
            "Attrition": attrition
        })
    df_emp = pd.DataFrame(emp_rows)
    df_emp.loc[8, "Salary"] = None
    df_emp.loc[20, "Department"] = None
    df_emp.loc[99, "Salary"] = 950000.0 # Outlier
    emp_csv_path = os.path.join(output_dir, "employee_analytics.csv")
    df_emp.to_csv(emp_csv_path, index=False)
    print(f"Created: {emp_csv_path} ({len(df_emp)} rows)")

if __name__ == "__main__":
    create_sample_datasets()
