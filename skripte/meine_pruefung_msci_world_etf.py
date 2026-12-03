import pandas as pd
from pathlib import Path
import re
from datetime import datetime

# 1. Excel-Datei einlesen
datei = Path("daten/roh/iShares-Core-MSCI-World-UCITS-ETF_fund.xlsx")

daten = pd.read_excel(
    datei,
    sheet_name="Historical NAVs",
    engine="openpyxl",
    header=None
)

print("=== MSCI WORLD ETF - DATENPRÜFUNG ===")

# 2. Datum und NAV aus den ersten zwei Spalten lesen
daten = daten.iloc[:, :2].copy()
daten.columns = ["datum_roh", "nav_roh"]

# Nur Zeilen mit Datumsangaben berücksichtigen
datumszeilen = daten["datum_roh"].astype(str).str.match(
    r"^\d{1,2}\."
)

daten = daten.loc[datumszeilen].copy()

# 3. Deutsche Datumsangaben umwandeln
monate = {
    "Jan": 1, "Feb": 2, "März": 3,
    "Apr": 4, "Mai": 5, "Juni": 6,
    "Juli": 7, "Aug": 8, "Sept": 9,
    "Okt": 10, "Nov": 11, "Dez": 12
}

def datum_umwandeln(wert):
    text = str(wert).strip()

    muster = re.fullmatch(
        r"(\d{1,2})\.([A-Za-zÄÖÜäöü]+)\.?(\d{4})",
        text
    )

    if not muster:
        return pd.NaT

    tag, monat, jahr = muster.groups()

    try:
        return pd.Timestamp(
            datetime(int(jahr), monate[monat], int(tag))
        )
    except (KeyError, ValueError):
        return pd.NaT

daten["datum"] = daten["datum_roh"].apply(datum_umwandeln)

# 4. NAV-Werte in Zahlen umwandeln
daten["nav"] = pd.to_numeric(
    daten["nav_roh"]
    .astype(str)
    .str.replace(".", "", regex=False)
    .str.replace(",", ".", regex=False),
    errors="coerce"
)

# 5. Anzahl der Beobachtungen
print("\nAnzahl der Beobachtungen:", len(daten))

# 6. Fehlende Werte
fehlende_daten = daten["datum"].isna().sum()
fehlende_nav = daten["nav"].isna().sum()

print("\nFehlende Datumswerte:", fehlende_daten)
print("Fehlende NAV-Werte:", fehlende_nav)

# 7. Doppelte Datumswerte
doppelte_daten = daten["datum"].dropna().duplicated().sum()

print("\nDoppelte Datumswerte:", doppelte_daten)

# 8. Ungültige NAV-Werte
ungueltige_nav = (
    daten["nav"].notna() & (daten["nav"] <= 0)
).sum()

print("\nUngültige NAV-Werte:", ungueltige_nav)

# 9. Zeitraum
print("\nZeitraum:")
print("Erstes Datum:", daten["datum"].min())
print("Letztes Datum:", daten["datum"].max())

# 10. Fehlende Werktage untersuchen
vorhandene_tage = pd.DatetimeIndex(
    daten["datum"].dropna().unique()
)

werktage = pd.date_range(
    start=daten["datum"].min(),
    end=daten["datum"].max(),
    freq="B"
)

fehlende_werktage = werktage.difference(vorhandene_tage)

print("\nWerktage ohne NAV:", len(fehlende_werktage))
print("Erste Werktage ohne NAV:", list(fehlende_werktage[:10]))

# 11. Prüfergebnisse speichern
ergebnis_ordner = Path("daten/pruefergebnisse")
ergebnis_ordner.mkdir(parents=True, exist_ok=True)

ergebnisse = pd.DataFrame({
    "Pruefung": [
        "Anzahl der Beobachtungen",
        "Fehlende Datumswerte",
        "Fehlende NAV-Werte",
        "Doppelte Datumswerte",
        "Ungueltige NAV-Werte",
        "Werktage ohne NAV"
    ],
    "Ergebnis": [
        len(daten),
        int(fehlende_daten),
        int(fehlende_nav),
        int(doppelte_daten),
        int(ungueltige_nav),
        len(fehlende_werktage)
    ]
})

ergebnisse.to_csv(
    ergebnis_ordner / "msci_world_etf_pruefergebnisse.csv",
    index=False,
    sep=";",
    encoding="utf-8-sig"
)

print("\n=== PRÜFUNG ABGESCHLOSSEN ===")
print("Prüfergebnisse wurden gespeichert!")


# === 12. FEHLENDE WERKTAGE IM PROJEKTZEITRAUM ===

projekt_start = "2017-08-17"
projekt_ende = "2026-09-30"

# ETF-Daten auf den Projektzeitraum begrenzen
projekt_daten = daten[
    daten["datum"].between(projekt_start, projekt_ende)
].copy()

# Alle Werktage im Projektzeitraum erstellen
werktage_projekt = pd.date_range(
    start=projekt_start,
    end=projekt_ende,
    freq="B"
)

# Vorhandene ETF-Daten ermitteln
vorhandene_tage_projekt = pd.DatetimeIndex(
    projekt_daten["datum"].dropna().unique()
)

# Fehlende Werktage identifizieren
fehlende_werktage_projekt = werktage_projekt.difference(
    vorhandene_tage_projekt
)

print("\n=== ETF - PROJEKTZEITRAUM ===")
print("Anzahl der Beobachtungen:", len(projekt_daten))

print("\nFehlende Werktage:", len(fehlende_werktage_projekt))

print("\nErste 20 fehlende Werktage:")
print(fehlende_werktage_projekt[:20])

# ETF-Beobachtungen am Wochenende prüfen
wochenend_daten = projekt_daten[
    projekt_daten["datum"].dt.day_of_week >= 5
]

print("\nETF-Beobachtungen am Wochenende:")
print(wochenend_daten[["datum", "nav"]].to_string(index=False))


# Alle fehlenden Werktage im Projektzeitraum anzeigen
print("\n=== ALLE FEHLENDEN ETF-WERKTAGE ===")

for datum in fehlende_werktage_projekt:
    print(datum.strftime("%Y-%m-%d"))