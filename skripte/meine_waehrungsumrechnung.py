from laden import btc_laden, etf_laden, fx_laden

print("=== WÄHRUNGSUMRECHNUNG IN EUR ===")

# 1. Daten laden
bitcoin = btc_laden()
etf = etf_laden()
wechselkurse = fx_laden()

# 2. Geladene Daten kontrollieren
print("\n=== BITCOIN ===")
print(bitcoin.head())
print("Anzahl:", len(bitcoin))

print("\n=== MSCI WORLD ETF ===")
print(etf.head())
print("Anzahl:", len(etf))

print("\n=== WECHSELKURSE (EZB) ===")
print(wechselkurse.head())
print("Anzahl:", len(wechselkurse))

# 3. Projektzeitraum festlegen

START = "2017-08-17"
ENDE = "2026-09-30"

# 4. Daten auf den Projektzeitraum begrenzen

bitcoin = bitcoin[
    bitcoin["datum"].between(START, ENDE)
].copy()

etf = etf[
    etf["datum"].between(START, ENDE)
].copy()

wechselkurse = wechselkurse[
    wechselkurse["datum"].between(START, ENDE)
].copy()

# 5. Projektzeitraum kontrollieren

print("\n=== PROJEKTZEITRAUM ===")

print("Startdatum:", START)
print("Enddatum:", ENDE)

print("\nBitcoin-Beobachtungen:", len(bitcoin))
print("ETF-Beobachtungen:", len(etf))
print("Wechselkurs-Beobachtungen:", len(wechselkurse))

print("\n=== ZEITRAUM DER DATENQUELLEN ===")

print("Bitcoin:", bitcoin["datum"].min(), 
      "bis", bitcoin["datum"].max())

print("ETF:", etf["datum"].min(), 
      "bis", etf["datum"].max())

print("EZB:", wechselkurse["datum"].min(), 
      "bis", wechselkurse["datum"].max())
# 6. Datenqualität kontrollieren

print("\n=== DATENQUALITÄT KONTROLLIEREN ===")

for name, tabelle, kursspalte in [
    ("Bitcoin", bitcoin, "btc_usd"),
    ("MSCI World ETF", etf, "nav_usd"),
    ("EZB", wechselkurse, "usd_je_eur")
]:

    print("\n---", name, "---")

    print("Anzahl der Beobachtungen:", len(tabelle))

    print(
        "Fehlende Werte:",
        tabelle.isna().sum().sum()
    )

    print(
        "Doppelte Datumswerte:",
        tabelle["datum"].duplicated().sum()
    )

    print(
        "Ungueltige Kurswerte:",
        (tabelle[kursspalte] <= 0).sum()
    )

    print(
        "Wochenendbeobachtungen:",
        (tabelle["datum"].dt.day_of_week >= 5).sum()
    )

    # 7. ETF-Wochenendbeobachtungen untersuchen

print("\n=== ETF-WOCHENENDBEOBACHTUNGEN ===")

etf_wochenende = etf[
    etf["datum"].dt.day_of_week >= 5
].copy()

print(etf_wochenende.to_string(index=False))

print("\nAnzahl:", len(etf_wochenende))

# 8. Variante A - Gemeinsame Handelstage

print("\n=== VARIANTE A - GEMEINSAME HANDELSTAGE ===")

# ETF-Wochenendbeobachtungen ausschließen
etf_handelstage = etf[
    etf["datum"].dt.day_of_week < 5
].copy()

# Gemeinsame Beobachtungstage ermitteln
variante_a = (
    bitcoin.merge(etf_handelstage, on="datum", how="inner")
           .merge(wechselkurse, on="datum", how="inner")
)

# Daten chronologisch sortieren
variante_a = variante_a.sort_values("datum").reset_index(drop=True)

# Umrechnung der Kurse in EUR
variante_a["btc_eur"] = (
    variante_a["btc_usd"] / variante_a["usd_je_eur"]
)

variante_a["etf_eur"] = (
    variante_a["nav_usd"] / variante_a["usd_je_eur"]
)

# Ergebnisse anzeigen
print("\nAnzahl gemeinsamer Beobachtungen:", len(variante_a))

print("\nErste fünf Beobachtungen:")
print(variante_a.head().to_string(index=False))

print("\nLetzte fünf Beobachtungen:")
print(variante_a.tail().to_string(index=False))

print("\nFehlende Werte:", variante_a.isna().sum().sum())

print("\n=== VARIANTE A ABGESCHLOSSEN ===")

# 9. Variante B - Vortageskurs auffüllen

print("\n=== VARIANTE B - VORTAGESKURS AUFFÜLLEN ===")

# Alle Bitcoin-Beobachtungen behalten
variante_b = (
    bitcoin.merge(etf_handelstage, on="datum", how="left")
           .merge(wechselkurse, on="datum", how="left")
)

# Daten chronologisch sortieren
variante_b = variante_b.sort_values("datum").reset_index(drop=True)

# Fehlende Werte vor dem Auffüllen kontrollieren
print("\nFehlende ETF-Kurse vor dem Auffüllen:",
      variante_b["nav_usd"].isna().sum())

print("Fehlende Wechselkurse vor dem Auffüllen:",
      variante_b["usd_je_eur"].isna().sum())

# Fehlende Wechselkurse mit dem letzten verfügbaren Wert auffüllen
variante_b["usd_je_eur"] = variante_b["usd_je_eur"].ffill()

# Bitcoin-Kurse in EUR umrechnen
variante_b["btc_eur"] = (
    variante_b["btc_usd"] / variante_b["usd_je_eur"]
)

# ETF-Kurse in EUR umrechnen
variante_b["etf_eur"] = (
    variante_b["nav_usd"] / variante_b["usd_je_eur"]
)

# Fehlende ETF-Kurse in EUR auffüllen
variante_b["etf_eur"] = variante_b["etf_eur"].ffill()

# Ergebnisse kontrollieren
print("\nAnzahl der Beobachtungen:", len(variante_b))

print("\nErste zehn Beobachtungen:")
print(variante_b.head(10).to_string(index=False))

print("\nLetzte fünf Beobachtungen:")
print(variante_b.tail().to_string(index=False))

print("\nFehlende EUR-Kurse:",
      variante_b[["btc_eur", "etf_eur"]].isna().sum().sum())

print("Wochenendbeobachtungen:",
      (variante_b["datum"].dt.day_of_week >= 5).sum())

print("\n=== VARIANTE B ABGESCHLOSSEN ===")


# 10. Varianten A und B speichern

from pathlib import Path

print("\n=== ERGEBNISSE SPEICHERN ===")

# Ausgabeordner erstellen
ausgabeordner = Path("daten/aufbereitet")
ausgabeordner.mkdir(parents=True, exist_ok=True)

# Variante A speichern
variante_a.to_csv(
    ausgabeordner / "variante_a.csv",
    index=False,
    sep=";",
    encoding="utf-8-sig"
)

print("Variante A erfolgreich gespeichert.")

# Variante B speichern
variante_b.to_csv(
    ausgabeordner / "variante_b.csv",
    index=False,
    sep=";",
    encoding="utf-8-sig"
)

print("Variante B erfolgreich gespeichert.")

# Speicherort anzeigen
print("\nSpeicherort:", ausgabeordner.resolve())

print("\n=== SPEICHERUNG ABGESCHLOSSEN ===")



# 11. Variante C - Wochendurchschnitt

print("\n=== VARIANTE C - WOCHENDURCHSCHNITT ===")

# Datengrundlage kopieren
wochendaten = variante_b.copy()

# Künstlich ergänzte ETF-Kurse ausschließen
wochendaten.loc[
    wochendaten["nav_usd"].isna(), "etf_eur"
] = float("nan")

# Wöchentliche Durchschnittskurse berechnen
variante_c = (
    wochendaten.set_index("datum")
    .resample("W-SUN")
    .agg(
        btc_eur=("btc_eur", "mean"),
        etf_eur=("etf_eur", "mean"),
        btc_beobachtungen=("btc_eur", "count"),
        etf_beobachtungen=("etf_eur", "count")
    )
    .reset_index()
)

# Nur vollständige Bitcoin-Wochen mit ETF-Kursen behalten
variante_c = variante_c[
    (variante_c["btc_beobachtungen"] == 7) &
    (variante_c["etf_beobachtungen"] > 0)
].copy()

# Ergebnisse anzeigen
print("\nAnzahl der Wochen:", len(variante_c))

print("\nErste fünf Wochen:")
print(variante_c.head().to_string(index=False))

print("\nLetzte fünf Wochen:")
print(variante_c.tail().to_string(index=False))

print("\nFehlende EUR-Kurse:",
      variante_c[["btc_eur", "etf_eur"]].isna().sum().sum())

print("\n=== VARIANTE C ABGESCHLOSSEN ===")


# 12. Variante C speichern

variante_c.to_csv(
    ausgabeordner / "variante_c.csv",
    index=False,
    sep=";",
    encoding="utf-8-sig"
)

print("\nVariante C erfolgreich gespeichert.")