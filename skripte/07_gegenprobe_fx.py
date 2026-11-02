import pandas as pd
from laden import fx_laden, fx_laden_bundesbank

ecb = fx_laden().rename(columns={"usd_je_eur": "usd_ecb"})
v = fx_laden_bundesbank().merge(ecb, on="datum", how="outer")
v = v[(v["datum"] >= "2017-08-17") & (v["datum"] <= "2026-09-30")]

nur_bbk = v["usd_je_eur"].notna() & v["usd_ecb"].isna()
nur_ecb = v["usd_je_eur"].isna() & v["usd_ecb"].notna()
beide = v.dropna()
abw = (beide["usd_je_eur"] - beide["usd_ecb"]).abs()

print("Tage mit Kurs bei beiden:", len(beide))
print("nur Bundesbank:", nur_bbk.sum())
print("nur EZB:", nur_ecb.sum())
print("größte Abweichung:", abw.max())
print("Tage mit Abweichung > 0:", (abw > 0).sum())