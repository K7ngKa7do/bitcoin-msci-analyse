from laden import fx_laden, etf_laden

for name, df, spalte in [("FX", fx_laden(), "usd_je_eur"), ("ETF", etf_laden(), "nav_usd")]:
    gleich = df[spalte].diff() == 0
    tage = df.loc[gleich]
    print(name)
    print("Pro Jahr:")
    print(tage["datum"].dt.year.value_counts().sort_index())
    print("Pro Wochentag:")
    print(tage["datum"].dt.day_name().value_counts())