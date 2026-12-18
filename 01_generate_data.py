"""
01_generate_data.py
Generates a realistic *synthetic* e-commerce dataset for NovaMart (fictional Indian online retailer).
Raw files are intentionally messy (duplicates, nulls, inconsistent text) so the cleaning step is meaningful.
Run:  python python/01_generate_data.py
"""
import numpy as np
import pandas as pd
from pathlib import Path

rng = np.random.default_rng(42)
OUT = Path(__file__).resolve().parents[1] / "data" / "raw"
OUT.mkdir(parents=True, exist_ok=True)

# ---------------------------------------------------------------- customers
N_CUST = 2000
cities = {  # city: (state, region, weight)
    "Mumbai": ("Maharashtra", "West", 12), "Pune": ("Maharashtra", "West", 6),
    "Ahmedabad": ("Gujarat", "West", 4), "Delhi": ("Delhi", "North", 12),
    "Chandigarh": ("Chandigarh", "North", 3), "Jaipur": ("Rajasthan", "North", 4),
    "Lucknow": ("Uttar Pradesh", "North", 4), "Bengaluru": ("Karnataka", "South", 12),
    "Chennai": ("Tamil Nadu", "South", 8), "Hyderabad": ("Telangana", "South", 9),
    "Kochi": ("Kerala", "South", 3), "Kolkata": ("West Bengal", "East", 8),
    "Bhubaneswar": ("Odisha", "East", 3), "Patna": ("Bihar", "East", 3),
    "Guwahati": ("Assam", "East", 2), "Bhopal": ("Madhya Pradesh", "Central", 3),
    "Indore": ("Madhya Pradesh", "Central", 4), "Nagpur": ("Maharashtra", "Central", 3),
}
city_names = list(cities)
city_p = np.array([cities[c][2] for c in city_names], float); city_p /= city_p.sum()

first = ["Aarav","Vivaan","Aditya","Arjun","Rohan","Karan","Rahul","Amit","Sanjay","Vikram","Ananya","Priya","Neha","Pooja",
         "Sneha","Kavya","Isha","Riya","Meera","Divya","Rajesh","Suresh","Manoj","Deepak","Anjali","Sunita","Nisha","Tanvi"]
last = ["Sharma","Verma","Gupta","Patel","Reddy","Nair","Iyer","Das","Banerjee","Chatterjee","Singh","Kumar","Mehta","Joshi",
        "Kulkarni","Rao","Mishra","Yadav","Shah","Bose"]

cust = pd.DataFrame({
    "customer_id": [f"C{str(i).zfill(5)}" for i in range(1, N_CUST + 1)],
    "customer_name": [f"{rng.choice(first)} {rng.choice(last)}" for _ in range(N_CUST)],
    "gender": rng.choice(["Male", "Female"], N_CUST, p=[0.52, 0.48]),
    "age": np.clip(rng.normal(33, 9, N_CUST).round(), 18, 70).astype(int),
    "city": rng.choice(city_names, N_CUST, p=city_p),
    "segment": rng.choice(["Consumer", "Corporate", "Home Office"], N_CUST, p=[0.6, 0.25, 0.15]),
})
cust["state"] = cust["city"].map(lambda c: cities[c][0])
cust["region"] = cust["city"].map(lambda c: cities[c][1])
cust["email"] = [f"{n.lower().replace(' ', '.')}{i}@mail.com" for i, n in enumerate(cust.customer_name, 1)]
cust["signup_date"] = pd.to_datetime("2022-01-01") + pd.to_timedelta(rng.integers(0, 1260, N_CUST), unit="D")

# ---------------------------------------------------------------- products
catalog = {
    "Electronics": {"Smartphones": (8000, 45000), "Headphones": (800, 15000), "Laptops": (25000, 85000), "Smartwatches": (2000, 25000)},
    "Fashion": {"Men's Wear": (600, 4000), "Women's Wear": (700, 6000), "Footwear": (900, 7000), "Accessories": (300, 3500)},
    "Home & Kitchen": {"Cookware": (500, 6000), "Furniture": (3000, 30000), "Decor": (300, 5000), "Appliances": (2000, 20000)},
    "Beauty & Personal Care": {"Skincare": (250, 3000), "Haircare": (200, 2500), "Fragrances": (500, 6000)},
    "Sports & Fitness": {"Gym Equipment": (800, 15000), "Outdoor": (600, 9000), "Yoga": (300, 3500)},
    "Books & Stationery": {"Books": (150, 1200), "Office Supplies": (100, 2000)},
}
margin = {"Electronics": 0.19, "Fashion": 0.45, "Home & Kitchen": 0.30, "Beauty & Personal Care": 0.50,
          "Sports & Fitness": 0.32, "Books & Stationery": 0.35}
rows, pid = [], 1
for cat, subs in catalog.items():
    for sub, (lo, hi) in subs.items():
        for k in range(1, 7):
            price = float(np.round(rng.uniform(lo, hi), -1))
            m = np.clip(rng.normal(margin[cat], 0.05), 0.05, 0.7)
            rows.append([f"P{str(pid).zfill(4)}", f"{sub} Model {chr(64 + k)}{pid}", cat, sub,
                         round(price * (1 - m), 2), price])
            pid += 1
prod = pd.DataFrame(rows, columns=["product_id", "product_name", "category", "sub_category", "cost_price", "unit_price"])

# ---------------------------------------------------------------- orders
N_ORD = 12000
start, end = pd.Timestamp("2024-01-01"), pd.Timestamp("2025-12-31")
days = (end - start).days + 1
# seasonality: festive Oct-Nov peak, mild Jan sale, upward trend
d_idx = np.arange(days)
dates = start + pd.to_timedelta(d_idx, unit="D")
w = 1 + 0.5 * (d_idx / days)
w *= np.where(dates.month.isin([10, 11]), 1.8, 1.0)
w *= np.where(dates.month == 1, 1.2, 1.0)
w *= np.where(dates.dayofweek >= 5, 1.15, 1.0)
w /= w.sum()
order_dates = rng.choice(dates, N_ORD, p=w)

# customer activity is skewed: some customers buy far more
act = rng.pareto(2.0, N_CUST) + 0.3
act /= act.sum()
order_dates = np.sort(order_dates)
signup_arr = cust["signup_date"].values
order_sorted_idx = np.argsort(signup_arr)                     # customers sorted by signup
sorted_signup = signup_arr[order_sorted_idx]
cust_ids = []
for od in order_dates:
    k = np.searchsorted(sorted_signup, od, side="left")      # customers who signed up before this order
    k = max(k, 50)
    pool = order_sorted_idx[:k]
    pr = act[pool] / act[pool].sum()
    cust_ids.append(cust.customer_id.values[rng.choice(pool, p=pr)])
cust_ids = np.array(cust_ids)

ship_mode = rng.choice(["Standard", "Express", "Same Day"], N_ORD, p=[0.62, 0.28, 0.10])
lead = np.where(ship_mode == "Standard", rng.integers(3, 8, N_ORD),
                np.where(ship_mode == "Express", rng.integers(1, 4, N_ORD), 0))
orders = pd.DataFrame({
    "order_id": [f"O{str(i).zfill(6)}" for i in range(1, N_ORD + 1)],
    "customer_id": cust_ids,
    "order_date": pd.to_datetime(order_dates),
    "ship_mode": ship_mode,
    "payment_method": rng.choice(["UPI", "Credit Card", "Debit Card", "Net Banking", "Cash on Delivery"], N_ORD,
                                 p=[0.38, 0.22, 0.14, 0.08, 0.18]),
})
orders["ship_date"] = orders["order_date"] + pd.to_timedelta(lead, unit="D")
orders = orders.sort_values("order_date").reset_index(drop=True)
orders["order_id"] = [f"O{str(i).zfill(6)}" for i in range(1, N_ORD + 1)]
status_p = np.array([[0.80, 0.10, 0.10] if p == "Cash on Delivery" else [0.90, 0.04, 0.06] for p in orders.payment_method])
u = rng.random(N_ORD)
orders["order_status"] = np.where(u < status_p[:, 0], "Delivered",
                           np.where(u < status_p[:, 0] + status_p[:, 1], "Cancelled", "Returned"))

# ---------------------------------------------------------------- order items
cat_w = {"Electronics": 0.22, "Fashion": 0.26, "Home & Kitchen": 0.17, "Beauty & Personal Care": 0.14,
         "Sports & Fitness": 0.09, "Books & Stationery": 0.12}
prod["_w"] = prod.category.map(cat_w) / prod.groupby("category")["product_id"].transform("count")
prod["_w"] /= prod["_w"].sum()
items = []
iid = 1
for oid, od in zip(orders.order_id, orders.order_date):
    n = rng.choice([1, 2, 3, 4], p=[0.55, 0.28, 0.12, 0.05])
    chosen = rng.choice(prod.product_id, n, replace=False, p=prod["_w"])
    for p_ in chosen:
        up = prod.loc[prod.product_id == p_, "unit_price"].iloc[0]
        qty = 1 if up > 10000 else int(rng.choice([1, 2, 3], p=[0.7, 0.22, 0.08]))
        festive = od.month in (10, 11)
        cat_ = prod.loc[prod.product_id == p_, "category"].iloc[0]
        if cat_ == "Electronics":
            disc = float(rng.choice([0, 0.05, 0.10, 0.15], p=[0.40, 0.30, 0.22, 0.08]))
        else:
            disc = float(rng.choice([0, 0.05, 0.10, 0.15, 0.20, 0.30],
                                    p=[0.15, 0.2, 0.25, 0.2, 0.12, 0.08] if festive else [0.42, 0.2, 0.17, 0.12, 0.07, 0.02]))
        items.append([f"OI{str(iid).zfill(6)}", oid, p_, qty, disc]); iid += 1
items = pd.DataFrame(items, columns=["order_item_id", "order_id", "product_id", "quantity", "discount"])

# ---------------------------------------------------------------- make raw data messy (on purpose)
cust_raw = cust.copy()
cust_raw["city"] = cust_raw["city"].map(lambda c: rng.choice([c, c.upper(), c.lower(), f" {c} "], p=[0.9, 0.04, 0.03, 0.03]))
cust_raw.loc[rng.choice(N_CUST, 90, replace=False), "age"] = np.nan
cust_raw.loc[rng.choice(N_CUST, 40, replace=False), "gender"] = rng.choice(["M", "F", "male", "female"], 40)
cust_raw.loc[rng.choice(N_CUST, 60, replace=False), "email"] = np.nan
cust_raw = pd.concat([cust_raw, cust_raw.sample(25, random_state=1)])  # duplicate customers

orders_raw = orders.copy()
orders_raw.loc[rng.choice(N_ORD, 240, replace=False), "payment_method"] = np.nan
orders_raw["order_date"] = orders_raw["order_date"].dt.strftime("%Y-%m-%d")
orders_raw["ship_date"] = orders_raw["ship_date"].dt.strftime("%Y-%m-%d")
bad = rng.choice(N_ORD, 30, replace=False)                       # ship date before order date
orders_raw.loc[bad, "ship_date"] = (pd.to_datetime(orders_raw.loc[bad, "order_date"]) - pd.Timedelta(days=2)).dt.strftime("%Y-%m-%d")
orders_raw = pd.concat([orders_raw, orders_raw.sample(60, random_state=2)])  # duplicate orders

items_raw = items.copy()
items_raw.loc[rng.choice(len(items_raw), 20, replace=False), "quantity"] = -1   # invalid qty

cust_raw.to_csv(OUT / "customers_raw.csv", index=False)
prod.drop(columns="_w").to_csv(OUT / "products_raw.csv", index=False)
orders_raw.to_csv(OUT / "orders_raw.csv", index=False)
items_raw.to_csv(OUT / "order_items_raw.csv", index=False)
print({k: len(v) for k, v in dict(customers=cust_raw, products=prod, orders=orders_raw, order_items=items_raw).items()})
