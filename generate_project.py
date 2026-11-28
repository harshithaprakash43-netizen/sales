"""Generate the Sales Data Analysis project files with a fixed random seed."""

from __future__ import annotations

import csv
import random
import sqlite3
from collections import defaultdict
from datetime import date, timedelta
from pathlib import Path

import xlsxwriter


PROJECT_DIR = Path(__file__).resolve().parent
RANDOM_SEED = 2026
RECORD_COUNT = 1500

PRODUCTS = {
    "Laptop": ("Electronics", 650.00, 1450.00, 0.78),
    "Monitor": ("Electronics", 150.00, 520.00, 0.70),
    "Headphones": ("Electronics", 35.00, 260.00, 0.58),
    "Keyboard": ("Electronics", 25.00, 180.00, 0.55),
    "Office Chair": ("Furniture", 110.00, 480.00, 0.66),
    "Standing Desk": ("Furniture", 260.00, 900.00, 0.72),
    "Desk Lamp": ("Furniture", 18.00, 95.00, 0.52),
    "Notebook": ("Office Supplies", 2.50, 12.00, 0.38),
    "Pen Set": ("Office Supplies", 4.00, 22.00, 0.35),
    "Printer Paper": ("Office Supplies", 5.00, 18.00, 0.46),
    "Stapler": ("Office Supplies", 6.00, 28.00, 0.42),
    "Coffee Maker": ("Appliances", 45.00, 220.00, 0.62),
    "Blender": ("Appliances", 38.00, 190.00, 0.60),
}
REGION_CITIES = {
    "East": ["New York", "Boston", "Philadelphia", "Baltimore"],
    "Central": ["Chicago", "Detroit", "Minneapolis", "St. Louis"],
    "South": ["Dallas", "Houston", "Atlanta", "Miami"],
    "West": ["Los Angeles", "San Francisco", "Seattle", "Phoenix"],
}
FIRST_NAMES = [
    "Avery", "Jordan", "Taylor", "Morgan", "Riley", "Casey", "Jamie", "Alex",
    "Cameron", "Drew", "Skyler", "Reese", "Quinn", "Parker", "Rowan", "Elliot",
    "Harper", "Sage", "Logan", "Emerson",
]
LAST_NAMES = [
    "Parker", "Morgan", "Reed", "Bennett", "Carter", "Hayes", "Brooks", "Flores",
    "Price", "Ross", "Cooper", "Bailey", "Kelly", "Diaz", "Ward", "Gray",
    "James", "Turner", "Bell", "Cook",
]
PAYMENT_MODES = ["Credit Card", "Debit Card", "Bank Transfer", "Cash", "Digital Wallet"]
FIELDS = [
    "Order_ID", "Order_Date", "Customer_ID", "Customer_Name", "Product",
    "Category", "Region", "City", "Quantity", "Unit_Price", "Sales", "Cost",
    "Profit", "Payment_Mode",
]


def build_records() -> list[dict[str, object]]:
    rng = random.Random(RANDOM_SEED)
    customers = [
        (f"CUST-{index:04d}", f"{rng.choice(FIRST_NAMES)} {rng.choice(LAST_NAMES)}")
        for index in range(1, 251)
    ]
    start_date = date(2024, 1, 1)
    day_count = (date(2025, 12, 31) - start_date).days + 1
    records: list[dict[str, object]] = []

    for index in range(1, RECORD_COUNT + 1):
        order_date = start_date + timedelta(days=rng.randrange(day_count))
        customer_id, customer_name = rng.choice(customers)
        product = rng.choice(list(PRODUCTS))
        category, min_price, max_price, unit_cost_ratio = PRODUCTS[product]
        region = rng.choice(list(REGION_CITIES))
        quantity = rng.choices([1, 2, 3, 4, 5, 6, 7, 8], weights=[28, 25, 18, 12, 8, 5, 3, 1])[0]
        unit_price = round(rng.uniform(min_price, max_price), 2)
        sales = round(unit_price * quantity, 2)
        cost = round(sales * unit_cost_ratio * rng.uniform(0.94, 1.06), 2)
        profit = round(sales - cost, 2)
        records.append(
            {
                "Order_ID": f"ORD-{index:06d}",
                "Order_Date": order_date.isoformat(),
                "Customer_ID": customer_id,
                "Customer_Name": customer_name,
                "Product": product,
                "Category": category,
                "Region": region,
                "City": rng.choice(REGION_CITIES[region]),
                "Quantity": quantity,
                "Unit_Price": unit_price,
                "Sales": sales,
                "Cost": cost,
                "Profit": profit,
                "Payment_Mode": rng.choice(PAYMENT_MODES),
            }
        )
    return records


def write_csv(records: list[dict[str, object]]) -> None:
    with (PROJECT_DIR / "sales_data.csv").open("w", newline="", encoding="utf-8-sig") as file:
        writer = csv.DictWriter(file, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(records)


def write_database(records: list[dict[str, object]]) -> None:
    database_path = PROJECT_DIR / "Sales_Analysis.db"
    if database_path.exists():
        database_path.unlink()
    with sqlite3.connect(database_path) as connection:
        connection.execute(
            """
            CREATE TABLE sales (
                Order_ID TEXT PRIMARY KEY,
                Order_Date TEXT NOT NULL,
                Customer_ID TEXT NOT NULL,
                Customer_Name TEXT NOT NULL,
                Product TEXT NOT NULL,
                Category TEXT NOT NULL,
                Region TEXT NOT NULL,
                City TEXT NOT NULL,
                Quantity INTEGER NOT NULL CHECK (Quantity > 0),
                Unit_Price REAL NOT NULL CHECK (Unit_Price >= 0),
                Sales REAL NOT NULL CHECK (Sales >= 0),
                Cost REAL NOT NULL CHECK (Cost >= 0),
                Profit REAL NOT NULL,
                Payment_Mode TEXT NOT NULL
            )
            """
        )
        connection.executemany(
            """
            INSERT INTO sales VALUES (
                :Order_ID, :Order_Date, :Customer_ID, :Customer_Name, :Product,
                :Category, :Region, :City, :Quantity, :Unit_Price, :Sales,
                :Cost, :Profit, :Payment_Mode
            )
            """,
            records,
        )
        connection.execute("CREATE INDEX idx_sales_order_date ON sales(Order_Date)")
        connection.execute("CREATE INDEX idx_sales_customer_id ON sales(Customer_ID)")


def percentile(sorted_values: list[float], fraction: float) -> float:
    position = (len(sorted_values) - 1) * fraction
    lower = int(position)
    upper = min(lower + 1, len(sorted_values) - 1)
    weight = position - lower
    return sorted_values[lower] * (1 - weight) + sorted_values[upper] * weight


def write_workbook(records: list[dict[str, object]]) -> None:
    path = PROJECT_DIR / "sales_analysis.xlsx"
    workbook = xlsxwriter.Workbook(path)
    workbook.set_properties(
        {
            "title": "Sales Data Analysis",
            "subject": "Sales, profit, product, region and monthly analysis",
            "author": "Sales Analysis Project",
        }
    )
    header = workbook.add_format(
        {"bold": True, "font_color": "#FFFFFF", "bg_color": "#17365D", "border": 0}
    )
    money = workbook.add_format({"num_format": "$#,##0.00"})
    integer = workbook.add_format({"num_format": "#,##0"})
    percent = workbook.add_format({"num_format": "0.0%"})
    title = workbook.add_format({"bold": True, "font_size": 16, "font_color": "#17365D"})
    label = workbook.add_format({"bold": True, "bg_color": "#D9EAF7"})

    data_sheet = workbook.add_worksheet("Sales Data")
    data_sheet.freeze_panes(1, 0)
    data_sheet.autofilter(0, 0, len(records), len(FIELDS) - 1)
    data_sheet.set_column("A:A", 14)
    data_sheet.set_column("B:B", 13)
    data_sheet.set_column("C:C", 14)
    data_sheet.set_column("D:D", 22)
    data_sheet.set_column("E:H", 20)
    data_sheet.set_column("I:I", 10, integer)
    data_sheet.set_column("J:M", 14, money)
    data_sheet.set_column("N:N", 20)
    date_format = workbook.add_format({"num_format": "yyyy-mm-dd"})
    for column, field in enumerate(FIELDS):
        data_sheet.write(0, column, field, header)
    for row_index, record in enumerate(records, start=1):
        for column, field in enumerate(FIELDS):
            value = record[field]
            if field == "Order_Date":
                data_sheet.write_datetime(
                    row_index,
                    column,
                    date.fromisoformat(str(value)),
                    date_format,
                )
            elif field in {"Unit_Price", "Sales", "Cost", "Profit"}:
                data_sheet.write_number(row_index, column, float(value), money)
            elif field == "Quantity":
                data_sheet.write_number(row_index, column, int(value), integer)
            else:
                data_sheet.write(row_index, column, value)

    total_sales = sum(float(record["Sales"]) for record in records)
    total_profit = sum(float(record["Profit"]) for record in records)
    total_quantity = sum(int(record["Quantity"]) for record in records)
    customer_revenue: defaultdict[str, float] = defaultdict(float)
    product_revenue: defaultdict[str, float] = defaultdict(float)
    category_revenue: defaultdict[str, float] = defaultdict(float)
    region_sales: defaultdict[str, float] = defaultdict(float)
    region_profit: defaultdict[str, float] = defaultdict(float)
    monthly_sales: defaultdict[str, float] = defaultdict(float)
    for record in records:
        customer_revenue[str(record["Customer_Name"])] += float(record["Sales"])
        product_revenue[str(record["Product"])] += float(record["Sales"])
        category_revenue[str(record["Category"])] += float(record["Sales"])
        region_sales[str(record["Region"])] += float(record["Sales"])
        region_profit[str(record["Region"])] += float(record["Profit"])
        month = str(record["Order_Date"])[:7]
        monthly_sales[month] += float(record["Sales"])

    summary = workbook.add_worksheet("KPI Summary")
    summary.set_column("A:A", 28)
    summary.set_column("B:B", 22)
    summary.write("A1", "Sales Performance Overview", title)
    kpis = [
        ("Total Revenue", total_sales, money),
        ("Total Profit", total_profit, money),
        ("Profit Margin", total_profit / total_sales, percent),
        ("Orders", len(records), integer),
        ("Average Order Value", total_sales / len(records), money),
        ("Quantity Sold", total_quantity, integer),
    ]
    for row, (name, value, fmt) in enumerate(kpis, start=2):
        summary.write(row, 0, name, label)
        summary.write_number(row, 1, value, fmt)
    summary.write("A10", "Sales data quality checks", title)
    checks = [
        ("Rows", len(records)),
        ("Duplicate Order_ID values", len(records) - len({r["Order_ID"] for r in records})),
        ("Missing values", sum(1 for r in records for value in r.values() if value is None)),
        ("Cost/profit identity mismatches", sum(
            1 for r in records
            if round(float(r["Sales"]) - float(r["Cost"]), 2) != float(r["Profit"])
        )),
    ]
    for row, (name, value) in enumerate(checks, start=11):
        summary.write(row, 0, name, label)
        summary.write_number(row, 1, value, integer)
    summary.write("A17", "Excel PivotTable practice", title)
    summary.write(
        "A18",
        "Select the Sales Data table, then Insert > PivotTable. Try Rows=Region, "
        "Values=Sum of Sales; repeat with Product, Category, or Order_Date grouped by Month.",
    )
    summary.set_column("A:A", 34)
    summary.set_column("B:B", 24)

    monthly = workbook.add_worksheet("Monthly Sales")
    monthly.write_row(0, 0, ["Month", "Sales", "Profit"], header)
    month_profit: defaultdict[str, float] = defaultdict(float)
    for record in records:
        month_profit[str(record["Order_Date"])[:7]] += float(record["Profit"])
    months = sorted(monthly_sales)
    for row, month in enumerate(months, start=1):
        monthly.write(row, 0, month)
        monthly.write_number(row, 1, monthly_sales[month], money)
        monthly.write_number(row, 2, month_profit[month], money)
    monthly.set_column("A:A", 14)
    monthly.set_column("B:C", 18, money)
    chart = workbook.add_chart({"type": "line"})
    chart.add_series(
        {
            "name": "Revenue",
            "categories": ["Monthly Sales", 1, 0, len(months), 0],
            "values": ["Monthly Sales", 1, 1, len(months), 1],
            "line": {"color": "#4472C4", "width": 2.25},
        }
    )
    chart.set_title({"name": "Monthly Revenue"})
    chart.set_x_axis({"name": "Month"})
    chart.set_y_axis({"name": "Sales ($)", "num_format": "$#,##0"})
    chart.set_legend({"none": True})
    summary.insert_chart("D2", chart, {"x_scale": 1.7, "y_scale": 1.3})

    product_sheet = workbook.add_worksheet("Product Summary")
    product_sheet.write_row(0, 0, ["Product", "Revenue"], header)
    products = sorted(product_revenue.items(), key=lambda item: item[1], reverse=True)
    for row, (product, revenue) in enumerate(products, start=1):
        product_sheet.write(row, 0, product)
        product_sheet.write_number(row, 1, revenue, money)
    product_sheet.set_column("A:A", 22)
    product_sheet.set_column("B:B", 18, money)

    category_sheet = workbook.add_worksheet("Category Summary")
    category_sheet.write_row(0, 0, ["Category", "Revenue"], header)
    categories = sorted(category_revenue.items(), key=lambda item: item[1], reverse=True)
    for row, (category, revenue) in enumerate(categories, start=1):
        category_sheet.write(row, 0, category)
        category_sheet.write_number(row, 1, revenue, money)
    category_sheet.set_column("A:A", 22)
    category_sheet.set_column("B:B", 18, money)
    category_chart = workbook.add_chart({"type": "column"})
    category_chart.add_series(
        {
            "name": "Revenue",
            "categories": ["Category Summary", 1, 0, len(categories), 0],
            "values": ["Category Summary", 1, 1, len(categories), 1],
            "fill": {"color": "#70AD47"},
        }
    )
    category_chart.set_title({"name": "Revenue by Category"})
    category_chart.set_y_axis({"name": "Sales ($)", "num_format": "$#,##0"})
    category_chart.set_legend({"none": True})
    summary.insert_chart("D20", category_chart, {"x_scale": 1.45, "y_scale": 1.25})

    region_sheet = workbook.add_worksheet("Region Summary")
    region_sheet.write_row(0, 0, ["Region", "Revenue", "Profit"], header)
    regions = sorted(region_sales.items(), key=lambda item: item[1], reverse=True)
    for row, (region, revenue) in enumerate(regions, start=1):
        region_sheet.write(row, 0, region)
        region_sheet.write_number(row, 1, revenue, money)
        region_sheet.write_number(row, 2, region_profit[region], money)
    region_sheet.set_column("A:A", 18)
    region_sheet.set_column("B:C", 18, money)
    region_chart = workbook.add_chart({"type": "bar"})
    region_chart.add_series(
        {
            "name": "Revenue",
            "categories": ["Region Summary", 1, 0, len(regions), 0],
            "values": ["Region Summary", 1, 1, len(regions), 1],
            "fill": {"color": "#ED7D31"},
        }
    )
    region_chart.set_title({"name": "Revenue by Region"})
    region_chart.set_x_axis({"name": "Sales ($)", "num_format": "$#,##0"})
    region_chart.set_legend({"none": True})
    summary.insert_chart("J2", region_chart, {"x_scale": 1.4, "y_scale": 1.25})

    sorted_sales = sorted(float(record["Sales"]) for record in records)
    q1 = percentile(sorted_sales, 0.25)
    q3 = percentile(sorted_sales, 0.75)
    iqr = q3 - q1
    lower_bound = q1 - 1.5 * iqr
    upper_bound = q3 + 1.5 * iqr
    outliers = [r for r in records if float(r["Sales"]) < lower_bound or float(r["Sales"]) > upper_bound]
    outlier_sheet = workbook.add_worksheet("Outlier Check")
    outlier_sheet.write("A1", "Sales outlier check (1.5 x IQR rule)", title)
    outlier_sheet.write_row("A3", ["Q1", "Q3", "IQR", "Lower bound", "Upper bound", "Outlier count"], header)
    outlier_sheet.write_row(
        "A4",
        [q1, q3, iqr, lower_bound, upper_bound, len(outliers)],
    )
    for column in range(5):
        outlier_sheet.write(3, column, [q1, q3, iqr, lower_bound, upper_bound][column], money)
    outlier_sheet.write(3, 5, len(outliers), integer)
    outlier_sheet.write_row(6, 0, FIELDS, header)
    for row, record in enumerate(outliers, start=7):
        for column, field in enumerate(FIELDS):
            value = record[field]
            if field in {"Unit_Price", "Sales", "Cost", "Profit"}:
                outlier_sheet.write_number(row, column, float(value), money)
            else:
                outlier_sheet.write(row, column, value)
    outlier_sheet.freeze_panes(7, 0)
    outlier_sheet.set_column("A:N", 16)
    outlier_sheet.set_column("J:M", 14, money)
    workbook.close()


def main() -> None:
    records = build_records()
    write_csv(records)
    write_database(records)
    write_workbook(records)
    print(f"Generated {len(records):,} records in {PROJECT_DIR}")


if __name__ == "__main__":
    main()
