# 54: Gewinn (Median) und Anteil Verlust-Zeitraeume je Haltedauer und Mischung (Zufallstage, Einmalkauf)
import pandas as pd
import matplotlib.pyplot as plt

d = pd.read_csv("ausgaben/42_haltedauer_zufall.csv")
dauern = ["1 Monat", "6 Monate", "1 Jahr", "2 Jahre", "3 Jahre", "4 Jahre", "5 Jahre"]
d = d[d["dauer"].isin(dauern)]
farben = ["#c6dbef", "#9ecae1", "#6baed6", "#4292c6", "#2171b5", "#08306b"]   # hell = wenig Bitcoin

fig, (links, rechts) = plt.subplots(1, 2, figsize=(13, 5))
for farbe, w in zip(farben, sorted(d["bitcoin_prozent"].unique())):
    t = d[d["bitcoin_prozent"] == w].set_index("dauer").loc[dauern]
    links.plot(dauern, t["median"], marker="o", color=farbe, linewidth=2, label=str(w) + " % BTC")
    rechts.plot(dauern, t["verlust_anteil"], marker="o", color=farbe, linewidth=2, label=str(w) + " % BTC")
    print(w, "% BTC | Median:", [round(x, 1) for x in t["median"]],
          "| Verlust %:", [round(x, 1) for x in t["verlust_anteil"]])

links.set_title("Typischer Gewinn (Median) nach Haltedauer")
links.set_ylabel("Gewinn in %")
rechts.set_title("Anteil der Zeitraeume mit Verlust")
rechts.set_ylabel("Anteil in %")
for ax in (links, rechts):
    ax.set_xlabel("Haltedauer (Kauf an den Zufallstagen)")
    ax.grid(axis="y", color="#e5e5e5")
    ax.tick_params(axis="x", rotation=30)
links.legend(title="Mischung")
fig.suptitle("Einmalkauf, EUR, Buy-and-Hold: mehr Bitcoin = hoeherer typischer Gewinn; ab 3 Jahren bei keiner Mischung ein Verlust")
plt.tight_layout()
plt.savefig("abbildungen/z_gewinn_verlust_haltedauer.png", dpi=150)
plt.show()