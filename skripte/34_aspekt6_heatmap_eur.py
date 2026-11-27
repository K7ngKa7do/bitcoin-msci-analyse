import matplotlib.pyplot as plt
import seaborn as sns
from portfolio import eur_tabelle

m = eur_tabelle()
m["fx_rend"] = m["usd_je_eur"].pct_change()
m = m.dropna()
t = m[["btc_rend", "etf_rend", "fx_rend"]].rename(columns={
    "btc_rend": "Bitcoin (EUR)", "etf_rend": "ETF (EUR)", "fx_rend": "EZB-Kurs USD je EUR"})
for methode in ["pearson", "spearman"]:
    print(methode)
    print(t.corr(method=methode).round(3))

plt.figure(figsize=(6, 5))
sns.heatmap(t.corr(method="pearson"), annot=True, fmt=".2f", cmap="RdBu_r", vmin=-1, vmax=1, center=0)
plt.title("Pearson-Korrelation der Tagesrenditen (EUR)")
plt.savefig("abbildungen/a6_heatmap_rendite_eur.png", dpi=150, bbox_inches="tight")
plt.show()
