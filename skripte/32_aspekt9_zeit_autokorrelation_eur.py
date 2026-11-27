from portfolio import eur_tabelle

m = eur_tabelle()
tage = m["datum"].diff().dt.days
print("Abstand in Kalendertagen (Anzahl Zeilen):")
print(tage.value_counts().sort_index())
kalendertage = (m["datum"].iloc[-1] - m["datum"].iloc[0]).days
jahre = kalendertage / 365
print("Zeilen:", len(m), " Kalendertage:", kalendertage, " Jahre:", round(jahre, 3),
      " Zeilen je Jahr N:", round(len(m) / jahre, 1))

m = m.dropna()
print("Zufallsbereich ±", round(1.96 / len(m) ** 0.5, 3))
for name, spalte in [("BTC", "btc_rend"), ("ETF", "etf_rend")]:
    r = m[spalte]
    print(name, "Renditen   Lag 1-5:", [round(float(r.autocorr(k)), 3) for k in range(1, 6)])
    print(name, "Renditen^2 Lag 1-5:", [round(float((r ** 2).autocorr(k)), 3) for k in range(1, 6)])