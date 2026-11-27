from laden import btc_laden, fx_laden, etf_laden

daten = {
    "BTC": (btc_laden(), "btc_usd"),
    "FX": (fx_laden(), "usd_je_eur"),
    "ETF": (etf_laden(), "nav_usd"),
}

for name, (df, spalte) in daten.items():
    gleich = df[spalte].diff() == 0
    laeufe = gleich.groupby((~gleich).cumsum()).sum()
    print(name)
    print("  Tage mit gleichem Wert wie Vortag:", gleich.sum())
    print("  längste Serie (Wiederholungen in Folge):", laeufe.max())
    print(df.loc[gleich, ["datum", spalte]].head(10))