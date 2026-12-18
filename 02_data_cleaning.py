"""
02_data_cleaning.py
Cleans the raw NovaMart files, documents every fix in a log, engineers features,
and writes analysis-ready CSVs + a SQLite database used by the SQL scripts.
Run:  python python/02_data_cleaning.py
"""
import sqlite3
import numpy as np
import pandas as pd
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW, CLEAN = ROOT / "data" / "raw", ROOT / "data" / "clean"
CLEAN.mkdir(parents=True, exist_ok=True)
log = []

def note(step, table, n):
    log.append({"table": table, "issue_fixed": step, "rows_affected": int(n)})
    print(f"[{table}] {step}: {n}")

# ------------------------------------------------------------------ customers
c = pd.read_csv(RAW / "customers_raw.csv", parse_dates=["signup_date"])
n = c.duplicated("customer_id").sum();           c = c.drop_duplicates("customer_id"); note("Removed duplicate customer rows", "customers", n)
n = (c.city != c.city.str.strip().str.title()).sum(); c["city"] = c.city.str.strip().str.title(); note("Standardised city text (trim / case)", "customers", n)
gmap = {"M": "Male", "male": "Male", "F": "Female", "female": "Female"}
n = c.gender.isin(gmap).sum();                   c["gender"] = c.gender.replace(gmap); note("Standardised gender labels", "customers", n)
n = c.age.isna().sum();                          c["age"] = c.age.fillna(c.groupby("segment")["age"].transform("median")).round().astype(int); note("Imputed missing age with segment median", "customers", n)
n = c.email.isna().sum();                        c["email"] = c.email.fillna("unknown"); note("Missing email set to 'unknown'", "customers", n)
c["age_group"] = pd.cut(c.age, [17, 24, 34, 44, 54, 100], labels=["18-24", "25-34", "35-44", "45-54", "55+"]).astype(str)

# ------------------------------------------------------------------ products
p = pd.read_csv(RAW / "products_raw.csv")
p["unit_margin"] = (p.unit_price - p.cost_price).round(2)
p["margin_pct"] = (p.unit_margin / p.unit_price).round(4)

# ------------------------------------------------------------------ orders
o = pd.read_csv(RAW / "orders_raw.csv", parse_dates=["order_date", "ship_date"])
n = o.duplicated("order_id").sum();              o = o.drop_duplicates("order_id"); note("Removed duplicate orders", "orders", n)
n = o.payment_method.isna().sum();               o["payment_method"] = o.payment_method.fillna("Unknown"); note("Missing payment method -> 'Unknown'", "orders", n)
bad = o.ship_date < o.order_date
n = bad.sum();                                   o.loc[bad, "ship_date"] = o.loc[bad, "order_date"] + pd.to_timedelta(o.loc[bad, "ship_mode"].map({"Standard": 5, "Express": 2, "Same Day": 0}), unit="D")
note("Fixed ship_date earlier than order_date (re-derived from ship mode)", "orders", n)
o["delivery_days"] = (o.ship_date - o.order_date).dt.days
o["order_year"] = o.order_date.dt.year
o["order_month"] = o.order_date.dt.month
o["year_month"] = o.order_date.dt.strftime("%Y-%m")
o["quarter"] = "Q" + o.order_date.dt.quarter.astype(str)
o["day_of_week"] = o.order_date.dt.day_name()

# ------------------------------------------------------------------ order items
i = pd.read_csv(RAW / "order_items_raw.csv")
bad = i.quantity <= 0
n = bad.sum();                                   i = i[~bad]; note("Dropped line items with invalid quantity (<=0)", "order_items", n)
i = i[i.order_id.isin(o.order_id) & i.product_id.isin(p.product_id)]
i = i.merge(p[["product_id", "unit_price", "cost_price"]], on="product_id")
i["gross_sales"] = (i.unit_price * i.quantity).round(2)
i["discount_amount"] = (i.gross_sales * i.discount).round(2)
i["net_sales"] = (i.gross_sales - i.discount_amount).round(2)
i["cogs"] = (i.cost_price * i.quantity).round(2)
i["profit"] = (i.net_sales - i.cogs).round(2)
i = i.drop(columns=["unit_price", "cost_price"])

# ------------------------------------------------------------------ export
c.to_csv(CLEAN / "customers.csv", index=False)
p.to_csv(CLEAN / "products.csv", index=False)
o.to_csv(CLEAN / "orders.csv", index=False, date_format="%Y-%m-%d")
i.to_csv(CLEAN / "order_items.csv", index=False)
pd.DataFrame(log).to_csv(CLEAN / "cleaning_log.csv", index=False)

# one flat table - convenient for Excel / Power BI / quick pandas work
flat = (i.merge(o, on="order_id").merge(c.drop(columns=["email"]), on="customer_id").merge(p[["product_id", "product_name", "category", "sub_category"]], on="product_id"))
flat.to_csv(CLEAN / "sales_flat.csv", index=False, date_format="%Y-%m-%d")

# SQLite database
db = ROOT / "sql" / "novamart.db"
db.unlink(missing_ok=True)
con = sqlite3.connect(db)
for name, df in dict(customers=c, products=p, orders=o, order_items=i).items():
    df2 = df.copy()
    for col in df2.select_dtypes("datetime64").columns:
        df2[col] = df2[col].dt.strftime("%Y-%m-%d")
    df2.to_sql(name, con, index=False, if_exists="replace")
con.close()
print("clean rows:", dict(customers=len(c), products=len(p), orders=len(o), order_items=len(i), flat=len(flat)))
