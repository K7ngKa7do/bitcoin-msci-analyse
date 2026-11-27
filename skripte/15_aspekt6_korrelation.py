from laden import btc_laden, etf_laden

btc = btc_laden()
etf = etf_laden()
m = btc.merge(etf, on="datum", how="inner")
m = m[(m["datum"] >= "2017-08-17") & (m["datum"] <= "2026-09-30")]

print("gemeinsame Tage im Fenster:", len(m))
print(m[["btc_usd", "nav_usd"]].corr(method="pearson"))
print(m[["btc_usd", "nav_usd"]].corr(method="spearman"))

r = m[["btc_usd", "nav_usd"]].pct_change().dropna()
print("Renditen:", len(r))
print(r.corr(method="pearson"))
print(r.corr(method="spearman"))

