-- IKEA Gifting: SQL data cleaning (MySQL 8.0+)
-- Run from the project folder, after unzipping the two raw CSV files into data/raw/
--   mysql --local-infile=1 -u root -p -e "source sql/ikea_cleaning.sql"
-- If you get "local data is disabled", run once:  SET GLOBAL local_infile = 1;
-- In MySQL Workbench, replace the two file paths with full paths (use / not \).

CREATE DATABASE IF NOT EXISTS ecommerceproject;
USE ecommerceproject;

DROP TABLE IF EXISTS online_retail, online_retail_2, online_retail_all, online_retail_clean;

-- 1. IMPORT ---------------------------------------------------------------
CREATE TABLE online_retail (
  Invoice VARCHAR(20), StockCode VARCHAR(20), Description VARCHAR(255),
  Quantity INT, InvoiceDate DATETIME, Price DECIMAL(10,3),
  Customer_ID INT NULL, Country VARCHAR(50)
);
CREATE TABLE online_retail_2 LIKE online_retail;

LOAD DATA LOCAL INFILE 'data/raw/online_retail_II page 1.csv'
INTO TABLE online_retail CHARACTER SET latin1
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"' ESCAPED BY ''
LINES TERMINATED BY '\r\n' IGNORE 1 LINES
(Invoice, StockCode, Description, Quantity, @dt, Price, @cust, Country)
SET InvoiceDate = STR_TO_DATE(@dt, '%d-%m-%Y %H:%i'), Customer_ID = NULLIF(@cust, '');

LOAD DATA LOCAL INFILE 'data/raw/online_retail_II page 2.csv'
INTO TABLE online_retail_2 CHARACTER SET latin1
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"' ESCAPED BY ''
LINES TERMINATED BY '\r\n' IGNORE 1 LINES
(Invoice, StockCode, Description, Quantity, @dt, Price, @cust, Country)
SET InvoiceDate = STR_TO_DATE(@dt, '%d-%m-%Y %H:%i'), Customer_ID = NULLIF(@cust, '');

-- 2. COMBINE (the two files overlap by 9 days, keep those days once) -------
CREATE TABLE online_retail_all (
  RowID INT AUTO_INCREMENT PRIMARY KEY,
  Invoice VARCHAR(20), StockCode VARCHAR(20), Description VARCHAR(255),
  Quantity INT, InvoiceDate DATETIME, Price DECIMAL(10,3),
  Customer_ID INT NULL, Country VARCHAR(50), SourcePage VARCHAR(10)
);
SET @page1_start = (SELECT MIN(InvoiceDate) FROM online_retail);

INSERT INTO online_retail_all
  (Invoice, StockCode, Description, Quantity, InvoiceDate, Price, Customer_ID, Country, SourcePage)
SELECT Invoice, StockCode, Description, Quantity, InvoiceDate, Price, Customer_ID, Country, 'page 2'
FROM online_retail_2 WHERE InvoiceDate < @page1_start
UNION ALL
SELECT Invoice, StockCode, Description, Quantity, InvoiceDate, Price, Customer_ID, Country, 'page 1'
FROM online_retail;

-- 3. DATA QUALITY CHECKS ----------------------------------------------------
SELECT COUNT(*) AS total_rows,
       SUM(Customer_ID IS NULL) AS missing_customer_id,
       SUM(Quantity <= 0) AS negative_or_zero_qty,
       SUM(Description IS NULL OR Description = '') AS missing_description,
       SUM(InvoiceDate IS NULL) AS null_dates,
       SUM(Price IS NULL) AS null_prices
FROM online_retail_all;

-- 4. REMOVE EXACT DUPLICATES (keep the first copy) --------------------------
CREATE TABLE online_retail_clean LIKE online_retail_all;

INSERT INTO online_retail_clean
SELECT a.* FROM online_retail_all a
JOIN (
  SELECT MIN(RowID) AS RowID FROM online_retail_all
  GROUP BY Invoice, StockCode, Description, Quantity, InvoiceDate, Price, Customer_ID, Country
) k ON a.RowID = k.RowID;

-- 5. VERIFY -----------------------------------------------------------------
SELECT (SELECT COUNT(*) FROM online_retail_all)   AS raw_rows,      -- 1,044,848
       (SELECT COUNT(*) FROM online_retail_clean) AS clean_rows;    -- 1,033,036

SELECT COUNT(*) AS remaining_duplicate_groups FROM (                -- 0
  SELECT 1 FROM online_retail_clean
  GROUP BY Invoice, StockCode, Description, Quantity, InvoiceDate, Price, Customer_ID, Country
  HAVING COUNT(*) > 1
) d;
