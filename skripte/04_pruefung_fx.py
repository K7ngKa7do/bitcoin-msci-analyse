import pandas as pd

fx = pd.read_csv("daten/gegenprobe/Bundesbank.csv", sep=";", encoding="utf-8-sig",
                 usecols=["TIME_PERIOD", "OBS_VALUE"], na_values=".")
fx = fx.rename(columns={"TIME_PERIOD": "datum", "OBS_VALUE": "usd_je_eur"})
fx["datum"] = pd.to_datetime(fx["datum"])

print(fx.shape)
print(fx.dtypes)
print(fx.head())

fenster = fx[(fx["datum"] >= "2017-08-17") & (fx["datum"] <= "2026-09-30")]
print("Tage im Zeitraum:", len(fenster))
print("Ohne Kurs im Zeitraum:", fenster["usd_je_eur"].isna().sum())
print(fenster["usd_je_eur"].describe())