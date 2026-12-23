"""IKEA Gifting Customer Analytics: clean -> RFM -> export for Power BI."""
import os
import sys
import zipfile
from pathlib import Path

import pandas as pd
import xlsxwriter

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
OUT = ROOT / "output"
RAW_ZIP = DATA / "Online_Retail_Raw_Data.zip"
SNAPSHOT = pd.Timestamp("2011-12-10")   # "today" for the Recency calculation
CHURN_DAYS = 90


def load_page(z, name):
    with z.open(name) as f:
        df = pd.read_csv(f, encoding="latin1", dtype=str, keep_default_na=False)
    df = df.rename(columns={"Customer ID": "Customer_ID"})
    df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"], format="%d-%m-%Y %H:%M")
    df["Quantity"] = df["Quantity"].astype(int)
    df["Price"] = df["Price"].astype(float).round(3)
    df["Customer_ID"] = pd.to_numeric(df["Customer_ID"], errors="coerce").astype("Int64")
    return df


def clean_data():
    """Same logic as sql/ikea_cleaning.sql."""
    with zipfile.ZipFile(RAW_ZIP) as z:
        page1 = load_page(z, "online_retail_II page 1.csv")   # Dec 2010 - Dec 2011
        page2 = load_page(z, "online_retail_II page 2.csv")   # Dec 2009 - Dec 2010
    # The two files overlap by 9 days, so keep those days once
    page2 = page2[page2["InvoiceDate"] < page1["InvoiceDate"].min()]
    df = pd.concat([page2, page1], ignore_index=True)
    combined = len(df)
    # Remove exact duplicates (case-insensitive, like MySQL)
    key = df.copy()
    for col in ["Invoice", "StockCode", "Description", "Country"]:
        key[col] = key[col].str.upper()
    df = df[~key.duplicated()].reset_index(drop=True)
    print(f"    Combined rows: {combined:,} | Duplicates removed: {combined - len(df):,} "
          f"| Clean rows: {len(df):,}")
    return df


def segment_customer(r, f, m):
    if r >= 4 and f >= 4 and m >= 4:
        return "Champions"
    if r >= 3 and f >= 3:
        return "Loyal"
    if r <= 2 and f >= 3:
        return "At Risk"
    if r >= 4 and f <= 2:
        return "New"
    if r == 3 and f <= 2:
        return "Needs Attention"
    return "Lost"


def rfm_analysis(df):
    sales = df[df["Customer_ID"].notna() & (df["Quantity"] > 0)].copy()
    sales["InvoiceMonth"] = sales["InvoiceDate"].dt.to_period("M").dt.to_timestamp()
    sales["Revenue"] = sales["Quantity"] * sales["Price"]

    rfm = sales.groupby("Customer_ID").agg(
        LAST=("InvoiceDate", "max"),
        FREQUENCY=("Invoice", "nunique"),
        MONETARY=("Revenue", "sum"),
    ).reset_index()
    rfm["RECENCY"] = (SNAPSHOT - rfm["LAST"]).dt.days

    rfm["R_Score"] = pd.qcut(rfm["RECENCY"], 5, labels=[5, 4, 3, 2, 1]).astype(int)
    rfm["F_Score"] = pd.qcut(rfm["FREQUENCY"].rank(method="first"), 5,
                             labels=[1, 2, 3, 4, 5]).astype(int)
    rfm["M_Score"] = pd.qcut(rfm["MONETARY"], 5, labels=[1, 2, 3, 4, 5]).astype(int)
    rfm["Segment"] = [segment_customer(r, f, m) for r, f, m in
                      zip(rfm["R_Score"], rfm["F_Score"], rfm["M_Score"])]
    rfm["IsChurned"] = rfm["RECENCY"] > CHURN_DAYS
    rfm = rfm.drop(columns="LAST")

    cols = ["Customer_ID", "RECENCY", "FREQUENCY", "MONETARY",
            "R_Score", "F_Score", "M_Score", "Segment", "IsChurned"]
    final = sales.merge(rfm[cols], on="Customer_ID", how="left")
    final["Invoice"] = final["Invoice"].astype(int)
    return final, rfm[cols]


def write_excel(df, path):
    """Writes sheet 'Sheet1', which is what the Power BI file reads."""
    book = xlsxwriter.Workbook(str(path), {
        "constant_memory": True,
        "strings_to_urls": False,
        "strings_to_formulas": False,
        "default_date_format": "yyyy-mm-dd hh:mm",
    })
    sheet = book.add_worksheet("Sheet1")
    sheet.write_row(0, 0, df.columns.tolist())
    columns = [df[c].tolist() for c in df.columns]
    for i, row in enumerate(zip(*columns), start=1):
        sheet.write_row(i, 0, row)
        if i % 100_000 == 0:
            print(f"    {i:,} rows written")
    book.close()


def main():
    if not RAW_ZIP.exists():
        sys.exit(f"Missing file: {RAW_ZIP}")
    OUT.mkdir(exist_ok=True)

    print("[1/4] Loading and cleaning raw data...")
    clean = clean_data()

    print("[2/4] RFM scoring and segmentation...")
    final, rfm = rfm_analysis(clean)

    print("[3/4] Saving summary files...")
    rfm.to_csv(OUT / "customer_rfm.csv", index=False)
    summary = rfm.groupby("Segment").agg(
        Customers=("Customer_ID", "count"), Revenue=("MONETARY", "sum"),
        Avg_R=("R_Score", "mean"), Avg_F=("F_Score", "mean"), Avg_M=("M_Score", "mean"),
    ).sort_values("Revenue", ascending=False).round(2)
    summary.to_csv(OUT / "segment_summary.csv")
    print(summary.to_string())
    total = final["Revenue"].sum()
    print(f"\n    Customers: {len(rfm):,} | Revenue: {total:,.0f} "
          f"| Churned: {rfm['IsChurned'].mean():.2%} | Avg value: {total / len(rfm):,.0f}\n")

    print(f"[4/4] Writing Excel ({len(final):,} rows, takes a few minutes)...")
    target = OUT / "EcommerceDashboardData.xlsx"
    try:
        write_excel(final, target)
    except (PermissionError, xlsxwriter.exceptions.FileCreateError):
        sys.exit("Close EcommerceDashboardData.xlsx in Excel / Power BI, then run again.")
    print(f"\nDONE. Power BI data file: {target}")

    pbix = ROOT / "powerbi" / "Ikea_Dashboard.pbix"
    if os.name == "nt" and pbix.exists():
        try:
            os.startfile(pbix)
        except OSError:
            print("Install Power BI Desktop, then double-click powerbi\\Ikea_Dashboard.pbix")


if __name__ == "__main__":
    main()
