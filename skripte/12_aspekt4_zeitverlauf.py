import matplotlib.pyplot as plt
import seaborn as sns
from laden import btc_laden, fx_laden, etf_laden

btc = btc_laden()
fx = fx_laden()
etf = etf_laden()

plt.figure(figsize=(10, 4))
sns.lineplot(data=btc, x="datum", y="btc_usd")
plt.title("Bitcoin-Schlusskurs im Zeitverlauf")
plt.xlabel("Datum")
plt.ylabel("USD")
plt.savefig("abbildungen/a4_linie_btc_close.png", dpi=150, bbox_inches="tight")
plt.show()

plt.figure(figsize=(10, 4))
sns.lineplot(data=fx, x="datum", y="usd_je_eur")
plt.title("Wechselkurs USD je EUR im Zeitverlauf")
plt.xlabel("Datum")
plt.ylabel("USD je EUR")
plt.savefig("abbildungen/a4_linie_fx_usdeur.png", dpi=150, bbox_inches="tight")
plt.show()

plt.figure(figsize=(10, 4))
sns.lineplot(data=etf, x="datum", y="nav_usd")
plt.title("ETF-Preis NAV im Zeitverlauf")
plt.xlabel("Datum")
plt.ylabel("NAV in USD")
plt.savefig("abbildungen/a4_linie_etf_nav.png", dpi=150, bbox_inches="tight")
plt.show()

