import glob
import pandas as pd
from laden import etf_laden

pfad = glob.glob("daten/gegenprobe/990100*.xlsx")[0]
m = pd.read_excel(pfad, skiprows=5, usecols="A:B")
m.columns = ["datum", "msci"]
m["datum"] = pd.to_datetime(m["datum"])
m["monat"] = m["datum"].dt.to_period("M")

e = etf_laden()
e["monat"] = e["datum"].dt.to_period("M")
e_ende = e.groupby("monat")["nav_usd"].last().reset_index()

v = m.merge(e_ende, on="monat")
v = v[(v["datum"] >= "2017-08-01") & (v["datum"] <= "2026-09-30")].copy()
v["r_msci"] = v["msci"].pct_change()
v["r_etf"] = v["nav_usd"].pct_change()
v["diff"] = v["r_etf"] - v["r_msci"]

print("Monate:", v["diff"].notna().sum())
print("Korrelation:", v["r_etf"].corr(v["r_msci"]))
print("mittlere Differenz pro Monat:", v["diff"].mean())
print("größte Abweichung:", v["diff"].abs().max())
print("Gesamtrendite ETF:", (1 + v["r_etf"]).prod() - 1)
print("Gesamtrendite MSCI Net:", (1 + v["r_msci"]).prod() - 1)