"""Task 3 - Predictive Analytics Using Historical Data
Usage: python forecast.py [sales.csv]   (columns: Date, Sales)
Pipeline: clean -> feature engineering -> Linear Regression vs Random Forest -> evaluate -> 12-month forecast"""
import sys, numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

def make_data(seed=7):
    rng = np.random.default_rng(seed)
    d = pd.date_range("2019-01-01", "2025-12-01", freq="MS")
    t = np.arange(len(d))
    s = 50000 + 600*t + 9000*np.sin(2*np.pi*(d.month-3)/12) + 6000*(d.month == 11) + rng.normal(0, 2500, len(d))
    df = pd.DataFrame({"Date": d, "Sales": s.round(2)})
    df.loc[rng.choice(len(df), 4, replace=False), "Sales"] = np.nan   # missing values
    df.loc[10, "Sales"] *= 6                                           # outlier
    return df

df = pd.read_csv(sys.argv[1], parse_dates=["Date"]) if len(sys.argv) > 1 else make_data()

# ---- 1. Cleaning ----
df = df.drop_duplicates("Date").sort_values("Date").set_index("Date").asfreq("MS")
q1, q3 = df.Sales.quantile([.25, .75]); iqr = q3 - q1
outliers = (df.Sales < q1 - 3*iqr) | (df.Sales > q3 + 3*iqr)
print(f"Outliers removed: {int(outliers.sum())} | Missing filled: {int(df.Sales.isna().sum() + outliers.sum())}")
df.loc[outliers, "Sales"] = np.nan
df["Sales"] = df.Sales.interpolate()

# ---- 2. Features ----
def feats(d):
    f = pd.DataFrame(index=d.index)
    f["t"] = np.arange(len(d)) if "t" not in d else d["t"]
    f["month_sin"] = np.sin(2*np.pi*d.index.month/12); f["month_cos"] = np.cos(2*np.pi*d.index.month/12)
    f["is_nov"] = (d.index.month == 11).astype(int)
    return f
X = feats(df); y = df.Sales
split = len(df) - 12
Xtr, Xte, ytr, yte = X.iloc[:split], X.iloc[split:], y.iloc[:split], y.iloc[split:]

# ---- 3. Models + evaluation ----
models = {"Linear Regression": LinearRegression(),
          "Random Forest": RandomForestRegressor(300, random_state=42)}
res, preds = [], {}
for n, m in models.items():
    m.fit(Xtr, ytr); p = m.predict(Xte); preds[n] = p
    res.append([n, mean_absolute_error(yte, p), np.sqrt(mean_squared_error(yte, p)),
                np.mean(np.abs((yte-p)/yte))*100, r2_score(yte, p)])
res = pd.DataFrame(res, columns=["Model", "MAE", "RMSE", "MAPE %", "R2"]).round(3)
print(res.to_string(index=False)); res.to_csv("model_accuracy.csv", index=False)
best = res.sort_values("RMSE").Model.iloc[0]; print("Best model:", best)

# ---- 4. Test-set plot ----
plt.figure(figsize=(10, 4.5))
plt.plot(y.index, y, label="Actual", c="black")
for n, p in preds.items(): plt.plot(Xte.index, p, "--", label=n)
plt.axvline(Xte.index[0], c="grey", ls=":"); plt.title("Actual vs Predicted (last 12 months held out)")
plt.legend(); plt.tight_layout(); plt.savefig("1_actual_vs_predicted.png", dpi=130); plt.close()

# ---- 5. Final fit on all data, forecast next 12 months ----
final = models[best].fit(X, y)
fidx = pd.date_range(df.index[-1] + pd.offsets.MonthBegin(), periods=12, freq="MS")
fut = pd.DataFrame(index=fidx); fut["t"] = np.arange(len(df), len(df)+12)
fut["month_sin"] = np.sin(2*np.pi*fidx.month/12); fut["month_cos"] = np.cos(2*np.pi*fidx.month/12)
fut["is_nov"] = (fidx.month == 11).astype(int)
fc = pd.Series(final.predict(fut[X.columns]), index=fidx, name="Forecast").round(2)
fc.to_csv("forecast_next_12_months.csv")
plt.figure(figsize=(10, 4.5)); plt.plot(y, label="History"); plt.plot(fc, "r-o", ms=4, label="Forecast")
plt.title(f"12-Month Sales Forecast ({best})"); plt.legend(); plt.tight_layout()
plt.savefig("2_forecast.png", dpi=130); plt.close()
print(fc.head(), "...")
