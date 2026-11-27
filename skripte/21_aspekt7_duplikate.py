from laden import btc_laden, fx_laden, etf_laden

daten = {"BTC": btc_laden(), "FX": fx_laden(), "ETF": etf_laden()}

for name, df in daten.items():
    print(name)
    print("  Zeilen:", len(df))
    print("  ganze Zeile doppelt:", df.duplicated().sum())
    print("  Datum doppelt:", df["datum"].duplicated().sum())