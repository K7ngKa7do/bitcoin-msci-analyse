import pandas as pd
from laden import btc_laden

g = pd.read_csv("daten/gegenprobe/BTCUSDT_1d_2017-08_2026-09.csv")
ms = g["open_time"].where(g["open_time"] < 10**15, g["open_time"] // 1000)
g["datum"] = pd.to_datetime(ms, unit="ms")
g = g[["datum", "close"]].rename(columns={"close": "btc_gegenprobe"})

v = btc_laden().merge(g, on="datum", how="outer")

nur_haupt = v["btc_usd"].notna() & v["btc_gegenprobe"].isna()
nur_gegen = v["btc_usd"].isna() & v["btc_gegenprobe"].notna()
beide = v.dropna()
abw = (beide["btc_usd"] - beide["btc_gegenprobe"]).abs()

print("Tage in beiden:", len(beide))
print("nur Hauptdaten:", nur_haupt.sum())
print("nur Gegenprobe:", nur_gegen.sum())
print("größte Abweichung:", abw.max())
print("Tage mit Abweichung > 0:", (abw > 0).sum())