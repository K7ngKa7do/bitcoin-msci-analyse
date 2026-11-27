from portfolio import eur_tabelle

m = eur_tabelle()
m["nav_rend"] = m["nav_usd"].pct_change()
m["fx_rend"] = m["usd_je_eur"].pct_change()
m = m.dropna()

print("Lag-1-Autokorrelation  NAV in USD:", round(m["nav_rend"].autocorr(1), 3),
      " EZB-Kurs:", round(m["fx_rend"].autocorr(1), 3),
      " ETF in EUR:", round(m["etf_rend"].autocorr(1), 3))
print("Korrelation EZB-Kurs (Tag t) mit NAV in USD (Tag t-1):",
      round(m["fx_rend"].corr(m["nav_rend"].shift(1)), 3))

n_jahr = 252.1
for name, spalte in [("ETF in EUR", "etf_rend"), ("ETF in USD", "nav_rend")]:
    s, rho = m[spalte].std(), m[spalte].autocorr(1)
    normal = s * n_jahr ** 0.5
    lo = s * (n_jahr + 2 * (n_jahr - 1) * rho) ** 0.5
    print(name, "Jahresvolatilität:", round(normal * 100, 2), "%  mit Lo-Korrektur Lag 1:", round(lo * 100, 2), "%")