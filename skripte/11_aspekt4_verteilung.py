import matplotlib.pyplot as plt
import seaborn as sns
from laden import btc_laden, fx_laden, etf_laden

btc = btc_laden()
fx = fx_laden()
etf = etf_laden()

plt.figure(figsize=(8, 6))
sns.histplot(data=btc, x="btc_usd", bins=40, kde=True)
plt.title("Verteilung Bitcoin-Schlusskurs (USD)")
plt.xlabel("Schlusskurs in USD")
plt.ylabel("Anzahl Tage")
plt.savefig("abbildungen/a4_hist_btc_close.png", dpi=150, bbox_inches="tight")
plt.show()

plt.figure(figsize=(8, 4))
sns.boxplot(data=btc, x="btc_usd")
plt.title("Boxplot Bitcoin-Schlusskurs (USD)")
plt.xlabel("Schlusskurs in USD")
plt.savefig("abbildungen/a4_box_btc_close.png", dpi=150, bbox_inches="tight")
plt.show()

plt.figure(figsize=(8, 6))
sns.histplot(data=fx, x="usd_je_eur", bins=40, kde=True)
plt.title("Verteilung Wechselkurs USD je EUR")
plt.xlabel("USD je EUR")
plt.ylabel("Anzahl Tage")
plt.savefig("abbildungen/a4_hist_fx_usdeur.png", dpi=150, bbox_inches="tight")
plt.show()

plt.figure(figsize=(8, 4))
sns.boxplot(data=fx, x="usd_je_eur")
plt.title("Boxplot Wechselkurs USD je EUR")
plt.xlabel("USD je EUR")
plt.savefig("abbildungen/a4_box_fx_usdeur.png", dpi=150, bbox_inches="tight")
plt.show()

plt.figure(figsize=(8, 6))
sns.histplot(data=etf, x="nav_usd", bins=40, kde=True)
plt.title("Verteilung ETF-Preis NAV (USD)")
plt.xlabel("NAV in USD")
plt.ylabel("Anzahl Tage")
plt.savefig("abbildungen/a4_hist_etf_nav.png", dpi=150, bbox_inches="tight")
plt.show()

plt.figure(figsize=(8, 4))
sns.boxplot(data=etf, x="nav_usd")
plt.title("Boxplot ETF-Preis NAV (USD)")
plt.xlabel("NAV in USD")
plt.savefig("abbildungen/a4_box_etf_nav.png", dpi=150, bbox_inches="tight")
plt.show()

