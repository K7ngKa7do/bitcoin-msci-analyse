# 61: Rendite je Kalenderjahr und Mischung (Neustart je Jahr, nur beschreibend)
import numpy as np
import matplotlib.pyplot as plt
from portfolio import eur_tabelle, ANTEILE

t = eur_tabelle()
jahre = sorted(t["datum"].dt.year.unique())
farben = ["#c6dbef", "#9ecae1", "#6baed6", "#4292c6", "#2171b5", "#08306b"]   # hell = wenig Bitcoin
breite = 0.13

fig, ax = plt.subplots(figsize=(13, 5.5))
for k, w in enumerate(ANTEILE):
    werte = []
    for jahr in jahre:
        teil = t[t["datum"].dt.year == jahr]
        vorher = t[t["datum"] < teil["datum"].iloc[0]]
        start = vorher.iloc[-1] if len(vorher) else teil.iloc[0]       # Start = letzter Handelstag des Vorjahres
        r = w * teil["btc_eur"].iloc[-1] / start["btc_eur"] + (1 - w) * teil["etf_eur"].iloc[-1] / start["etf_eur"] - 1
        werte.append(r * 100)
    x = np.arange(len(jahre)) + (k - 2.5) * breite
    ax.bar(x, werte, width=breite, color=farben[k], label=str(int(w * 100)) + " % BTC")
    print(int(w * 100), "% BTC:", [float(round(v, 1)) for v in werte])
ax.axhline(0, color="#555555", linewidth=0.8)
ax.set_ylim(-50, 165)
ax.set_xticks(range(len(jahre)))
ax.set_xticklabels(["2017\n(ab 17.08.)"] + [str(j) for j in jahre[1:-1]] + ["2026\n(bis 30.09.)"])
ax.set_ylabel("Rendite im Kalenderjahr in %")
ax.set_title("Rendite je Kalenderjahr (EUR): In schlechten Jahren (2018, 2022) verliert die Mischung mit mehr Bitcoin mehr")
ax.legend(ncol=6, loc="upper left", fontsize=8)
ax.grid(axis="y", color="#e5e5e5")
plt.tight_layout()
plt.savefig("abbildungen/z_kalenderjahre.png", dpi=150)
plt.show()