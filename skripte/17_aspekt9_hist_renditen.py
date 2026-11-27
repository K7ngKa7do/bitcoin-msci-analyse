import matplotlib.pyplot as plt
import seaborn as sns
from laden import btc_laden, etf_laden

m = btc_laden().merge(etf_laden(), on="datum", how="inner")
m = m[(m["datum"] >= "2017-08-17") & (m["datum"] <= "2026-09-30")].reset_index(drop=True)
m["btc_rend"] = m["btc_usd"].pct_change()
m["etf_rend"] = m["nav_usd"].pct_change()
m = m.dropna()

plt.figure(figsize=(8, 6))
sns.histplot(data=m, x="btc_rend", bins=60, kde=True)
plt.title("Verteilung Tagesrendite Bitcoin")
plt.xlabel("Rendite")
plt.ylabel("Anzahl Tage")
plt.savefig("abbildungen/a9_hist_btc_rendite.png", dpi=150, bbox_inches="tight")
plt.show()

plt.figure(figsize=(8, 6))
sns.histplot(data=m, x="etf_rend", bins=60, kde=True)
plt.title("Verteilung Tagesrendite ETF")
plt.xlabel("Rendite")
plt.ylabel("Anzahl Tage")
plt.savefig("abbildungen/a9_hist_etf_rendite.png", dpi=150, bbox_inches="tight")
plt.show()

