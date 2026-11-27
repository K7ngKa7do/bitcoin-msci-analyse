from laden import btc_laden, etf_laden, fx_laden

m = (btc_laden()
     .merge(etf_laden(), on="datum", how="inner")
     .merge(fx_laden(), on="datum", how="inner"))
m = m[(m["datum"] >= "2017-08-17") & (m["datum"] <= "2026-09-30")]

m["btc_eur"] = m["btc_usd"] / m["usd_je_eur"]
m["etf_eur"] = m["nav_usd"] / m["usd_je_eur"]

print("Tage:", len(m))
print(m[["btc_eur", "etf_eur"]].describe())

r = m[["btc_eur", "etf_eur"]].pct_change().dropna()
print("Renditen:", len(r))
print(r.describe())

