# 53: Grafik zum Konfidenzintervall (KI) der mittleren Tagesrendite je Mischung
import numpy as np
import matplotlib.pyplot as plt
from portfolio import eur_tabelle, pfad, ANTEILE

t = eur_tabelle()
namen, mittel, unten, oben = [], [], [], []
for w in ANTEILE:
    r = pfad(t, w).pct_change().dropna() * 100      # Tagesrendite in %
    n = len(r)
    m, s = r.mean(), r.std()
    rand = 1.96 * s / np.sqrt(n)                     # Vorlesung 06, Folie 14
    namen.append(str(int(w * 100)) + " %")
    mittel.append(m)
    unten.append(m - rand)
    oben.append(m + rand)
    print(namen[-1], "BTC: n =", n, "| Mittel =", round(m, 4), "% | KI =",
          round(m - rand, 4), "bis", round(m + rand, 4), "%")

fig, ax = plt.subplots(figsize=(9, 5))
x = range(len(namen))
fehler = [np.array(mittel) - np.array(unten), np.array(oben) - np.array(mittel)]
ax.errorbar(x, mittel, yerr=fehler, fmt="o", color="#2a6fb0", ecolor="#2a6fb0",
            capsize=8, markersize=7, linewidth=2)
for i in x:
    ax.text(i + 0.08, mittel[i], f"{mittel[i]:.3f} %", va="center", fontsize=9)
ax.axhline(0, color="#888888", linewidth=1, linestyle="--")
ax.set_xticks(list(x))
ax.set_xticklabels(namen)
ax.set_xlabel("Bitcoin-Anteil beim Kauf (Rest MSCI-World-ETF)")
ax.set_ylabel("mittlere Tagesrendite in %")
ax.set_title("95-%-Konfidenzintervall der mittleren Tagesrendite je Mischung\n"
             "(EUR, 17.08.2017 bis 30.09.2026, n = 2300 Tage)")
ax.grid(axis="y", color="#e5e5e5")
plt.tight_layout()
plt.savefig("abbildungen/z_ki_mischungen.png", dpi=150)
plt.show()