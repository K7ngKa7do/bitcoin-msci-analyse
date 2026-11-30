# 59: Sparplan 125 EUR/Monat, Start an den Zufallstagen: typischer Gewinn und Anteil Verlust je Laufzeit
import pandas as pd
import matplotlib.pyplot as plt

d = pd.read_csv("ausgaben/46_sparplan.csv")
d = d[d["jahre"] <= 5]                                   # 6-9 Jahre: zu wenige Sparplaene, nur beschreiben
farben = ["#c6dbef", "#9ecae1", "#6baed6", "#4292c6", "#2171b5", "#08306b"]   # hell = wenig Bitcoin

fig, (links, rechts) = plt.subplots(1, 2, figsize=(13, 5))
for farbe, w in zip(farben, sorted(d["bitcoin_prozent"].unique())):
    t = d[d["bitcoin_prozent"] == w].groupby("jahre")["gewinn"]
    median = t.median()
    verlust = t.apply(lambda s: (s < 0).mean() * 100)
    links.plot(median.index, median, marker="o", color=farbe, linewidth=2, label=str(w) + " % BTC")
    rechts.plot(verlust.index, verlust, marker="o", color=farbe, linewidth=2, label=str(w) + " % BTC")
    print(w, "% BTC | Median:", [float(round(v, 1)) for v in median],
          "| Verlust %:", [float(round(v, 1)) for v in verlust])
print("Anzahl Sparplaene je Laufzeit:", d[d["bitcoin_prozent"] == 0].groupby("jahre").size().tolist())

links.set_title("Typischer Gewinn (Median) des Sparplans")
links.set_ylabel("Gewinn in % der Einzahlungen")
rechts.set_title("Anteil der Sparplaene mit Verlust")
rechts.set_ylabel("Anteil in %")
for ax in (links, rechts):
    ax.set_xlabel("Laufzeit in Jahren (Start an den Zufallstagen)")
    ax.set_xticks([1, 2, 3, 4, 5])
    ax.grid(axis="y", color="#e5e5e5")
links.legend(title="Mischung")
fig.suptitle("Sparplan 125 EUR/Monat, EUR: mit viel Bitcoin hoeherer typischer Gewinn, aber bis 2 Jahre oefter Verlust; ab 3 Jahren kein Verlust")
plt.tight_layout()
plt.savefig("abbildungen/z_sparplan_laufzeit.png", dpi=150)
plt.show()