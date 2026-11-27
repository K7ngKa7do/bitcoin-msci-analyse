import numpy as np
import pandas as pd
from laden import btc_laden, fx_laden, etf_laden

START, ENDE = "2017-08-17", "2026-09-30"
ANTEILE = [0.00, 0.05, 0.10, 0.15, 0.20, 0.50]
SEED = 20261125
DAUERN = {"1 Monat": pd.DateOffset(months=1), "6 Monate": pd.DateOffset(months=6),
          "1 Jahr": pd.DateOffset(years=1), "2 Jahre": pd.DateOffset(years=2),
          "3 Jahre": pd.DateOffset(years=3), "4 Jahre": pd.DateOffset(years=4),
          "5 Jahre": pd.DateOffset(years=5), "6 Jahre": pd.DateOffset(years=6),
          "7 Jahre": pd.DateOffset(years=7), "8 Jahre": pd.DateOffset(years=8),
          "9 Jahre": pd.DateOffset(years=9)}


def eur_tabelle():
    """Variante A: Drei-Wege-Join im Fenster, Preise und Tagesrenditen in EUR (D2, D14)."""
    m = btc_laden().merge(etf_laden(), on="datum", how="inner").merge(fx_laden(), on="datum", how="inner")
    m = m[(m["datum"] >= START) & (m["datum"] <= ENDE)].reset_index(drop=True)
    m["btc_eur"] = m["btc_usd"] / m["usd_je_eur"]
    m["etf_eur"] = m["nav_usd"] / m["usd_je_eur"]
    m["btc_rend"] = m["btc_eur"].pct_change()
    m["etf_rend"] = m["etf_eur"].pct_change()
    return m


def kalender_tabelle():
    """Variante B: alle Bitcoin-Kalendertage, ETF-NAV und EZB-Kurs mit Vortageswert aufgefuellt."""
    k = btc_laden().merge(etf_laden(), on="datum", how="left").merge(fx_laden(), on="datum", how="left")
    k = k.sort_values("datum")
    k[["nav_usd", "usd_je_eur"]] = k[["nav_usd", "usd_je_eur"]].ffill()
    k = k[(k["datum"] >= START) & (k["datum"] <= ENDE)].reset_index(drop=True)
    k["btc_eur"] = k["btc_usd"] / k["usd_je_eur"]
    k["etf_eur"] = k["nav_usd"] / k["usd_je_eur"]
    return k


def wochen_tabelle():
    """Variante C: Mittel je Kalenderwoche (Mo-So) ueber die Tage der Variante A."""
    a = eur_tabelle()
    a["woche"] = a["datum"].dt.to_period("W-SUN")
    w = a.groupby("woche").agg(datum=("datum", "max"), btc_eur=("btc_eur", "mean"),
                               etf_eur=("etf_eur", "mean"))
    return w.reset_index(drop=True)


def pfad(t, w):
    """Buy-and-Hold-Wert (Start = 1) mit Bitcoin-Anteil w beim Kauf (D1)."""
    return w * t["btc_eur"] / t["btc_eur"].iloc[0] + (1 - w) * t["etf_eur"] / t["etf_eur"].iloc[0]


def drawdown_phasen(datum, v):
    """Drawdown-Phasen nach der Zaehlregel (Datei 03): Peak, Tiefpunkt, Erholung."""
    v, datum = v.to_numpy(), datum.to_numpy()
    phasen, peak, tief, in_phase = [], 0, 0, False
    for i in range(1, len(v)):
        if v[i] >= v[peak]:
            if in_phase:
                phasen.append((peak, tief, i))
                in_phase = False
            peak = i
        elif not in_phase:
            in_phase, tief = True, i
        elif v[i] < v[tief]:
            tief = i
    if in_phase:
        phasen.append((peak, tief, None))
    zeilen = []
    for p, t, e in phasen:
        zeilen.append({"peak": pd.Timestamp(datum[p]), "tief": pd.Timestamp(datum[t]),
                       "erholt": None if e is None else pd.Timestamp(datum[e]),
                       "tiefe": v[t] / v[p] - 1,
                       "erholung_tage": None if e is None else (pd.Timestamp(datum[e]) - pd.Timestamp(datum[t])).days})
    return pd.DataFrame(zeilen)


def fenster(t, jahre, w):
    """Haltedauer-Fenster: Start an jedem Tag, Ende = erster Tag an oder nach dem Jahrestag (Datei 03)."""
    d = t["datum"].reset_index(drop=True)
    ende = d.searchsorted(d + pd.DateOffset(years=jahre))
    ok = ende < len(d)
    s, e = d.index[ok], ende[ok]
    b, f = t["btc_eur"].to_numpy(), t["etf_eur"].to_numpy()
    rendite = w * b[e] / b[s] + (1 - w) * f[e] / f[s] - 1
    tage = (d.to_numpy()[e] - d.to_numpy()[s]).astype("timedelta64[D]").astype(int)
    return pd.DataFrame({"start": d.to_numpy()[s], "ende": d.to_numpy()[e], "rendite": rendite,
                         "rendite_pa": (1 + rendite) ** (365 / tage) - 1})


def zufallstage(t):
    """D17: je Jahr 2 verschiedene Quartale zufaellig, darin je 1 zufaelliger Handelstag (Seed fest)."""
    rng = np.random.default_rng(SEED)
    d = t["datum"]
    tage = []
    for jahr in sorted(d.dt.year.unique()):
        im_jahr = d[d.dt.year == jahr]
        quartale = sorted(im_jahr.dt.quarter.unique())
        gezogen = sorted(rng.choice(quartale, size=2, replace=False))
        for q in gezogen:
            kandidaten = im_jahr[im_jahr.dt.quarter == q].to_numpy()
            tage.append(pd.Timestamp(rng.choice(kandidaten)))
    return tage


def fenster_ab(t, starts, dauer):
    """Gesamtrendite BTC und ETF von jedem Starttag bis zum ersten Tag an/nach Start + Dauer."""
    d = t["datum"].reset_index(drop=True)
    b, f = t["btc_eur"].to_numpy(), t["etf_eur"].to_numpy()
    zeilen = []
    for s in starts:
        i = d.searchsorted(s)
        e = d.searchsorted(d[i] + dauer)
        if e < len(d):
            zeilen.append({"start": d[i], "ende": d[e],
                           "btc": b[e] / b[i] - 1, "etf": f[e] / f[i] - 1})
    return pd.DataFrame(zeilen)