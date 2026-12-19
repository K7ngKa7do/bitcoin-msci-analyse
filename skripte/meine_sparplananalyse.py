import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path

print("=== SPARPLANANALYSE ===")


# ==================================================
# 1. DATEN LADEN
# ==================================================

daten = pd.read_csv(
    "daten/aufbereitet/variante_a.csv",
    sep=";",
    parse_dates=["datum"]
)

zufallstage = pd.read_csv(
    "daten/aufbereitet/zufaellige_einstiegszeitpunkte.csv",
    sep=";",
    parse_dates=["einstiegsdatum"]
)

daten = daten.sort_values("datum").reset_index(drop=True)

print("Kursbeobachtungen:", len(daten))
print("Zufällige Einstiegszeitpunkte:", len(zufallstage))
print("Startdatum:", daten["datum"].min())
print("Enddatum:", daten["datum"].max())


# ==================================================
# 2. EINSTELLUNGEN
# ==================================================

MONATLICHE_SPARRATE = 125

BITCOIN_ANTEILE = [
    0.00, 0.05, 0.10, 0.15, 0.20, 0.50
]

PORTFOLIOS = [
    "P0", "P5", "P10", "P15", "P20", "P50"
]

HALTEDAUERN = range(1, 10)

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

assert daten["datum"].is_unique

assert np.isfinite(
    daten[["btc_eur", "etf_eur"]]
).all().all()

assert (
    daten[["btc_eur", "etf_eur"]] > 0
).all().all()


# ==================================================
# 3. ERSTEN HANDELSTAG JEDES MONATS BESTIMMEN
# ==================================================

daten["monat"] = daten["datum"].dt.to_period("M")

monatskurse = daten.groupby(
    "monat",
    sort=True
).head(1).reset_index(drop=True)

print("\n=== MONATLICHE KAUFZEITPUNKTE ===")

print("Verfügbare Monate:", len(monatskurse))

print(
    monatskurse[[
        "datum",
        "btc_eur",
        "etf_eur"
    ]].head(10).to_string(index=False)
)


# ==================================================
# 4. SPARPLAN SIMULIEREN
# ==================================================

print("\n=== SPARPLANSIMULATIONEN ===")

ergebnisse = []

letztes_datum = daten["datum"].max()

for einstiegsdatum in zufallstage["einstiegsdatum"]:

    # Ersten monatlichen Kauftermin ab Zufallstag finden

    kauf_index = monatskurse["datum"].searchsorted(
        einstiegsdatum
    )

    if kauf_index >= len(monatskurse):

        continue

    sparplan_start = monatskurse.iloc[
        kauf_index
    ]["datum"]

    for jahre in HALTEDAUERN:

        anzahl_monate = jahre * 12

        geplantes_enddatum = (
            sparplan_start
            + pd.DateOffset(years=jahre)
        )

        # Nur vollständige Laufzeiten berücksichtigen

        if geplantes_enddatum > letztes_datum:

            continue

        ende_index = daten["datum"].searchsorted(
            geplantes_enddatum
        )

        if ende_index >= len(daten):

            continue

        endkurse = daten.iloc[ende_index]

        enddatum = endkurse["datum"]

        # Monatliche Kaufkurse auswählen

        kaeufe = monatskurse.iloc[
            kauf_index:kauf_index + anzahl_monate
        ].copy()

        if len(kaeufe) != anzahl_monate:

            continue

        erwartete_monate = pd.period_range(
            start=sparplan_start.to_period("M"),
            periods=anzahl_monate,
            freq="M"
        )

        assert list(kaeufe["monat"]) == list(
            erwartete_monate
        )

        assert kaeufe["datum"].iloc[-1] < enddatum

        # Gesamte Einzahlungen berechnen

        einzahlungen = (
            MONATLICHE_SPARRATE * len(kaeufe)
        )


        # ==========================================
        # 5. ALLE PORTFOLIOS BERECHNEN
        # ==========================================

        for bitcoin_anteil in BITCOIN_ANTEILE:

            etf_anteil = 1 - bitcoin_anteil

            portfolio_name = (
                f"P{bitcoin_anteil * 100:.0f}"
            )

            # Monatliche Sparrate aufteilen

            bitcoin_sparrate = (
                MONATLICHE_SPARRATE * bitcoin_anteil
            )

            etf_sparrate = (
                MONATLICHE_SPARRATE * etf_anteil
            )

            # Monatlich gekaufte Mengen summieren

            bitcoin_menge = (
                bitcoin_sparrate / kaeufe["btc_eur"]
            ).sum()

            etf_menge = (
                etf_sparrate / kaeufe["etf_eur"]
            ).sum()

            # Endwert des Sparplans

            bitcoin_endwert = (
                bitcoin_menge * endkurse["btc_eur"]
            )

            etf_endwert = (
                etf_menge * endkurse["etf_eur"]
            )

            sparplan_endwert = (
                bitcoin_endwert + etf_endwert
            )

            # Gewinn oder Verlust des Sparplans

            sparplan_gewinn = (
                sparplan_endwert - einzahlungen
            )

            sparplan_rendite = (
                sparplan_gewinn / einzahlungen
            ) * 100


            # ======================================
            # 6. VERGLEICH MIT EINMALANLAGE
            # ======================================

            bitcoin_startkurs = (
                kaeufe["btc_eur"].iloc[0]
            )

            etf_startkurs = (
                kaeufe["etf_eur"].iloc[0]
            )

            einmalanlage_bitcoin = (
                einzahlungen * bitcoin_anteil
            )

            einmalanlage_etf = (
                einzahlungen * etf_anteil
            )

            einmalanlage_endwert = (

                einmalanlage_bitcoin
                / bitcoin_startkurs
                * endkurse["btc_eur"]

                +

                einmalanlage_etf
                / etf_startkurs
                * endkurse["etf_eur"]
            )

            einmalanlage_gewinn = (
                einmalanlage_endwert
                - einzahlungen
            )

            einmalanlage_rendite = (
                einmalanlage_gewinn
                / einzahlungen
            ) * 100

            ergebnisse.append({
                "portfolio": portfolio_name,
                "bitcoin_anteil_prozent":
                    bitcoin_anteil * 100,
                "etf_anteil_prozent":
                    etf_anteil * 100,
                "einstiegsdatum": einstiegsdatum,
                "sparplan_start": sparplan_start,
                "enddatum": enddatum,
                "laufzeit_jahre": jahre,
                "anzahl_einzahlungen": len(kaeufe),
                "monatliche_sparrate_eur":
                    MONATLICHE_SPARRATE,
                "einzahlungen_eur": einzahlungen,
                "sparplan_endwert_eur":
                    sparplan_endwert,
                "sparplan_gewinn_eur":
                    sparplan_gewinn,
                "sparplan_rendite_prozent":
                    sparplan_rendite,
                "sparplan_verlust":
                    sparplan_rendite < 0,
                "einmalanlage_endwert_eur":
                    einmalanlage_endwert,
                "einmalanlage_gewinn_eur":
                    einmalanlage_gewinn,
                "einmalanlage_rendite_prozent":
                    einmalanlage_rendite,
                "einmalanlage_verlust":
                    einmalanlage_rendite < 0,
                "renditedifferenz_prozentpunkte":
                    sparplan_rendite
                    - einmalanlage_rendite
            })


sparplan_ergebnisse = pd.DataFrame(ergebnisse)

print(
    "Anzahl der Portfoliosimulationen:",
    len(sparplan_ergebnisse)
)

print("\n=== BEISPIELSIMULATIONEN ===")

print(
    sparplan_ergebnisse[[
        "portfolio",
        "sparplan_start",
        "laufzeit_jahre",
        "einzahlungen_eur",
        "sparplan_endwert_eur",
        "sparplan_gewinn_eur",
        "sparplan_rendite_prozent",
        "einmalanlage_endwert_eur"
    ]].head(6).to_string(
        index=False,
        float_format=lambda wert: f"{wert:.2f}"
    )
)


# ==================================================
# 7. DESKRIPTIVE STATISTIK
# ==================================================

statistik = []

for jahre in HALTEDAUERN:

    for portfolio in PORTFOLIOS:

        gruppe = sparplan_ergebnisse[
            (sparplan_ergebnisse["laufzeit_jahre"] == jahre)
            &
            (sparplan_ergebnisse["portfolio"] == portfolio)
        ]

        if gruppe.empty:

            continue

        statistik.append({
            "laufzeit_jahre": jahre,
            "portfolio": portfolio,
            "anzahl": len(gruppe),

            "einzahlungen_eur":
                gruppe["einzahlungen_eur"].iloc[0],

            "sparplan_mittelwert_prozent":
                gruppe["sparplan_rendite_prozent"].mean(),

            "sparplan_median_prozent":
                gruppe["sparplan_rendite_prozent"].median(),

            "sparplan_minimum_prozent":
                gruppe["sparplan_rendite_prozent"].min(),

            "sparplan_maximum_prozent":
                gruppe["sparplan_rendite_prozent"].max(),

            "sparplan_verlustanteil_prozent":
                gruppe["sparplan_verlust"].mean() * 100,

            "einmalanlage_median_prozent":
                gruppe[
                    "einmalanlage_rendite_prozent"
                ].median(),

            "einmalanlage_verlustanteil_prozent":
                gruppe["einmalanlage_verlust"].mean() * 100,

            "median_renditedifferenz_prozentpunkte":
                gruppe[
                    "renditedifferenz_prozentpunkte"
                ].median()
        })


sparplan_statistik = pd.DataFrame(statistik)

print("\n=== SPARPLANSTATISTIK: 1 JAHR ===")

print(
    sparplan_statistik[
        sparplan_statistik["laufzeit_jahre"] == 1
    ].to_string(
        index=False,
        float_format=lambda wert: f"{wert:.2f}"
    )
)


# ==================================================
# 8. VERGLEICHSTABELLEN
# ==================================================

median_vergleich = sparplan_statistik.pivot(
    index="laufzeit_jahre",
    columns="portfolio",
    values="sparplan_median_prozent"
).reindex(columns=PORTFOLIOS)

verlust_vergleich = sparplan_statistik.pivot(
    index="laufzeit_jahre",
    columns="portfolio",
    values="sparplan_verlustanteil_prozent"
).reindex(columns=PORTFOLIOS)

anzahl_vergleich = sparplan_statistik[
    sparplan_statistik["portfolio"] == "P0"
][[
    "laufzeit_jahre",
    "anzahl"
]]

print("\n=== ANZAHL DER SPARPLANZEITRÄUME ===")

print(anzahl_vergleich.to_string(index=False))

print("\n=== SPARPLAN: MEDIAN NACH LAUFZEIT ===")

print(median_vergleich.round(2))

print("\n=== SPARPLAN: VERLUSTANTEIL ===")

print(verlust_vergleich.round(2))


# ==================================================
# 9. GRAFIKFUNKTION
# ==================================================

def sparplan_grafik(
    tabelle,
    titel,
    y_beschriftung,
    dateiname
):

    plt.figure(figsize=(12, 7))

    for portfolio in PORTFOLIOS:

        plt.plot(
            tabelle.index,
            tabelle[portfolio],
            marker="o",
            linewidth=2,
            color=FARBEN[portfolio],
            label=f"{portfolio[1:]} % BTC"
        )

    plt.axhline(
        y=0,
        color="black",
        linewidth=0.8
    )

    anzahl = anzahl_vergleich.set_index(
        "laufzeit_jahre"
    )["anzahl"]

    beschriftungen = [
        f"{jahr} J.\n(n={anzahl.loc[jahr]})"
        for jahr in tabelle.index
    ]

    plt.xticks(
        tabelle.index,
        beschriftungen
    )

    plt.xlabel("Laufzeit")

    plt.ylabel(y_beschriftung)

    plt.title(titel)

    plt.legend()

    plt.grid(alpha=0.25)

    plt.tight_layout()

    plt.savefig(
        grafikordner / dateiname,
        dpi=300,
        bbox_inches="tight"
    )

    plt.close()

    print(f"Grafik gespeichert: {dateiname}")


# ==================================================
# GRAFIK 28 - SPARPLANRENDITEN
# ==================================================

sparplan_grafik(
    median_vergleich,
    "Median der Sparplanrenditen nach Laufzeit\n"
    "Monatliche Sparrate: 125 Euro",
    "Median der Rendite in %",
    "28_sparplan_median.png"
)


# ==================================================
# GRAFIK 29 - VERLUSTANTEIL
# ==================================================

sparplan_grafik(
    verlust_vergleich,
    "Verlustanteil der Sparpläne nach Laufzeit",
    "Verlustanteil in %",
    "29_sparplan_verlustanteil.png"
)


# ==================================================
# GRAFIK 30 - SPARPLAN VS. EINMALANLAGE
# ==================================================

# Beispielportfolio mit 5 % Bitcoin

p5 = sparplan_statistik[
    sparplan_statistik["portfolio"] == "P5"
]

plt.figure(figsize=(11, 6))

plt.plot(
    p5["laufzeit_jahre"],
    p5["sparplan_median_prozent"],
    marker="o",
    color="#1F77B4",
    linewidth=2,
    label="Sparplan"
)

plt.plot(
    p5["laufzeit_jahre"],
    p5["einmalanlage_median_prozent"],
    marker="s",
    color="#FF7F0E",
    linewidth=2,
    label="Einmalanlage"
)

plt.axhline(
    y=0,
    color="black",
    linewidth=0.8
)

plt.xticks(p5["laufzeit_jahre"])

plt.xlabel("Laufzeit in Jahren")

plt.ylabel("Median der Rendite in %")

plt.title(
    "Sparplan und Einmalanlage im Vergleich\n"
    "Portfolio P5: 5 % Bitcoin und 95 % ETF"
)

plt.legend()

plt.grid(alpha=0.25)

plt.tight_layout()

plt.savefig(
    grafikordner / "30_sparplan_einmalanlage.png",
    dpi=300,
    bbox_inches="tight"
)

plt.close()

print("Grafik 30 erfolgreich gespeichert.")


# ==================================================
# 10. QUALITÄTSKONTROLLE
# ==================================================

assert (
    sparplan_ergebnisse["anzahl_einzahlungen"]
    ==
    sparplan_ergebnisse["laufzeit_jahre"] * 12
).all()

assert np.allclose(
    sparplan_ergebnisse["einzahlungen_eur"],
    sparplan_ergebnisse["anzahl_einzahlungen"]
    * MONATLICHE_SPARRATE
)

assert np.allclose(
    sparplan_ergebnisse["sparplan_endwert_eur"],
    sparplan_ergebnisse["einzahlungen_eur"]
    + sparplan_ergebnisse["sparplan_gewinn_eur"]
)

assert (
    sparplan_ergebnisse["enddatum"]
    <= letztes_datum
).all()

assert sparplan_ergebnisse.groupby([
    "einstiegsdatum",
    "laufzeit_jahre"
]).size().eq(6).all()

assert np.isfinite(
    sparplan_ergebnisse[[
        "sparplan_rendite_prozent",
        "einmalanlage_rendite_prozent"
    ]]
).all().all()

print("Qualitätskontrolle erfolgreich.")


# ==================================================
# 11. ERGEBNISSE SPEICHERN
# ==================================================

sparplan_ergebnisse.to_csv(
    ausgabeordner / "sparplan_ergebnisse.csv",
    sep=";",
    encoding="utf-8-sig",
    index=False
)

sparplan_statistik.to_csv(
    ausgabeordner / "sparplan_statistik.csv",
    sep=";",
    encoding="utf-8-sig",
    index=False
)

median_vergleich.to_csv(
    ausgabeordner / "sparplan_medianvergleich.csv",
    sep=";",
    encoding="utf-8-sig"
)

verlust_vergleich.to_csv(
    ausgabeordner / "sparplan_verlustvergleich.csv",
    sep=";",
    encoding="utf-8-sig"
)

print("\nSparplanergebnisse erfolgreich gespeichert.")

print("Sparplanstatistik erfolgreich gespeichert.")

print("Medianvergleich erfolgreich gespeichert.")

print("Verlustvergleich erfolgreich gespeichert.")

print("\n=== SPARPLANANALYSE ABGESCHLOSSEN ===")