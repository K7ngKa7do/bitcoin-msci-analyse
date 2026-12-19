import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from scipy import stats
from pathlib import Path

print("=== HYPOTHESENTESTS ===")


# ==================================================
# 1. DATEN LADEN
# ==================================================

daten = pd.read_csv(
    "daten/aufbereitet/investitionszeitraeume.csv",
    sep=";",
    parse_dates=[
        "einstiegsdatum",
        "tatsaechliches_enddatum"
    ]
)

normalverteilung = pd.read_csv(
    "daten/aufbereitet/normalverteilung_ergebnisse.csv",
    sep=";"
)

print("Investitionszeiträume:", len(daten))


# ==================================================
# 2. EINSTELLUNGEN
# ==================================================

SIGNIFIKANZNIVEAU = 0.05

HALTEDAUERN = {
    1: "1 Monat",
    6: "6 Monate",
    12: "1 Jahr",
    24: "2 Jahre",
    36: "3 Jahre",
    48: "4 Jahre",
    60: "5 Jahre"
}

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
# 3. RENDITEDIFFERENZEN BERECHNEN
# ==================================================

daten["renditedifferenz_prozentpunkte"] = (
    daten["bitcoin_rendite_prozent"]
    - daten["etf_rendite_prozent"]
)

assert np.isfinite(
    daten["renditedifferenz_prozentpunkte"]
).all()


# ==================================================
# 4. FUNKTION FÜR DIE HYPOTHESENTESTS
# ==================================================

def tests_berechnen(gruppe):

    differenzen = gruppe[
        "renditedifferenz_prozentpunkte"
    ].to_numpy()

    # Gepaarter t-Test

    t_test = stats.ttest_1samp(
        differenzen,
        popmean=0,
        alternative="two-sided"
    )

    # Wilcoxon-Test

    wilcoxon_test = stats.wilcoxon(
        differenzen,
        alternative="two-sided"
    )

    # Positive und negative Differenzen zählen

    anzahl_positiv = int(
        (differenzen > 0).sum()
    )

    anzahl_negativ = int(
        (differenzen < 0).sum()
    )

    anzahl_ungleich_null = (
        anzahl_positiv + anzahl_negativ
    )

    # Vorzeichentest

    vorzeichentest = stats.binomtest(
        anzahl_positiv,
        n=anzahl_ungleich_null,
        p=0.5,
        alternative="two-sided"
    )

    return {
        "anzahl": len(differenzen),
        "mittelwert_differenz":
            differenzen.mean(),
        "median_differenz":
            np.median(differenzen),
        "anzahl_positiv": anzahl_positiv,
        "anzahl_negativ": anzahl_negativ,
        "t_statistik": t_test.statistic,
        "t_p_wert": t_test.pvalue,
        "wilcoxon_statistik":
            wilcoxon_test.statistic,
        "wilcoxon_p_wert":
            wilcoxon_test.pvalue,
        "vorzeichentest_p_wert":
            vorzeichentest.pvalue
    }


# ==================================================
# 5. HYPOTHESENTESTS NACH HALTEDAUER
# ==================================================

print("\n=== HYPOTHESENTESTS NACH HALTEDAUER ===")

ergebnisse = []

for monate, haltedauer in HALTEDAUERN.items():

    gruppe = daten[
        daten["haltedauer_monate"] == monate
    ].copy()

    testergebnis = tests_berechnen(gruppe)

    normaltest = normalverteilung[
        normalverteilung["haltedauer_monate"]
        == monate
    ].iloc[0]

    ergebnisse.append({
        "haltedauer": haltedauer,
        "haltedauer_monate": monate,
        **testergebnis,
        "shapiro_p_wert":
            normaltest["shapiro_p_wert"],
        "ks_p_wert":
            normaltest["ks_p_wert"],
        "signifikanzniveau":
            SIGNIFIKANZNIVEAU,
        "analyseart":
            "Explorativ"
    })


hypothesentest_ergebnisse = pd.DataFrame(
    ergebnisse
)


# ==================================================
# 6. ERGEBNISSE ANZEIGEN
# ==================================================

print("\n=== HYPOTHESENTEST-VERGLEICH ===")

print(
    hypothesentest_ergebnisse[[
        "haltedauer",
        "anzahl",
        "mittelwert_differenz",
        "median_differenz",
        "t_p_wert",
        "wilcoxon_p_wert",
        "vorzeichentest_p_wert"
    ]].to_string(
        index=False,
        float_format=lambda wert: f"{wert:.6f}"
    )
)


# ==================================================
# 7. HAUPTANALYSE: EIN JAHR
# ==================================================

print("\n=== HAUPTANALYSE: 1 JAHR ===")

ein_jahr = daten[
    daten["haltedauer_monate"] == 12
].copy()

haupttest = hypothesentest_ergebnisse[
    hypothesentest_ergebnisse[
        "haltedauer_monate"
    ] == 12
].iloc[0]

print("Anzahl:", haupttest["anzahl"])

print(
    "Mittlere Renditedifferenz:",
    round(haupttest["mittelwert_differenz"], 2),
    "Prozentpunkte"
)

print(
    "Median der Renditedifferenzen:",
    round(haupttest["median_differenz"], 2),
    "Prozentpunkte"
)

print(
    "Positive Differenzen:",
    haupttest["anzahl_positiv"]
)

print(
    "Negative Differenzen:",
    haupttest["anzahl_negativ"]
)

print(
    f"t-Test p-Wert: "
    f"{haupttest['t_p_wert']:.6f}"
)

print(
    f"Wilcoxon p-Wert: "
    f"{haupttest['wilcoxon_p_wert']:.6f}"
)

print(
    f"Vorzeichentest p-Wert: "
    f"{haupttest['vorzeichentest_p_wert']:.6f}"
)


# ==================================================
# 8. SENSITIVITÄTSANALYSE
# NICHT ÜBERLAPPENDE ZEITRÄUME
# ==================================================

print("\n=== SENSITIVITÄTSANALYSE ===")

ein_jahr = ein_jahr.sort_values(
    "einstiegsdatum"
)

ausgewaehlte_zeitraeume = []

letztes_enddatum = pd.Timestamp.min

for _, zeile in ein_jahr.iterrows():

    if zeile["einstiegsdatum"] >= letztes_enddatum:

        ausgewaehlte_zeitraeume.append(zeile)

        letztes_enddatum = zeile[
            "tatsaechliches_enddatum"
        ]

nicht_ueberlappend = pd.DataFrame(
    ausgewaehlte_zeitraeume
)

print(
    "Nicht überlappende Zeiträume:",
    len(nicht_ueberlappend)
)

print(
    nicht_ueberlappend[[
        "einstiegsdatum",
        "tatsaechliches_enddatum",
        "renditedifferenz_prozentpunkte"
    ]].to_string(
        index=False,
        float_format=lambda wert: f"{wert:.2f}"
    )
)

sensitivitaet = tests_berechnen(
    nicht_ueberlappend
)

sensitivitaet_ergebnisse = pd.DataFrame(
    [sensitivitaet]
)

print(
    "\n",
    sensitivitaet_ergebnisse.to_string(
        index=False,
        float_format=lambda wert: f"{wert:.6f}"
    )
)


# ==================================================
# 9. GRAFIK 22 - P-WERTE NACH HALTEDAUER
# ==================================================

positionen = np.arange(
    len(hypothesentest_ergebnisse)
)

breite = 0.25

plt.figure(figsize=(12, 6))

plt.bar(
    positionen - breite,
    hypothesentest_ergebnisse["t_p_wert"],
    width=breite,
    label="t-Test",
    color="#1F77B4"
)

plt.bar(
    positionen,
    hypothesentest_ergebnisse["wilcoxon_p_wert"],
    width=breite,
    label="Wilcoxon-Test",
    color="#FF7F0E"
)

plt.bar(
    positionen + breite,
    hypothesentest_ergebnisse[
        "vorzeichentest_p_wert"
    ],
    width=breite,
    label="Vorzeichentest",
    color="#64748B"
)

plt.axhline(
    y=SIGNIFIKANZNIVEAU,
    color="red",
    linestyle="--",
    label="Signifikanzniveau: 0,05"
)

plt.xticks(
    positionen,
    hypothesentest_ergebnisse["haltedauer"]
)

plt.xlabel("Haltedauer")

plt.ylabel("p-Wert")

plt.title(
    "Hypothesentests nach Haltedauer\n"
    "Explorative Analyse – Bitcoin vs. MSCI World ETF"
)

plt.ylim(0, 1)

plt.legend()

plt.grid(axis="y", alpha=0.25)

plt.tight_layout()

plt.savefig(
    grafikordner / "22_hypothesentests_p_werte.png",
    dpi=300,
    bbox_inches="tight"
)

plt.close()

print("\nGrafik 22 erfolgreich gespeichert.")


# ==================================================
# 10. QUALITÄTSKONTROLLE
# ==================================================

assert len(hypothesentest_ergebnisse) == 7

for spalte in [
    "t_p_wert",
    "wilcoxon_p_wert",
    "vorzeichentest_p_wert"
]:

    assert hypothesentest_ergebnisse[
        spalte
    ].between(0, 1).all()

print("Qualitätskontrolle erfolgreich.")


# ==================================================
# 11. ERGEBNISSE SPEICHERN
# ==================================================

hypothesentest_ergebnisse.to_csv(
    ausgabeordner / "hypothesentest_ergebnisse.csv",
    sep=";",
    encoding="utf-8-sig",
    index=False
)

nicht_ueberlappend.to_csv(
    ausgabeordner / "nicht_ueberlappende_zeitraeume.csv",
    sep=";",
    encoding="utf-8-sig",
    index=False
)

sensitivitaet_ergebnisse.to_csv(
    ausgabeordner / "sensitivitaet_hypothesentests.csv",
    sep=";",
    encoding="utf-8-sig",
    index=False
)

print("\nHypothesentestergebnisse gespeichert.")

print("Sensitivitätsanalyse gespeichert.")

print("\n=== HYPOTHESENTESTS ABGESCHLOSSEN ===")