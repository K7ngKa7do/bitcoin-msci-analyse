import matplotlib.pyplot as plt
from scipy import stats
from portfolio import eur_tabelle

m = eur_tabelle().dropna()
fig, ax = plt.subplots(1, 2, figsize=(11, 5))
for i, (name, spalte) in enumerate([("Bitcoin", "btc_rend"), ("ETF", "etf_rend")]):
    s = m[spalte]
    jb, sw = stats.jarque_bera(s), stats.shapiro(s)
    print(name, "n =", len(s), " Schiefe:", round(stats.skew(s), 3), " Wölbung:", round(stats.kurtosis(s), 3))
    print("  Jarque-Bera:", round(jb.statistic, 1), " p:", jb.pvalue)
    print("  Shapiro-Wilk W:", round(sw.statistic, 4), " p:", sw.pvalue)
    stats.probplot(s, dist="norm", plot=ax[i])
    ax[i].set_title(f"QQ-Plot Tagesrendite {name} (EUR)")
    ax[i].set_xlabel("Theoretische Quantile (Normalverteilung)")
    ax[i].set_ylabel("Beobachtete Quantile")
plt.savefig("abbildungen/a9_qq_rendite_eur.png", dpi=150, bbox_inches="tight")
plt.show()