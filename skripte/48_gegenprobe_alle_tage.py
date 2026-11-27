import pandas as pd
from portfolio import eur_tabelle, fenster_ab, ANTEILE, DAUERN

t = eur_tabelle()
zeilen = []
for name, dauer in DAUERN.items():
    f = fenster_ab(t, t["datum"], dauer)            # jeder Handelstag ist ein Starttag
    for w in ANTEILE:
        r = w * f["btc"] + (1 - w) * f["etf"]
        zeilen.append({"dauer": name, "bitcoin_prozent": int(w * 100), "n": len(r),
                       "median": r.median() * 100, "verlust_anteil": (r < 0).mean() * 100})
e = pd.DataFrame(zeilen)
for kennzahl in ["median", "verlust_anteil"]:
    print(f"\n{kennzahl} in % (alle Starttage, Gegenprobe):")
    print(e.pivot_table(index="dauer", columns="bitcoin_prozent", values=kennzahl).loc[list(DAUERN)].round(1).to_string())
print("\nAnzahl Fenster:", e.groupby("dauer", sort=False)["n"].first().to_dict())

# Kalenderjahre (Neustart je Jahr, Ende = letzter Handelstag des Jahres; 2017 ab 17.08., 2026 bis 30.09.)
jahre = []
for jahr, teil in t.groupby(t["datum"].dt.year):
    vorher = t[t["datum"] < teil["datum"].iloc[0]]
    start = vorher.iloc[-1] if len(vorher) else teil.iloc[0]       # Start = letzter Handelstag des Vorjahres
    for w in ANTEILE:
        r = w * teil["btc_eur"].iloc[-1] / start["btc_eur"] + (1 - w) * teil["etf_eur"].iloc[-1] / start["etf_eur"] - 1
        jahre.append({"jahr": jahr, "bitcoin_prozent": int(w * 100), "rendite": r * 100})
print("\nRendite je Kalenderjahr in % (Neustart je Jahr):")
print(pd.DataFrame(jahre).pivot_table(index="jahr", columns="bitcoin_prozent", values="rendite").round(1).to_string())