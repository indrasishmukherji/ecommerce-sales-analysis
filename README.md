# 🛒 NovaMart E-commerce — End-to-End Sales \& Customer Analytics

> \*\*One dataset, four tools:\*\* SQL → Python → Excel → Power BI, answering real business questions for a (fictional) Indian online retailer.

**Tools:** `SQL (SQLite)` · `Python (pandas, matplotlib, seaborn, scipy)` · `Excel (formulas, charts, what-if)` · `Power BI (DAX, star schema)`

\---

## 1\. Business problem

NovaMart's leadership sees revenue growing but wants to know **where the profit actually comes from**, whether **discounts are worth it**, who the **best customers** are, and why **returns/cancellations** are high.

|#|Question|Where answered|
|-|-|-|
|1|How fast are we growing and how seasonal is demand?|SQL Q2–Q3 · Notebook §3 · Excel *Monthly*|
|2|Which categories/regions make money (not just revenue)?|SQL Q4–Q6 · Notebook §4,6 · Excel *Category/Region*|
|3|Do discounts help or hurt profit?|SQL Q7 · Notebook §5 · Excel *Discount* (what-if)|
|4|Who are our best customers? Do they come back?|SQL Q10–Q12 · Notebook §7–8|
|5|What drives returns and cancellations?|SQL Q8 · Notebook §9 (chi-square test)|
|6|What should we expect next quarter?|Notebook §10|

## 2\. Key findings

||Insight|Evidence|
|-|-|-|
|📈|**Revenue ₹161.0M, profit ₹32.0M (19.9% margin).** 2025 revenue **+21.5%** YoY, profit **+25.2%**.|KPI cards|
|🎄|**Oct–Nov = 27% of revenue** from 2 of 12 months.|!\[](images/01\_monthly\_revenue.png)|
|⚖️|**Electronics = 62% of revenue but only 14% margin**; Beauty (49%) \& Fashion (38%) are far more profitable per rupee.|!\[](images/03\_category\_revenue\_vs\_margin.png)|
|🏷️|**Margin collapses from 24% (no discount) to 8% (21–30% off)** — while units per line stay flat (\~1.3), so deep discounts give margin away. Capping at 15% lifts profit \~**+1.9%** (Excel what-if).|!\[](images/05\_discount\_vs\_margin.png)|
|👑|**Top 20% of customers = 63% of revenue.** RFM "Champions" are 15% of customers but 45% of revenue.|!\[](images/08\_pareto.png)|
|🔁|Only **\~20%** of a cohort buys again in a given following month.|!\[](images/09\_cohort\_retention.png)|
|💵|**Cash-on-Delivery:** 10.1% cancelled / 9.8% returned vs 3.7% / 6.6% for prepaid (χ² p < 0.001).|!\[](images/10\_cod\_returns.png)|
|🔮|Baseline forecast: **Q1 2026 ≈ ₹22.3M** (+22.7% YoY run-rate).|!\[](images/11\_forecast.png)|

## 3\. Recommendations

1. **Cap discounts at \~15%** outside festive season; stop >20% discounts on thin-margin sub-categories.
2. **Cross-sell Beauty/Fashion** into Electronics baskets to lift blended margin.
3. **Plan for the Oct–Nov peak** (inventory, logistics, ad spend) and build smaller mid-year events.
4. **Loyalty programme for Champions** + **win-back campaign for "At Risk"** customers (16% of revenue).
5. **Reduce COD friction:** prepaid incentive and OTP/phone confirmation for high-value COD orders.
6. **Post-purchase journey** within 30 days to improve repeat rate.

## 4\. Project structure

```
ecommerce-sales-analysis/
├── data/
│   ├── raw/            # messy source files (duplicates, nulls, bad dates…)
│   └── clean/          # analysis-ready tables + sales\_flat.csv + cleaning\_log.csv
├── python/
│   ├── 01\_generate\_data.py   # builds the synthetic dataset (seeded → reproducible)
│   ├── 02\_data\_cleaning.py   # cleaning, feature engineering, loads SQLite DB
│   └── 03\_build\_excel.py     # builds the Excel workbook (formulas, charts)
├── notebooks/
│   ├── ecommerce\_analysis.ipynb   # EDA, RFM, cohorts, hypothesis test, forecast
│   └── ecommerce\_analysis.html    # rendered copy (no Jupyter needed)
├── sql/
│   ├── 01\_schema.sql          # DDL: keys, constraints, indexes
│   ├── 02\_analysis\_queries.sql# 14 business queries (CTEs, window functions)
│   └── novamart.db            # SQLite database
├── excel/NovaMart\_Sales\_Analysis.xlsx   # Dashboard, Monthly, Category, Region, Discount what-if
├── dashboard/index.html   # interactive HTML dashboard (open in browser)
├── powerbi/               # DAX measures, date table, theme, layout blueprint, build guide
├── docs/data\_dictionary.md
└── images/                # charts used in this README
```

## 5\. What each part demonstrates

|Tool|Skills shown|
|-|-|
|**Data cleaning (Python)**|De-duplication, standardising text/labels, imputation, invalid-value repair, documented cleaning log (9 issue types, 754 fixes)|
|**SQL**|Joins, CTEs, window functions (`LAG`, `RANK`, `NTILE`, running totals), conditional aggregation, cohort \& RFM analysis, Pareto, market-basket self-join|
|**Python**|pandas wrangling, EDA, matplotlib/seaborn storytelling, RFM segmentation, cohort heatmap, chi-square hypothesis test, seasonal forecast|
|**Excel**|375 live `SUMIFS/COUNTIFS` formulas (no hard-coded results), input cells, dynamic text, conditional formatting, native charts, **what-if discount cap scenario**|
|**Power BI**|Star-schema model, date table, 34 DAX measures (time intelligence, what-if parameter, RFM), theme, 3-page report design|

All four tools were **cross-checked against each other** (e.g. revenue = ₹160,998,210 in SQL, pandas and Excel).

## 6\. How to run

```bash
pip install -r requirements.txt
python python/01\_generate\_data.py     # raw data
python python/02\_data\_cleaning.py     # clean data + SQLite DB
python python/03\_build\_excel.py       # Excel workbook
python python/04\_build\_dashboard.py   # HTML dashboard
jupyter notebook notebooks/ecommerce\_analysis.ipynb
sqlite3 sql/novamart.db < sql/02\_analysis\_queries.sql     # or open in DB Browser for SQLite
```

Power BI: follow [`powerbi/README\_PowerBI.md`](powerbi/README_PowerBI.md).

## 7\. Dashboards

### Interactive web dashboard

Open [`dashboard/index.html`](dashboard/index.html) in any browser (filters for year, category and region; KPIs and 6 charts recalculate live). To get a public link, enable **GitHub Pages** (Settings ▸ Pages ▸ deploy from branch ▸ `/dashboard` or root) and add the URL here. *Add a screenshot: `images/dashboard\_screenshot.png`.*

### Power BI dashboard

*(Add your screenshots here after building the report — layout blueprint below.)*

!\[Layout blueprint](powerbi/dashboard\_layout\_blueprint.png)

## 8\. Assumptions \& limitations

* Data is **synthetic** (seeded random generator with built-in seasonality, discount and COD effects) — findings illustrate the method, not a real company.
* Revenue = net sales of *Delivered* orders; returned and cancelled orders are excluded.
* The what-if discount cap assumes order volumes don't change (supported by flat units/line by discount band, but real demand may react).
* The forecast is a seasonal-naive × growth baseline, not a fitted statistical model.

## 9\. Author

**Indrasish Mukherjee** · [LinkedIn](#) https://www.linkedin.com/in/indrasish-mukherjee-689bbb18a/?lipi=urn%3Ali%3Apage%3Ad\_flagship3\_profile\_view\_base\_contact\_details%3BovtxCVTmT9G0ZQiRuppZZA%3D%3D · indrasishmukherji@gmail.com

