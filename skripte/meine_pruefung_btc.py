import pandas as pd
from pathlib import Path

# Ordner mit den Bitcoin-Rohdaten
ordner = Path("daten/roh/binance_btcusdt")

# Alle monatlichen CSV-Dateien suchen
dateien = sorted(ordner.glob("BTCUSDT-1d-????-??.csv"))

# Spaltennamen festlegen
spalten = [
    "open_time", "open", "high", "low", "close", "volume",
    "close_time", "quote_volume", "trades",
    "taker_buy_base", "taker_buy_quote", "ignore"
]

# Alle Dateien einlesen
tabellen = []

for datei in dateien:
    tabelle = pd.read_csv(datei, header=None, names=spalten)
    tabellen.append(tabelle)

if not tabellen:
    raise FileNotFoundError("Keine Bitcoin-CSV-Dateien gefunden!")

# Alle Monatsdaten zusammenführen
daten = pd.concat(tabellen, ignore_index=True)

print("=== BITCOIN-DATENPRÜFUNG ===")

# 1. Anzahl der Dateien und Beobachtungen
print("Anzahl der Dateien:", len(dateien))
print("Anzahl der Zeilen:", len(daten))
print("Anzahl der Spalten:", len(daten.columns))

# 2. Fehlende Werte
print("\nFehlende Werte pro Spalte:")
print(daten.isna().sum())

# 3. Doppelte Zeitstempel
print("\nDoppelte Zeitstempel:")
print(daten["open_time"].duplicated().sum())

# 4. Zeitstempel in Datumswerte umwandeln
# Binance verwendet in älteren Daten Millisekunden,
# in neueren Daten teilweise Mikrosekunden.
zeitstempel = pd.to_numeric(daten["open_time"], errors="coerce")

# Zeitstempel in UTC-Datumswerte umwandeln
ms = zeitstempel < 10**14
us = zeitstempel >= 10**14

datum_ms = pd.to_datetime(
    zeitstempel.where(ms),
    unit="ms",
    utc=True,
    errors="coerce"
)

datum_us = pd.to_datetime(
    zeitstempel.where(us),
    unit="us",
    utc=True,
    errors="coerce"
)

daten["datum"] = datum_ms.fillna(datum_us)

# 5. Zeitraum
print("\nZeitraum:")
print("Erstes Datum:", daten["datum"].min())
print("Letztes Datum:", daten["datum"].max())

# 6. Fehlende Tage
tage = pd.DatetimeIndex(daten["datum"].dropna().dt.normalize().unique())

alle_tage = pd.date_range(
    start=tage.min(),
    end=tage.max(),
    freq="D",
    tz="UTC"
)

fehlende_tage = alle_tage.difference(tage)

print("\nAnzahl fehlender Tage:", len(fehlende_tage))
print("Erste fehlende Tage:", list(fehlende_tage[:10]))

# 7. Ungültige Preise
preise = ["open", "high", "low", "close"]

for spalte in preise:
    daten[spalte] = pd.to_numeric(daten[spalte], errors="coerce")

ungueltige_preise = daten[preise].isna().any(axis=1) | (
    daten[preise] <= 0
).any(axis=1)

print("\nZeilen mit ungültigen Preisen:", ungueltige_preise.sum())

print("\n=== PRÜFUNG ABGESCHLOSSEN ===")

# OHLC-Werte auf Plausibilität prüfen: O = Open : prix d'ouverture.
#H = High : prix maximum.
#L = Low : prix minimum.
#C = Close : prix de clôture.
fehlerhafte_ohlc = (
    (daten["high"] < daten["low"])
    | (daten["open"] > daten["high"])
    | (daten["open"] < daten["low"])
    | (daten["close"] > daten["high"])
    | (daten["close"] < daten["low"])
)

print("\nAnzahl unplausibler OHLC-Zeilen:")
print(fehlerhafte_ohlc.sum())
print("\nKleinster Schlusskurs:", daten["close"].min())

# Prüfergebnisse speichern

ergebnis_ordner = Path("daten/pruefergebnisse")
ergebnis_ordner.mkdir(parents=True, exist_ok=True)

ergebnisse = {
    "Pruefung": [
        "Anzahl der Dateien",
        "Anzahl der Zeilen",
        "Fehlende Werte",
        "Doppelte Zeitstempel",
        "Fehlende Tage",
        "Ungueltige Preise",
        "Unplausible OHLC-Zeilen"
    ],
    "Ergebnis": [
        len(dateien),
        len(daten),
        int(daten[spalten].isna().sum().sum()),
        int(daten["open_time"].duplicated().sum()),
        len(fehlende_tage),
        int(ungueltige_preise.sum()),
        int(fehlerhafte_ohlc.sum())
    ]
}

ergebnis_tabelle = pd.DataFrame(ergebnisse)

ergebnis_tabelle.to_csv(
    ergebnis_ordner / "bitcoin_pruefergebnisse.csv",
    index=False,
    sep=";",
    encoding="utf-8-sig"
)

print("\nPrüfergebnisse wurden gespeichert!")
