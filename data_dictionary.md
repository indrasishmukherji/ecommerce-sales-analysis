# Data Dictionary (clean layer — `data/clean/`)

Synthetic data for **NovaMart**, a fictional Indian online retailer, 1 Jan 2024 – 31 Dec 2025. Currency: INR.

### customers.csv (2,000 rows)
| Column | Description |
|---|---|
| customer_id | PK, e.g. C00001 |
| customer_name, email | Synthetic; email may be `unknown` |
| gender, age, age_group | Cleaned (Male/Female); age imputed with segment median where missing |
| city, state, region | Cleaned city text; region ∈ North/South/East/West/Central |
| segment | Consumer / Corporate / Home Office |
| signup_date | Account creation date |

### products.csv (120 rows)
| Column | Description |
|---|---|
| product_id | PK |
| product_name, category, sub_category | 6 categories, 21 sub-categories |
| cost_price, unit_price | INR per unit |
| unit_margin, margin_pct | Derived |

### orders.csv (12,000 rows)
| Column | Description |
|---|---|
| order_id | PK |
| customer_id | FK → customers |
| order_date, ship_date | Dates; invalid ship dates repaired during cleaning |
| ship_mode | Standard / Express / Same Day |
| payment_method | UPI, Credit Card, Debit Card, Net Banking, Cash on Delivery, Unknown |
| order_status | Delivered / Cancelled / Returned |
| delivery_days, order_year, order_month, year_month, quarter, day_of_week | Derived |

### order_items.csv (19,815 rows)
| Column | Description |
|---|---|
| order_item_id | PK |
| order_id, product_id | FKs |
| quantity, discount | Units; discount as fraction (0.10 = 10%) |
| gross_sales | unit_price × quantity |
| discount_amount | gross_sales × discount |
| net_sales | gross_sales − discount_amount (**revenue**) |
| cogs | cost_price × quantity |
| profit | net_sales − cogs |

### sales_flat.csv
All four tables joined at line-item level (19,815 rows) — used by Excel and the notebook.

### cleaning_log.csv
Every data-quality fix applied, with rows affected.

### Metric definitions
- **Revenue** = Σ net_sales for orders with status *Delivered*.
- **Profit margin** = Σ profit / Σ net_sales.
- **AOV** = Revenue / distinct delivered orders.
- **Return rate** = Returned orders / all orders.
