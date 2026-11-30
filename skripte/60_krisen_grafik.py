# 60: Haengen Bitcoin und ETF in Krisen staerker zusammen? Streudiagramme Krisentage gegen uebrige Tage
import pandas as pd
import matplotlib.pyplot as plt
from portfolio import eur_tabelle, pfad, drawdown_phasen

m = eur_tabelle()
ph = drawdown_phasen(m["datum"], pfad(m, 0.0))          # Abstiegsphasen des reinen ETF
krise = pd.Series(False, index=m.index)
for _, p in ph[ph["tiefe"] <= -0.10].iterrows():         # Krise = ETF faellt mindestens 10 %
    krise |= (m["datum"] > p["peak"]) & (m["datum"] <= p["tief"])
t = m.assign(krise=krise).dropna()

fig, axes = plt.subplots(1, 2, figsize=(12, 5.5), sharex=True, sharey=True)
for ax, (name, teil, farbe) in zip(axes, [("Uebrige Tage", t[~t["krise"]], "#b8b8b8"),
                                         ("Krisentage (ETF faellt mind. 10 %)", t[t["krise"]], "#d62728")]):
    r = teil["btc_rend"].corr(teil["etf_rend"])
    ax.scatter(teil["etf_rend"] * 100, teil["btc_rend"] * 100, s=8, color=farbe, alpha=0.6)
    ax.axhline(0, color="#888888", linewidth=0.8)
    ax.axvline(0, color="#888888", linewidth=0.8)
    ax.set_title(name + "\nPearson r = " + f"{r:.2f}" + ", n = " + str(len(teil)) + " Tage")
    ax.set_xlabel("Tagesrendite ETF in %")
    ax.grid(color="#e5e5e5")
    print(name, "| r =", round(r, 3), "| n =", len(teil))
axes[0].set_ylabel("Tagesrendite Bitcoin in %")
fig.suptitle("In ETF-Krisen bewegen sich Bitcoin und ETF staerker gemeinsam (r 0,52 statt 0,21) - nur beschreibend")
plt.tight_layout()
plt.savefig("abbildungen/z_krisen_korrelation.png", dpi=150)
plt.show()