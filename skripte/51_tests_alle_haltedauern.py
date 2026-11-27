import numpy as np
import pandas as pd
from scipy import stats
from portfolio import DAUERN

# D23: ein Test je Haltedauer und Zaehlweise (Regel D19), Bonferroni-Grenze (Fahrmeir S. 434-435)
g = pd.read_csv("ausgaben/50_gewinn_je_zeitraum.csv")
zeilen = []
for zw in ["M1 Zufallstage", "M2 luckenlos"]:
    for dauer in DAUERN:
        teil = g[(g["zaehlweise"] == zw) & (g["dauer"] == dauer)]
        btc, etf = teil["100 %"] / 100, teil["0 %"] / 100
        d = btc - etf                                   # Differenz BTC - ETF je Zeitraum
        n = len(d)
        z = {"zaehlweise": zw, "dauer": dauer, "n": n, "mittel_diff": d.mean() * 100,
             "median_diff": d.median() * 100}
        if n < 2:
            z["test"] = "nicht testbar (n = 1)"
            zeilen.append(z)
            continue
        ks = stats.kstest((d - d.mean()) / d.std(), "norm")      # Vorlesung 07, F. 10
        p_t = stats.ttest_rel(btc, etf).pvalue
        p_w = stats.wilcoxon(btc, etf).pvalue
        nutze_t = ks.pvalue >= 0.05 or n >= 30                   # Regel D19
        z.update({"ks_p": ks.pvalue, "test": "t-Test" if nutze_t else "Wilcoxon",
                  "p": p_t if nutze_t else p_w, "p_t": p_t, "p_wilcoxon": p_w})
        if nutze_t:                                              # KI: Vorlesung 06, F. 14 (n >= 30),
            q = 1.96 if n >= 30 else stats.t.ppf(0.975, n - 1)   # sonst t-Wert (Fahrmeir S. 396-397)
            h = q * d.std() / np.sqrt(n)
            z["bereich"] = f"KI {(d.mean() - h) * 100:.1f} bis {(d.mean() + h) * 100:.1f}"
        else:                                                    # 95-%-Bereich der Differenzen
            z["bereich"] = f"2,5-97,5 % {np.percentile(d, 2.5) * 100:.1f} bis {np.percentile(d, 97.5) * 100:.1f}"
        zeilen.append(z)
e = pd.DataFrame(zeilen)
anzahl = int(e["p"].notna().sum())
grenze = 0.05 / anzahl
e["p<0,05"] = np.where(e["p"].notna(), np.where(e["p"] < 0.05, "ja", "nein"), "-")
e["p<Bonferroni"] = np.where(e["p"].notna(), np.where(e["p"] < grenze, "ja", "nein"), "-")
print(f"Anzahl durchgefuehrter Tests: {anzahl} | Bonferroni-Grenze = 0,05 / {anzahl} = {grenze:.5f}")
pd.set_option("display.width", 250)
spalten = ["zaehlweise", "dauer", "n", "mittel_diff", "median_diff", "ks_p", "test", "p",
           "p_t", "p_wilcoxon", "p<0,05", "p<Bonferroni", "bereich"]
print(e[spalten].round(4).to_string(index=False))
print("\nHinweis: der p-Wert gilt fuer jede Mischung 5-50 % gleich (Mischung - ETF = w * (BTC - ETF)).")
e.to_csv("ausgaben/51_tests.csv", index=False)