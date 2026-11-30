# 58: p-Werte aller 16 Tests (je Haltedauer und Zaehlweise) mit Grenze 0,05 und Bonferroni-Grenze
import pandas as pd
import matplotlib.pyplot as plt

d = pd.read_csv("ausgaben/51_tests.csv")
d = d.dropna(subset=["p"])                      # n = 1 ist nicht testbar
anzahl = len(d)
bonferroni = 0.05 / anzahl
dauern = ["1 Monat", "6 Monate", "1 Jahr", "2 Jahre", "3 Jahre", "4 Jahre",
          "5 Jahre", "6 Jahre", "7 Jahre", "8 Jahre"]
print("Anzahl Tests:", anzahl, "| Bonferroni-Grenze:", round(bonferroni, 4))

fig, ax = plt.subplots(figsize=(12, 5.5))
for name, farbe, marke, versatz in [("M1", "#2a6fb0", "o", -0.12), ("M2", "#f28e2b", "s", 0.12)]:
    t = d[d["zaehlweise"].str.startswith(name)]
    x = [dauern.index(v) + versatz for v in t["dauer"]]
    beschriftung = "M1 Zufallstage (Zeitraeume ueberschneiden sich)" if name == "M1" else "M2 lueckenlos (ohne Ueberschneidung)"
    ax.scatter(x, t["p"], color=farbe, marker=marke, s=60, zorder=3, label=beschriftung)
    for xi, (_, z) in zip(x, t.iterrows()):
        ax.text(xi, z["p"] * 1.25, "n=" + str(int(z["n"])), ha="center", fontsize=7, color=farbe)
    print(name, "| unter 0,05:", int((t["p"] < 0.05).sum()), "von", len(t),
          "| unter Bonferroni:", int((t["p"] < bonferroni).sum()))
ax.axhline(0.05, color="#d62728", linestyle="--", linewidth=1.2, label="Grenze 0,05")
ax.axhline(bonferroni, color="#7b1fa2", linestyle=":", linewidth=1.5,
           label="Bonferroni-Grenze 0,05 / " + str(anzahl) + " = " + f"{bonferroni:.4f}")
ax.set_yscale("log")
ax.set_yticks([1, 0.1, 0.01, 0.001, 0.0001])
ax.set_yticklabels(["1", "0,1", "0,01", "0,001", "0,0001"])
ax.set_xticks(range(len(dauern)))
ax.set_xticklabels(dauern)
ax.set_xlabel("Haltedauer")
ax.set_ylabel("p-Wert (log. Skala, unten = staerker signifikant)")
ax.set_title("Test BTC gegen ETF je Haltedauer: Punkte unter der Linie sind signifikant")
ax.legend(loc="lower left", fontsize=8)
ax.grid(axis="y", color="#e5e5e5", which="both")
plt.tight_layout()
plt.savefig("abbildungen/z_pwerte_haltedauer.png", dpi=150)
plt.show()