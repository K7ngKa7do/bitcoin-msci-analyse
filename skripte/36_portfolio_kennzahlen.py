import pandas as pd
import matplotlib.pyplot as plt
from portfolio import eur_tabelle, kalender_tabelle, pfad, drawdown_phasen, ANTEILE

m, k = eur_tabelle(), kalender_tabelle()
jahre = (m["datum"].iloc[-1] - m["datum"].iloc[0]).days / 365
n_jahr = len(m) / jahre
print("Jahre:", round(jahre, 3), " N:", round(n_jahr, 1))
farben = ["#86b6ef", "#5598e7", "#2a78d6", "#1c5cab", "#184f95", "#0d366b"]   # hell = wenig BTC

plt.figure(figsize=(10, 5))
for w, farbe in zip(ANTEILE, farben):
    v = pfad(m, w)
    rend_pa = v.iloc[-1] ** (1 / jahre) - 1
    vola = v.pct_change().std() * n_jahr ** 0.5
    ph = drawdown_phasen(m["datum"], v)
    mdd = ph.loc[ph["tiefe"].idxmin()]
    print(f"\n{w:.0%} Bitcoin: Rendite p. a. {rend_pa:.2%}, Volatilität p. a. {vola:.2%}")
    print(f"  max. Drawdown {mdd['tiefe']:.2%}: Peak {mdd['peak'].date()}, Tief {mdd['tief'].date()},",
          "erholt", "nein (offen)" if pd.isna(mdd["erholt"]) else f"{mdd['erholt'].date()} nach {mdd['erholung_tage']:.0f} Tagen")
    for schwelle in [0.10, 0.20]:
        p = ph[ph["tiefe"] <= -schwelle]
        dauer = p["erholung_tage"].dropna()
        print(f"  Phasen ab {schwelle:.0%}: {len(p)}, davon offen {p['erholt'].isna().sum()},",
              f"Erholung Median {dauer.median():.0f} Tage" if len(dauer) else "keine erholt")
    kp = drawdown_phasen(k["datum"], pfad(k, w))
    kmdd = kp.loc[kp["tiefe"].idxmin()]
    print(f"  Gegenprobe Kalendertage: max. Drawdown {kmdd['tiefe']:.2%}, Tief {kmdd['tief'].date()},",
          "erholt", "nein (offen)" if pd.isna(kmdd["erholt"]) else f"nach {kmdd['erholung_tage']:.0f} Tagen")
    plt.plot(m["datum"], (v / v.cummax() - 1) * 100, color=farbe, linewidth=1.5, label=f"{w:.0%} Bitcoin")

plt.title("Drawdown: Abstand zum bisherigen Höchststand (gemeinsame Handelstage)")
plt.ylabel("Drawdown in %")
plt.legend()
plt.grid(alpha=0.3)
plt.savefig("abbildungen/p_drawdown_portfolios.png", dpi=150, bbox_inches="tight")
plt.close()