"""Download UCI Online Retail and create a clean, app-ready transaction CSV."""
from pathlib import Path
from urllib.request import urlretrieve

import pandas as pd

ROOT = Path(__file__).parent
DATA = ROOT / "data"
SOURCE = DATA / "online_retail.xlsx"
OUTPUT = DATA / "online_retail_clean.csv.gz"
URL = "https://archive.ics.uci.edu/ml/machine-learning-databases/00352/Online%20Retail.xlsx"

DATA.mkdir(exist_ok=True)
if not SOURCE.exists():
    print("Downloading the UCI Online Retail workbook…")
    urlretrieve(URL, SOURCE)

print("Cleaning transaction lines…")
raw = pd.read_excel(SOURCE, engine="openpyxl")
raw.columns = [str(c).strip() for c in raw.columns]
raw["InvoiceDate"] = pd.to_datetime(raw["InvoiceDate"], errors="coerce")
raw["Quantity"] = pd.to_numeric(raw["Quantity"], errors="coerce")
raw["UnitPrice"] = pd.to_numeric(raw["UnitPrice"], errors="coerce")
raw["CustomerID"] = pd.to_numeric(raw["CustomerID"], errors="coerce")
raw = raw.dropna(subset=["InvoiceNo", "StockCode", "Description", "InvoiceDate", "CustomerID", "Country", "Quantity", "UnitPrice"])
raw = raw.loc[(raw["Quantity"] > 0) & (raw["UnitPrice"] > 0) & ~raw["InvoiceNo"].astype(str).str.startswith("C")]
raw["Description"] = raw["Description"].astype(str).str.strip().str.replace(r"\s+", " ", regex=True)
raw["Invoice"] = raw["InvoiceNo"].astype(str)
raw["CustomerID"] = raw["CustomerID"].astype("int64")
clean = raw[["Invoice", "StockCode", "Description", "Quantity", "InvoiceDate", "UnitPrice", "CustomerID", "Country"]]
clean.to_csv(OUTPUT, index=False, date_format="%Y-%m-%d %H:%M:%S", compression="gzip")
print(f"Saved {len(clean):,} rows to {OUTPUT}")

