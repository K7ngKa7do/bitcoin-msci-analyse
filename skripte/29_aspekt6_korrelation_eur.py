import matplotlib.pyplot as plt
from scipy import stats
from laden import btc_laden, fx_laden, etf_laden

# Drei-Wege-Join im Fenster, Preise in EUR (wie Skript 27)
m = btc_laden().merge(etf_laden(), on="datum", how="inner").merge(fx_laden(), on="datum", how="inner")
m = m[(m["datum"] >= "2017-08-17") & (m["datum"] <= "2026-09-30")].reset_index(drop=True)
m["btc_rend"] = (m["btc_usd"] / m["usd_je_eur"]).pct_change()
m["etf_rend"] = (m["nav_usd"] / m["usd_je_eur"]).pct_change()
m = m.dropna()
n = len(m)
print("Tagesrenditen n =", n)

# Pearson mit p-Wert und 95-%-Konfidenzintervall (Folie 27)
p = stats.pearsonr(m["btc_rend"], m["etf_rend"])
ki = p.confidence_interval(confidence_level=0.95)
print("Pearson r =", round(p.statistic, 4), " p-Wert =", p.pvalue)
print("  95-%-KI von r:", round(ki.low, 4), "bis", round(ki.high, 4))

# Gegenprobe: t-Formel von Folie 27
r = p.statistic
t = r * (n - 2) ** 0.5 / (1 - r ** 2) ** 0.5
print("  t =", round(t, 2), " Freiheitsgrade =", n - 2)

# Spearman als Gegenprobe (robust gegen Ausreißer)
s = stats.spearmanr(m["btc_rend"], m["etf_rend"])
print("Spearman rho =", round(s.statistic, 4), " p-Wert =", s.pvalue)

# Kovarianz (Folie 04, F. 6)
print("Kovarianz =", m["btc_rend"].cov(m["etf_rend"]))

# Streudiagramm
plt.figure(figsize=(7, 6))
plt.scatter(m["etf_rend"] * 100, m["btc_rend"] * 100, s=8, alpha=0.35, color="#2a78d6")
plt.axhline(0, color="grey", linewidth=0.8)
plt.axvline(0, color="grey", linewidth=0.8)
plt.title(f"Tagesrenditen in EUR, 17.08.2017–30.09.2026 (n = {n}, r = {r:.2f})")
plt.xlabel("ETF (MSCI World), Tagesrendite in %")
plt.ylabel("Bitcoin, Tagesrendite in %")
plt.grid(alpha=0.3)
plt.savefig("abbildungen/a6_streu_btc_etf_rendite_eur.png", dpi=150, bbox_inches="tight")
plt.show()