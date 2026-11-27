import numpy as np
import pandas as pd
from portfolio import eur_tabelle, zufallstage, fenster_ab, ANTEILE, DAUERN

t = eur_tabelle()
tage = zufallstage(t)
zeilen = []
for name, dauer in DAUERN.items():
    f = fenster_ab(t, tage, dauer)
    for w in ANTEILE:
        r = w * f["btc"] + (1 - w) * f["etf"]
        zeilen.append({"dauer": name, "bitcoin_prozent": int(w * 100), "n": len(r),
                       "mittel": r.mean() * 100, "median": r.median() * 100,
                       "p2_5": np.percentile(r, 2.5) * 100, "p97_5": np.percentile(r, 97.5) * 100,
                       "verlust_anteil": (r < 0).mean() * 100})
e = pd.DataFrame(zeilen)
reihenfolge = list(DAUERN)
for kennzahl in ["median", "mittel", "verlust_anteil"]:
    p = e.pivot_table(index="dauer", columns="bitcoin_prozent", values=kennzahl).loc[reihenfolge]
    print(f"\n{kennzahl} (Gewinn in %, Zufallstage):")
    print(p.round(1).to_string())
print("\nAnzahl Fenster je Dauer:")
print(e.groupby("dauer", sort=False)["n"].first().to_string())
print("\n95-%-Bereich (2,5 % bis 97,5 %) je Dauer und Anteil:")
e["bereich"] = e["p2_5"].round(1).astype(str) + " bis " + e["p97_5"].round(1).astype(str)
print(e.pivot_table(index="dauer", columns="bitcoin_prozent", values="bereich", aggfunc="first").loc[reihenfolge].to_string())
e.to_csv("ausgaben/42_haltedauer_zufall.csv", index=False)