from laden import btc_laden, etf_laden

m = btc_laden().merge(etf_laden(), on="datum", how="inner")
m = m[(m["datum"] >= "2017-08-17") & (m["datum"] <= "2026-09-30")].reset_index(drop=True)
m["btc_rend"] = m["btc_usd"].pct_change()
m["etf_rend"] = m["nav_usd"].pct_change()
m = m.dropna()

print("Zufallsbereich etwa ±", round(2 / len(m) ** 0.5, 3))
for name, spalte in [("BTC", "btc_rend"), ("ETF", "etf_rend")]:
    r = m[spalte]
    print(name)
    print("  Renditen      Lag 1-5:", [round(r.autocorr(k), 3) for k in range(1, 6)])
    print("  Renditen^2    Lag 1-5:", [round((r ** 2).autocorr(k), 3) for k in range(1, 6)])