from laden import btc_laden, fx_laden, etf_laden

START, ENDE = "2017-08-17", "2026-09-30"

btc = btc_laden()
fx = fx_laden()
etf = etf_laden()

etf = etf[(etf["datum"] >= START) & (etf["datum"] <= ENDE)]
etf = etf[etf["datum"].dt.day_of_week < 5]

tab = etf.merge(fx, on="datum", how="left").merge(btc, on="datum", how="left")

print("ETF-Werktage im Zeitraum:", len(tab))
print("davon ohne Wechselkurs:", tab["usd_je_eur"].isna().sum())
print("davon ohne BTC-Kurs:", tab["btc_usd"].isna().sum())
print(tab[tab["usd_je_eur"].isna()])