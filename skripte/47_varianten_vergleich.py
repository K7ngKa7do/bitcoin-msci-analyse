import numpy as np
from scipy import stats
from portfolio import (eur_tabelle, kalender_tabelle, wochen_tabelle, pfad, drawdown_phasen,
                       zufallstage, fenster_ab, ANTEILE, DAUERN)

a = eur_tabelle()
tage = zufallstage(a)                       # dieselben Zufallstage fuer alle Varianten (D17)
varianten = {"A gemeinsame Tage": a, "B Vortageswert": kalender_tabelle(), "C Wochenmittel": wochen_tabelle()}
for name, t in varianten.items():
    jahre = (t["datum"].iloc[-1] - t["datum"].iloc[0]).days / 365
    n_jahr = len(t) / jahre                            # Beobachtungen pro Jahr aus den Daten (D5)
    f = fenster_ab(t, tage, DAUERN["1 Jahr"])
    d = f["btc"] - f["etf"]
    ks = stats.kstest((d - d.mean()) / d.std(), "norm")
    if ks.pvalue >= 0.05 or len(d) >= 30:
        test, p = "t-Test", stats.ttest_rel(f["btc"], f["etf"]).pvalue
    else:
        test, p = "Wilcoxon", stats.wilcoxon(f["btc"], f["etf"]).pvalue
    print(f"\n{name}: {len(t)} Zeilen, {n_jahr:.1f} pro Jahr | Haupttest 1 Jahr: n = {len(d)}, "
          f"KS p = {ks.pvalue:.3f}, {test} p = {p:.4f}")
    for w in ANTEILE:
        v = pfad(t, w)
        vola = v.pct_change().std() * np.sqrt(n_jahr) * 100
        mdd = drawdown_phasen(t["datum"], v)["tiefe"].min() * 100
        med = (w * f["btc"] + (1 - w) * f["etf"]).median() * 100
        print(f"  {int(w*100):>3} %: Vola {vola:.2f} % | max. DD {mdd:.2f} % | Median 1 Jahr {med:.1f} %")