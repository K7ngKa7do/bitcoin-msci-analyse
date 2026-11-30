# 63: Bewertung D21 als Tabelle mit Daumen hoch (gruen) / runter (rot) - gleiche Regeln wie Skript 45
import numpy as np
import matplotlib.pyplot as plt
from scipy import stats
from portfolio import eur_tabelle, pfad, drawdown_phasen, zufallstage, fenster_ab, ANTEILE, DAUERN

t = eur_tabelle()
f = fenster_ab(t, zufallstage(t), DAUERN["1 Jahr"])
p_haupttest = stats.ttest_rel(f["btc"], f["etf"]).pvalue
btc_besser = (f["btc"] - f["etf"]).mean() > 0

k = {}
for w in ANTEILE:
    v = pfad(t, w)
    ph = drawdown_phasen(t["datum"], v)
    tiefste = ph.loc[ph["tiefe"].idxmin()]
    r1 = w * f["btc"] + (1 - w) * f["etf"]
    k[w] = {"vola": v.pct_change().std() * np.sqrt(252.1) * 100, "mdd": tiefste["tiefe"] * 100,
            "erholung": tiefste["erholung_tage"], "median": r1.median() * 100, "verlust": (r1 < 0).mean() * 100}

b = k[0.0]
spalten = ["K1 Gewinn 1 J.\n+ Haupttest", "K2 Schwankung", "K3 max. Absturz", "K4 Erholung", "K5 Verlust 1 J.", "Summe", "Urteil"]
zeilen, texte, farben = [], [], []
for w in ANTEILE[1:]:
    a = k[w]
    punkte = [a["median"] > b["median"] and p_haupttest < 0.05 and btc_besser,
              a["vola"] < b["vola"], a["mdd"] > b["mdd"],
              not np.isnan(a["erholung"]) and a["erholung"] < b["erholung"], a["verlust"] < b["verlust"]]
    werte = [f"{a['median']:.1f} vs {b['median']:.1f} %", f"{a['vola']:.1f} vs {b['vola']:.1f} %",
             f"{a['mdd']:.1f} vs {b['mdd']:.1f} %", f"{a['erholung']:.0f} vs {b['erholung']:.0f} Tage",
             f"{a['verlust']:.1f} vs {b['verlust']:.1f} %"]
    summe = sum(punkte)
    urteil = "empfehlenswert" if summe >= 4 else ("bedingt" if summe == 3 else "eher nicht")
    zeilen.append(str(int(w * 100)) + " % BTC")
    texte.append([("hoch: " if p else "runter: ") + x for p, x in zip(punkte, werte)] + [f"{summe}/5", urteil])
    farben.append(["#c7e9c0" if p else "#fcbba1" for p in punkte] + ["#f0f0f0", "#f0f0f0"])
    print(zeilen[-1], "|", [int(p) for p in punkte], "|", summe, "/5", urteil)

fig, ax = plt.subplots(figsize=(15, 3.8))
ax.axis("off")
tab = ax.table(cellText=texte, cellColours=farben, rowLabels=zeilen, colLabels=spalten, loc="center", cellLoc="center")
tab.auto_set_font_size(False)
tab.set_fontsize(9)
tab.scale(1, 2.2)
ax.set_title("Bewertung nach Regel D21 (je Mischung gegen 0 % BTC; gruen = Daumen hoch, rot = runter; gleich = runter)\n"
             f"Haupttest 1 Jahr: p = {p_haupttest:.4f}", fontsize=10)
plt.tight_layout()
plt.savefig("abbildungen/z_bewertung_d21.png", dpi=150)
plt.show()