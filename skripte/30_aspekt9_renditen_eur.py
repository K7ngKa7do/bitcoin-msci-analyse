import matplotlib.pyplot as plt
import seaborn as sns
from portfolio import eur_tabelle

m = eur_tabelle().dropna()
print(m[["btc_rend", "etf_rend"]].describe())

for name, spalte in [("BTC", "btc_rend"), ("ETF", "etf_rend")]:
    s = m[spalte]
    q1, q3 = s.quantile(0.25), s.quantile(0.75)
    unten, oben = q1 - 1.5 * (q3 - q1), q3 + 1.5 * (q3 - q1)
    print(name, "Median:", round(s.median(), 5), " Zäune:", round(unten, 4), round(oben, 4),
          " Ausreißer:", ((s < unten) | (s > oben)).sum())
    print("  schlechtester Tag:", round(s.min(), 4), m.loc[s.idxmin(), "datum"].date(),
          " bester Tag:", round(s.max(), 4), m.loc[s.idxmax(), "datum"].date())

for name, spalte in [("Bitcoin", "btc_rend"), ("ETF", "etf_rend")]:
    plt.figure(figsize=(8, 5))
    sns.histplot(x=m[spalte] * 100, bins=60, kde=True)
    plt.title(f"Verteilung Tagesrendite {name} in EUR")
    plt.xlabel("Tagesrendite in %")
    plt.ylabel("Anzahl Tage")
    plt.savefig(f"abbildungen/a9_hist_{spalte[:3]}_rendite_eur.png", dpi=150, bbox_inches="tight")
    plt.show()

fig, ax = plt.subplots(1, 2, figsize=(9, 5))
for i, (name, spalte) in enumerate([("Bitcoin", "btc_rend"), ("ETF", "etf_rend")]):
    ax[i].boxplot(m[spalte] * 100)
    ax[i].set_title(name)
    ax[i].set_ylabel("Tagesrendite in %")
    ax[i].set_xticks([])
fig.suptitle("Boxplot Tagesrenditen in EUR (eigene Achsen)")
plt.savefig("abbildungen/a9_box_rendite_eur.png", dpi=150, bbox_inches="tight")
plt.show()