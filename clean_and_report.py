"""Task 4 - Data Cleaning & Reporting Automation
Usage: python clean_and_report.py [raw.csv]
One command: cleans data -> logs every fix -> writes cleaned CSV, Excel report, charts."""
import sys, numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from datetime import datetime

def make_messy(n=400, seed=1):
    rng = np.random.default_rng(seed)
    cities = ["Chennai","chennai ","CHENNAI","Salem","salem","Coimbatore","Madurai","coimbatore"]
    cats = ["Electronics","electronics","Fashion","FASHION","Grocery","grocery ","Home"]
    df = pd.DataFrame({"OrderID": range(1, n+1),
        "Date": pd.to_datetime("2026-01-01") + pd.to_timedelta(rng.integers(0, 330, n), "D"),
        "City": rng.choice(cities, n), "Category": rng.choice(cats, n),
        "Quantity": rng.integers(1, 10, n).astype(float), "UnitPrice": rng.integers(100, 5000, n).astype(float)})
    fmt = rng.random(n) < .5   # mixed date formats
    df["Date"] = np.where(fmt, df.Date.dt.strftime("%Y-%m-%d"), df.Date.dt.strftime("%d/%m/%Y"))
    for c in ["Quantity", "UnitPrice", "City"]: df.loc[rng.choice(n, 20, replace=False), c] = np.nan
    return pd.concat([df, df.sample(15, random_state=2)]).sample(frac=1, random_state=3).reset_index(drop=True)

raw = pd.read_csv(sys.argv[1]) if len(sys.argv) > 1 else make_messy()
log = []; df = raw.copy()
log.append(("Rows loaded", len(df)))

# 1. duplicates
before = len(df); df = df.drop_duplicates(); log.append(("Duplicate rows removed", before - len(df)))
# 2. inconsistent text
for c in df.select_dtypes("object").columns:
    if c != "Date":
        df[c] = df[c].str.strip().str.title()
log.append(("Text columns standardised (trim + Title Case)", ", ".join(c for c in df.select_dtypes('object').columns if c != 'Date')))
# 3. dates
df["Date"] = pd.to_datetime(df["Date"], errors="coerce", dayfirst=True, format="mixed")
log.append(("Invalid dates", int(df.Date.isna().sum())))
df = df.dropna(subset=["Date"])
# 4. missing values
for c in df.select_dtypes("number").columns:
    n = int(df[c].isna().sum())
    if n: df[c] = df[c].fillna(df[c].median()); log.append((f"Missing '{c}' filled with median", n))
for c in df.select_dtypes("object").columns:
    n = int(df[c].isna().sum())
    if n: df[c] = df[c].fillna(df[c].mode()[0]); log.append((f"Missing '{c}' filled with mode", n))
df["Revenue"] = df.Quantity * df.UnitPrice
df["Month"] = df.Date.dt.to_period("M").astype(str)
log.append(("Rows after cleaning", len(df)))

# ---- Reporting ----
by_month = df.groupby("Month").Revenue.sum()
by_city = df.groupby("City").Revenue.sum().sort_values(ascending=False)
by_cat = df.groupby("Category").Revenue.sum().sort_values(ascending=False)
kpi = pd.DataFrame({"KPI": ["Total Revenue", "Orders", "Avg Order Value", "Top City", "Top Category", "Best Month"],
    "Value": [f"{df.Revenue.sum():,.0f}", len(df), f"{df.Revenue.mean():,.0f}", by_city.index[0], by_cat.index[0], by_month.idxmax()]})

fig, ax = plt.subplots(1, 3, figsize=(15, 4))
by_month.plot(ax=ax[0], marker="o", title="Monthly Revenue"); by_city.plot.bar(ax=ax[1], title="Revenue by City", rot=30)
by_cat.plot.bar(ax=ax[2], title="Revenue by Category", rot=30, color="seagreen")
plt.tight_layout(); plt.savefig("report_charts.png", dpi=130); plt.close()

df.to_csv("cleaned_data.csv", index=False)
with pd.ExcelWriter(f"report_{datetime.now():%Y%m%d}.xlsx", engine="openpyxl") as w:
    kpi.to_excel(w, sheet_name="Summary", index=False)
    pd.DataFrame(log, columns=["Cleaning Step", "Result"]).to_excel(w, sheet_name="Cleaning Log", index=False)
    by_month.reset_index().to_excel(w, sheet_name="By Month", index=False)
    by_city.reset_index().to_excel(w, sheet_name="By City", index=False)
    by_cat.reset_index().to_excel(w, sheet_name="By Category", index=False)
    df.to_excel(w, sheet_name="Cleaned Data", index=False)
    for ws in w.book.worksheets:
        for col in ws.columns: ws.column_dimensions[col[0].column_letter].width = 22
print(pd.DataFrame(log, columns=["Step", "Result"]).to_string(index=False)); print(kpi.to_string(index=False))
