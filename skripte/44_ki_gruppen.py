import numpy as np
from scipy import stats
from portfolio import eur_tabelle, pfad, ANTEILE

t = eur_tabelle()
print("KI der mittleren Tagesrendite je Mischung (Variante A, Buy-and-Hold ab 17.08.2017)")
for w in ANTEILE:
    r = pfad(t, w).pct_change().dropna()
    n = len(r)
    ks = stats.kstest((r - r.mean()) / r.std(), "norm")
    mittel, s = r.mean(), r.std()
    rand = 1.96 * s / np.sqrt(n)
    print(f"{int(w*100):>3} % BTC: n = {n}, KS p = {ks.pvalue:.2e}, Mittel = {mittel*100:.4f} %, "
          f"KI = [{(mittel-rand)*100:.4f} %; {(mittel+rand)*100:.4f} %]")