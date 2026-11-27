import pandas as pd
from portfolio import eur_tabelle, pfad, drawdown_phasen

m = eur_tabelle()
ph = drawdown_phasen(m["datum"], pfad(m, 0.0))
for schwelle in [0.10, 0.20]:
    krise = pd.Series(False, index=m.index)
    for _, p in ph[ph["tiefe"] <= -schwelle].iterrows():
        krise |= (m["datum"] > p["peak"]) & (m["datum"] <= p["tief"])
    t = m.assign(krise=krise).dropna()
    print(f"ETF-Abstiegsphasen ab {schwelle:.0%}: {(ph['tiefe'] <= -schwelle).sum()} Phasen, {t['krise'].sum()} Tage")
    for name, teil in [("  Krisentage ", t[t["krise"]]), ("  übrige Tage", t[~t["krise"]])]:
        print(name, "Pearson r =", round(teil["btc_rend"].corr(teil["etf_rend"]), 3),
              " n =", len(teil), " mittlere Bitcoin-Rendite:", f"{teil['btc_rend'].mean():.3%}")

