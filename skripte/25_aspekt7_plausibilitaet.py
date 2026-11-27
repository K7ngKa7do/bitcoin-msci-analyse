from laden import btc_laden, fx_laden, etf_laden

daten = {
    "BTC": (btc_laden(), "btc_usd"),
    "FX": (fx_laden(), "usd_je_eur"),
    "ETF": (etf_laden(), "nav_usd"),
}

for name, (df, spalte) in daten.items():
    print(name)
    print("  kleinster Wert:", df[spalte].min())
    print("  Werte <= 0:", (df[spalte] <= 0).sum())
    print("  Werte fehlend (NaN):", df[spalte].isna().sum())
    print("  Datum aufsteigend:", df["datum"].is_monotonic_increasing)
    print("  erstes / letztes Datum:", df["datum"].min().date(), df["datum"].max().date())
    print("  Wochenend-Zeilen:", (df["datum"].dt.day_of_week >= 5).sum())