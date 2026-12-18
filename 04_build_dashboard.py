"""04_build_dashboard.py - embeds the cleaned delivered line items into the HTML dashboard template."""
import json, pandas as pd
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
d = pd.read_csv(ROOT / "data/clean/sales_flat.csv")
d = d[d.order_status == "Delivered"].copy()
cats = sorted(d.category.unique()); regions = ["North", "South", "East", "West", "Central"]; segs = ["Consumer", "Corporate", "Home Office"]
band = pd.cut(d.discount, [-1, 0, .10, .20, .30], labels=False)
ym = (d.order_year - 2024) * 12 + d.order_month - 1
lines = list(zip(pd.factorize(d.order_id)[0].tolist(), ym.tolist(), d.category.map(cats.index).tolist(),
                 d.region.map(regions.index).tolist(), d.segment.map(segs.index).tolist(), band.tolist(),
                 d.quantity.tolist(), d.net_sales.round(0).astype(int).tolist(), d.profit.round(0).astype(int).tolist()))
data = dict(cats=cats, regions=regions, segs=segs, bands=["0%", "1–10%", "11–20%", "21–30%"], lines=lines)
assert abs(sum(l[7] for l in lines) - d.net_sales.sum()) < 20000, "revenue mismatch"
html = (ROOT.parent / "dash_template.html").read_text() if (ROOT.parent / "dash_template.html").exists() else (ROOT / "dashboard/template.html").read_text()
(ROOT / "dashboard/template.html").write_text(html)
out = html.replace("/*DATA*/", json.dumps(data, separators=(",", ":"), ensure_ascii=False))
(ROOT / "dashboard/index.html").write_text(out)
Path("/mnt/user-data/outputs/NovaMart_Dashboard.html").write_text(out)
print(len(lines), "lines | revenue", round(d.net_sales.sum()), "| size KB", len(out) // 1024)
