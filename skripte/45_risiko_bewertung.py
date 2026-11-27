import numpy as np
from scipy import stats
from portfolio import eur_tabelle, pfad, drawdown_phasen, zufallstage, fenster_ab, ANTEILE, DAUERN

t = eur_tabelle()
f = fenster_ab(t, zufallstage(t), DAUERN["1 Jahr"])
p_haupttest = stats.ttest_rel(f["btc"], f["etf"]).pvalue      # Regel D19 ergab t-Test (Skript 43)
btc_besser = (f["btc"] - f["etf"]).mean() > 0

kennzahlen = {}
for w in ANTEILE:
    v = pfad(t, w)
    ph = drawdown_phasen(t["datum"], v)
    tiefste = ph.loc[ph["tiefe"].idxmin()]
    r1 = w * f["btc"] + (1 - w) * f["etf"]
    kennzahlen[w] = {"vola": v.pct_change().std() * np.sqrt(252.1) * 100,
                     "mdd": tiefste["tiefe"] * 100,
                     "erholung": tiefste["erholung_tage"],
                     "median_1j": r1.median() * 100,
                     "verlust_1j": (r1 < 0).mean() * 100}
    k = kennzahlen[w]
    print(f"{int(w*100):>3} %: Vola {k['vola']:.2f} % | max. DD {k['mdd']:.2f} % "
          f"(Tief {tiefste['tief'].date()}, erholt {tiefste['erholt'].date()}) | Erholung {k['erholung']:.0f} Tage | "
          f"Median 1 J. {k['median_1j']:.1f} % | Verlust 1 J. {k['verlust_1j']:.1f} %")

print("\nBewertung (D21): 1 = Daumen hoch, 0 = runter; gleich = runter")
b = kennzahlen[0.0]
for w in ANTEILE[1:]:
    k = kennzahlen[w]
    k1 = int(k["median_1j"] > b["median_1j"] and p_haupttest < 0.05 and btc_besser)
    k2 = int(k["vola"] < b["vola"])
    k3 = int(k["mdd"] > b["mdd"])
    k4 = int(k["erholung"] is not None and not np.isnan(k["erholung"]) and k["erholung"] < b["erholung"])
    k5 = int(k["verlust_1j"] < b["verlust_1j"])
    summe = k1 + k2 + k3 + k4 + k5
    urteil = "empfehlenswert" if summe >= 4 else ("bedingt" if summe == 3 else "eher nicht")
    print(f"{int(w*100):>3} %: K1 {k1} K2 {k2} K3 {k3} K4 {k4} K5 {k5} -> {summe}/5 {urteil}")