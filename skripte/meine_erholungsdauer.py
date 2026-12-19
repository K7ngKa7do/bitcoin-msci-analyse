import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path

print("=== ERHOLUNGSDAUER ===")


# ==================================================
# 1. DATEN LADEN
# ==================================================

daten = pd.read_csv(
    "daten/aufbereitet/portfolio_wertentwicklung.csv",
    sep=";",
    parse_dates=["datum"]
)

daten = daten.sort_values("datum").reset_index(drop=True)

portfoliovergleich = pd.read_csv(
    "daten/aufbereitet/portfoliovergleich.csv",
    sep=";"
)

print("Anzahl der Beobachtungen:", len(daten))
print("Startdatum:", daten["datum"].min())
print("Enddatum:", daten["datum"].max())


# ==================================================
# 2. EINSTELLUNGEN
# ==================================================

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

assert daten["datum"].is_unique

assert np.isfinite(daten[PORTFOLIOS]).all().all()

assert (daten[PORTFOLIOS] > 0).all().all()


# ==================================================
# 3. DRAWDOWN-PHASEN BESTIMMEN
# ==================================================

def drawdown_phasen_berechnen(portfolio):

    werte = daten[portfolio].to_numpy()

    datumswerte = daten["datum"]

    phasen = []

    hoch_index = 0

    tief_index = None

    def phase_speichern(erholungs_index):

        hoch_datum = datumswerte.iloc[hoch_index]

        tief_datum = datumswerte.iloc[tief_index]

        hoch_wert = werte[hoch_index]

        tief_wert = werte[tief_index]

        drawdown = (
            tief_wert / hoch_wert - 1
        ) * 100

        if erholungs_index is not None:

            erholungsdatum = datumswerte.iloc[
                erholungs_index
            ]

            erholungsdauer = (
                erholungsdatum - tief_datum
            ).days

            unterwasserzeit = (
                erholungsdatum - hoch_datum
            ).days

            erholt = True

            beobachtete_tage = erholungsdauer

        else:

            erholungsdatum = pd.NaT

            erholungsdauer = np.nan

            unterwasserzeit = np.nan

            erholt = False

            beobachtete_tage = (
                datumswerte.iloc[-1] - tief_datum
            ).days

        phasen.append({
            "portfolio": portfolio,
            "hoechststand_datum": hoch_datum,
            "hoechststand_eur": hoch_wert,
            "tiefpunkt_datum": tief_datum,
            "tiefpunkt_eur": tief_wert,
            "drawdown_prozent": drawdown,
            "abstiegsdauer_tage": (
                tief_datum - hoch_datum
            ).days,
            "erholungsdatum": erholungsdatum,
            "erholungsdauer_tage": erholungsdauer,
            "unterwasserzeit_tage": unterwasserzeit,
            "beobachtete_tage_seit_tiefpunkt":
                beobachtete_tage,
            "erholt": erholt
        })

    for index in range(1, len(werte)):

        # Neuer oder wieder erreichter Höchststand

        if werte[index] >= werte[hoch_index]:

            if tief_index is not None:

                phase_speichern(index)

            hoch_index = index

            tief_index = None

        # Portfolio befindet sich im Drawdown

        else:

            if tief_index is None:

                tief_index = index

            elif werte[index] < werte[tief_index]:

                tief_index = index

    # Noch nicht abgeschlossene Drawdown-Phase

    if tief_index is not None:

        phase_speichern(None)

    return phasen


# ==================================================
# 4. ALLE PORTFOLIOS ANALYSIEREN
# ==================================================

print("\n=== DRAWDOWN-PHASEN ===")

alle_phasen = []

for portfolio in PORTFOLIOS:

    phasen = drawdown_phasen_berechnen(
        portfolio
    )

    alle_phasen.extend(phasen)

    print(
        f"{portfolio}: "
        f"{len(phasen)} Drawdown-Phasen"
    )

drawdown_phasen = pd.DataFrame(
    alle_phasen
)


# ==================================================
# 5. MAXIMUM DRAWDOWN UND ERHOLUNGSDAUER
# ==================================================

print("\n=== ERHOLUNG NACH MAXIMUM DRAWDOWN ===")

ergebnisse = []

for portfolio in PORTFOLIOS:

    gruppe = drawdown_phasen[
        drawdown_phasen["portfolio"] == portfolio
    ]

    # Stärksten Drawdown auswählen

    maximum_drawdown = gruppe.loc[
        gruppe["drawdown_prozent"].idxmin()
    ]

    ergebnisse.append(
        maximum_drawdown.to_dict()
    )

erholungsvergleich = pd.DataFrame(
    ergebnisse
)

print(
    erholungsvergleich[[
        "portfolio",
        "hoechststand_datum",
        "tiefpunkt_datum",
        "drawdown_prozent",
        "erholungsdatum",
        "erholungsdauer_tage",
        "unterwasserzeit_tage",
        "erholt"
    ]].to_string(
        index=False,
        float_format=lambda wert: f"{wert:.2f}"
    )
)


# ==================================================
# 6. ZUSAMMENFASSUNG DER DRAWDOWN-PHASEN
# ==================================================

zusammenfassungen = []

for portfolio in PORTFOLIOS:

    gruppe = drawdown_phasen[
        drawdown_phasen["portfolio"] == portfolio
    ]

    abgeschlossene_phasen = gruppe[
        gruppe["erholt"]
    ]

    zusammenfassungen.append({
        "portfolio": portfolio,
        "anzahl_drawdown_phasen": len(gruppe),
        "anzahl_erholte_phasen":
            len(abgeschlossene_phasen),
        "anzahl_offene_phasen":
            int((~gruppe["erholt"]).sum()),
        "median_erholungsdauer_tage":
            abgeschlossene_phasen[
                "erholungsdauer_tage"
            ].median(),
        "laengste_erholungsdauer_tage":
            abgeschlossene_phasen[
                "erholungsdauer_tage"
            ].max()
    })

drawdown_statistik = pd.DataFrame(
    zusammenfassungen
)

print("\n=== DRAWDOWN-STATISTIK ===")

print(
    drawdown_statistik.to_string(
        index=False,
        float_format=lambda wert: f"{wert:.2f}"
    )
)


# ==================================================
# GRAFIK 25 - ERHOLUNGSDAUER
# ==================================================

fig, ax = plt.subplots(figsize=(11, 6))

for position, (_, zeile) in enumerate(
    erholungsvergleich.iterrows()
):

    portfolio = zeile["portfolio"]

    tage = zeile[
        "beobachtete_tage_seit_tiefpunkt"
    ]

    erholt = zeile["erholt"]

    ax.barh(
        position,
        tage,
        color=FARBEN[portfolio],
        hatch="" if erholt else "//",
        edgecolor="black"
    )

    beschriftung = (
        f"{tage:.0f} Tage"
        if erholt
        else f"≥ {tage:.0f} Tage (offen)"
    )

    ax.annotate(
        beschriftung,
        xy=(tage, position),
        xytext=(6, 0),
        textcoords="offset points",
        va="center"
    )

ax.set_yticks(
    range(len(PORTFOLIOS)),
    [f"{p[1:]} % BTC" for p in PORTFOLIOS]
)

ax.invert_yaxis()

ax.set_xlim(
    0,
    erholungsvergleich[
        "beobachtete_tage_seit_tiefpunkt"
    ].max() * 1.35 + 1
)

ax.set_title(
    "Erholungsdauer nach dem Maximum Drawdown\n"
    "Buy-and-Hold-Portfolios"
)

ax.set_xlabel(
    "Kalendertage seit dem Tiefpunkt"
)

ax.grid(axis="x", alpha=0.25)

plt.tight_layout()

plt.savefig(
    grafikordner / "25_erholungsdauer.png",
    dpi=300,
    bbox_inches="tight"
)

plt.close()

print("\nGrafik 25 erfolgreich gespeichert.")


# ==================================================
# 7. QUALITÄTSKONTROLLE
# ==================================================

assert len(erholungsvergleich) == 6

assert (
    drawdown_phasen["drawdown_prozent"] < 0
).all()

# Maximum Drawdown mit Portfolioanalyse vergleichen

kontrolle = erholungsvergleich.merge(
    portfoliovergleich[[
        "portfolio",
        "maximum_drawdown_prozent"
    ]],
    on="portfolio",
    validate="one_to_one"
)

assert len(kontrolle) == 6

assert np.allclose(
    kontrolle["drawdown_prozent"],
    kontrolle["maximum_drawdown_prozent"]
)

# Erholungsdauer kontrollieren

erholte_phasen = drawdown_phasen[
    drawdown_phasen["erholt"]
]

assert (
    erholte_phasen["erholungsdauer_tage"] >= 0
).all()

assert (
    erholte_phasen["abstiegsdauer_tage"]
    + erholte_phasen["erholungsdauer_tage"]
    == erholte_phasen["unterwasserzeit_tage"]
).all()

print("Qualitätskontrolle erfolgreich.")


# ==================================================
# 8. ERGEBNISSE SPEICHERN
# ==================================================

drawdown_phasen.to_csv(
    ausgabeordner / "drawdown_phasen.csv",
    sep=";",
    encoding="utf-8-sig",
    index=False
)

erholungsvergleich.to_csv(
    ausgabeordner / "erholungsvergleich.csv",
    sep=";",
    encoding="utf-8-sig",
    index=False
)

drawdown_statistik.to_csv(
    ausgabeordner / "drawdown_statistik.csv",
    sep=";",
    encoding="utf-8-sig",
    index=False
)

print("\nDrawdown-Phasen erfolgreich gespeichert.")

print("Erholungsvergleich erfolgreich gespeichert.")

print("Drawdown-Statistik erfolgreich gespeichert.")

print("\n=== ERHOLUNGSDAUER ABGESCHLOSSEN ===")