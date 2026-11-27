from laden import btc_laden, etf_laden

m = btc_laden().merge(etf_laden(), on="datum", how="inner")
m = m[(m["datum"] >= "2017-08-17") & (m["datum"] <= "2026-09-30")].reset_index(drop=True)
m["btc_rend"] = m["btc_usd"].pct_change()
m["etf_rend"] = m["nav_usd"].pct_change()
m = m.dropna()

print(m[["btc_rend", "etf_rend"]].describe())

for spalte in ["btc_rend", "etf_rend"]:
    s = m[spalte]
    q1, q3 = s.quantile(0.25), s.quantile(0.75)
    iqr = q3 - q1
    unten, oben = q1 - 1.5 * iqr, q3 + 1.5 * iqr
    aus = m[(s < unten) | (s > oben)]
    print(spalte, "Grenzen:", round(unten, 4), round(oben, 4), "Ausreißer:", len(aus))
    print("  kleinste:", round(s.min(), 4), m.loc[s.idxmin(), "datum"].date(),
          "größte:", round(s.max(), 4), m.loc[s.idxmax(), "datum"].date())