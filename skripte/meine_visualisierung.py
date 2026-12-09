import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

# Einheitliche Farben für alle Grafiken

FARBE_BITCOIN = "#1F77B4"
FARBE_ETF = "#FF7F0E"

print("=== DATENVISUALISIERUNG ===")


# 1. Vergleichsdaten laden

vergleich = pd.read_csv(
    "daten/aufbereitet/variantenvergleich_gemeinsam.csv",
    sep=";"
)


# 2. Ausgabeordner erstellen

ausgabeordner = Path("abbildungen/bobo")
ausgabeordner.mkdir(parents=True, exist_ok=True)

# Grafiken anzeigen oder nur speichern
GRAFIKEN_ANZEIGEN = False


# ==================================================
# GRAFIK 1 - ANNUALISIERTE VOLATILITÄT
# ==================================================

print("\n=== GRAFIK 1 - ANNUALISIERTE VOLATILITÄT ===")

# Grafikdaten auswählen

grafikdaten = vergleich.set_index("variante")[
    [
        "btc_volatilitaet_jahr_prozent",
        "etf_volatilitaet_jahr_prozent"
    ]
]

grafikdaten.columns = ["Bitcoin", "MSCI World ETF"]


# Säulendiagramm erstellen

ax = grafikdaten.plot(
    kind="bar",
    figsize=(10, 6),
    width=0.65,
    color=[FARBE_BITCOIN, FARBE_ETF]
)



# Titel und Achsenbeschriftungen

plt.title(
    "Annualisierte Volatilität im Variantenvergleich\n"
    "Untersuchungszeitraum: 21.08.2017 – 27.09.2026"
)

plt.xlabel("Variante")
plt.ylabel("Annualisierte Volatilität (%)")

plt.xticks(rotation=0)
plt.legend()
plt.grid(axis="y", alpha=0.3)

ax.set_axisbelow(True)
ax.set_ylim(0, grafikdaten.max().max() * 1.15)


# Werte über den Säulen anzeigen

for balken in ax.containers:
    ax.bar_label(
        balken,
        fmt="%.2f %%",
        padding=3
    )

plt.tight_layout()


# Grafik speichern

plt.savefig(
    ausgabeordner / "01_volatilitaet_vergleich.png",
    dpi=300,
    bbox_inches="tight"
)

print("Grafik 1 erfolgreich gespeichert.")


# Grafik bei Bedarf anzeigen

if GRAFIKEN_ANZEIGEN:
    plt.show()

# Grafik schließen

plt.close()


# ==================================================
# GRAFIK 2 - ANNUALISIERTE RENDITE
# ==================================================

print("\n=== GRAFIK 2 - ANNUALISIERTE RENDITE ===")

# Grafikdaten auswählen

grafikdaten = vergleich.set_index("variante")[
    [
        "btc_rendite_jahr_prozent",
        "etf_rendite_jahr_prozent"
    ]
]

grafikdaten.columns = ["Bitcoin", "MSCI World ETF"]


# Säulendiagramm erstellen

ax = grafikdaten.plot(
    kind="bar",
    figsize=(10, 6),
    width=0.65,
    color=[FARBE_BITCOIN, FARBE_ETF]
)

# Titel und Achsenbeschriftungen

plt.title(
    "Annualisierte Rendite im Variantenvergleich\n"
    "Untersuchungszeitraum: 21.08.2017 – 27.09.2026"
)

plt.xlabel("Variante")
plt.ylabel("Annualisierte Rendite (%)")

plt.xticks(rotation=0)
plt.legend()
plt.grid(axis="y", alpha=0.3)

ax.set_axisbelow(True)
ax.set_ylim(0, grafikdaten.max().max() * 1.15)


# Werte über den Säulen anzeigen

for balken in ax.containers:
    ax.bar_label(
        balken,
        fmt="%.2f %%",
        padding=3
    )

plt.tight_layout()


# Grafik speichern

plt.savefig(
    ausgabeordner / "02_rendite_vergleich.png",
    dpi=300,
    bbox_inches="tight"
)

print("Grafik 2 erfolgreich gespeichert.")


# Grafik bei Bedarf anzeigen

if GRAFIKEN_ANZEIGEN:
    plt.show()

# Grafik schließen

plt.close()


# ==================================================
# GRAFIK 3 - MAXIMUM DRAWDOWN
# ==================================================

print("\n=== GRAFIK 3 - MAXIMUM DRAWDOWN ===")

# Grafikdaten auswählen

grafikdaten = vergleich.set_index("variante")[
    [
        "btc_maximum_drawdown_prozent",
        "etf_maximum_drawdown_prozent"
    ]
]

grafikdaten.columns = ["Bitcoin", "MSCI World ETF"]


# Säulendiagramm erstellen

ax = grafikdaten.plot(
    kind="bar",
    figsize=(10, 6),
    width=0.65,
    color=[FARBE_BITCOIN, FARBE_ETF]
)


# Titel und Achsenbeschriftungen

plt.title(
    "Maximum Drawdown im Variantenvergleich\n"
    "Untersuchungszeitraum: 21.08.2017 – 27.09.2026"
)

plt.xlabel("Variante")
plt.ylabel("Maximum Drawdown (%)")

plt.xticks(rotation=0)
plt.legend()
plt.grid(axis="y", alpha=0.3)

ax.set_axisbelow(True)

# Negative Y-Achse festlegen

ax.set_ylim(-100, 0)

# Nulllinie hinzufügen

ax.axhline(0, color="black", linewidth=1)


# Werte an den Säulen anzeigen

for balken in ax.containers:
    ax.bar_label(
        balken,
        fmt="%.2f %%",
        padding=3
    )

plt.tight_layout()


# Grafik speichern

plt.savefig(
    ausgabeordner / "03_maximum_drawdown.png",
    dpi=300,
    bbox_inches="tight"
)

print("Grafik 3 erfolgreich gespeichert.")


# Grafik bei Bedarf anzeigen

if GRAFIKEN_ANZEIGEN:
    plt.show()

# Grafik schließen

plt.close()




# ==================================================
# GRAFIK 4 - PEARSON-KORRELATION
# ==================================================

print("\n=== GRAFIK 4 - PEARSON-KORRELATION ===")

# Grafikdaten auswählen

grafikdaten = vergleich.set_index("variante")[
    "pearson_korrelation"
]


# Säulendiagramm erstellen

ax = grafikdaten.plot(
    kind="bar",
    figsize=(10, 6),
    width=0.5,
    color="#64748B"
)


# Titel und Achsenbeschriftungen

plt.title(
    "Pearson-Korrelation zwischen Bitcoin und MSCI World ETF\n"
    "Untersuchungszeitraum: 21.08.2017 – 27.09.2026"
)

plt.xlabel("Variante")
plt.ylabel("Pearson-Korrelationskoeffizient")

plt.xticks(rotation=0)
plt.grid(axis="y", alpha=0.3)

ax.set_axisbelow(True)


# Wertebereich der Korrelation festlegen

ax.set_ylim(-1, 1)


# Nulllinie hinzufügen

ax.axhline(0, color="black", linewidth=1)


# Werte über den Säulen anzeigen

for balken in ax.containers:
    ax.bar_label(
        balken,
        fmt="%.4f",
        padding=5
    )

plt.tight_layout()


# Grafik speichern

plt.savefig(
    ausgabeordner / "04_korrelation.png",
    dpi=300,
    bbox_inches="tight"
)

print("Grafik 4 erfolgreich gespeichert.")


# Grafik bei Bedarf anzeigen

if GRAFIKEN_ANZEIGEN:
    plt.show()


# Grafik schließen

plt.close()


# ==================================================
# GRAFIK 5 - STREUDIAGRAMM
# ==================================================

print("\n=== GRAFIK 5 - STREUDIAGRAMM ===")


# Daten der Variante A laden

variante_a = pd.read_csv(
    "daten/aufbereitet/variante_a.csv",
    sep=";",
    parse_dates=["datum"]
)


# Gemeinsamen Untersuchungszeitraum auswählen

variante_a = variante_a[
    variante_a["datum"].between(
        "2017-08-21",
        "2026-09-27"
    )
].copy()

variante_a = variante_a.sort_values("datum")


# Renditen neu berechnen

variante_a["btc_rendite"] = (
    variante_a["btc_eur"].pct_change(fill_method=None) * 100
)

variante_a["etf_rendite"] = (
    variante_a["etf_eur"].pct_change(fill_method=None) * 100
)


# Fehlende Renditen entfernen

streudaten = variante_a.dropna(
    subset=["btc_rendite", "etf_rendite"]
)


# Pearson-Korrelation berechnen

korrelation = streudaten["btc_rendite"].corr(
    streudaten["etf_rendite"]
)

print("Anzahl der Beobachtungen:", len(streudaten))
print("Pearson-Korrelation:", round(korrelation, 4))


# Streudiagramm erstellen

plt.figure(figsize=(10, 6))

plt.scatter(
    streudaten["etf_rendite"],
    streudaten["btc_rendite"],
    color="#64748B",
    alpha=0.4,
    s=15
)


# Titel und Achsenbeschriftungen

plt.title(
    "Zusammenhang zwischen Bitcoin- und ETF-Renditen\n"
    "Variante A - Gemeinsame Handelstage"
)

plt.xlabel("MSCI World ETF - Rendite (%)")
plt.ylabel("Bitcoin - Rendite (%)")


# Nulllinien hinzufügen

plt.axhline(0, color="black", linewidth=0.8)
plt.axvline(0, color="black", linewidth=0.8)

plt.grid(alpha=0.2)


# Korrelationskoeffizient anzeigen

plt.text(
    0.03,
    0.95,
    f"Pearson-Korrelation: {korrelation:.4f}\n"
    f"Beobachtungen: {len(streudaten)}",
    transform=plt.gca().transAxes,
    verticalalignment="top",
    bbox=dict(
        facecolor="white",
        alpha=0.9
    )
)

plt.tight_layout()


# Grafik speichern

plt.savefig(
    ausgabeordner / "05_streudiagramm.png",
    dpi=300,
    bbox_inches="tight"
)

print("Grafik 5 erfolgreich gespeichert.")


# Grafik bei Bedarf anzeigen

if GRAFIKEN_ANZEIGEN:
    plt.show()


# Grafik schließen

plt.close()


# ==================================================
# GRAFIK 6 - WERTENTWICKLUNG
# ==================================================

print("\n=== GRAFIK 6 - WERTENTWICKLUNG ===")


# Anfangsinvestition festlegen

anfangsinvestition = 1000


# Wertentwicklung berechnen

wertentwicklung = variante_a[
    ["datum", "btc_eur", "etf_eur"]
].copy()

wertentwicklung["bitcoin_wert"] = (
    wertentwicklung["btc_eur"]
    / wertentwicklung["btc_eur"].iloc[0]
    * anfangsinvestition
)

wertentwicklung["etf_wert"] = (
    wertentwicklung["etf_eur"]
    / wertentwicklung["etf_eur"].iloc[0]
    * anfangsinvestition
)


# Anfangs- und Endwerte kontrollieren

print("Anfangsinvestition:", anfangsinvestition, "EUR")

print(
    "Bitcoin-Endwert:",
    round(wertentwicklung["bitcoin_wert"].iloc[-1], 2),
    "EUR"
)

print(
    "ETF-Endwert:",
    round(wertentwicklung["etf_wert"].iloc[-1], 2),
    "EUR"
)


# Liniendiagramm erstellen

plt.figure(figsize=(12, 6))

plt.plot(
    wertentwicklung["datum"],
    wertentwicklung["bitcoin_wert"],
    label="Bitcoin",
    color=FARBE_BITCOIN,
    linewidth=1.5
)

plt.plot(
    wertentwicklung["datum"],
    wertentwicklung["etf_wert"],
    label="MSCI World ETF",
    color=FARBE_ETF,
    linewidth=1.5
)


# Anfangsinvestition als Referenzlinie

plt.axhline(
    anfangsinvestition,
    color="gray",
    linestyle="--",
    linewidth=1,
    label="Anfangsinvestition"
)


# Titel und Achsenbeschriftungen

plt.title(
    "Wertentwicklung einer Investition von 1.000 Euro\n"
    "Variante A - Gemeinsame Handelstage"
)

plt.xlabel("Datum")
plt.ylabel("Anlagewert (EUR)")

plt.legend()
plt.grid(alpha=0.3)

plt.tight_layout()


# Grafik speichern

plt.savefig(
    ausgabeordner / "06_wertentwicklung.png",
    dpi=300,
    bbox_inches="tight"
)

print("Grafik 6 erfolgreich gespeichert.")


# Grafik bei Bedarf anzeigen

if GRAFIKEN_ANZEIGEN:
    plt.show()


# Grafik schließen

plt.close()

# ==================================================
# GRAFIK 7 - BOXPLOT
# ==================================================

print("\n=== GRAFIK 7 - BOXPLOT ===")


# Renditedaten auswählen

boxplot_daten = [
    streudaten["btc_rendite"],
    streudaten["etf_rendite"]
]


# Boxplot erstellen

fig, ax = plt.subplots(figsize=(10, 6))

boxplot = ax.boxplot(
    boxplot_daten,
    tick_labels=["Bitcoin", "MSCI World ETF"],
    patch_artist=True,
    widths=0.4,
    showfliers=True
)


# Einheitliche Farben verwenden

farben = [FARBE_BITCOIN, FARBE_ETF]

for box, farbe in zip(boxplot["boxes"], farben):
    box.set_facecolor(farbe)
    box.set_alpha(0.7)


# Medianlinien formatieren

for median in boxplot["medians"]:
    median.set_color("black")
    median.set_linewidth(2)


# Ausreißer formatieren

for ausreisser, farbe in zip(boxplot["fliers"], farben):
    ausreisser.set_markerfacecolor(farbe)
    ausreisser.set_markeredgecolor(farbe)
    ausreisser.set_markersize(3)
    ausreisser.set_alpha(0.4)


# Titel und Achsenbeschriftungen

plt.title(
    "Verteilung der Bitcoin- und ETF-Renditen\n"
    "Variante A - Gemeinsame Handelstage"
)

plt.xlabel("Anlageklasse")
plt.ylabel("Rendite (%)")


# Nulllinie hinzufügen

plt.axhline(
    0,
    color="gray",
    linestyle="--",
    linewidth=1
)

plt.grid(axis="y", alpha=0.3)

ax.set_axisbelow(True)

plt.tight_layout()


# Grafik speichern

plt.savefig(
    ausgabeordner / "07_boxplot.png",
    dpi=300,
    bbox_inches="tight"
)

print("Grafik 7 erfolgreich gespeichert.")


# Grafik bei Bedarf anzeigen

if GRAFIKEN_ANZEIGEN:
    plt.show()


# Grafik schließen

plt.close()


# ==================================================
# GRAFIK 8 - HISTOGRAMM
# ==================================================

print("\n=== GRAFIK 8 - HISTOGRAMM ===")


# Renditedaten auswählen

bitcoin_renditen = streudaten["btc_rendite"]
etf_renditen = streudaten["etf_rendite"]


# Gemeinsame Klassengrenzen bestimmen

import numpy as np

minimum = min(
    bitcoin_renditen.min(),
    etf_renditen.min()
)

maximum = max(
    bitcoin_renditen.max(),
    etf_renditen.max()
)

klassengrenzen = np.linspace(minimum, maximum, 81)


# Histogramm erstellen

fig, ax = plt.subplots(figsize=(12, 6))


# Bitcoin-Histogramm

ax.hist(
    bitcoin_renditen,
    bins=klassengrenzen,
    color=FARBE_BITCOIN,
    alpha=0.6,
    label="Bitcoin",
    edgecolor="white"
)


# ETF-Histogramm

ax.hist(
    etf_renditen,
    bins=klassengrenzen,
    color=FARBE_ETF,
    alpha=0.6,
    label="MSCI World ETF",
    edgecolor="white"
)


# Titel und Achsenbeschriftungen

plt.title(
    "Häufigkeitsverteilung der Bitcoin- und ETF-Renditen\n"
    "Variante A - Gemeinsame Handelstage"
)

plt.xlabel("Rendite (%)")
plt.ylabel("Absolute Häufigkeit")

plt.legend()


# Nulllinie hinzufügen

plt.axvline(
    0,
    color="black",
    linestyle="--",
    linewidth=1
)


# Gitternetz hinzufügen

plt.grid(axis="y", alpha=0.3)

ax.set_axisbelow(True)

plt.tight_layout()


# Grafik speichern

plt.savefig(
    ausgabeordner / "08_histogramm.png",
    dpi=300,
    bbox_inches="tight"
)

print("Grafik 8 erfolgreich gespeichert.")


# Grafik bei Bedarf anzeigen

if GRAFIKEN_ANZEIGEN:
    plt.show()


# Grafik schließen

plt.close()












# ==================================================
# ABSCHLUSS
# ==================================================

print("\nSpeicherort:", ausgabeordner.resolve())

print("\n=== DATENVISUALISIERUNG ABGESCHLOSSEN ===")