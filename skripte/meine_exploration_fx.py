import pandas as pd
from pathlib import Path

# === 1. EUR/USD-DATEN EINLESEN ===

datei = Path("daten/roh/Bundesbank.csv")

daten = pd.read_csv(
    datei,
    sep=";",
    dtype=str,
    keep_default_na=False
)

print("=== EUR/USD - DATENEXPLORATION ===")

# === 2. DATEN VORBEREITEN ===

# Datumswerte umwandeln
daten["datum"] = pd.to_datetime(
    daten["TIME_PERIOD"],
    format="%Y-%m-%d",
    errors="coerce"
)

# Wechselkurse in Zahlen umwandeln
# Ein einzelner Punkt bedeutet: kein Wechselkurs vorhanden
daten["wechselkurs"] = pd.to_numeric(
    daten["OBS_VALUE"].str.strip().replace(".", ""),
    errors="coerce"
)

daten = daten.sort_values("datum").reset_index(drop=True)

# === 3. ALLGEMEINE INFORMATIONEN ===

print("\n=== ALLGEMEINE INFORMATIONEN ===")

print("Anzahl aller Beobachtungen:", len(daten))

print("Erstes Datum:", daten["datum"].min())
print("Letztes Datum:", daten["datum"].max())

# === 4. PROJEKTZEITRAUM AUSWÄHLEN ===

projekt_daten = daten[
    daten["datum"].between("2017-08-17", "2026-09-30")
].copy()

if projekt_daten.empty:
    raise ValueError("Keine Daten im Projektzeitraum gefunden!")

print("\n=== PROJEKTZEITRAUM ===")

print("Anzahl der Beobachtungen:", len(projekt_daten))

# === 5. FEHLENDE WECHSELKURSE ===

fehlende_kurse = projekt_daten["wechselkurs"].isna().sum()

gueltige_kurse = projekt_daten.dropna(
    subset=["datum", "wechselkurs"]
).copy()

print("\n=== DATENVERFÜGBARKEIT ===")

print("Fehlende Wechselkurse:", fehlende_kurse)

print("Verfügbare Wechselkurse:", len(gueltige_kurse))

# === 6. WECHSELKURSE UNTERSUCHEN ===

kleinster_kurs = gueltige_kurse["wechselkurs"].min()
groesster_kurs = gueltige_kurse["wechselkurs"].max()
durchschnittlicher_kurs = gueltige_kurse["wechselkurs"].mean()

print("\n=== WECHSELKURSE ===")

print("Kleinster Wechselkurs:",
      round(kleinster_kurs, 4))

print("Groesster Wechselkurs:",
      round(groesster_kurs, 4))

print("Durchschnittlicher Wechselkurs:",
      round(durchschnittlicher_kurs, 4))

# === 7. VERÄNDERUNG DER WECHSELKURSE ===

# Veränderung gegenüber dem letzten verfügbaren Referenzkurs
# Wochenenden und Feiertage ohne Wechselkurs werden übersprungen

gueltige_kurse["veraenderung_prozent"] = (
    gueltige_kurse["wechselkurs"].pct_change(
        fill_method=None
    ) * 100
)

durchschnittliche_veraenderung = (
    gueltige_kurse["veraenderung_prozent"].mean()
)

groesste_steigerung = (
    gueltige_kurse["veraenderung_prozent"].max()
)

groesster_rueckgang = (
    gueltige_kurse["veraenderung_prozent"].min()
)

print("\n=== WECHSELKURSVERÄNDERUNGEN ===")

print(
    "Durchschnittliche Veränderung (%):",
    round(durchschnittliche_veraenderung, 4)
)

print(
    "Groesste Steigerung (%):",
    round(groesste_steigerung, 2)
)

print(
    "Groesster Rueckgang (%):",
    round(groesster_rueckgang, 2)
)

# === 8. ERGEBNISSE SPEICHERN ===

ergebnis_ordner = Path("daten/pruefergebnisse")

ergebnis_ordner.mkdir(
    parents=True,
    exist_ok=True
)

ergebnisse = pd.DataFrame({
    "Kennzahl": [
        "Anzahl Beobachtungen im Projektzeitraum",
        "Fehlende Wechselkurse",
        "Verfuegbare Wechselkurse",
        "Kleinster Wechselkurs",
        "Groesster Wechselkurs",
        "Durchschnittlicher Wechselkurs",
        "Durchschnittliche Veraenderung Prozent",
        "Groesste Steigerung Prozent",
        "Groesster Rueckgang Prozent"
    ],

    "Wert": [
        len(projekt_daten),
        int(fehlende_kurse),
        len(gueltige_kurse),
        kleinster_kurs,
        groesster_kurs,
        durchschnittlicher_kurs,
        durchschnittliche_veraenderung,
        groesste_steigerung,
        groesster_rueckgang
    ]
})

ergebnisse.to_csv(
    ergebnis_ordner / "eur_usd_exploration.csv",
    index=False,
    sep=";",
    encoding="utf-8-sig"
)

print("\n=== EXPLORATION ABGESCHLOSSEN ===")

print("Ergebnisse wurden gespeichert!")