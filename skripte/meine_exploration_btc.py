import pandas as pd
from pathlib import Path

# === 1. BITCOIN-DATEN EINLESEN ===

ordner = Path("daten/roh/binance_btcusdt")
dateien = sorted(ordner.glob("BTCUSDT-1d-????-??.csv"))

spalten = [
    "open_time", "open", "high", "low", "close", "volume",
    "close_time", "quote_volume", "trades",
    "taker_buy_base", "taker_buy_quote", "ignore"
]

if not dateien:
    raise FileNotFoundError("Keine Bitcoin-Dateien gefunden!")

tabellen = []

for datei in dateien:
    tabelle = pd.read_csv(datei, header=None, names=spalten)
    tabellen.append(tabelle)

daten = pd.concat(tabellen, ignore_index=True)

# === 2. DATUM UND PREISE VORBEREITEN ===

zeitstempel = pd.to_numeric(daten["open_time"], errors="coerce")

datum_ms = pd.to_datetime(
    zeitstempel.where(zeitstempel < 10**14),
    unit="ms",
    utc=True,
    errors="coerce"
)

datum_us = pd.to_datetime(
    zeitstempel.where(zeitstempel >= 10**14),
    unit="us",
    utc=True,
    errors="coerce"
)

daten["datum"] = datum_ms.fillna(datum_us)

daten["close"] = pd.to_numeric(
    daten["close"], errors="coerce"
)

daten["volume"] = pd.to_numeric(
    daten["volume"], errors="coerce"
)

daten = daten.sort_values("datum").reset_index(drop=True)

print("=== BITCOIN - DATENEXPLORATION ===")

# === 3. ALLGEMEINE INFORMATIONEN ===

print("\nAnzahl der Dateien:", len(dateien))
print("Anzahl der Beobachtungen:", len(daten))

print("\nErstes Datum:", daten["datum"].min())
print("Letztes Datum:", daten["datum"].max())

# === 4. SCHLUSSKURSE UNTERSUCHEN ===

kleinster_kurs = daten["close"].min()
groesster_kurs = daten["close"].max()
durchschnittlicher_kurs = daten["close"].mean()

print("\n=== SCHLUSSKURSE ===")

print("Kleinster Schlusskurs:", kleinster_kurs)
print("Groesster Schlusskurs:", groesster_kurs)
print("Durchschnittlicher Schlusskurs:", round(durchschnittlicher_kurs, 2))

# === 5. HANDELSVOLUMEN UNTERSUCHEN ===

durchschnittliches_volumen = daten["volume"].mean()

print("\n=== HANDELSVOLUMEN ===")

print("Durchschnittliches Handelsvolumen (BTC):",
      round(durchschnittliches_volumen, 2))

# === 6. TAGESRENDITE BERECHNEN ===

daten["tagesrendite"] = daten["close"].pct_change() * 100

durchschnittliche_rendite = daten["tagesrendite"].mean()
groesste_steigerung = daten["tagesrendite"].max()
groesster_verlust = daten["tagesrendite"].min()

print("\n=== TAGESRENDITE ===")

print("Durchschnittliche Tagesrendite (%):",
      round(durchschnittliche_rendite, 4))

print("Groesste Tagessteigerung (%):",
      round(groesste_steigerung, 2))

print("Groesster Tagesverlust (%):",
      round(groesster_verlust, 2))

# === 7. ERGEBNISSE SPEICHERN ===

ergebnis_ordner = Path("daten/pruefergebnisse")
ergebnis_ordner.mkdir(parents=True, exist_ok=True)

ergebnisse = pd.DataFrame({
    "Kennzahl": [
        "Anzahl der Beobachtungen",
        "Kleinster Schlusskurs",
        "Groesster Schlusskurs",
        "Durchschnittlicher Schlusskurs",
        "Durchschnittliches Handelsvolumen BTC",
        "Durchschnittliche Tagesrendite Prozent",
        "Groesste Tagessteigerung Prozent",
        "Groesster Tagesverlust Prozent"
    ],
    "Wert": [
        len(daten),
        kleinster_kurs,
        groesster_kurs,
        durchschnittlicher_kurs,
        durchschnittliches_volumen,
        durchschnittliche_rendite,
        groesste_steigerung,
        groesster_verlust
    ]
})

ergebnisse.to_csv(
    ergebnis_ordner / "bitcoin_exploration.csv",
    index=False,
    sep=";",
    encoding="utf-8-sig"
)

print("\n=== EXPLORATION ABGESCHLOSSEN ===")
print("Ergebnisse wurden gespeichert!")