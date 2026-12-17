"""Download UCI Online Retail II (CC BY 4.0) and convert it to Parquet.

Usage: python scripts/get_data.py [--xlsx PATH] [--out data/uci_online_retail_ii.parquet]
No login needed. Source: https://archive.ics.uci.edu/dataset/502/online+retail+ii
"""
from __future__ import annotations

import argparse
import io
import urllib.request
import zipfile
from pathlib import Path

import pandas as pd

URL = "https://archive.ics.uci.edu/static/public/502/online+retail+ii.zip"
COLUMNS = {
    "Invoice": "invoice_no",
    "StockCode": "stock_code",
    "Description": "description",
    "Quantity": "quantity",
    "InvoiceDate": "invoice_ts",
    "Price": "unit_price_gbp",
    "Customer ID": "customer_id",
    "Country": "country",
}


def download_xlsx(dest: Path) -> Path:
    dest.parent.mkdir(parents=True, exist_ok=True)
    with urllib.request.urlopen(URL, timeout=120) as r:  # noqa: S310 (fixed https URL)
        blob = r.read()
    with zipfile.ZipFile(io.BytesIO(blob)) as z:
        name = next(n for n in z.namelist() if n.lower().endswith(".xlsx"))
        dest.write_bytes(z.read(name))
    return dest


def convert(df_sheets: list[pd.DataFrame]) -> pd.DataFrame:
    df = pd.concat(df_sheets, ignore_index=True).rename(columns=COLUMNS)
    df = df[list(COLUMNS.values())].copy()
    df["invoice_no"] = df["invoice_no"].astype(str)
    df["stock_code"] = df["stock_code"].astype(str)
    df["description"] = df["description"].astype("string")
    df["quantity"] = df["quantity"].astype("int32")
    df["invoice_ts"] = pd.to_datetime(df["invoice_ts"])
    df["unit_price_gbp"] = df["unit_price_gbp"].astype("float64")
    df["customer_id"] = df["customer_id"].astype("Int64")
    df["country"] = df["country"].astype("string")
    # the two sheets overlap on one day; keep exact duplicate rows (they are real
    # repeat lines) but drop the sheet-overlap duplicates only via the staging model
    return df


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--xlsx", type=Path, default=None, help="use an already-downloaded xlsx")
    ap.add_argument("--out", type=Path, default=Path("data/uci_online_retail_ii.parquet"))
    a = ap.parse_args()
    xlsx = a.xlsx or download_xlsx(Path("data/raw_download/online_retail_II.xlsx"))
    sheets = pd.read_excel(xlsx, sheet_name=None, engine="calamine")
    df = convert(list(sheets.values()))
    a.out.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(a.out, compression="zstd", index=False)
    print(f"{len(df):,} rows -> {a.out} ({a.out.stat().st_size/1e6:.1f} MB)")


if __name__ == "__main__":
    main()
