import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

from matplotlib.colors import ListedColormap, BoundaryNorm
from matplotlib.patches import Patch
from pathlib import Path

print("=== PORTFOLIOBEWERTUNG ===")


# ==================================================
# 1. DATEN LADEN
# ==================================================

portfoliovergleich = pd.read_csv(
    "daten/aufbereitet/portfoliovergleich.csv",
    sep=";"
)

haltedauer_statistik = pd.read_csv(
    "daten/aufbereitet/haltedauer_statistik.csv",
    sep=";"
)

erholungsvergleich = pd.read_csv(
    "daten/aufbereitet/erholungsvergleich.csv",
    sep=";"
)

hypothesentests = pd.read_csv(
    "daten/aufbereitet/hypothesentest_ergebnisse.csv",
    sep=";"
)

sensitivitaet = pd.read_csv(
    "daten/aufbereitet/sensitivitaet_hypothesentests.csv",
    sep=";"
)

print("Alle Datengrundlagen erfolgreich geladen.")


# ==================================================
# 2. EINSTELLUNGEN
# ==================================================

PORTFOLIOS = [
    "P0", "P5", "P10", "P15", "P20", "P50"
]

BENCHMARK = "P0"

SIGNIFIKANZNIVEAU = 0.05

HAUPT_HALTEDAUER = 12

KRITERIEN = [
    "K1", "K2", "K3", "K4", "K5"
]

ausgabeordner = Path("daten/aufbereitet")

grafikordner = Path("abbildungen/bobo")

ausgabeordner.mkdir(
    parents=True,
    exist_ok=True
)

grafikordner.mkdir(
    parents=True,
    exist_ok=True
)


# ==================================================
# 3. KENNZAHLEN ZUSAMMENFÜHREN
# ==================================================

ein_jahr = haltedauer_statistik[
    haltedauer_statistik["haltedauer_monate"]
    == HAUPT_HALTEDAUER
].copy()

# Erholung nach Maximum Drawdown kontrollieren

assert erholungsvergleich["erholt"].all()

kennzahlen = portfoliovergleich[[
    "portfolio",
    "bitcoin_anteil_prozent",
    "volatilitaet_jahr_prozent",
    "maximum_drawdown_prozent"
]].merge(
    ein_jahr[[
        "portfolio",
        "median_prozent",
        "verlustanteil_prozent"
    ]],
    on="portfolio",
    validate="one_to_one"
).merge(
    erholungsvergleich[[
        "portfolio",
        "erholungsdauer_tage"
    ]],
    on="portfolio",
    validate="one_to_one"
)

kennzahlen = kennzahlen.set_index(
    "portfolio"
).loc[PORTFOLIOS].reset_index()

print("\n=== BEWERTUNGSKENNZAHLEN ===")

print(
    kennzahlen.to_string(
        index=False,
        float_format=lambda wert: f"{wert:.2f}"
    )
)


# ==================================================
# 4. BENCHMARK BESTIMMEN
# ==================================================

benchmark = kennzahlen[
    kennzahlen["portfolio"] == BENCHMARK
].iloc[0]

print("\n=== BENCHMARK: P0 ===")

print(
    benchmark.to_string()
)


# ==================================================
# 5. BEWERTUNGSFUNKTION
# ==================================================

def punkte_berechnen(
    wert,
    vergleichswert,
    hoeher_ist_besser
):

    if np.isclose(
        wert,
        vergleichswert,
        atol=1e-8,
        rtol=0
    ):

        return 0

    if hoeher_ist_besser:

        return 1 if wert > vergleichswert else -1

    else:

        return 1 if wert < vergleichswert else -1


# ==================================================
# 6. PORTFOLIOS BEWERTEN
# ==================================================

ergebnisse = []

for _, zeile in kennzahlen.iterrows():

    # K1: Median der Rendite nach einem Jahr

    k1 = punkte_berechnen(
        zeile["median_prozent"],
        benchmark["median_prozent"],
        hoeher_ist_besser=True
    )

    # K2: Annualisierte Volatilität

    k2 = punkte_berechnen(
        zeile["volatilitaet_jahr_prozent"],
        benchmark["volatilitaet_jahr_prozent"],
        hoeher_ist_besser=False
    )

    # K3: Maximum Drawdown
    # Ein weniger negativer Drawdown ist besser

    k3 = punkte_berechnen(
        zeile["maximum_drawdown_prozent"],
        benchmark["maximum_drawdown_prozent"],
        hoeher_ist_besser=True
    )

    # K4: Erholungsdauer

    k4 = punkte_berechnen(
        zeile["erholungsdauer_tage"],
        benchmark["erholungsdauer_tage"],
        hoeher_ist_besser=False
    )

    # K5: Verlustanteil nach einem Jahr

    k5 = punkte_berechnen(
        zeile["verlustanteil_prozent"],
        benchmark["verlustanteil_prozent"],
        hoeher_ist_besser=False
    )

    punkte = [k1, k2, k3, k4, k5]

    gesamtpunkte = sum(punkte)

    score = gesamtpunkte / len(KRITERIEN)

    ergebnisse.append({
        "portfolio": zeile["portfolio"],
        "bitcoin_anteil_prozent":
            zeile["bitcoin_anteil_prozent"],
        "K1": k1,
        "K2": k2,
        "K3": k3,
        "K4": k4,
        "K5": k5,
        "anzahl_besser": punkte.count(1),
        "anzahl_gleich": punkte.count(0),
        "anzahl_schlechter": punkte.count(-1),
        "gesamtpunkte": gesamtpunkte,
        "score": score
    })


bewertung = pd.DataFrame(ergebnisse)

print("\n=== PORTFOLIOBEWERTUNG ===")

print(
    bewertung.to_string(
        index=False,
        float_format=lambda wert: f"{wert:.2f}"
    )
)


# ==================================================
# 7. HYPOTHESENTESTS BERÜCKSICHTIGEN
# ==================================================

haupttest = hypothesentests[
    hypothesentests["haltedauer_monate"] == 12
].iloc[0]

sensitivitaet_test = sensitivitaet.iloc[0]

print("\n=== STATISTISCHE EVIDENZ ===")

print(
    "t-Test, alle Zeiträume:",
    round(haupttest["t_p_wert"], 6)
)

print(
    "Wilcoxon-Test, alle Zeiträume:",
    round(haupttest["wilcoxon_p_wert"], 6)
)

print(
    "t-Test, nicht überlappende Zeiträume:",
    round(sensitivitaet_test["t_p_wert"], 6)
)

print(
    "Wilcoxon-Test, nicht überlappende Zeiträume:",
    round(sensitivitaet_test["wilcoxon_p_wert"], 6)
)

print(
    "Hinweis: Das Scoring ist deskriptiv "
    "und keine Anlageempfehlung."
)


# ==================================================
# GRAFIK 31 - BEWERTUNGSMATRIX
# ==================================================

matrix = bewertung.set_index(
    "portfolio"
)[KRITERIEN]

farben = ListedColormap([
    "#EF9A9A",
    "#E5E7EB",
    "#81C784"
])

normierung = BoundaryNorm(
    [-1.5, -0.5, 0.5, 1.5],
    farben.N
)

fig, ax = plt.subplots(figsize=(11, 6))

ax.imshow(
    matrix.to_numpy(),
    cmap=farben,
    norm=normierung,
    aspect="auto"
)

for zeile in range(len(matrix)):

    for spalte in range(len(KRITERIEN)):

        wert = matrix.iloc[zeile, spalte]

        ax.text(
            spalte,
            zeile,
            f"{wert:+d}" if wert != 0 else "0",
            ha="center",
            va="center",
            fontsize=13
        )

ax.set_xticks(
    range(len(KRITERIEN)),
    [
        "K1\nRendite",
        "K2\nVolatilität",
        "K3\nDrawdown",
        "K4\nErholung",
        "K5\nVerlustanteil"
    ]
)

ax.set_yticks(
    range(len(PORTFOLIOS)),
    [f"{p[1:]} % BTC" for p in PORTFOLIOS]
)

ax.set_title(
    "Bewertungsmatrix der Portfolios\n"
    "Vergleich mit dem reinen MSCI World ETF"
)

legende = [
    Patch(
        facecolor="#81C784",
        label="Besser (+1)"
    ),
    Patch(
        facecolor="#E5E7EB",
        label="Gleich (0)"
    ),
    Patch(
        facecolor="#EF9A9A",
        label="Schlechter (-1)"
    )
]

ax.legend(
    handles=legende,
    loc="upper center",
    bbox_to_anchor=(0.5, -0.15),
    ncol=3
)

plt.tight_layout()

plt.savefig(
    grafikordner / "31_bewertungsmatrix.png",
    dpi=300,
    bbox_inches="tight"
)

plt.close()

print("\nGrafik 31 erfolgreich gespeichert.")


# ==================================================
# GRAFIK 32 - GESAMTSCORE
# ==================================================

plt.figure(figsize=(10, 6))

score_farben = [
    "#81C784" if score > 0
    else "#EF9A9A" if score < 0
    else "#9CA3AF"
    for score in bewertung["score"]
]

balken = plt.bar(
    bewertung["portfolio"],
    bewertung["score"],
    color=score_farben,
    edgecolor="black"
)

plt.bar_label(
    balken,
    fmt="%.2f",
    padding=5
)

plt.axhline(
    y=0,
    color="black",
    linewidth=1
)

plt.ylim(-1.1, 1.1)

plt.xlabel("Portfolio")

plt.ylabel("Score")

plt.title(
    "Gesamtbewertung der Portfolios\n"
    "Fünf gleich gewichtete Kriterien"
)

plt.grid(
    axis="y",
    alpha=0.25
)

plt.tight_layout()

plt.savefig(
    grafikordner / "32_portfolio_gesamtscore.png",
    dpi=300,
    bbox_inches="tight"
)

plt.close()

print("Grafik 32 erfolgreich gespeichert.")


# ==================================================
# 8. QUALITÄTSKONTROLLE
# ==================================================

assert len(bewertung) == 6

assert bewertung[KRITERIEN].isin(
    [-1, 0, 1]
).all().all()

assert bewertung["score"].between(
    -1, 1
).all()

assert (
    bewertung["anzahl_besser"]
    + bewertung["anzahl_gleich"]
    + bewertung["anzahl_schlechter"]
    == 5
).all()

assert (
    bewertung.loc[
        bewertung["portfolio"] == "P0",
        KRITERIEN
    ] == 0
).all().all()

print("Qualitätskontrolle erfolgreich.")


# ==================================================
# 9. ERGEBNISSE SPEICHERN
# ==================================================

kennzahlen.to_csv(
    ausgabeordner / "bewertung_kennzahlen.csv",
    sep=";",
    encoding="utf-8-sig",
    index=False
)

bewertung.to_csv(
    ausgabeordner / "portfoliobewertung.csv",
    sep=";",
    encoding="utf-8-sig",
    index=False
)

print("\nBewertungskennzahlen erfolgreich gespeichert.")

print("Portfoliobewertung erfolgreich gespeichert.")

print("\n=== PORTFOLIOBEWERTUNG ABGESCHLOSSEN ===")