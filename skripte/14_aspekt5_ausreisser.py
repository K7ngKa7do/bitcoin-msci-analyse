from laden import btc_laden, fx_laden, etf_laden

for name, df, spalte in [("BTC", btc_laden(), "btc_usd"),
                         ("FX", fx_laden(), "usd_je_eur"),
                         ("ETF", etf_laden(), "nav_usd")]:
    s = df[spalte].dropna()
    q1, q3 = s.quantile(0.25), s.quantile(0.75)
    iqr = q3 - q1
    unten, oben = q1 - 1.5 * iqr, q3 + 1.5 * iqr
    aus = df[(df[spalte] < unten) | (df[spalte] > oben)]
    print(name, "Grenzen:", round(unten, 4), round(oben, 4), "Ausreißer:", len(aus))
    if len(aus) > 0:
        print("  erstes Datum:", aus["datum"].min().date(),
              "letztes:", aus["datum"].max().date())