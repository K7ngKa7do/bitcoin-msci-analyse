import json
import urllib.request
import pandas as pd
from laden import etf_laden

url = "https://www.gov.uk/bank-holidays.json"
with urllib.request.urlopen(url) as antwort:
    daten = json.load(antwort)

feiertage = pd.to_datetime([e["date"] for e in daten["england-and-wales"]["events"]])
print("Feiertage von", feiertage.min().date(), "bis", feiertage.max().date())

etf = etf_laden()
gleich = etf["nav_usd"].diff() == 0
tage = etf.loc[gleich, "datum"]

print("Tage mit gleichem NAV:", len(tage))
print("davon englische Feiertage:", tage.isin(feiertage).sum())
print("nicht auf Feiertag:", (~tage.isin(feiertage)).sum())