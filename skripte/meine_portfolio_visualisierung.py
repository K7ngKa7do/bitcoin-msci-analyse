import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

print("=== PORTFOLIO-VISUALISIERUNG ===")


# ==================================================
# 1. DATEN LADEN
# ==================================================

portfolio_werte = pd.read_csv(
    "daten/aufbereitet/portfolio_wertentwicklung.csv",
    sep=";",
    parse_dates=["datum"]
)

portfoliovergleich = pd.read_csv(
    "daten/aufbereitet/portfoliovergleich.csv",
    sep=";"
)

bitcoin_gewichtung = pd.read_csv(
    "daten/aufbereitet/bitcoin_gewichtung.csv",
    sep=";",
    parse_dates=["datum"]
)

print("Portfoliodaten erfolgreich geladen.")


# ==================================================
# 2. EINSTELLUNGEN
# ==================================================

ausgabeordner = Path("abbildungen/bobo")

ausgabeordner.mkdir(
    parents=True,
    exist_ok=True
)

GRAFIKEN_ANZEIGEN = False

PORTFOLIOS = [
    "P0",
    "P5",
    "P10",
    "P15",
    "P20",
    "P50"
]

BESCHRIFTUNGEN = [
    "0 % BTC",
    "5 % BTC",
    "10 % BTC",
    "15 % BTC",
    "20 % BTC",
    "50 % BTC"
]

FARBEN = {
    "P0": "#FF7F0E",
    "P5": "#90CAF9",
    "P10": "#64B5F6",
    "P15": "#2196F3",
    "P20": "#1565C0",
    "P50": "#0D326D"
}

ZEITRAUM = "17.08.2017 – 30.09.2026"


# ==================================================
# 3. FUNKTION ZUM SPEICHERN DER GRAFIKEN
# ==================================================

def grafik_speichern(dateiname):

    plt.tight_layout()

    plt.savefig(
        ausgabeordner / dateiname,
        dpi=300,
        bbox_inches="tight"
    )

    if GRAFIKEN_ANZEIGEN:
        plt.show()

    plt.close()

    print(f"Grafik gespeichert: {dateiname}")


# ==================================================
# GRAFIK 09 - WERTENTWICKLUNG DER PORTFOLIOS
# ==================================================

plt.figure(figsize=(12, 6))

for portfolio, beschriftung in zip(
    PORTFOLIOS,
    BESCHRIFTUNGEN
):

    plt.plot(
        portfolio_werte["datum"],
        portfolio_werte[portfolio],
        label=beschriftung,
        color=FARBEN[portfolio],
        linewidth=1.5
    )

plt.title(
    "Wertentwicklung der Buy-and-Hold-Portfolios\n"
    + ZEITRAUM
)

plt.xlabel("Datum")

plt.ylabel("Portfoliowert in EUR")

plt.legend(title="Anfänglicher Bitcoin-Anteil")

plt.grid(alpha=0.25)

grafik_speichern(
    "09_portfolio_wertentwicklung.png"
)


# ==================================================
# GRAFIK 10 - ENDWERT DER PORTFOLIOS
# ==================================================

plt.figure(figsize=(10, 6))

balken = plt.bar(
    BESCHRIFTUNGEN,
    portfoliovergleich["endwert_eur"],
    color=[FARBEN[p] for p in PORTFOLIOS]
)

plt.bar_label(
    balken,
    fmt="%.2f €",
    padding=4
)

plt.title(
    "Endwert der Portfolios\n" + ZEITRAUM
)

plt.xlabel("Anfänglicher Bitcoin-Anteil")

plt.ylabel("Endwert in EUR")

plt.axhline(
    y=1000,
    color="grey",
    linestyle="--",
    label="Anfangsinvestition: 1.000 EUR"
)

plt.ylim(
    0,
    portfoliovergleich["endwert_eur"].max() * 1.15
)

plt.legend()

plt.grid(axis="y", alpha=0.25)

grafik_speichern(
    "10_portfolio_endwert.png"
)


# ==================================================
# GRAFIK 11 - ANNUALISIERTE RENDITE
# ==================================================

plt.figure(figsize=(10, 6))

balken = plt.bar(
    BESCHRIFTUNGEN,
    portfoliovergleich["rendite_jahr_prozent"],
    color=[FARBEN[p] for p in PORTFOLIOS]
)

plt.bar_label(
    balken,
    fmt="%.2f %%",
    padding=4
)

plt.title(
    "Annualisierte Rendite der Portfolios\n"
    + ZEITRAUM
)

plt.xlabel("Anfänglicher Bitcoin-Anteil")

plt.ylabel("Annualisierte Rendite in %")

plt.ylim(
    0,
    portfoliovergleich[
        "rendite_jahr_prozent"
    ].max() * 1.15
)

plt.grid(axis="y", alpha=0.25)

grafik_speichern(
    "11_portfolio_rendite.png"
)


# ==================================================
# GRAFIK 12 - ANNUALISIERTE VOLATILITÄT
# ==================================================

plt.figure(figsize=(10, 6))

balken = plt.bar(
    BESCHRIFTUNGEN,
    portfoliovergleich["volatilitaet_jahr_prozent"],
    color=[FARBEN[p] for p in PORTFOLIOS]
)

plt.bar_label(
    balken,
    fmt="%.2f %%",
    padding=4
)

plt.title(
    "Annualisierte Volatilität der Portfolios\n"
    + ZEITRAUM
)

plt.xlabel("Anfänglicher Bitcoin-Anteil")

plt.ylabel("Annualisierte Volatilität in %")

plt.ylim(
    0,
    portfoliovergleich[
        "volatilitaet_jahr_prozent"
    ].max() * 1.15
)

plt.grid(axis="y", alpha=0.25)

grafik_speichern(
    "12_portfolio_volatilitaet.png"
)


# ==================================================
# GRAFIK 13 - MAXIMUM DRAWDOWN
# ==================================================

plt.figure(figsize=(10, 6))

balken = plt.bar(
    BESCHRIFTUNGEN,
    portfoliovergleich["maximum_drawdown_prozent"],
    color=[FARBEN[p] for p in PORTFOLIOS]
)

plt.bar_label(
    balken,
    fmt="%.2f %%",
    padding=4
)

plt.title(
    "Maximum Drawdown der Portfolios\n"
    + ZEITRAUM
)

plt.xlabel("Anfänglicher Bitcoin-Anteil")

plt.ylabel("Maximum Drawdown in %")

plt.ylim(-100, 0)

plt.grid(axis="y", alpha=0.25)

grafik_speichern(
    "13_portfolio_maximum_drawdown.png"
)


# ==================================================
# GRAFIK 14 - RENDITE-RISIKO-VERHÄLTNIS
# ==================================================

plt.figure(figsize=(10, 6))

for _, zeile in portfoliovergleich.iterrows():

    portfolio = zeile["portfolio"]

    risiko = zeile[
        "volatilitaet_jahr_prozent"
    ]

    rendite = zeile[
        "rendite_jahr_prozent"
    ]

    plt.scatter(
        risiko,
        rendite,
        color=FARBEN[portfolio],
        s=120
    )

    plt.annotate(
        portfolio,
        (risiko, rendite),
        xytext=(8, 8),
        textcoords="offset points"
    )

plt.title(
    "Rendite-Risiko-Verhältnis der Portfolios\n"
    + ZEITRAUM
)

plt.xlabel("Annualisierte Volatilität in %")

plt.ylabel("Annualisierte Rendite in %")

plt.margins(0.15)

plt.grid(alpha=0.25)

grafik_speichern(
    "14_portfolio_rendite_risiko.png"
)


# ==================================================
# GRAFIK 15 - ENTWICKLUNG DER BITCOIN-GEWICHTUNG
# ==================================================

plt.figure(figsize=(12, 6))

for portfolio, beschriftung in zip(
    PORTFOLIOS,
    BESCHRIFTUNGEN
):

    plt.plot(
        bitcoin_gewichtung["datum"],
        bitcoin_gewichtung[portfolio],
        color=FARBEN[portfolio],
        label=beschriftung,
        linewidth=1.5
    )

plt.title(
    "Entwicklung der Bitcoin-Gewichtung\n"
    "Buy-and-Hold-Strategie | " + ZEITRAUM
)

plt.xlabel("Datum")

plt.ylabel("Tatsächlicher Bitcoin-Anteil in %")

plt.ylim(0, 100)

plt.legend(title="Anfänglicher Bitcoin-Anteil")

plt.grid(alpha=0.25)

grafik_speichern(
    "15_bitcoin_gewichtung.png"
)


print("\n=== PORTFOLIO-VISUALISIERUNG ABGESCHLOSSEN ===")