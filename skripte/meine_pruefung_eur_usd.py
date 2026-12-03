import pandas as pd
from pathlib import Path

# === 1. WECHSELKURSDATEN EINLESEN ===

datei = Path("daten/roh/Bundesbank.csv")

daten = pd.read_csv(
    datei,
    sep=";",
    dtype=str,
    keep_default_na=False
)

print("=== EUR/USD - DATENPRÜFUNG ===")

# === 2. DATEN VORBEREITEN ===

# Datumswerte umwandeln
daten["datum"] = pd.to_datetime(
    daten["TIME_PERIOD"],
    format="%Y-%m-%d",
    errors="coerce"
)

# Wechselkurse in Zahlen umwandeln
# Ein Punkt (.) steht für einen fehlenden Wechselkurs
daten["wechselkurs"] = pd.to_numeric(
    daten["OBS_VALUE"].str.strip().replace(".", ""),
    errors="coerce"
)

# === 3. ANZAHL DER BEOBACHTUNGEN ===

print("\nAnzahl der Beobachtungen:", len(daten))

# === 4. FEHLENDE WERTE PRÜFEN ===

fehlende_daten = daten["datum"].isna().sum()
fehlende_kurse = daten["wechselkurs"].isna().sum()

print("\nFehlende Datumswerte:", fehlende_daten)
print("Fehlende Wechselkurse:", fehlende_kurse)

# === 5. DOPPELTE DATUMSWERTE PRÜFEN ===

doppelte_daten = daten["datum"].dropna().duplicated().sum()

print("\nDoppelte Datumswerte:", doppelte_daten)

# === 6. UNGÜLTIGE WECHSELKURSE PRÜFEN ===

ungueltige_kurse = (
    daten["wechselkurs"].notna()
    & (daten["wechselkurs"] <= 0)
).sum()

print("\nUngültige Wechselkurse:", ungueltige_kurse)

# === 7. ZEITRAUM PRÜFEN ===

print("\nZeitraum:")
print("Erstes Datum:", daten["datum"].min())
print("Letztes Datum:", daten["datum"].max())

# === 8. FEHLENDE KURSE NACH WOCHENTAGEN ===

wochenende = daten["datum"].dt.dayofweek >= 5

fehlende_wochenenden = (
    wochenende & daten["wechselkurs"].isna()
).sum()

fehlende_werktage = (
    (~wochenende)
    & daten["datum"].notna()
    & daten["wechselkurs"].isna()
).sum()

print("\nFehlende Kurse am Wochenende:", fehlende_wochenenden)
print("Fehlende Kurse an Werktagen:", fehlende_werktage)

# === 9. PROJEKTZEITRAUM PRÜFEN ===

projekt_daten = daten[
    daten["datum"].between("2017-08-17", "2026-09-30")
]

print("\n=== PROJEKTZEITRAUM ===")
print("Anzahl der Beobachtungen:", len(projekt_daten))
print(
    "Fehlende Wechselkurse:",
    projekt_daten["wechselkurs"].isna().sum()
)

# === 10. PRÜFERGEBNISSE SPEICHERN ===

ergebnis_ordner = Path("daten/pruefergebnisse")
ergebnis_ordner.mkdir(parents=True, exist_ok=True)

ergebnisse = pd.DataFrame({
    "Pruefung": [
        "Anzahl der Beobachtungen",
        "Fehlende Datumswerte",
        "Fehlende Wechselkurse",
        "Doppelte Datumswerte",
        "Ungueltige Wechselkurse",
        "Fehlende Kurse am Wochenende",
        "Fehlende Kurse an Werktagen",
        "Beobachtungen im Projektzeitraum",
        "Fehlende Kurse im Projektzeitraum"
    ],
    "Ergebnis": [
        len(daten),
        int(fehlende_daten),
        int(fehlende_kurse),
        int(doppelte_daten),
        int(ungueltige_kurse),
        int(fehlende_wochenenden),
        int(fehlende_werktage),
        len(projekt_daten),
        int(projekt_daten["wechselkurs"].isna().sum())
    ]
})

ergebnisse.to_csv(
    ergebnis_ordner / "eur_usd_pruefergebnisse.csv",
    index=False,
    sep=";",
    encoding="utf-8-sig"
)

print("\n=== PRÜFUNG ABGESCHLOSSEN ===")
print("Prüfergebnisse wurden gespeichert!")

# Fehlende Wechselkurse an Werktagen im Projektzeitraum anzeigen

fehlende_werktage_projekt = projekt_daten[
    (projekt_daten["datum"].dt.day_of_week < 5)
    & (projekt_daten["wechselkurs"].isna())
]

print("\nErste fehlende Werktage im Projektzeitraum:")
print(fehlende_werktage_projekt["datum"].head(15))


print("\n=== FEHLENDE WERKTAGE IM PROJEKTZEITRAUM ===")
print("Anzahl:", len(fehlende_werktage_projekt))

# Alle fehlenden Werktage im Projektzeitraum anzeigen
print("\n=== ALLE FEHLENDEN WERKTAGE ===")
print(fehlende_werktage_projekt["datum"].dt.strftime("%Y-%m-%d").to_string(index=False))