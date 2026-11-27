import xml.etree.ElementTree as ET
import re
import pandas as pd

URI = "urn:schemas-microsoft-com:office:spreadsheet"
NS = {"ss": URI}

baum = ET.parse("daten/roh/iShares-Core-MSCI-World-UCITS-ETF_fund.xls")
blaetter = baum.getroot().findall("ss:Worksheet", NS)

for blatt in blaetter:
    print(blatt.get("{" + URI + "}Name"))

nav = [b for b in blaetter if b.get("{" + URI + "}Name") == "Historical NAVs"][0]

zeilen = []
for zeile in nav.findall(".//ss:Row", NS):
    zeilen.append([d.text for d in zeile.findall(".//ss:Data", NS)])

print(len(zeilen))
print(zeilen[:4])
print(zeilen[-4:])

daten = [z for z in zeilen if len(z) == 2]
rest = [z for z in zeilen if len(z) != 2]
print("Datenzeilen:", len(daten), "| andere Zeilen:", len(rest))

monate = sorted({re.sub(r"[\d.]", "", z[0]) for z in daten})
print(monate)

MONAT = {"Jan": 1, "Feb": 2, "März": 3, "Apr": 4, "Mai": 5, "Juni": 6,
         "Juli": 7, "Aug": 8, "Sept": 9, "Okt": 10, "Nov": 11, "Dez": 12}


def datum_lesen(text):
    tag, rest = text.split(".", 1)
    monat = re.sub(r"[\d.]", "", rest)
    jahr = re.sub(r"\D", "", rest)
    return pd.Timestamp(int(jahr), MONAT[monat], int(tag))


etf = pd.DataFrame({"datum": [datum_lesen(z[0]) for z in daten],
                    "nav_usd": [float(z[1].replace(",", ".")) for z in daten]})
etf = etf.sort_values("datum").reset_index(drop=True)

print(etf.shape)
print(etf.dtypes)
print(etf.head(3))
print(etf.tail(3))
print("Doppelte Tage:", etf["datum"].duplicated().sum())

fenster = etf[(etf["datum"] >= "2017-08-17") & (etf["datum"] <= "2026-09-30")]
print("Tage im Fenster:", len(fenster))

wochentag = fenster["datum"].dt.day_of_week
print("Wochenend-Einträge:", (wochentag >= 5).sum())
print(fenster[wochentag >= 5])

luecken = fenster["datum"].diff().dt.days
print(luecken.value_counts().sort_index())

print("NAV unverändert zum Vortag:", (fenster["nav_usd"].diff() == 0).sum())