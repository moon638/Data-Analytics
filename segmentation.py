"""Task 2 - Customer Segmentation (K-Means, scikit-learn)
Usage: python segmentation.py [customers.csv]
CSV columns needed: CustomerID, Age, AnnualIncome, Recency, Frequency, Monetary, TopCategory
(If no CSV is given, a realistic sample dataset is generated.)"""
import sys, numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
from sklearn.decomposition import PCA

def make_data(n=600, seed=42):
    rng = np.random.default_rng(seed)
    seg = rng.choice(4, n, p=[.3, .25, .25, .2])
    p = {0: (24, 35, 20, 10, 1500), 1: (45, 90, 15, 25, 9000),
         2: (38, 55, 90, 3, 600), 3: (52, 70, 40, 12, 4000)}
    rows = []
    for i, s in enumerate(seg):
        age, inc, rec, fr, mon = p[s]
        rows.append([f"C{i+1:04d}", int(np.clip(rng.normal(age, 5), 18, 70)),
                     round(max(rng.normal(inc, 8), 10), 1),
                     int(max(rng.normal(rec, 8), 1)), int(max(rng.normal(fr, 3), 1)),
                     round(max(rng.normal(mon, mon * .2), 100), 2),
                     rng.choice(["Electronics", "Fashion", "Grocery", "Home", "Beauty"],
                                p=[[.1,.5,.1,.1,.2],[.4,.2,.1,.2,.1],[.1,.1,.6,.1,.1],[.2,.1,.2,.4,.1]][s])])
    return pd.DataFrame(rows, columns=["CustomerID","Age","AnnualIncome","Recency","Frequency","Monetary","TopCategory"])

df = pd.read_csv(sys.argv[1]) if len(sys.argv) > 1 else make_data()
df = df.drop_duplicates("CustomerID").dropna()
feats = ["Age", "AnnualIncome", "Recency", "Frequency", "Monetary"]
X = StandardScaler().fit_transform(df[feats])

# choose k with elbow + silhouette
ks = range(2, 9)
inertia, sil = [], []
for k in ks:
    km = KMeans(k, n_init=10, random_state=42).fit(X)
    inertia.append(km.inertia_); sil.append(silhouette_score(X, km.labels_))
best_k = list(ks)[int(np.argmax(sil))]
print("Silhouette by k:", dict(zip(ks, np.round(sil, 3))), "-> best k =", best_k)

fig, ax = plt.subplots(1, 2, figsize=(11, 4))
ax[0].plot(ks, inertia, "o-"); ax[0].set(title="Elbow Method", xlabel="k", ylabel="Inertia")
ax[1].plot(ks, sil, "o-", c="green"); ax[1].set(title="Silhouette Score", xlabel="k")
plt.tight_layout(); plt.savefig("1_elbow_silhouette.png", dpi=130); plt.close()

df["Cluster"] = KMeans(best_k, n_init=10, random_state=42).fit_predict(X)

# name segments from their profile
prof = df.groupby("Cluster")[feats].mean().round(1)
prof["Size"] = df.Cluster.value_counts().sort_index()
prof["TopCategory"] = df.groupby("Cluster").TopCategory.agg(lambda s: s.mode()[0])
def label(r):
    if r.Monetary >= prof.Monetary.quantile(.75): return "High-Value Loyalists"
    if r.Recency >= prof.Recency.quantile(.75): return "At-Risk / Lapsed"
    if r.Age <= prof.Age.median(): return "Young Trend Shoppers"
    return "Steady Regulars"
prof["Segment"] = prof.apply(label, axis=1)
if prof.Segment.duplicated().any():
    prof["Segment"] = [f"{s} (C{i})" if d else s for (i, s), d in zip(prof.Segment.items(), prof.Segment.duplicated(keep=False))]
df["Segment"] = df.Cluster.map(prof.Segment)
print(prof)

pc = PCA(2, random_state=42).fit_transform(X)
plt.figure(figsize=(7, 5))
for s in df.Segment.unique():
    m = df.Segment == s; plt.scatter(pc[m, 0], pc[m, 1], s=18, label=s, alpha=.75)
plt.legend(); plt.title("Customer Segments (PCA view)"); plt.tight_layout()
plt.savefig("2_segments_pca.png", dpi=130); plt.close()

prof.set_index("Segment")[["Age","AnnualIncome","Recency","Frequency","Monetary"]].plot.bar(subplots=True, layout=(2,3), figsize=(12,6), legend=False, rot=20)
plt.suptitle("Segment Characteristics"); plt.tight_layout(); plt.savefig("3_segment_profile.png", dpi=130); plt.close()

pd.crosstab(df.Segment, df.TopCategory, normalize="index").mul(100).round(1).plot.bar(stacked=True, figsize=(8,5), rot=15)
plt.ylabel("% of customers"); plt.title("Category Preference by Segment"); plt.tight_layout()
plt.savefig("4_category_preference.png", dpi=130); plt.close()

df.to_csv("customers_segmented.csv", index=False); prof.to_csv("segment_summary.csv")
print("Saved charts + CSVs.")
