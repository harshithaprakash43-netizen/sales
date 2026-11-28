# Sales Data Analysis Dashboard

A beginner-friendly portfolio project analyzing revenue, profit, products, customers, regions, and monthly sales. The data is synthetic and reproducible; it covers 1,500 individual orders from January 2024 through December 2025.

## Project files

- `sales_data.csv` — clean source dataset with the requested 14 columns.
- `Sales_Analysis.db` — SQLite database containing the `sales` table.
- `sales_analysis.sql` — the 12 requested analysis queries.
- `sales_analysis.xlsx` — formatted data, KPI checks, summaries, charts, and an IQR outlier check.
- `SalesDashboard.pbip` — Power BI Desktop project with an import model, DAX measures, and a one-page dashboard.
- `SalesDashboard.Report/` and `SalesDashboard.SemanticModel/` — editable report and semantic model definitions.
- `generate_project.py` — rebuilds all generated data files with a fixed seed.
- `generate_powerbi_project.py` — rebuilds the Power BI project files.

## Rebuild the data files

Python 3 and `xlsxwriter` are required. From this folder, run:

```powershell
python -m pip install XlsxWriter
python generate_project.py
python generate_powerbi_project.py
```

The CSV and SQLite database use only the Python standard library. The workbook is generated with XlsxWriter.

## Open the Power BI project

Open `SalesDashboard.pbip` in Power BI Desktop. If the dataset hasn't been loaded yet, select **Refresh** to run the CSV import query. The report includes revenue, profit, margin, order, and quantity cards; monthly revenue; revenue and profit by region; category revenue; and units sold by product. The model's CSV source points to the `sales_data.csv` beside this README, so update the path in `SalesDashboard.SemanticModel/definition/tables/Sales.tmdl` if you move the project to another computer or folder.

## Dataset and business rules

Each row represents one order. `Order_ID` is unique; customer IDs recur across orders. Dates are ISO formatted (`YYYY-MM-DD`). Sales are `Quantity × Unit_Price`, Cost is a plausible share of sales, and Profit is `Sales − Cost`. Prices, products, customers, payment methods, cities, and regions vary. The generator uses seed `2026`, so rebuilding produces the same data.

## Excel workflow

Open `sales_analysis.xlsx` in Excel. The **Sales Data** sheet has filters, frozen headers, date/number formatting, and the complete generated dataset.

1. **Check and clean:** Select the dataset and use **Data > Remove Duplicates**, selecting `Order_ID`. Filter each column for blanks. For a real source file, investigate missing values before filling or removing them; do not replace missing values with zero without a business reason. This generated data has no duplicate IDs or missing fields.
2. **Check types and calculations:** Confirm `Order_Date` is a date, `Quantity` is a whole number, and price/revenue/cost/profit are numeric currency. Validate `Sales = Quantity × Unit_Price` and `Profit = Sales − Cost`.
3. **Identify outliers:** The **Outlier Check** sheet applies the Tukey 1.5 × IQR rule to `Sales`: values below `Q1 − 1.5 × IQR` or above `Q3 + 1.5 × IQR` are flagged for investigation. An outlier is not automatically an error.
4. **Calculate KPIs:** The **KPI Summary** sheet reports total revenue, total profit, profit margin, order count, average order value, and total quantity. Formula examples for the 1,500 data rows: `=SUM(K2:K1501)`, `=SUM(M2:M1501)`, `=SUM(I2:I1501)`, `=SUM(K2:K1501)/COUNTA(A2:A1501)`, and `=SUM(M2:M1501)/SUM(K2:K1501)`.
5. **Create PivotTables:** Select the source data, choose **Insert > PivotTable**, and place it on a new worksheet. Try `Region` in Rows and `Sales` in Values (Sum); repeat with `Product`, `Category`, or `Order_Date` grouped by Months. Add `Profit` as another Values field.
6. **Create charts:** From PivotTables, choose **Insert > PivotChart**. Use a line chart for monthly sales, a bar chart for regional revenue, and a column chart for category revenue. The workbook already includes these basic charts and summary sheets.

## SQLite workflow

The database and table are created by the generator. To explore them in SQLite's command-line shell:

```text
sqlite3 Sales_Analysis.db
.read sales_analysis.sql
```

Alternatively, open `Sales_Analysis.db` with a SQLite GUI such as DB Browser for SQLite, open `sales_analysis.sql`, and execute the queries. Query 1 returns the full dataset; run individual sections when you only need one result. `sales_analysis.sql` contains the requested product, region, month, category, AOV, customer, quantity, and profit analyses.

## Power BI dashboard

1. In Power BI Desktop, choose **Get data > Text/CSV**, select `sales_data.csv`, and load it. Set `Order_Date` to **Date**, `Quantity` to **Whole number**, and the four amount columns to **Decimal number** or **Fixed decimal number** in Power Query. Select **Close & Apply**.
2. Rename the imported table to `sales` if needed. Create the following measures with **Modeling > New measure**:

   ```DAX
   Total Revenue = SUM(sales[Sales])
   Total Profit = SUM(sales[Profit])
   Profit Margin = DIVIDE([Total Profit], [Total Revenue])
   Orders = DISTINCTCOUNT(sales[Order_ID])
   Average Order Value = DIVIDE([Total Revenue], [Orders])
   Quantity Sold = SUM(sales[Quantity])
   ```

3. Create a date table and connect it to the sales table:

   ```DAX
   Date = CALENDAR(MIN(sales[Order_Date]), MAX(sales[Order_Date]))
   ```

   Add `Year = YEAR('Date'[Date])`, `Month = FORMAT('Date'[Date], "MMM")`, and `Month Number = MONTH('Date'[Date])`. Sort `Month` by `Month Number`; mark `Date` as the date table and create a one-to-many relationship from `Date[Date]` to `sales[Order_Date]`.
4. Build a single-page report:
   - KPI cards: Total Revenue, Total Profit, Profit Margin, Orders, and Average Order Value.
   - Line chart: `Date[Date]` by month on the axis and Total Revenue as values.
   - Bar chart: Region by Total Revenue; add Total Profit to tooltips.
   - Column chart: Category by Total Revenue.
   - Bar chart or table: Product by Quantity Sold, sorted descending (top 5 if desired).
   - Slicers: Date, Region, Category, and Payment_Mode.
5. Format revenue/profit as currency, margin as percentage, add descriptive titles, and verify that slicers update the cards and charts.

## Interview-ready insights

Use the workbook or SQL queries to find the best revenue month, top-selling products, leading region, top customer, and regional profit differences. In an interview, explain the difference between revenue and profit, why AOV is revenue divided by order count, how the IQR rule identifies unusual observations, and why flagged outliers should be investigated rather than deleted automatically. Avoid presenting a trend as causal without additional evidence.

## Limitations

This is synthetic practice data, not a company's actual sales. One row equals one order, so AOV is straightforward; a real order-line dataset may contain multiple rows per order and needs distinct-order logic. Costs, prices, and profit are simulated and should not be treated as financial forecasts.
