import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path

print("=== KALENDERJAHRESANALYSE ===")


# ==================================================
# 1. DATEN LADEN
# ==================================================

daten = pd.read_csv(
    "daten/aufbereitet/variante_a.csv",
    sep=";",
    parse_dates=["datum"]
)

daten = daten.sort_values("datum").reset_index(drop=True)

daten["jahr"] = daten["datum"].dt.year

print("Anzahl der Beobachtungen:", len(daten))
print("Startdatum:", daten["datum"].min())
print("Enddatum:", daten["datum"].max())


# ==================================================
# 2. EINSTELLUNGEN
# ==================================================

ANFANGSINVESTITION = 1000

BITCOIN_ANTEILE = [
    0.00, 0.05, 0.10, 0.15, 0.20, 0.50
]

PORTFOLIOS = [
    "P0", "P5", "P10", "P15", "P20", "P50"
]

FARBEN = {
    "P0": "#FF7F0E",
    "P5": "#90CAF9",
    "P10": "#64B5F6",
    "P15": "#2196F3",
    "P20": "#1565C0",
    "P50": "#0D326D"
}

ausgabeordner = Path("daten/aufbereitet")

grafikordner = Path("abbildungen/bobo")

ausgabeordner.mkdir(parents=True, exist_ok=True)

grafikordner.mkdir(parents=True, exist_ok=True)


# ==================================================
# 3. VERFÜGBARE JAHRE BESTIMMEN
# ==================================================

jahre = sorted(daten["jahr"].unique())

print("\n=== VERFÜGBARE KALENDERJAHRE ===")

print([int(jahr) for jahr in jahre])


# ==================================================
# 4. KALENDERJAHRESRENDITEN BERECHNEN
# ==================================================

print("\n=== KALENDERJAHRESRENDITEN ===")

ergebnisse = []

for jahr in jahre:

    jahresdaten = daten[
        daten["jahr"] == jahr
    ]

    erster_index = jahresdaten.index[0]

    letzter_index = jahresdaten.index[-1]

    # Letzten Handelstag des Vorjahres verwenden
    # Beim ersten Jahr: erste verfügbare Beobachtung

    start_index = max(0, erster_index - 1)

    start = daten.iloc[start_index]

    ende = daten.iloc[letzter_index]

    # Teiljahre kennzeichnen

    teiljahr = jahr in [jahre[0], jahre[-1]]

    # Bitcoin-Rendite berechnen

    bitcoin_rendite = (
        ende["btc_eur"] / start["btc_eur"] - 1
    ) * 100

    # ETF-Rendite berechnen

    etf_rendite = (
        ende["etf_eur"] / start["etf_eur"] - 1
    ) * 100

    print(f"\n--- Kalenderjahr {jahr} ---")

    print("Startdatum:", start["datum"].date())

    print("Enddatum:", ende["datum"].date())

    print(f"Bitcoin-Rendite: {bitcoin_rendite:.2f} %")

    print(f"ETF-Rendite: {etf_rendite:.2f} %")

    # Renditen aller Portfolios berechnen

    for bitcoin_anteil in BITCOIN_ANTEILE:

        etf_anteil = 1 - bitcoin_anteil

        portfolio_name = f"P{bitcoin_anteil * 100:.0f}"

        # Buy-and-Hold-Rendite

        portfolio_rendite = (
            bitcoin_anteil * bitcoin_rendite
            + etf_anteil * etf_rendite
        )

        # Endwert berechnen

        endwert = ANFANGSINVESTITION * (
            1 + portfolio_rendite / 100
        )

        # Gewinn oder Verlust berechnen

        gewinn = endwert - ANFANGSINVESTITION

        ergebnisse.append({
            "jahr": int(jahr),
            "portfolio": portfolio_name,
            "bitcoin_anteil_prozent": bitcoin_anteil * 100,
            "etf_anteil_prozent": etf_anteil * 100,
            "startdatum": start["datum"],
            "enddatum": ende["datum"],
            "teiljahr": teiljahr,
            "bitcoin_rendite_prozent": bitcoin_rendite,
            "etf_rendite_prozent": etf_rendite,
            "rendite_prozent": portfolio_rendite,
            "endwert_eur": endwert,
            "gewinn_eur": gewinn,
            "verlust": portfolio_rendite < 0
        })


kalenderjahresanalyse = pd.DataFrame(ergebnisse)


# ==================================================
# 5. VERGLEICHSTABELLE ERSTELLEN
# ==================================================

print("\n=== PORTFOLIOVERGLEICH NACH KALENDERJAHR ===")

jahresvergleich = kalenderjahresanalyse.pivot(
    index="jahr",
    columns="portfolio",
    values="rendite_prozent"
)

jahresvergleich = jahresvergleich[PORTFOLIOS]

print(
    jahresvergleich.to_string(
        float_format=lambda wert: f"{wert:.2f}"
    )
)


# ==================================================
# 6. BESTES UND SCHLECHTESTES JAHR
# ==================================================

print("\n=== BESTES UND SCHLECHTESTES JAHR ===")

# Nur vollständige Kalenderjahre vergleichen

vollstaendige_jahre = kalenderjahresanalyse[
    ~kalenderjahresanalyse["teiljahr"]
]

for portfolio in PORTFOLIOS:

    gruppe = vollstaendige_jahre[
        vollstaendige_jahre["portfolio"] == portfolio
    ]

    bestes_jahr = gruppe.loc[
        gruppe["rendite_prozent"].idxmax()
    ]

    schlechtestes_jahr = gruppe.loc[
        gruppe["rendite_prozent"].idxmin()
    ]

    print(f"\n--- {portfolio} ---")

    print(
        f"Bestes Jahr: {bestes_jahr['jahr']} | "
        f"{bestes_jahr['rendite_prozent']:.2f} %"
    )

    print(
        f"Schlechtestes Jahr: "
        f"{schlechtestes_jahr['jahr']} | "
        f"{schlechtestes_jahr['rendite_prozent']:.2f} %"
    )


# ==================================================
# GRAFIK 24 - KALENDERJAHRESRENDITEN
# ==================================================

positionen = np.arange(len(jahre))

breite = 0.13

plt.figure(figsize=(15, 7))

for nummer, portfolio in enumerate(PORTFOLIOS):

    verschiebung = (
        nummer - (len(PORTFOLIOS) - 1) / 2
    ) * breite

    plt.bar(
        positionen + verschiebung,
        jahresvergleich[portfolio],
        width=breite,
        color=FARBEN[portfolio],
        label=f"{portfolio[1:]} % BTC"
    )

# Nulllinie

plt.axhline(
    y=0,
    color="black",
    linewidth=1
)

# Teiljahre kennzeichnen

jahresbeschriftungen = [
    f"{jahr}*" if jahr in [jahre[0], jahre[-1]]
    else str(jahr)
    for jahr in jahre
]

plt.xticks(
    positionen,
    jahresbeschriftungen
)

plt.title(
    "Rendite der Portfolios nach Kalenderjahr\n"
    "Buy-and-Hold | Jährlich gleicher Startanteil"
)

plt.xlabel(
    "Kalenderjahr (*2017 und 2026: Teiljahre)"
)

plt.ylabel("Rendite in %")

plt.legend(
    title="Anfänglicher Bitcoin-Anteil"
)

plt.grid(
    axis="y",
    alpha=0.25
)

plt.tight_layout()

plt.savefig(
    grafikordner / "24_kalenderjahresrenditen.png",
    dpi=300,
    bbox_inches="tight"
)

plt.close()

print("\nGrafik 24 erfolgreich gespeichert.")


# ==================================================
# 7. QUALITÄTSKONTROLLE
# ==================================================

assert len(kalenderjahresanalyse) == (
    len(jahre) * len(PORTFOLIOS)
)

assert np.isfinite(
    kalenderjahresanalyse["rendite_prozent"]
).all()

# P0 muss der reinen ETF-Rendite entsprechen

p0 = kalenderjahresanalyse[
    kalenderjahresanalyse["portfolio"] == "P0"
]

assert np.allclose(
    p0["rendite_prozent"],
    p0["etf_rendite_prozent"]
)

# Zusammengesetzte ETF-Jahresrenditen kontrollieren

etf_gesamtfaktor = np.prod(
    1 + p0["rendite_prozent"] / 100
)

etf_kursfaktor = (
    daten["etf_eur"].iloc[-1]
    / daten["etf_eur"].iloc[0]
)

assert np.isclose(
    etf_gesamtfaktor,
    etf_kursfaktor
)

print("Qualitätskontrolle erfolgreich.")


# ==================================================
# 8. ERGEBNISSE SPEICHERN
# ==================================================

kalenderjahresanalyse.to_csv(
    ausgabeordner / "kalenderjahresanalyse.csv",
    sep=";",
    encoding="utf-8-sig",
    index=False
)

jahresvergleich.to_csv(
    ausgabeordner / "kalenderjahresvergleich.csv",
    sep=";",
    encoding="utf-8-sig"
)

print("Kalenderjahresanalyse erfolgreich gespeichert.")

print("Kalenderjahresvergleich erfolgreich gespeichert.")

print("\n=== KALENDERJAHRESANALYSE ABGESCHLOSSEN ===")