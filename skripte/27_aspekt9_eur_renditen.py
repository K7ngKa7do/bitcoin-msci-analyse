from laden import btc_laden, fx_laden, etf_laden

m = btc_laden().merge(etf_laden(), on="datum", how="inner").merge(fx_laden(), on="datum", how="inner")
m = m[(m["datum"] >= "2017-08-17") & (m["datum"] <= "2026-09-30")].reset_index(drop=True)
m["btc_eur"] = m["btc_usd"] / m["usd_je_eur"]
m["etf_eur"] = m["nav_usd"] / m["usd_je_eur"]

print("Gemeinsame Tage:", len(m))
for spalte in ["btc_usd", "btc_eur", "nav_usd", "etf_eur"]:
    r = m[spalte].pct_change().dropna()
    print(spalte, "n =", len(r), "Std =", round(r.std(), 5), "Mittel =", round(r.mean(), 6))