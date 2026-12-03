import pandas as pd
from pathlib import Path
from laden import btc_laden, etf_laden

print("=== DATENBEREINIGUNG - ÜBERSCHNEIDUNG ===")

# 1. Bitcoin und ETF laden
bitcoin = btc_laden()
etf = etf_laden()

# 2. EUR/USD aus der Bundesbank-Datei laden
wechselkurse = pd.read_csv(
    "daten/roh/Bundesbank.csv",
    sep=";",
    usecols=["TIME_PERIOD", "OBS_VALUE"],
    na_values="."
)

wechselkurse["datum"] = pd.to_datetime(
    wechselkurse["TIME_PERIOD"]
)

wechselkurse["usd_je_eur"] = pd.to_numeric(
    wechselkurse["OBS_VALUE"],
    errors="coerce"
)

wechselkurse = wechselkurse[["datum", "usd_je_eur"]]

# 3. Projektzeitraum auswählen
etf = etf[
    etf["datum"].between("2017-08-17", "2026-09-30")
].copy()

# 4. ETF-Wochenenddaten zunächst ausschließen
etf = etf[etf["datum"].dt.day_of_week < 5]

# 5. Daten anhand des Datums zusammenführen
gemeinsame_tabelle = (
    etf.merge(wechselkurse, on="datum", how="left")
       .merge(bitcoin, on="datum", how="left")
)

# 6. Fehlende Werte prüfen
print("\nETF-Beobachtungen:", len(gemeinsame_tabelle))

print(
    "Ohne Wechselkurs:",
    gemeinsame_tabelle["usd_je_eur"].isna().sum()
)

print(
    "Ohne Bitcoin-Kurs:",
    gemeinsame_tabelle["btc_usd"].isna().sum()
)

# 7. Nur vollständig verfügbare Beobachtungen auswählen
vollstaendige_daten = gemeinsame_tabelle.dropna(
    subset=["nav_usd", "usd_je_eur", "btc_usd"]
).copy()

print("\nGemeinsame Beobachtungen:", len(vollstaendige_daten))

# 8. Ergebnisse speichern
ordner = Path("daten/pruefergebnisse")
ordner.mkdir(parents=True, exist_ok=True)

vollstaendige_daten.to_csv(
    ordner / "gemeinsame_daten.csv",
    index=False,
    sep=";",
    encoding="utf-8-sig"
)

print("\n=== ÜBERSCHNEIDUNG ABGESCHLOSSEN ===")


# === FEHLENDE WECHSELKURSE UNTERSUCHEN ===

fehlende_wechselkurse = gemeinsame_tabelle[
    gemeinsame_tabelle["usd_je_eur"].isna()
]

print("\n=== 8 ETF-TAGE OHNE WECHSELKURS ===")

print(
    fehlende_wechselkurse[
        ["datum", "nav_usd", "btc_usd", "usd_je_eur"]
    ].to_string(index=False)
)

# === KONTROLLE DER GEMEINSAMEN DATEN ===

print("\n=== KONTROLLE DER GEMEINSAMEN DATEN ===")

print("Anzahl der Beobachtungen:", len(vollstaendige_daten))

print(
    "Doppelte Datumswerte:",
    vollstaendige_daten["datum"].duplicated().sum()
)

spalten = ["btc_usd", "nav_usd", "usd_je_eur"]

print(
    "Fehlende Werte:",
    vollstaendige_daten[spalten].isna().sum().sum()
)

print(
    "Ungueltige Werte:",
    (vollstaendige_daten[spalten] <= 0).sum().sum()
)