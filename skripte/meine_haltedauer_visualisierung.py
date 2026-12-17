import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

print("=== HALTEDAUER-VISUALISIERUNG ===")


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

haltedauer_ergebnisse = pd.read_csv(
    "daten/aufbereitet/haltedauer_ergebnisse.csv",
    sep=";",
    parse_dates=["einstiegsdatum", "enddatum"]
)

haltedauer_statistik = pd.read_csv(
    "daten/aufbereitet/haltedauer_statistik.csv",
    sep=";"
)

print("Alle Daten erfolgreich geladen.")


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
    "P0", "P5", "P10", "P15", "P20", "P50"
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

HAUPT_HALTEDAUERN = [
    1, 6, 12, 24, 36, 48, 60
]

HALTEDAUER_LABELS = [
    "1 Monat",
    "6 Monate",
    "1 Jahr",
    "2 Jahre",
    "3 Jahre",
    "4 Jahre",
    "5 Jahre"
]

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
# 4. HAUPTANALYSE VORBEREITEN
# ==================================================

hauptstatistik = haltedauer_statistik[
    haltedauer_statistik["haltedauer_monate"].isin(
        HAUPT_HALTEDAUERN
    )
].copy()

# Anzahl gültiger Zeiträume pro Haltedauer

zeitraum_anzahl = (
    hauptstatistik[
        hauptstatistik["portfolio"] == "P0"
    ]
    .set_index("haltedauer_monate")
    .reindex(HAUPT_HALTEDAUERN)["anzahl"]
)

# Achsenbeschriftungen mit Stichprobengröße

achsenbeschriftungen = [
    f"{label}\n(n={anzahl})"
    for label, anzahl in zip(
        HALTEDAUER_LABELS,
        zeitraum_anzahl
    )
]


# ==================================================
# GRAFIK 16 - ZUFÄLLIGE EINSTIEGSZEITPUNKTE
# ==================================================

einstiegsdaten = daten.merge(
    zufallstage,
    left_on="datum",
    right_on="einstiegsdatum",
    how="inner"
)

assert len(einstiegsdaten) == len(zufallstage)

plt.figure(figsize=(13, 6))

plt.plot(
    daten["datum"],
    daten["btc_eur"],
    color="#1F77B4",
    linewidth=1.3,
    label="Bitcoin-Kurs"
)

plt.scatter(
    einstiegsdaten["datum"],
    einstiegsdaten["btc_eur"],
    color="#D62728",
    edgecolors="white",
    s=65,
    zorder=5,
    label="Zufällige Einstiegszeitpunkte"
)

plt.title(
    "Zufällige Einstiegszeitpunkte\n"
    "Zwei Zeitpunkte pro Jahr | Seed: 20261125"
)

plt.xlabel("Datum")

plt.ylabel("Bitcoin-Kurs in EUR")

plt.legend()

plt.grid(alpha=0.25)

grafik_speichern(
    "16_zufaellige_einstiegszeitpunkte.png"
)


# ==================================================
# GRAFIK 17 - RENDITEVERTEILUNG BEI EINEM JAHR
# ==================================================

ein_jahr = haltedauer_ergebnisse[
    haltedauer_ergebnisse["haltedauer_monate"] == 12
]

renditegruppen = []

for portfolio in PORTFOLIOS:

    renditen = ein_jahr[
        ein_jahr["portfolio"] == portfolio
    ]["rendite_prozent"]

    renditegruppen.append(renditen)


plt.figure(figsize=(11, 6))

boxplot = plt.boxplot(
    renditegruppen,
    tick_labels=BESCHRIFTUNGEN,
    patch_artist=True,
    showfliers=True,
    medianprops={
        "color": "black",
        "linewidth": 2
    }
)

for box, portfolio in zip(
    boxplot["boxes"],
    PORTFOLIOS
):

    box.set_facecolor(
        FARBEN[portfolio]
    )

    box.set_alpha(0.8)

plt.axhline(
    y=0,
    color="grey",
    linestyle="--"
)

plt.title(
    "Renditeverteilung der Portfolios\n"
    "Haltedauer: 1 Jahr | n = 17 je Portfolio"
)

plt.xlabel("Anfänglicher Bitcoin-Anteil")

plt.ylabel("Rendite in %")

plt.grid(axis="y", alpha=0.25)

grafik_speichern(
    "17_renditeverteilung_1_jahr.png"
)


# ==================================================
# GRAFIK 18 - MEDIAN NACH HALTEDAUER
# ==================================================

plt.figure(figsize=(12, 6))

for portfolio, beschriftung in zip(
    PORTFOLIOS,
    BESCHRIFTUNGEN
):

    gruppe = hauptstatistik[
        hauptstatistik["portfolio"] == portfolio
    ].set_index(
        "haltedauer_monate"
    ).reindex(HAUPT_HALTEDAUERN)

    plt.plot(
        achsenbeschriftungen,
        gruppe["median_prozent"],
        marker="o",
        color=FARBEN[portfolio],
        linewidth=2,
        label=beschriftung
    )

plt.title(
    "Median der Portfoliorenditen nach Haltedauer\n"
    "Einmalanlage | Buy-and-Hold | Variante A"
)

plt.xlabel("Haltedauer und Anzahl der Zeiträume")

plt.ylabel("Median der Renditen in %")

plt.axhline(
    y=0,
    color="grey",
    linestyle="--"
)

plt.legend(title="Anfänglicher Bitcoin-Anteil")

plt.grid(alpha=0.25)

grafik_speichern(
    "18_median_nach_haltedauer.png"
)


# ==================================================
# GRAFIK 19 - VERLUSTANTEIL NACH HALTEDAUER
# ==================================================

plt.figure(figsize=(12, 6))

for portfolio, beschriftung in zip(
    PORTFOLIOS,
    BESCHRIFTUNGEN
):

    gruppe = hauptstatistik[
        hauptstatistik["portfolio"] == portfolio
    ].set_index(
        "haltedauer_monate"
    ).reindex(HAUPT_HALTEDAUERN)

    plt.plot(
        achsenbeschriftungen,
        gruppe["verlustanteil_prozent"],
        marker="o",
        color=FARBEN[portfolio],
        linewidth=2,
        label=beschriftung
    )

plt.title(
    "Verlustanteil der Portfolios nach Haltedauer\n"
    "Einmalanlage | Buy-and-Hold | Variante A"
)

plt.xlabel("Haltedauer und Anzahl der Zeiträume")

plt.ylabel("Anteil der Zeiträume mit Verlust in %")

plt.ylim(0, 100)

plt.legend(title="Anfänglicher Bitcoin-Anteil")

plt.grid(alpha=0.25)

grafik_speichern(
    "19_verlustanteil_nach_haltedauer.png"
)


# ==================================================
# GRAFIK 20 - SPANNWEITE NACH HALTEDAUER
# ==================================================

plt.figure(figsize=(12, 6))

for portfolio, beschriftung in zip(
    PORTFOLIOS,
    BESCHRIFTUNGEN
):

    gruppe = hauptstatistik[
        hauptstatistik["portfolio"] == portfolio
    ].set_index(
        "haltedauer_monate"
    ).reindex(HAUPT_HALTEDAUERN)

    plt.plot(
        achsenbeschriftungen,
        gruppe["spannweite_prozentpunkte"],
        marker="o",
        color=FARBEN[portfolio],
        linewidth=2,
        label=beschriftung
    )

plt.title(
    "Spannweite der Portfoliorenditen nach Haltedauer\n"
    "Maximum minus Minimum"
)

plt.xlabel("Haltedauer und Anzahl der Zeiträume")

plt.ylabel("Spannweite in Prozentpunkten")

plt.legend(title="Anfänglicher Bitcoin-Anteil")

plt.grid(alpha=0.25)

grafik_speichern(
    "20_spannweite_nach_haltedauer.png"
)


print(
    "\n=== HALTEDAUER-VISUALISIERUNG ABGESCHLOSSEN ==="
)