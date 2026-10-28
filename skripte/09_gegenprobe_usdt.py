import pandas as pd
from laden import fx_laden

e = pd.read_csv("daten/gegenprobe/EURUSDT_1d_2020-01_2026-09.csv")
ms = e["open_time"].where(e["open_time"] < 10**15, e["open_time"] // 1000)
e["datum"] = pd.to_datetime(ms, unit="ms")
e = e[["datum", "close"]].rename(columns={"close": "eurusdt"})

v = fx_laden().merge(e, on="datum", how="inner").dropna()
v["rel"] = v["eurusdt"] / v["usd_je_eur"] - 1

print("Tage:", len(v))
print("Mittelwert:", v["rel"].mean())
print("Median:", v["rel"].median())
print("Standardabweichung:", v["rel"].std())
print(v.loc[v["rel"].abs().nlargest(5).index, ["datum", "usd_je_eur", "eurusdt", "rel"]])