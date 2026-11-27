import pandas as pd
from portfolio import eur_tabelle, zufallstage, ANTEILE

RATE = 125.0
t = eur_tabelle()
d = t["datum"]
kauftage = t.groupby(d.dt.to_period("M"))["datum"].min().reset_index(drop=True)   # 1. Handelstag je Monat
kurs = t.set_index("datum")[["btc_eur", "etf_eur"]]


def sparplan(erster_kauf, raten, bewertung, w):
    """Endwert und Gewinn in % eines Sparplans (D22)."""
    tage = kauftage[kauftage >= erster_kauf].iloc[:raten]
    btc_stueck = (w * RATE / kurs.loc[tage, "btc_eur"]).sum()
    etf_stueck = ((1 - w) * RATE / kurs.loc[tage, "etf_eur"]).sum()
    endwert = btc_stueck * kurs.loc[bewertung, "btc_eur"] + etf_stueck * kurs.loc[bewertung, "etf_eur"]
    eingezahlt = RATE * len(tage)
    return endwert, eingezahlt, (endwert - eingezahlt) / eingezahlt * 100


print("Ganzer Zeitraum (erster Kauf 17.08.2017, Bewertung 30.09.2026):")
for w in ANTEILE:
    end, ein, g = sparplan(kauftage.iloc[0], len(kauftage), d.iloc[-1], w)
    print(f"{int(w*100):>3} %: eingezahlt {ein:,.0f} EUR, Endwert {end:,.0f} EUR, Gewinn {g:.1f} %")

zeilen = []
for s in zufallstage(t):
    erster = kauftage[kauftage >= s].iloc[0]
    for jahre in range(1, 10):
        i = d.searchsorted(erster + pd.DateOffset(years=jahre))
        if i >= len(d):
            continue
        for w in ANTEILE:
            end, ein, g = sparplan(erster, 12 * jahre, d.iloc[i], w)
            zeilen.append({"jahre": jahre, "bitcoin_prozent": int(w * 100), "gewinn": g})
z = pd.DataFrame(zeilen)
print("\nMedian Gewinn in % (Start an den Zufallstagen):")
print(z.pivot_table(index="jahre", columns="bitcoin_prozent", values="gewinn", aggfunc="median").round(1).to_string())
print("\nAnteil Sparplaene mit Verlust in %:")
print(z.pivot_table(index="jahre", columns="bitcoin_prozent", values="gewinn",
                    aggfunc=lambda x: (x < 0).mean() * 100).round(1).to_string())
print("\nAnzahl Sparplaene je Laufzeit:", z[z["bitcoin_prozent"] == 0].groupby("jahre").size().to_dict())
z.to_csv("ausgaben/46_sparplan.csv", index=False)