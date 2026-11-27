import matplotlib.pyplot as plt
from scipy import stats
from laden import btc_laden, etf_laden

m = btc_laden().merge(etf_laden(), on="datum", how="inner")
m = m[(m["datum"] >= "2017-08-17") & (m["datum"] <= "2026-09-30")].reset_index(drop=True)
m["btc_rend"] = m["btc_usd"].pct_change()
m["etf_rend"] = m["nav_usd"].pct_change()
m = m.dropna()

for name, spalte in [("BTC", "btc_rend"), ("ETF", "etf_rend")]:
    s = m[spalte]
    print(name, "n =", len(s))
    print("  Schiefe g_m:", round(stats.skew(s), 3),
          " Wölbung gamma (Fisher):", round(stats.kurtosis(s), 3))
    jb = stats.jarque_bera(s)
    print("  Jarque-Bera:", round(jb.statistic, 1), " p-Wert:", jb.pvalue)
    sw = stats.shapiro(s)
    print("  Shapiro-Wilk W:", round(sw.statistic, 4), " p-Wert:", sw.pvalue)

    plt.figure(figsize=(6, 6))
    stats.probplot(s, dist="norm", plot=plt)
    plt.title(f"QQ-Plot Tagesrendite {name}")
    plt.xlabel("Theoretische Quantile (Normalverteilung)")
    plt.ylabel("Beobachtete Quantile")
    plt.savefig(f"abbildungen/a9_qq_{name.lower()}_rendite.png", dpi=150, bbox_inches="tight")
    plt.show()