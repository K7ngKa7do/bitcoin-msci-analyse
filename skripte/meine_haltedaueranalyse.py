import pandas as pd
import numpy as np
from pathlib import Path

print("=== HALTEDAUERANALYSE ===")


# ==================================================
# 1. DATEN DER HAUPTVARIANTE LADEN
# ==================================================

daten = pd.read_csv(
    "daten/aufbereitet/variante_a.csv",
    sep=";",
    parse_dates=["datum"]
)

daten = daten.sort_values("datum").reset_index(drop=True)

print("\n=== DATENGRUNDLAGE ===")

print("Anzahl der Beobachtungen:", len(daten))
print("Startdatum:", daten["datum"].min())
print("Enddatum:", daten["datum"].max())


# ==================================================
# 2. EINSTELLUNGEN
# ==================================================

ANFANGSINVESTITION = 1000

SEED = 20261125

BITCOIN_ANTEILE = [
    0.00,
    0.05,
    0.10,
    0.15,
    0.20,
    0.50
]

ZUFALLSTAGE_PRO_JAHR = 2


# ==================================================
# 3. JAHRE UND QUARTALE BESTIMMEN
# ==================================================

daten["jahr"] = daten["datum"].dt.year

daten["quartal"] = daten["datum"].dt.quarter

jahre = sorted(daten["jahr"].unique())

print("\n=== VERFÜGBARE JAHRE ===")

print(jahre)


# ==================================================
# 4. ZUFALLSGENERATOR ERSTELLEN
# ==================================================

zufallsgenerator = np.random.default_rng(SEED)

einstiegszeitpunkte = []


# ==================================================
# 5. ZUFÄLLIGE EINSTIEGSZEITPUNKTE AUSWÄHLEN
# ==================================================

print("\n=== ZUFÄLLIGE EINSTIEGSZEITPUNKTE ===")

for jahr in jahre:

    jahresdaten = daten[daten["jahr"] == jahr]

    quartale = sorted(
        jahresdaten["quartal"].unique()
    )

    # Verfügbare Quartale kontrollieren

    if len(quartale) < ZUFALLSTAGE_PRO_JAHR:

        print(f"Jahr {jahr}: Zu wenige Quartale.")

        continue

    # Zwei unterschiedliche Quartale auswählen

    ausgewaehlte_quartale = sorted(
        zufallsgenerator.choice(
            quartale,
            size=ZUFALLSTAGE_PRO_JAHR,
            replace=False
        )
    )

    # Einen zufälligen Handelstag pro Quartal auswählen

    for quartal in ausgewaehlte_quartale:

        quartalsdaten = jahresdaten[
            jahresdaten["quartal"] == quartal
        ]

        einstiegsdatum = pd.Timestamp(
            zufallsgenerator.choice(
                quartalsdaten["datum"].to_numpy()
            )
        )

        einstiegszeitpunkte.append({
            "jahr": jahr,
            "quartal": quartal,
            "einstiegsdatum": einstiegsdatum
        })

        print(
            f"Jahr: {jahr} | "
            f"Quartal: {quartal} | "
            f"Einstiegsdatum: "
            f"{einstiegsdatum:%d.%m.%Y}"
        )


# ==================================================
# 6. ERGEBNISTABELLE ERSTELLEN
# ==================================================

zufallstage = pd.DataFrame(einstiegszeitpunkte)

zufallstage = zufallstage.sort_values(
    "einstiegsdatum"
).reset_index(drop=True)

print("\n=== ÜBERSICHT DER EINSTIEGSZEITPUNKTE ===")

print(zufallstage.to_string(index=False))

print(
    "\nAnzahl der Einstiegszeitpunkte:",
    len(zufallstage)
)


# ==================================================
# 7. DATENQUALITÄT KONTROLLIEREN
# ==================================================

assert zufallstage["einstiegsdatum"].is_unique

assert zufallstage[
    "einstiegsdatum"
].isin(daten["datum"]).all()

assert (
    zufallstage.groupby("jahr").size()
    == ZUFALLSTAGE_PRO_JAHR
).all()

assert (
    zufallstage.groupby("jahr")["quartal"].nunique()
    == ZUFALLSTAGE_PRO_JAHR
).all()

assert len(zufallstage) == len(jahre) * ZUFALLSTAGE_PRO_JAHR

print("\nQualitätskontrolle erfolgreich.")


# ==================================================
# 8. ERGEBNISSE SPEICHERN
# ==================================================

ausgabeordner = Path("daten/aufbereitet")

ausgabeordner.mkdir(
    parents=True,
    exist_ok=True
)

zufallstage.to_csv(
    ausgabeordner / "zufaellige_einstiegszeitpunkte.csv",
    sep=";",
    encoding="utf-8-sig",
    index=False
)

print("\nEinstiegszeitpunkte erfolgreich gespeichert.")

print("\n=== AUSWAHL DER ZUFALLSTAGE ABGESCHLOSSEN ===")

# ==================================================
# 9. HALTEDAUERN DEFINIEREN
# ==================================================

print("\n=== HALTEDAUERN ===")

HALTEDAUERN = {
    "1 Monat": 1,
    "6 Monate": 6,
    "1 Jahr": 12,
    "2 Jahre": 24,
    "3 Jahre": 36,
    "4 Jahre": 48,
    "5 Jahre": 60,
    "6 Jahre": 72,
    "7 Jahre": 84,
    "8 Jahre": 96,
    "9 Jahre": 108
}

for bezeichnung, monate in HALTEDAUERN.items():

    print(f"{bezeichnung}: {monate} Monate")


# ==================================================
# 10. INVESTITIONSZEITRÄUME BESTIMMEN
# ==================================================

print("\n=== INVESTITIONSZEITRÄUME ===")

zeitraum_ergebnisse = []

letztes_datum = daten["datum"].iloc[-1]


for einstiegsdatum in zufallstage["einstiegsdatum"]:

    for haltedauer, monate in HALTEDAUERN.items():

        # Geplantes Enddatum berechnen

        geplantes_enddatum = (
            einstiegsdatum + pd.DateOffset(months=monate)
        )

        # Nicht vollständig verfügbare Zeiträume ausschließen

        if geplantes_enddatum > letztes_datum:

            continue

        # Position des Einstiegstages bestimmen

        start_index = daten["datum"].searchsorted(
            einstiegsdatum
        )

        # Ersten verfügbaren Handelstag ab dem Enddatum suchen

        ende_index = daten["datum"].searchsorted(
            geplantes_enddatum
        )

        # Verfügbarkeit des Enddatums kontrollieren

        if ende_index >= len(daten):

            continue

        # Tatsächliche Start- und Enddaten bestimmen

        start = daten.iloc[start_index]

        ende = daten.iloc[ende_index]

        tatsaechliches_enddatum = ende["datum"]

        anlagedauer_tage = (
            tatsaechliches_enddatum - einstiegsdatum
        ).days

        # Bitcoin-Rendite berechnen

        bitcoin_rendite = (
            ende["btc_eur"] / start["btc_eur"] - 1
        ) * 100

        # ETF-Rendite berechnen

        etf_rendite = (
            ende["etf_eur"] / start["etf_eur"] - 1
        ) * 100

        # Analyseart bestimmen

        analyseart = (
            "Statistisch"
            if monate <= 60
            else "Deskriptiv"
        )

        # Ergebnisse speichern

        zeitraum_ergebnisse.append({
            "einstiegsdatum": einstiegsdatum,
            "geplantes_enddatum": geplantes_enddatum,
            "tatsaechliches_enddatum":
                tatsaechliches_enddatum,
            "haltedauer": haltedauer,
            "haltedauer_monate": monate,
            "anlagedauer_tage": anlagedauer_tage,
            "bitcoin_rendite_prozent": bitcoin_rendite,
            "etf_rendite_prozent": etf_rendite,
            "analyseart": analyseart
        })


investitionszeitraeume = pd.DataFrame(
    zeitraum_ergebnisse
)

print(
    "Anzahl gültiger Investitionszeiträume:",
    len(investitionszeitraeume)
)


# ==================================================
# 11. VERFÜGBARE ZEITRÄUME JE HALTEDAUER
# ==================================================

print("\n=== ANZAHL DER ZEITRÄUME JE HALTEDAUER ===")

zeitraum_anzahl = (
    investitionszeitraeume
    .groupby(["haltedauer_monate", "haltedauer"])
    .size()
    .reset_index(name="anzahl")
)

zeitraum_anzahl = zeitraum_anzahl.sort_values(
    "haltedauer_monate"
)

print(
    zeitraum_anzahl.to_string(index=False)
)


# ==================================================
# 12. PORTFOLIORENDITE JE INVESTITIONSZEITRAUM
# ==================================================

print("\n=== PORTFOLIORENDITE JE HALTEDAUER ===")

portfolio_ergebnisse = []


for _, zeitraum in investitionszeitraeume.iterrows():

    bitcoin_rendite = zeitraum[
        "bitcoin_rendite_prozent"
    ]

    etf_rendite = zeitraum[
        "etf_rendite_prozent"
    ]

    for bitcoin_anteil in BITCOIN_ANTEILE:

        etf_anteil = 1 - bitcoin_anteil

        portfolio_name = f"P{bitcoin_anteil * 100:.0f}"

        # Buy-and-Hold-Portfoliorendite berechnen

        portfolio_rendite = (
            bitcoin_anteil * bitcoin_rendite
            + etf_anteil * etf_rendite
        )

        # Endwert berechnen

        endwert = ANFANGSINVESTITION * (
            1 + portfolio_rendite / 100
        )

        # Gewinn berechnen

        gewinn = endwert - ANFANGSINVESTITION

        # Verlust feststellen

        verlust = portfolio_rendite < 0

        # Ergebnisse speichern

        portfolio_ergebnisse.append({
            "portfolio": portfolio_name,
            "bitcoin_anteil_prozent":
                bitcoin_anteil * 100,
            "etf_anteil_prozent":
                etf_anteil * 100,
            "einstiegsdatum":
                zeitraum["einstiegsdatum"],
            "enddatum":
                zeitraum["tatsaechliches_enddatum"],
            "haltedauer":
                zeitraum["haltedauer"],
            "haltedauer_monate":
                zeitraum["haltedauer_monate"],
            "anlagedauer_tage":
                zeitraum["anlagedauer_tage"],
            "anfangswert_eur":
                ANFANGSINVESTITION,
            "endwert_eur": endwert,
            "gewinn_eur": gewinn,
            "rendite_prozent": portfolio_rendite,
            "verlust": verlust,
            "analyseart": zeitraum["analyseart"]
        })


haltedauer_ergebnisse = pd.DataFrame(
    portfolio_ergebnisse
)

print(
    "Anzahl der Portfoliosimulationen:",
    len(haltedauer_ergebnisse)
)

print("\nErste sechs Portfoliosimulationen:")

print(
    haltedauer_ergebnisse.head(6).to_string(
        index=False,
        float_format=lambda wert: f"{wert:.2f}"
    )
)


# ==================================================
# 13. QUALITÄTSKONTROLLE
# ==================================================

assert len(haltedauer_ergebnisse) == (
    len(investitionszeitraeume) * len(BITCOIN_ANTEILE)
)

assert (
    haltedauer_ergebnisse["enddatum"] <= letztes_datum
).all()

assert (
    haltedauer_ergebnisse["enddatum"]
    > haltedauer_ergebnisse["einstiegsdatum"]
).all()

assert np.allclose(
    haltedauer_ergebnisse[
        haltedauer_ergebnisse["portfolio"] == "P0"
    ]["rendite_prozent"].to_numpy(),
    investitionszeitraeume[
        "etf_rendite_prozent"
    ].to_numpy()
)

print("\nQualitätskontrolle erfolgreich.")


# ==================================================
# 14. ERGEBNISSE SPEICHERN
# ==================================================

investitionszeitraeume.to_csv(
    ausgabeordner / "investitionszeitraeume.csv",
    sep=";",
    encoding="utf-8-sig",
    index=False
)

haltedauer_ergebnisse.to_csv(
    ausgabeordner / "haltedauer_ergebnisse.csv",
    sep=";",
    encoding="utf-8-sig",
    index=False
)

zeitraum_anzahl.to_csv(
    ausgabeordner / "haltedauer_anzahl.csv",
    sep=";",
    encoding="utf-8-sig",
    index=False
)

print("\nInvestitionszeiträume erfolgreich gespeichert.")

print("Haltedauerergebnisse erfolgreich gespeichert.")

print("Zeitraumanzahl erfolgreich gespeichert.")


# ==================================================
# 15. STATISTISCHE AUSWERTUNG DER HALTEDAUERN
# ==================================================

print("\n=== STATISTISCHE AUSWERTUNG ===")

statistik_ergebnisse = []


# Alle Haltedauern untersuchen

for haltedauer, monate in HALTEDAUERN.items():

    # Alle Portfoliomischungen untersuchen

    for bitcoin_anteil in BITCOIN_ANTEILE:

        portfolio_name = f"P{bitcoin_anteil * 100:.0f}"

        # Passende Portfoliosimulationen auswählen

        gruppe = haltedauer_ergebnisse[
            (
                haltedauer_ergebnisse["haltedauer_monate"]
                == monate
            )
            &
            (
                haltedauer_ergebnisse["portfolio"]
                == portfolio_name
            )
        ]

        if gruppe.empty:

            continue

        # Renditen auswählen

        renditen = gruppe["rendite_prozent"]

        # Anzahl der Beobachtungen

        anzahl = len(renditen)

        # Mittelwert und Median berechnen

        mittelwert = renditen.mean()

        median = renditen.median()

        # Minimum und Maximum bestimmen

        minimum = renditen.min()

        maximum = renditen.max()

        # Standardabweichung berechnen

        standardabweichung = renditen.std()

        # Quartile berechnen

        quartil_1 = renditen.quantile(0.25)

        quartil_3 = renditen.quantile(0.75)

        # Spannweite berechnen

        spannweite = maximum - minimum

        # Gewinne und Verluste zählen

        anzahl_verluste = (renditen < 0).sum()

        anzahl_gewinne = (renditen > 0).sum()

        anzahl_ohne_veraenderung = (renditen == 0).sum()

        # Verlustanteil berechnen

        verlustanteil = (
            anzahl_verluste / anzahl
        ) * 100

        # Gewinnanteil berechnen

        gewinnanteil = (
            anzahl_gewinne / anzahl
        ) * 100

        # Analyseart bestimmen

        analyseart = (
            "Statistisch"
            if monate <= 60
            else "Deskriptiv"
        )

        # Ergebnisse speichern

        statistik_ergebnisse.append({
            "portfolio": portfolio_name,
            "bitcoin_anteil_prozent":
                bitcoin_anteil * 100,
            "haltedauer": haltedauer,
            "haltedauer_monate": monate,
            "anzahl": anzahl,
            "mittelwert_prozent": mittelwert,
            "median_prozent": median,
            "minimum_prozent": minimum,
            "maximum_prozent": maximum,
            "standardabweichung_prozent":
                standardabweichung,
            "quartil_1_prozent": quartil_1,
            "quartil_3_prozent": quartil_3,
            "spannweite_prozentpunkte": spannweite,
            "anzahl_verluste": anzahl_verluste,
            "anzahl_gewinne": anzahl_gewinne,
            "anzahl_ohne_veraenderung":
                anzahl_ohne_veraenderung,
            "verlustanteil_prozent": verlustanteil,
            "gewinnanteil_prozent": gewinnanteil,
            "analyseart": analyseart
        })


haltedauer_statistik = pd.DataFrame(
    statistik_ergebnisse
)

print(
    "Anzahl statistischer Zusammenfassungen:",
    len(haltedauer_statistik)
)


# ==================================================
# 16. HAUPT-HALTEDAUER: 1 JAHR
# ==================================================

print("\n=== ERGEBNISSE FÜR 1 JAHR ===")

hauptanalyse = haltedauer_statistik[
    haltedauer_statistik["haltedauer_monate"] == 12
]

print(
    hauptanalyse[[
        "portfolio",
        "anzahl",
        "mittelwert_prozent",
        "median_prozent",
        "minimum_prozent",
        "maximum_prozent",
        "verlustanteil_prozent"
    ]].to_string(
        index=False,
        float_format=lambda wert: f"{wert:.2f}"
    )
)


# ==================================================
# 17. MEDIAN NACH HALTEDAUER
# ==================================================

print("\n=== MEDIAN NACH HALTEDAUER ===")

median_vergleich = haltedauer_statistik.pivot(
    index="haltedauer_monate",
    columns="portfolio",
    values="median_prozent"
)

portfolio_namen = [
    "P0", "P5", "P10", "P15", "P20", "P50"
]

median_vergleich = median_vergleich[
    portfolio_namen
].sort_index()

print(
    median_vergleich.to_string(
        float_format=lambda wert: f"{wert:.2f}"
    )
)


# ==================================================
# 18. VERLUSTANTEIL NACH HALTEDAUER
# ==================================================

print("\n=== VERLUSTANTEIL NACH HALTEDAUER ===")

verlust_vergleich = haltedauer_statistik.pivot(
    index="haltedauer_monate",
    columns="portfolio",
    values="verlustanteil_prozent"
)

verlust_vergleich = verlust_vergleich[
    portfolio_namen
].sort_index()

print(
    verlust_vergleich.to_string(
        float_format=lambda wert: f"{wert:.2f}"
    )
)


# ==================================================
# 19. QUALITÄTSKONTROLLE
# ==================================================

assert len(haltedauer_statistik) == (
    len(HALTEDAUERN) * len(BITCOIN_ANTEILE)
)

assert haltedauer_statistik["anzahl"].sum() == (
    len(haltedauer_ergebnisse)
)

assert haltedauer_statistik[
    "verlustanteil_prozent"
].between(0, 100).all()

assert (
    haltedauer_statistik["anzahl_verluste"]
    + haltedauer_statistik["anzahl_gewinne"]
    + haltedauer_statistik["anzahl_ohne_veraenderung"]
    == haltedauer_statistik["anzahl"]
).all()

assert (
    haltedauer_statistik["minimum_prozent"]
    <= haltedauer_statistik["median_prozent"]
).all()

assert (
    haltedauer_statistik["median_prozent"]
    <= haltedauer_statistik["maximum_prozent"]
).all()

print("\nQualitätskontrolle erfolgreich.")


# ==================================================
# 20. STATISTISCHE ERGEBNISSE SPEICHERN
# ==================================================

haltedauer_statistik.to_csv(
    ausgabeordner / "haltedauer_statistik.csv",
    sep=";",
    encoding="utf-8-sig",
    index=False
)

median_vergleich.to_csv(
    ausgabeordner / "median_vergleich.csv",
    sep=";",
    encoding="utf-8-sig"
)

verlust_vergleich.to_csv(
    ausgabeordner / "verlust_vergleich.csv",
    sep=";",
    encoding="utf-8-sig"
)

print("\nHaltedauerstatistik erfolgreich gespeichert.")

print("Medianvergleich erfolgreich gespeichert.")

print("Verlustvergleich erfolgreich gespeichert.")

print("\n=== HALTEDAUERANALYSE ABGESCHLOSSEN ===")








