import pandas as pd
import numpy as np
from pathlib import Path

print("=== PORTFOLIOANALYSE ===")


# ==================================================
# 1. DATEN DER HAUPTVARIANTE LADEN
# ==================================================

daten = pd.read_csv(
    "daten/aufbereitet/variante_a.csv",
    sep=";",
    parse_dates=["datum"]
)

daten = daten.sort_values("datum").reset_index(drop=True)


# ==================================================
# 2. DATENGRUNDLAGE KONTROLLIEREN
# ==================================================

print("\n=== DATENGRUNDLAGE ===")

print("Anzahl der Beobachtungen:", len(daten))
print("Startdatum:", daten["datum"].min())
print("Enddatum:", daten["datum"].max())

print("\nErste fünf Beobachtungen:")

print(
    daten[["datum", "btc_eur", "etf_eur"]]
    .head()
    .to_string(index=False)
)


# ==================================================
# 3. ANFANGSINVESTITION FESTLEGEN
# ==================================================

ANFANGSINVESTITION = 1000

HANDELSTAGE_PRO_JAHR = 252


# ==================================================
# 4. PORTFOLIOMISCHUNGEN DEFINIEREN
# ==================================================

BITCOIN_ANTEILE = [
    0.00,
    0.05,
    0.10,
    0.15,
    0.20,
    0.50
]


# ==================================================
# 5. PORTFOLIOMISCHUNGEN ANZEIGEN
# ==================================================

print("\n=== PORTFOLIOMISCHUNGEN ===")

for bitcoin_anteil in BITCOIN_ANTEILE:

    etf_anteil = 1 - bitcoin_anteil

    bitcoin_betrag = ANFANGSINVESTITION * bitcoin_anteil

    etf_betrag = ANFANGSINVESTITION * etf_anteil

    print(
        f"Bitcoin: {bitcoin_anteil:.0%} | "
        f"ETF: {etf_anteil:.0%} | "
        f"BTC-Betrag: {bitcoin_betrag:.2f} EUR | "
        f"ETF-Betrag: {etf_betrag:.2f} EUR"
    )


# ==================================================
# 6. BUY-AND-HOLD-STRATEGIE
# ==================================================

print("\n=== BUY-AND-HOLD-STRATEGIE ===")


# Anfangskurse bestimmen

bitcoin_anfangskurs = daten["btc_eur"].iloc[0]

etf_anfangskurs = daten["etf_eur"].iloc[0]

print(
    "Bitcoin-Anfangskurs:",
    round(bitcoin_anfangskurs, 2),
    "EUR"
)

print(
    "ETF-Anfangskurs:",
    round(etf_anfangskurs, 2),
    "EUR"
)


# Tabelle für die Wertentwicklung erstellen

portfolio_werte = pd.DataFrame()

portfolio_werte["datum"] = daten["datum"]


# Wertentwicklung aller Portfolios berechnen

for bitcoin_anteil in BITCOIN_ANTEILE:

    etf_anteil = 1 - bitcoin_anteil

    # Investierte Beträge berechnen

    bitcoin_betrag = ANFANGSINVESTITION * bitcoin_anteil

    etf_betrag = ANFANGSINVESTITION * etf_anteil

    # Gekaufte Mengen berechnen

    bitcoin_menge = bitcoin_betrag / bitcoin_anfangskurs

    etf_menge = etf_betrag / etf_anfangskurs

    # Wertentwicklung der beiden Anlagen berechnen

    bitcoin_wert = bitcoin_menge * daten["btc_eur"]

    etf_wert = etf_menge * daten["etf_eur"]

    # Portfolionamen erstellen

    portfolio_name = f"P{bitcoin_anteil * 100:.0f}"

    # Gesamtwert des Portfolios berechnen

    portfolio_werte[portfolio_name] = (
        bitcoin_wert + etf_wert
    )

    # Ergebnisse anzeigen

    print(f"\n--- Portfolio {portfolio_name} ---")

    print(f"Bitcoin-Menge: {bitcoin_menge:.8f} BTC")

    print(f"ETF-Anteile: {etf_menge:.6f}")

    print(
        "Anfangswert:",
        round(portfolio_werte[portfolio_name].iloc[0], 2),
        "EUR"
    )

    print(
        "Endwert:",
        round(portfolio_werte[portfolio_name].iloc[-1], 2),
        "EUR"
    )


# Erste fünf Beobachtungen anzeigen

print("\n=== PORTFOLIO-WERTENTWICKLUNG ===")

print(
    portfolio_werte.head().to_string(
        index=False,
        float_format=lambda wert: f"{wert:.2f}"
    )
)

print("\n=== BUY-AND-HOLD-BERECHNUNG ABGESCHLOSSEN ===")


# ==================================================
# 7. ANLAGEDAUER BERECHNEN
# ==================================================

print("\n=== ANLAGEDAUER ===")

startdatum = daten["datum"].iloc[0]

enddatum = daten["datum"].iloc[-1]

anlagedauer_tage = (enddatum - startdatum).days

anlagedauer_jahre = anlagedauer_tage / 365.25

print("Anlagedauer in Tagen:", anlagedauer_tage)

print(
    "Anlagedauer in Jahren:",
    round(anlagedauer_jahre, 4)
)


# ==================================================
# 8. PORTFOLIO-KENNZAHLEN BERECHNEN
# ==================================================

print("\n=== PORTFOLIO-KENNZAHLEN ===")


# Liste für die Ergebnisse erstellen

ergebnisse = []


# Tabelle für die Portfoliorenditen erstellen

portfolio_renditen = pd.DataFrame()

portfolio_renditen["datum"] = daten["datum"]


for bitcoin_anteil in BITCOIN_ANTEILE:

    etf_anteil = 1 - bitcoin_anteil

    portfolio_name = f"P{bitcoin_anteil * 100:.0f}"

    werte = portfolio_werte[portfolio_name]


    # Anfangswert und Endwert bestimmen

    anfangswert = werte.iloc[0]

    endwert = werte.iloc[-1]


    # Gewinn berechnen

    gewinn = endwert - anfangswert


    # Gesamtrendite berechnen

    gesamtrendite = (
        endwert / anfangswert - 1
    ) * 100


    # Annualisierte Rendite berechnen

    annualisierte_rendite = (
        (endwert / anfangswert)
        ** (1 / anlagedauer_jahre) - 1
    ) * 100


    # Renditen zwischen den Beobachtungen berechnen

    renditen = (
        werte.pct_change(fill_method=None) * 100
    )

    portfolio_renditen[portfolio_name] = renditen


    # Volatilität berechnen

    volatilitaet = renditen.std()


    # Annualisierte Volatilität berechnen

    annualisierte_volatilitaet = (
        volatilitaet * np.sqrt(HANDELSTAGE_PRO_JAHR)
    )


    # Maximum Drawdown berechnen

    hoechststand = werte.cummax()

    drawdown = (
        werte / hoechststand - 1
    ) * 100

    maximum_drawdown = drawdown.min()


    # Ergebnisse anzeigen

    print(f"\n--- Portfolio {portfolio_name} ---")

    print(f"Endwert: {endwert:.2f} EUR")

    print(f"Gewinn: {gewinn:.2f} EUR")

    print(f"Gesamtrendite: {gesamtrendite:.2f} %")

    print(
        f"Annualisierte Rendite: "
        f"{annualisierte_rendite:.2f} %"
    )

    print(
        f"Annualisierte Volatilität: "
        f"{annualisierte_volatilitaet:.2f} %"
    )

    print(f"Maximum Drawdown: {maximum_drawdown:.2f} %")


    # Ergebnisse in der Liste speichern

    ergebnisse.append({
        "portfolio": portfolio_name,
        "bitcoin_anteil_prozent": bitcoin_anteil * 100,
        "etf_anteil_prozent": etf_anteil * 100,
        "anfangswert_eur": anfangswert,
        "endwert_eur": endwert,
        "gewinn_eur": gewinn,
        "gesamtrendite_prozent": gesamtrendite,
        "rendite_jahr_prozent": annualisierte_rendite,
        "volatilitaet_jahr_prozent": annualisierte_volatilitaet,
        "maximum_drawdown_prozent": maximum_drawdown
    })


# ==================================================
# 9. PORTFOLIOVERGLEICH ERSTELLEN
# ==================================================

print("\n=== PORTFOLIOVERGLEICH ===")

portfoliovergleich = pd.DataFrame(ergebnisse)

print(
    portfoliovergleich.to_string(
        index=False,
        float_format=lambda wert: f"{wert:.2f}"
    )
)


# ==================================================
# 10. ERGEBNISSE SPEICHERN
# ==================================================

print("\n=== ERGEBNISSE SPEICHERN ===")

ausgabeordner = Path("daten/aufbereitet")

ausgabeordner.mkdir(
    parents=True,
    exist_ok=True
)


# Portfolio-Wertentwicklung speichern

portfolio_werte.to_csv(
    ausgabeordner / "portfolio_wertentwicklung.csv",
    sep=";",
    encoding="utf-8-sig",
    index=False
)


# Portfoliorenditen speichern

portfolio_renditen.to_csv(
    ausgabeordner / "portfolio_renditen.csv",
    sep=";",
    encoding="utf-8-sig",
    index=False
)


# Portfoliovergleich speichern

portfoliovergleich.to_csv(
    ausgabeordner / "portfoliovergleich.csv",
    sep=";",
    encoding="utf-8-sig",
    index=False
)

print("Portfolio-Wertentwicklung erfolgreich gespeichert.")

print("Portfoliorenditen erfolgreich gespeichert.")

print("Portfoliovergleich erfolgreich gespeichert.")



# ==================================================
# 11. ENTWICKLUNG DER PORTFOLIOGEWICHTUNG
# ==================================================

print("\n=== ENTWICKLUNG DER PORTFOLIOGEWICHTUNG ===")


# Tabelle für die Bitcoin-Gewichtung erstellen

bitcoin_gewichtung = pd.DataFrame()

bitcoin_gewichtung["datum"] = daten["datum"]


# Tabelle für die ETF-Gewichtung erstellen

etf_gewichtung = pd.DataFrame()

etf_gewichtung["datum"] = daten["datum"]


# Liste für die Zusammenfassung erstellen

gewichtung_ergebnisse = []


# Gewichtungen aller Portfolios berechnen

for bitcoin_anteil in BITCOIN_ANTEILE:

    etf_anteil = 1 - bitcoin_anteil

    portfolio_name = f"P{bitcoin_anteil * 100:.0f}"


    # Investierte Beträge berechnen

    bitcoin_betrag = ANFANGSINVESTITION * bitcoin_anteil

    etf_betrag = ANFANGSINVESTITION * etf_anteil


    # Gekaufte Mengen berechnen

    bitcoin_menge = bitcoin_betrag / bitcoin_anfangskurs

    etf_menge = etf_betrag / etf_anfangskurs


    # Wertentwicklung der Anlagen berechnen

    bitcoin_wert = bitcoin_menge * daten["btc_eur"]

    etf_wert = etf_menge * daten["etf_eur"]


    # Gesamtwert des Portfolios

    gesamtwert = bitcoin_wert + etf_wert


    # Tatsächliche Gewichtungen berechnen

    bitcoin_gewichtung[portfolio_name] = (
        bitcoin_wert / gesamtwert * 100
    )

    etf_gewichtung[portfolio_name] = (
        etf_wert / gesamtwert * 100
    )


    # Anfangsgewichtung und Endgewichtung bestimmen

    bitcoin_gewicht_start = (
        bitcoin_gewichtung[portfolio_name].iloc[0]
    )

    bitcoin_gewicht_ende = (
        bitcoin_gewichtung[portfolio_name].iloc[-1]
    )

    etf_gewicht_ende = (
        etf_gewichtung[portfolio_name].iloc[-1]
    )


    # Veränderung in Prozentpunkten berechnen

    gewichtungsveraenderung = (
        bitcoin_gewicht_ende - bitcoin_gewicht_start
    )


    # Maximale Bitcoin-Gewichtung bestimmen

    bitcoin_gewicht_maximum = (
        bitcoin_gewichtung[portfolio_name].max()
    )


    # Gewichtungen kontrollieren

    assert np.allclose(
        bitcoin_gewichtung[portfolio_name]
        + etf_gewichtung[portfolio_name],
        100
    ), "Fehler bei der Portfoliogewichtung"


    # Ergebnisse anzeigen

    print(f"\n--- Portfolio {portfolio_name} ---")

    print(
        f"Bitcoin-Anteil am Anfang: "
        f"{bitcoin_gewicht_start:.2f} %"
    )

    print(
        f"Bitcoin-Anteil am Ende: "
        f"{bitcoin_gewicht_ende:.2f} %"
    )

    print(
        f"ETF-Anteil am Ende: "
        f"{etf_gewicht_ende:.2f} %"
    )

    print(
        f"Maximaler Bitcoin-Anteil: "
        f"{bitcoin_gewicht_maximum:.2f} %"
    )

    print(
        f"Veränderung: "
        f"{gewichtungsveraenderung:.2f} Prozentpunkte"
    )


    # Ergebnisse speichern

    gewichtung_ergebnisse.append({
        "portfolio": portfolio_name,
        "bitcoin_anteil_start_prozent":
            bitcoin_gewicht_start,
        "bitcoin_anteil_ende_prozent":
            bitcoin_gewicht_ende,
        "etf_anteil_ende_prozent":
            etf_gewicht_ende,
        "bitcoin_anteil_maximum_prozent":
            bitcoin_gewicht_maximum,
        "veraenderung_prozentpunkte":
            gewichtungsveraenderung
    })


# ==================================================
# 12. GEWICHTUNGSVERGLEICH
# ==================================================

print("\n=== GEWICHTUNGSVERGLEICH ===")

gewichtungsvergleich = pd.DataFrame(
    gewichtung_ergebnisse
)

print(
    gewichtungsvergleich.to_string(
        index=False,
        float_format=lambda wert: f"{wert:.2f}"
    )
)


# ==================================================
# 13. GEWICHTUNGEN SPEICHERN
# ==================================================

bitcoin_gewichtung.to_csv(
    ausgabeordner / "bitcoin_gewichtung.csv",
    sep=";",
    encoding="utf-8-sig",
    index=False
)

etf_gewichtung.to_csv(
    ausgabeordner / "etf_gewichtung.csv",
    sep=";",
    encoding="utf-8-sig",
    index=False
)

gewichtungsvergleich.to_csv(
    ausgabeordner / "gewichtungsvergleich.csv",
    sep=";",
    encoding="utf-8-sig",
    index=False
)

print("\nGewichtungsdaten erfolgreich gespeichert.")

print("Kontrolle der Portfoliogewichtungen erfolgreich.")

print("\n=== PORTFOLIOANALYSE ABGESCHLOSSEN ===")












































