import pandas as pd
from pathlib import Path
from datetime import datetime, date
import re

# === 1. ETF-DATEN EINLESEN ===

datei = Path(
    "daten/roh/iShares-Core-MSCI-World-UCITS-ETF_fund.xlsx"
)

rohdaten = pd.read_excel(
    datei,
    sheet_name="Historical NAVs",
    header=None,
    engine="openpyxl"
)

# Die ersten beiden Spalten enthalten Datum und NAV
daten = rohdaten.iloc[:, :2].copy()
daten.columns = ["datum_roh", "nav_roh"]

# === 2. DATUMSWERTE VORBEREITEN ===

monate = {
    "Jan": 1,
    "Feb": 2,
    "Mär": 3,
    "März": 3,
    "Mrz": 3,
    "Mar": 3,
    "Apr": 4,
    "Mai": 5,
    "Jun": 6,
    "Juni": 6,
    "Jul": 7,
    "Juli": 7,
    "Aug": 8,
    "Sep": 9,
    "Sept": 9,
    "Okt": 10,
    "Oct": 10,
    "Nov": 11,
    "Dez": 12,
    "Dec": 12
}

def datum_umwandeln(wert):

    if isinstance(wert, (datetime, date, pd.Timestamp)):
        return pd.to_datetime(wert)

    text = str(wert).strip()

    muster = r"^(\d{1,2})\.\s*([A-Za-zÄÖÜäöüß]+)\.?\s*(\d{4})$"
    treffer = re.match(muster, text)

    if not treffer:
        return pd.NaT

    tag, monat, jahr = treffer.groups()

    if monat not in monate:
        return pd.NaT

    return pd.to_datetime(
        f"{jahr}-{monate[monat]:02d}-{int(tag):02d}",
        errors="coerce"
    )

daten["datum"] = daten["datum_roh"].apply(
    datum_umwandeln
)

# Zeilen ohne erkennbares Datum entfernen
daten = daten.dropna(subset=["datum"]).copy()

if daten.empty:
    raise ValueError("Keine ETF-Datumswerte erkannt!")

# === 3. NAV-WERTE IN ZAHLEN UMWANDELN ===

def nav_umwandeln(wert):

    if pd.isna(wert):
        return float("nan")

    text = str(wert).strip().replace(" ", "")

    # Deutsches Zahlenformat berücksichtigen
    if "," in text:
        text = text.replace(".", "").replace(",", ".")

    return pd.to_numeric(text, errors="coerce")

daten["nav"] = daten["nav_roh"].apply(
    nav_umwandeln
)

daten = daten.sort_values("datum").reset_index(drop=True)

# === 4. ALLGEMEINE INFORMATIONEN ===

print("=== MSCI WORLD ETF - DATENEXPLORATION ===")

print("\nAnzahl aller Beobachtungen:", len(daten))

print("Erstes Datum:", daten["datum"].min())
print("Letztes Datum:", daten["datum"].max())

print("Fehlende NAV-Werte:", daten["nav"].isna().sum())

# === 5. PROJEKTZEITRAUM AUSWÄHLEN ===

projekt_daten = daten[
    daten["datum"].between("2017-08-17", "2026-09-30")
].copy()

print("\n=== PROJEKTZEITRAUM ===")

print("Anzahl der Beobachtungen:", len(projekt_daten))

# === 6. NAV-WERTE UNTERSUCHEN ===

kleinster_nav = projekt_daten["nav"].min()
groesster_nav = projekt_daten["nav"].max()
durchschnittlicher_nav = projekt_daten["nav"].mean()

print("\n=== NAV-WERTE ===")

print("Kleinster NAV:", round(kleinster_nav, 2))
print("Groesster NAV:", round(groesster_nav, 2))
print("Durchschnittlicher NAV:", round(durchschnittlicher_nav, 2))

# === 7. TAGESRENDITE BERECHNEN ===

projekt_daten["tagesrendite"] = (
    projekt_daten["nav"].pct_change(fill_method=None) * 100
)

durchschnittliche_rendite = projekt_daten[
    "tagesrendite"
].mean()

groesste_steigerung = projekt_daten[
    "tagesrendite"
].max()

groesster_verlust = projekt_daten[
    "tagesrendite"
].min()

print("\n=== TAGESRENDITE ===")

print(
    "Durchschnittliche Tagesrendite (%):",
    round(durchschnittliche_rendite, 4)
)

print(
    "Groesste Tagessteigerung (%):",
    round(groesste_steigerung, 2)
)

print(
    "Groesster Tagesverlust (%):",
    round(groesster_verlust, 2)
)

# === 8. ERGEBNISSE SPEICHERN ===

ergebnis_ordner = Path("daten/pruefergebnisse")
ergebnis_ordner.mkdir(parents=True, exist_ok=True)

ergebnisse = pd.DataFrame({
    "Kennzahl": [
        "Anzahl Beobachtungen im Projektzeitraum",
        "Kleinster NAV",
        "Groesster NAV",
        "Durchschnittlicher NAV",
        "Durchschnittliche Tagesrendite Prozent",
        "Groesste Tagessteigerung Prozent",
        "Groesster Tagesverlust Prozent"
    ],
    "Wert": [
        len(projekt_daten),
        kleinster_nav,
        groesster_nav,
        durchschnittlicher_nav,
        durchschnittliche_rendite,
        groesste_steigerung,
        groesster_verlust
    ]
})

ergebnisse.to_csv(
    ergebnis_ordner / "etf_exploration.csv",
    index=False,
    sep=";",
    encoding="utf-8-sig"
)

print("\n=== EXPLORATION ABGESCHLOSSEN ===")
print("Ergebnisse wurden gespeichert!")