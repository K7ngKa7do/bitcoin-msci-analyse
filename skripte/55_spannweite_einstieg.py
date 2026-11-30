# 55: Wie stark zaehlt der Einstiegszeitpunkt? Schlechtester bis bester Zeitraum je Haltedauer (Zufallstage M1)
import pandas as pd
import matplotlib.pyplot as plt

d = pd.read_csv("ausgaben/50_zusammenfassung.csv")
d = d[d["zaehlweise"].str.startswith("M1")]
dauern = ["1 Monat", "6 Monate", "1 Jahr", "2 Jahre", "3 Jahre", "4 Jahre", "5 Jahre"]
mischungen = [(0, "#9ecae1"), (20, "#2171b5"), (50, "#08306b")]

fig, ax = plt.subplots(figsize=(12, 6))
for k, (w, farbe) in enumerate(mischungen):
    t = d[d["bitcoin_prozent"] == w].set_index("dauer").loc[dauern]
    x = [i + (k - 1) * 0.25 for i in range(len(dauern))]
    ax.vlines(x, t["min"], t["max"], color=farbe, linewidth=6, label=str(w) + " % BTC: schlechtester bis bester Einstieg")
    ax.scatter(x, t["median"], color="white", edgecolor="black", zorder=3, s=30)
    print(w, "% BTC | min:", [round(v, 1) for v in t["min"]], "| max:", [round(v, 1) for v in t["max"]])
ax.scatter([], [], color="white", edgecolor="black", s=30, label="Median (typischer Einstieg)")
ax.axhline(0, color="#888888", linewidth=1, linestyle="--")
ax.set_xticks(range(len(dauern)))
ax.set_xticklabels(dauern)
ax.set_xlabel("Haltedauer (Kauf an den Zufallstagen)")
ax.set_ylabel("Gewinn in %")
ax.set_title("Der Einstiegszeitpunkt zaehlt: je mehr Bitcoin, desto weiter liegen schlechter und guter Einstieg auseinander")
ax.legend(loc="upper left")
ax.grid(axis="y", color="#e5e5e5")
plt.tight_layout()
plt.savefig("abbildungen/z_spannweite_einstieg.png", dpi=150)
plt.show()