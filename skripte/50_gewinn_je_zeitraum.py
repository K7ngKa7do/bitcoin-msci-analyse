import pandas as pd
from portfolio import eur_tabelle, zufallstage, fenster_ab, ANTEILE, DAUERN

# D23: Gewinn in % fuer JEDEN einzelnen Zeitraum, zwei Zaehlweisen
#   M1 = Zufallstage (D17), M2 = luckenlos ohne Ueberschneidung ab 17.08.2017


def luckenlos(t, dauer):
    """M2: erster Start = erster Tag; naechster Start = Ende des vorigen Zeitraums."""
    d = t["datum"].reset_index(drop=True)
    starts, s = [], d.iloc[0]
    while True:
        e = d.searchsorted(d[d.searchsorted(s)] + dauer)
        if e >= len(d):
            break
        starts.append(s)
        s = d[e]
    return starts


t = eur_tabelle()
tage = zufallstage(t)
zeilen = []
for zaehlweise in ["M1 Zufallstage", "M2 luckenlos"]:
    for name, dauer in DAUERN.items():
        starts = tage if zaehlweise.startswith("M1") else luckenlos(t, dauer)
        f = fenster_ab(t, starts, dauer)
        for _, z in f.iterrows():
            zeile = {"zaehlweise": zaehlweise, "dauer": name,
                     "start": z["start"].date(), "ende": z["ende"].date()}
            for w in ANTEILE + [1.0]:
                zeile[f"{int(w * 100)} %"] = (w * z["btc"] + (1 - w) * z["etf"]) * 100
            zeilen.append(zeile)
g = pd.DataFrame(zeilen)
g.to_csv("ausgaben/50_gewinn_je_zeitraum.csv", index=False)

# Ausgabe: jeder Zeitraum (1 Monat bei M2 nur Anzahl, Liste steht in der CSV)
spalten = ["start", "ende", "0 %", "5 %", "10 %", "15 %", "20 %", "50 %", "100 %"]
for (zw, dauer), teil in g.groupby(["zaehlweise", "dauer"], sort=False):
    print(f"\n=== {zw} | {dauer} | n = {len(teil)} ===")
    if len(teil) > 25:
        print("(Liste zu lang, siehe CSV) erster:", teil["start"].iloc[0], "letzter:", teil["ende"].iloc[-1])
    else:
        print(teil[spalten].round(2).to_string(index=False))

# Zusammenfassung je Zaehlweise x Dauer x Mischung
zus = []
for (zw, dauer), teil in g.groupby(["zaehlweise", "dauer"], sort=False):
    for w in ANTEILE + [1.0]:
        s = teil[f"{int(w * 100)} %"]
        zus.append({"zaehlweise": zw, "dauer": dauer, "bitcoin_prozent": int(w * 100), "n": len(s),
                    "median": s.median(), "min": s.min(), "max": s.max(),
                    "verlust_anteil": (s < 0).mean() * 100,
                    "besser_als_etf": (teil["100 %"] > teil["0 %"]).mean() * 100})
zus = pd.DataFrame(zus)
zus.to_csv("ausgaben/50_zusammenfassung.csv", index=False)
reihenfolge = list(DAUERN)
for kennzahl in ["median", "min", "max", "verlust_anteil"]:
    for zw in ["M1 Zufallstage", "M2 luckenlos"]:
        p = zus[zus["zaehlweise"] == zw].pivot_table(index="dauer", columns="bitcoin_prozent",
                                                     values=kennzahl).loc[reihenfolge]
        print(f"\n{kennzahl} | {zw} (Gewinn in %):")
        print(p.round(1).to_string())
print("\nAnzahl Zeitraeume und Anteil 'BTC besser als ETF' (gilt fuer jede Mischung):")
b = zus[zus["bitcoin_prozent"] == 0].pivot_table(index="dauer", columns="zaehlweise",
                                                 values=["n", "besser_als_etf"]).loc[reihenfolge]
print(b.round(1).to_string())