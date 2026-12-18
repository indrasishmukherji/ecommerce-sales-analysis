# Power BI Build Guide (≈ 30–45 min)

I can't ship a binary `.pbix` from code, so this folder gives you everything to assemble the report quickly.
When finished: **save as `powerbi/NovaMart_Dashboard.pbix`, export screenshots to `images/powerbi_page1.png` …, and link them in the main README.**

| File | Use |
|---|---|
| `dax_measures.dax` | 34 ready-to-paste measures (+ RFM calculated columns) |
| `date_table.dax` | Calendar table |
| `theme.json` | NovaMart colour theme (View ▸ Themes ▸ Browse for themes) |
| `dashboard_layout_blueprint.png` | Wireframe of the 3 report pages |

## 1. Load the data
1. **Get Data ▸ Text/CSV** → load from `data/clean/`: `customers.csv`, `products.csv`, `orders.csv`, `order_items.csv`.
2. In **Power Query** (Transform data):
   - Set types: dates → *Date*, `discount`, `margin_pct`, `unit_margin`, `cost_price`, `unit_price`, `*_sales`, `profit`, `cogs`, `discount_amount` → *Fixed decimal / Decimal*, `quantity`, `age`, `delivery_days` → *Whole number*.
   - `customers[age_group]` → Text. Keep column names as-is (the DAX file uses them).
   - Optional: remove `customers[email]` (PII-style column not needed for analysis).
3. Close & Apply.

## 2. Data model (star schema)
Create the calendar: **Modeling ▸ New table** → paste `date_table.dax`; *Mark as date table* (column `Date`).
Sort `Date[Month]` by `Month Number`, `Date[Day Name]` by `Weekday No`.

| From (many) | To (one) | Cardinality / direction |
|---|---|---|
| `order_items[order_id]` | `orders[order_id]` | Many-to-one, single |
| `order_items[product_id]` | `products[product_id]` | Many-to-one, single |
| `orders[customer_id]` | `customers[customer_id]` | Many-to-one, single |
| `orders[order_date]` | `Date[Date]` | Many-to-one, single |

Hide foreign-key columns from report view. Put all measures in a dedicated empty table `_Measures`.

## 3. Measures
Paste from `dax_measures.dax` (Core → Time intelligence → Product/Discount → Returns → Customers).
For the discount what-if: **Modeling ▸ New parameter ▸ Numeric range** 0 → 0.30, step 0.05, default 0.15, name `Discount Cap`.
Add the 5 RFM calculated columns to `customers` (commented block at the bottom of the file).

## 4. Report pages
Follow `dashboard_layout_blueprint.png`.

**Page 1 — Executive Overview:** 6 KPI cards (Revenue, Profit, Margin %, Orders, AOV, Active Customers; show YoY % as subtitle using conditional formatting), monthly revenue vs LY line chart, category donut, state map/bar, margin by category, payment-method bar.
**Page 2 — Product & Discount:** scatter (sub-category revenue vs margin, size = profit), margin by discount band, category→sub-category matrix with conditional colours, top-10 products, what-if slider with *Profit Uplift %* card.
**Page 3 — Customers & Returns:** Repeat Customer %, Return %, Cancel %, Avg Delivery Days, RFM segment bars, cohort-style matrix, COD vs prepaid, age-group revenue.

**Polish checklist:** consistent theme · sync slicers across pages (View ▸ Sync slicers) · page navigation buttons · tooltips pages · drill-through from category → product · bookmarks ("Festive season" / "All year") · alt-text on visuals · title and one-line insight on every page ("Electronics = 62% of revenue but only 14% margin").

## 5. ✅ Validation checkpoints (computed independently in SQL, Python and Excel)
After building, with **no filters** your cards must show:

| Measure | Expected |
|---|---|
| Revenue | ₹160,998,210 (≈ 161.0M) |
| Profit | ₹32,048,988 |
| Profit Margin % | 19.9% |
| Orders | 10,553 |
| Active Customers | 1,792 |
| Avg Order Value | ₹15,256 |
| Revenue 2025 / 2024 | ₹88,325,739 / ₹72,672,471 → YoY **+21.5%** |
| Electronics revenue | ₹100,590,563 (62.5% share, 14.1% margin) |
| Return Rate % / Cancel Rate % (all orders) | 7.2% / 4.9% |
| Profit Uplift % with 15% discount cap | +1.9% |

> Note: the DAX in this repo was written to standard patterns but not executed in Power BI Desktop in the build environment — if any number above doesn't match, check the relationships' direction and that `orders[order_status]` is text, then fix and keep the table as your QA evidence (a nice portfolio detail).

## 6. Publishing
- Power BI Service: **Publish** → *File ▸ Publish to web* generates a public link (use only for synthetic data like this).
- Otherwise: export PDF + 3 PNGs and add a short screen-recording GIF to the README.
