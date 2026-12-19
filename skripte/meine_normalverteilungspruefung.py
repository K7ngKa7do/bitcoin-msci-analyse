import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from scipy import stats
from pathlib import Path

print("=== NORMALVERTEILUNGSPRÜFUNG ===")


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

print("\n=== DATENGRUNDLAGE ===")

print("Anzahl der Investitionszeiträume:", len(daten))


# ==================================================
# 2. EINSTELLUNGEN
# ==================================================

SIGNIFIKANZNIVEAU = 0.05

SEED = 20261125

MONTE_CARLO_STICHPROBEN = 9999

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

print("\n=== RENDITEDIFFERENZEN ===")

print(
    daten[[
        "einstiegsdatum",
        "haltedauer",
        "bitcoin_rendite_prozent",
        "etf_rendite_prozent",
        "renditedifferenz_prozentpunkte"
    ]].head().to_string(
        index=False,
        float_format=lambda wert: f"{wert:.2f}"
    )
)


# ==================================================
# 4. NORMALVERTEILUNG PRÜFEN
# ==================================================

print("\n=== NORMALVERTEILUNGSTESTS ===")

ergebnisse = []

for monate, haltedauer in HALTEDAUERN.items():

    gruppe = daten[
        daten["haltedauer_monate"] == monate
    ]

    differenzen = gruppe[
        "renditedifferenz_prozentpunkte"
    ].to_numpy()

    anzahl = len(differenzen)

    # Datenqualität kontrollieren

    assert anzahl >= 3

    assert np.isfinite(differenzen).all()

    assert np.std(differenzen) > 0

    # Shapiro-Wilk-Test

    shapiro_test = stats.shapiro(differenzen)

    # Kolmogorov-Smirnov-Test
    # Mit Monte-Carlo-Kalibrierung

    ks_test = stats.goodness_of_fit(
        stats.norm,
        differenzen,
        statistic="ks",
        n_mc_samples=MONTE_CARLO_STICHPROBEN,
        rng=np.random.default_rng(SEED)
    )

    # Ergebnisse interpretieren

    shapiro_entscheidung = (
        "H0 verwerfen"
        if shapiro_test.pvalue < SIGNIFIKANZNIVEAU
        else "H0 nicht verwerfen"
    )

    ks_entscheidung = (
        "H0 verwerfen"
        if ks_test.pvalue < SIGNIFIKANZNIVEAU
        else "H0 nicht verwerfen"
    )

    # Ergebnisse anzeigen

    print(f"\n--- {haltedauer} ---")

    print(f"Anzahl: {anzahl}")

    print(
        f"Shapiro-Wilk p-Wert: "
        f"{shapiro_test.pvalue:.6f}"
    )

    print(
        f"Shapiro-Wilk: "
        f"{shapiro_entscheidung}"
    )

    print(
        f"KS-Monte-Carlo p-Wert: "
        f"{ks_test.pvalue:.6f}"
    )

    print(
        f"KS-Test: {ks_entscheidung}"
    )

    # Ergebnisse speichern

    ergebnisse.append({
        "haltedauer": haltedauer,
        "haltedauer_monate": monate,
        "anzahl": anzahl,
        "shapiro_statistik": shapiro_test.statistic,
        "shapiro_p_wert": shapiro_test.pvalue,
        "shapiro_entscheidung": shapiro_entscheidung,
        "ks_statistik": ks_test.statistic,
        "ks_p_wert": ks_test.pvalue,
        "ks_entscheidung": ks_entscheidung,
        "signifikanzniveau": SIGNIFIKANZNIVEAU
    })


# ==================================================
# 5. ERGEBNISTABELLE ERSTELLEN
# ==================================================

normalverteilung_ergebnisse = pd.DataFrame(
    ergebnisse
)

print("\n=== NORMALVERTEILUNGSVERGLEICH ===")

print(
    normalverteilung_ergebnisse[[
        "haltedauer",
        "anzahl",
        "shapiro_p_wert",
        "ks_p_wert",
        "shapiro_entscheidung",
        "ks_entscheidung"
    ]].to_string(
        index=False,
        float_format=lambda wert: f"{wert:.6f}"
    )
)


# ==================================================
# 6. HAUPTANALYSE: 1 JAHR
# ==================================================

ein_jahr = daten[
    daten["haltedauer_monate"] == 12
].copy()

differenzen_ein_jahr = ein_jahr[
    "renditedifferenz_prozentpunkte"
]

print("\n=== HAUPTANALYSE: 1 JAHR ===")

print(
    "Anzahl der Renditedifferenzen:",
    len(differenzen_ein_jahr)
)

print(
    ein_jahr[[
        "einstiegsdatum",
        "bitcoin_rendite_prozent",
        "etf_rendite_prozent",
        "renditedifferenz_prozentpunkte"
    ]].to_string(
        index=False,
        float_format=lambda wert: f"{wert:.2f}"
    )
)


# ==================================================
# GRAFIK 21 - QQ-PLOT
# ==================================================

plt.figure(figsize=(9, 6))

stats.probplot(
    differenzen_ein_jahr,
    dist="norm",
    plot=plt
)

plt.title(
    "QQ-Plot der Renditedifferenzen\n"
    f"Bitcoin minus MSCI World ETF | "
    f"1 Jahr | n = {len(ein_jahr)}"
)

plt.xlabel("Theoretische Quantile der Normalverteilung")

plt.ylabel("Beobachtete Renditedifferenzen in Prozentpunkten")

plt.grid(alpha=0.25)

plt.tight_layout()

plt.savefig(
    grafikordner / "21_qq_plot_renditedifferenzen.png",
    dpi=300,
    bbox_inches="tight"
)

plt.close()

print("\nGrafik 21 erfolgreich gespeichert.")


# ==================================================
# 7. ERGEBNISSE SPEICHERN
# ==================================================

normalverteilung_ergebnisse.to_csv(
    ausgabeordner / "normalverteilung_ergebnisse.csv",
    sep=";",
    encoding="utf-8-sig",
    index=False
)

ein_jahr.to_csv(
    ausgabeordner / "renditedifferenzen_1_jahr.csv",
    sep=";",
    encoding="utf-8-sig",
    index=False
)

print("\nNormalverteilungsergebnisse gespeichert.")

print("Renditedifferenzen erfolgreich gespeichert.")

print("\n=== NORMALVERTEILUNGSPRÜFUNG ABGESCHLOSSEN ===")