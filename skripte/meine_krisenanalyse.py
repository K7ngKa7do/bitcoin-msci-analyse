import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path

print("=== KRISENANALYSE ===")


# ==================================================
# 1. DATEN LADEN
# ==================================================

daten = pd.read_csv(
    "daten/aufbereitet/variante_a.csv",
    sep=";",
    parse_dates=["datum"]
)

daten = daten.sort_values("datum").reset_index(drop=True)

print("Anzahl der Beobachtungen:", len(daten))
print("Startdatum:", daten["datum"].min())
print("Enddatum:", daten["datum"].max())


# ==================================================
# 2. EINSTELLUNGEN
# ==================================================

ANFANGSINVESTITION = 1000

HANDELSTAGE_PRO_JAHR = 252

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
# 3. KRISENZEITRÄUME DEFINIEREN
# ==================================================

KRISEN = {
    "Bitcoin-Einbruch 2018": (
        "2017-12-29",
        "2018-12-31"
    ),

    "Corona-Einbruch 2020": (
        "2020-02-19",
        "2020-03-23"
    ),

    "Marktabschwung 2022": (
        "2021-12-31",
        "2022-12-30"
    )
}

print("\n=== KRISENZEITRÄUME ===")

for krise, (startdatum, enddatum) in KRISEN.items():

    print(
        f"{krise}: "
        f"{startdatum} bis {enddatum}"
    )


# ==================================================
# 4. KRISEN ANALYSIEREN
# ==================================================

ergebnisse = []

print("\n=== ANALYSE DER KRISENZEITRÄUME ===")

for krise, (startdatum, enddatum) in KRISEN.items():

    krisendaten = daten[
        daten["datum"].between(
            pd.Timestamp(startdatum),
            pd.Timestamp(enddatum)
        )
    ].copy()

    assert len(krisendaten) >= 3

    assert krisendaten["datum"].iloc[0] == pd.Timestamp(startdatum)

    assert krisendaten["datum"].iloc[-1] == pd.Timestamp(enddatum)

    print(f"\n--- {krise} ---")

    print("Beobachtungen:", len(krisendaten))

    # Anfangskurse bestimmen

    bitcoin_startkurs = krisendaten["btc_eur"].iloc[0]

    etf_startkurs = krisendaten["etf_eur"].iloc[0]

    # Renditen der einzelnen Anlagen

    bitcoin_rendite = (
        krisendaten["btc_eur"].iloc[-1]
        / bitcoin_startkurs - 1
    ) * 100

    etf_rendite = (
        krisendaten["etf_eur"].iloc[-1]
        / etf_startkurs - 1
    ) * 100

    print(f"Bitcoin-Rendite: {bitcoin_rendite:.2f} %")

    print(f"ETF-Rendite: {etf_rendite:.2f} %")


    # ==============================================
    # 5. PORTFOLIOS SIMULIEREN
    # ==============================================

    for bitcoin_anteil in BITCOIN_ANTEILE:

        etf_anteil = 1 - bitcoin_anteil

        portfolio_name = f"P{bitcoin_anteil * 100:.0f}"

        # Anfangsinvestition aufteilen

        bitcoin_investition = (
            ANFANGSINVESTITION * bitcoin_anteil
        )

        etf_investition = (
            ANFANGSINVESTITION * etf_anteil
        )

        # Gekaufte Anteile bestimmen

        bitcoin_menge = (
            bitcoin_investition / bitcoin_startkurs
        )

        etf_menge = (
            etf_investition / etf_startkurs
        )

        # Portfolio-Wertentwicklung berechnen

        portfolio_werte = (
            bitcoin_menge * krisendaten["btc_eur"]
            + etf_menge * krisendaten["etf_eur"]
        )

        # Endwert bestimmen

        endwert = portfolio_werte.iloc[-1]

        # Gewinn oder Verlust

        gewinn = endwert - ANFANGSINVESTITION

        # Gesamtrendite berechnen

        rendite = (
            endwert / ANFANGSINVESTITION - 1
        ) * 100

        # Tägliche Renditen

        tagesrenditen = (
            portfolio_werte.pct_change(
                fill_method=None
            ).dropna() * 100
        )

        # Annualisierte Volatilität

        volatilitaet = (
            tagesrenditen.std()
            * np.sqrt(HANDELSTAGE_PRO_JAHR)
        )

        # Maximum Drawdown innerhalb der Krise

        bisheriger_hoechststand = (
            portfolio_werte.cummax()
        )

        drawdown = (
            portfolio_werte
            / bisheriger_hoechststand - 1
        ) * 100

        maximum_drawdown = drawdown.min()

        # Anfangswert kontrollieren

        assert np.isclose(
            portfolio_werte.iloc[0],
            ANFANGSINVESTITION
        )

        # Ergebnisse speichern

        ergebnisse.append({
            "krise": krise,
            "portfolio": portfolio_name,
            "bitcoin_anteil_prozent": bitcoin_anteil * 100,
            "etf_anteil_prozent": etf_anteil * 100,
            "startdatum": krisendaten["datum"].iloc[0],
            "enddatum": krisendaten["datum"].iloc[-1],
            "anzahl_beobachtungen": len(krisendaten),
            "anfangswert_eur": ANFANGSINVESTITION,
            "endwert_eur": endwert,
            "gewinn_eur": gewinn,
            "rendite_prozent": rendite,
            "volatilitaet_jahr_prozent": volatilitaet,
            "maximum_drawdown_prozent": maximum_drawdown
        })


krisenanalyse = pd.DataFrame(ergebnisse)


# ==================================================
# 6. ERGEBNISSE ANZEIGEN
# ==================================================

print("\n=== KRISENVERGLEICH ===")

print(
    krisenanalyse[[
        "krise",
        "portfolio",
        "endwert_eur",
        "gewinn_eur",
        "rendite_prozent",
        "volatilitaet_jahr_prozent",
        "maximum_drawdown_prozent"
    ]].to_string(
        index=False,
        float_format=lambda wert: f"{wert:.2f}"
    )
)


# ==================================================
# 7. VERGLEICHSTABELLEN ERSTELLEN
# ==================================================

renditevergleich = krisenanalyse.pivot(
    index="krise",
    columns="portfolio",
    values="rendite_prozent"
)

renditevergleich = renditevergleich.reindex(
    index=list(KRISEN),
    columns=PORTFOLIOS
)

drawdownvergleich = krisenanalyse.pivot(
    index="krise",
    columns="portfolio",
    values="maximum_drawdown_prozent"
)

drawdownvergleich = drawdownvergleich.reindex(
    index=list(KRISEN),
    columns=PORTFOLIOS
)

print("\n=== RENDITEVERGLEICH ===")

print(renditevergleich.round(2))

print("\n=== MAXIMUM DRAWDOWN VERGLEICH ===")

print(drawdownvergleich.round(2))


# ==================================================
# 8. FUNKTION FÜR DIE VISUALISIERUNG
# ==================================================

def vergleich_grafik(
    tabelle,
    titel,
    y_beschriftung,
    dateiname
):

    positionen = np.arange(len(KRISEN))

    breite = 0.13

    plt.figure(figsize=(13, 7))

    for nummer, portfolio in enumerate(PORTFOLIOS):

        verschiebung = (
            nummer - (len(PORTFOLIOS) - 1) / 2
        ) * breite

        plt.bar(
            positionen + verschiebung,
            tabelle[portfolio],
            width=breite,
            color=FARBEN[portfolio],
            label=f"{portfolio[1:]} % BTC"
        )

    plt.axhline(
        y=0,
        color="black",
        linewidth=1
    )

    plt.xticks(
        positionen,
        list(KRISEN)
    )

    plt.title(titel)

    plt.ylabel(y_beschriftung)

    plt.legend(
        title="Anfänglicher Bitcoin-Anteil"
    )

    plt.grid(axis="y", alpha=0.25)

    plt.tight_layout()

    plt.savefig(
        grafikordner / dateiname,
        dpi=300,
        bbox_inches="tight"
    )

    plt.close()

    print(f"Grafik gespeichert: {dateiname}")


# ==================================================
# GRAFIK 26 - KRISENRENDITEN
# ==================================================

vergleich_grafik(
    renditevergleich,
    "Portfoliorenditen in ausgewählten Krisenzeiträumen",
    "Rendite in %",
    "26_krisenrenditen.png"
)


# ==================================================
# GRAFIK 27 - MAXIMUM DRAWDOWN IN KRISEN
# ==================================================

vergleich_grafik(
    drawdownvergleich,
    "Maximum Drawdown in ausgewählten Krisenzeiträumen",
    "Maximum Drawdown in %",
    "27_krisen_drawdown.png"
)


# ==================================================
# 9. QUALITÄTSKONTROLLE
# ==================================================

assert len(krisenanalyse) == (
    len(KRISEN) * len(PORTFOLIOS)
)

assert (
    krisenanalyse["maximum_drawdown_prozent"] <= 0
).all()

assert np.isfinite(
    krisenanalyse["rendite_prozent"]
).all()

assert np.isfinite(
    krisenanalyse["volatilitaet_jahr_prozent"]
).all()

assert np.allclose(
    krisenanalyse["gewinn_eur"],
    krisenanalyse["endwert_eur"]
    - ANFANGSINVESTITION
)

print("\nQualitätskontrolle erfolgreich.")


# ==================================================
# 10. ERGEBNISSE SPEICHERN
# ==================================================

krisenanalyse.to_csv(
    ausgabeordner / "krisenanalyse.csv",
    sep=";",
    encoding="utf-8-sig",
    index=False
)

renditevergleich.to_csv(
    ausgabeordner / "krisen_renditevergleich.csv",
    sep=";",
    encoding="utf-8-sig"
)

drawdownvergleich.to_csv(
    ausgabeordner / "krisen_drawdownvergleich.csv",
    sep=";",
    encoding="utf-8-sig"
)

print("\nKrisenanalyse erfolgreich gespeichert.")

print("Renditevergleich erfolgreich gespeichert.")

print("Drawdownvergleich erfolgreich gespeichert.")

print("\n=== KRISENANALYSE ABGESCHLOSSEN ===")