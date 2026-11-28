-- Sales Data Analysis - SQLite
-- The generator populates this table; this DDL also supports a fresh SQLite database.
-- Money columns are stored as REAL for this learning dataset. Round values for display.
CREATE TABLE IF NOT EXISTS sales (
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
);

-- 1. Display all sales records
SELECT *
FROM sales
ORDER BY Order_Date, Order_ID;

-- 2. Calculate total revenue
SELECT ROUND(SUM(Sales), 2) AS total_revenue
FROM sales;

-- 3. Calculate total profit
SELECT ROUND(SUM(Profit), 2) AS total_profit
FROM sales;

-- 4. Find the top 5 selling products (by quantity)
SELECT Product, SUM(Quantity) AS units_sold, ROUND(SUM(Sales), 2) AS revenue
FROM sales
GROUP BY Product
ORDER BY units_sold DESC, revenue DESC
LIMIT 5;

-- 5. Find the highest revenue-generating region
SELECT Region, ROUND(SUM(Sales), 2) AS revenue
FROM sales
GROUP BY Region
ORDER BY revenue DESC
LIMIT 1;

-- 6. Calculate monthly sales
SELECT strftime('%Y-%m', Order_Date) AS sales_month,
       ROUND(SUM(Sales), 2) AS monthly_revenue,
       ROUND(SUM(Profit), 2) AS monthly_profit
FROM sales
GROUP BY sales_month
ORDER BY sales_month;

-- 7. Find category-wise sales
SELECT Category, SUM(Quantity) AS units_sold, ROUND(SUM(Sales), 2) AS revenue
FROM sales
GROUP BY Category
ORDER BY revenue DESC;

-- 8. Calculate average order value (one row represents one order)
SELECT ROUND(SUM(Sales) * 1.0 / COUNT(DISTINCT Order_ID), 2) AS average_order_value
FROM sales;

-- 9. Find the best-performing month by revenue
SELECT strftime('%Y-%m', Order_Date) AS sales_month,
       ROUND(SUM(Sales), 2) AS monthly_revenue
FROM sales
GROUP BY sales_month
ORDER BY monthly_revenue DESC
LIMIT 1;

-- 10. Find the top 10 customers by revenue
SELECT Customer_ID, Customer_Name,
       COUNT(DISTINCT Order_ID) AS order_count,
       ROUND(SUM(Sales), 2) AS revenue
FROM sales
GROUP BY Customer_ID, Customer_Name
ORDER BY revenue DESC
LIMIT 10;

-- 11. Calculate total quantity sold
SELECT SUM(Quantity) AS total_quantity_sold
FROM sales;

-- 12. Compare profit across different regions
SELECT Region, ROUND(SUM(Profit), 2) AS total_profit,
       ROUND(SUM(Sales), 2) AS revenue,
       ROUND(SUM(Profit) * 100.0 / NULLIF(SUM(Sales), 0), 2) AS profit_margin_percent
FROM sales
GROUP BY Region
ORDER BY total_profit DESC;
