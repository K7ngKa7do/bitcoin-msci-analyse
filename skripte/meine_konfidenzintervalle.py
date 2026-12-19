import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from scipy import stats
from pathlib import Path

print("=== KONFIDENZINTERVALLE ===")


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

nicht_ueberlappend = pd.read_csv(
    "daten/aufbereitet/nicht_ueberlappende_zeitraeume.csv",
    sep=";"
)

print("Investitionszeiträume:", len(daten))

print(
    "Nicht überlappende Zeiträume:",
    len(nicht_ueberlappend)
)


# ==================================================
# 2. EINSTELLUNGEN
# ==================================================

KONFIDENZNIVEAU = 0.95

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
# 4. FUNKTION FÜR DAS KONFIDENZINTERVALL
# ==================================================

def konfidenzintervall_berechnen(differenzen):

    differenzen = np.asarray(
        differenzen,
        dtype=float
    )

    anzahl = len(differenzen)

    assert anzahl >= 2

    assert np.isfinite(differenzen).all()

    # Mittelwert berechnen

    mittelwert = np.mean(differenzen)

    # Standardabweichung berechnen

    standardabweichung = np.std(
        differenzen,
        ddof=1
    )

    # Standardfehler berechnen

    standardfehler = (
        standardabweichung / np.sqrt(anzahl)
    )

    # Freiheitsgrade bestimmen

    freiheitsgrade = anzahl - 1

    # Kritischen t-Wert bestimmen

    kritischer_t_wert = stats.t.ppf(
        (1 + KONFIDENZNIVEAU) / 2,
        df=freiheitsgrade
    )

    # Fehlerspanne berechnen

    fehlerspanne = (
        kritischer_t_wert * standardfehler
    )

    # Intervallgrenzen berechnen

    untergrenze = mittelwert - fehlerspanne

    obergrenze = mittelwert + fehlerspanne

    return {
        "anzahl": anzahl,
        "mittelwert_prozentpunkte": mittelwert,
        "standardabweichung": standardabweichung,
        "standardfehler": standardfehler,
        "freiheitsgrade": freiheitsgrade,
        "kritischer_t_wert": kritischer_t_wert,
        "untergrenze": untergrenze,
        "obergrenze": obergrenze,
        "intervallbreite": obergrenze - untergrenze,
        "null_im_intervall":
            untergrenze <= 0 <= obergrenze,
        "konfidenzniveau": KONFIDENZNIVEAU
    }


# ==================================================
# 5. KONFIDENZINTERVALLE NACH HALTEDAUER
# ==================================================

print("\n=== KONFIDENZINTERVALLE NACH HALTEDAUER ===")

ergebnisse = []

for monate, haltedauer in HALTEDAUERN.items():

    gruppe = daten[
        daten["haltedauer_monate"] == monate
    ]

    differenzen = gruppe[
        "renditedifferenz_prozentpunkte"
    ]

    intervall = konfidenzintervall_berechnen(
        differenzen
    )

    ergebnisse.append({
        "haltedauer": haltedauer,
        "haltedauer_monate": monate,
        "analyseart": "Explorativ",
        "zeitraeume": "Alle",
        **intervall
    })


konfidenzintervalle = pd.DataFrame(
    ergebnisse
)

print(
    konfidenzintervalle[[
        "haltedauer",
        "anzahl",
        "mittelwert_prozentpunkte",
        "untergrenze",
        "obergrenze",
        "null_im_intervall"
    ]].to_string(
        index=False,
        float_format=lambda wert: f"{wert:.2f}"
    )
)


# ==================================================
# 6. SENSITIVITÄTSANALYSE
# ==================================================

print("\n=== SENSITIVITÄTSANALYSE: 1 JAHR ===")

# Alle Zeiträume mit einer Haltedauer von einem Jahr

hauptanalyse = konfidenzintervalle[
    konfidenzintervalle["haltedauer_monate"] == 12
].iloc[0].to_dict()


# Nicht überlappende Zeiträume

sensitivitaetsintervall = (
    konfidenzintervall_berechnen(
        nicht_ueberlappend[
            "renditedifferenz_prozentpunkte"
        ]
    )
)

sensitivitaetsanalyse = {
    "haltedauer": "1 Jahr",
    "haltedauer_monate": 12,
    "analyseart": "Sensitivitätsanalyse",
    "zeitraeume": "Nicht überlappend",
    **sensitivitaetsintervall
}

intervallvergleich = pd.DataFrame([
    hauptanalyse,
    sensitivitaetsanalyse
])

print(
    intervallvergleich[[
        "zeitraeume",
        "anzahl",
        "mittelwert_prozentpunkte",
        "untergrenze",
        "obergrenze",
        "null_im_intervall"
    ]].to_string(
        index=False,
        float_format=lambda wert: f"{wert:.2f}"
    )
)


# ==================================================
# GRAFIK 23 - KONFIDENZINTERVALLE
# ==================================================

plt.figure(figsize=(11, 6))

beschriftungen = [
    "Alle Zeiträume (n = 17)",
    "Nicht überlappend (n = 7)"
]

farben = [
    "#1F77B4",
    "#64748B"
]

for position, (_, zeile) in enumerate(
    intervallvergleich.iterrows()
):

    mittelwert = zeile[
        "mittelwert_prozentpunkte"
    ]

    untergrenze = zeile["untergrenze"]

    obergrenze = zeile["obergrenze"]

    plt.errorbar(
        x=mittelwert,
        y=position,
        xerr=[
            [mittelwert - untergrenze],
            [obergrenze - mittelwert]
        ],
        fmt="o",
        color=farben[position],
        markersize=9,
        capsize=7,
        linewidth=2
    )


# Referenzlinie bei null

plt.axvline(
    x=0,
    color="red",
    linestyle="--",
    label="Keine Renditedifferenz"
)

plt.yticks(
    [0, 1],
    beschriftungen
)

plt.gca().invert_yaxis()

plt.xlabel(
    "Mittlere Renditedifferenz in Prozentpunkten"
)

plt.title(
    "95-%-t-Konfidenzintervalle der Renditedifferenz\n"
    "Bitcoin minus MSCI World ETF | Haltedauer: 1 Jahr"
    "\nExplorative Analyse"
)

plt.legend()

plt.grid(axis="x", alpha=0.25)

plt.tight_layout()

plt.savefig(
    grafikordner / "23_konfidenzintervalle.png",
    dpi=300,
    bbox_inches="tight"
)

plt.close()

print("\nGrafik 23 erfolgreich gespeichert.")


# ==================================================
# 7. QUALITÄTSKONTROLLE
# ==================================================

assert len(konfidenzintervalle) == 7

assert (
    konfidenzintervalle["untergrenze"]
    <= konfidenzintervalle["mittelwert_prozentpunkte"]
).all()

assert (
    konfidenzintervalle["obergrenze"]
    >= konfidenzintervalle["mittelwert_prozentpunkte"]
).all()

print("Qualitätskontrolle erfolgreich.")


# ==================================================
# 8. ERGEBNISSE SPEICHERN
# ==================================================

konfidenzintervalle.to_csv(
    ausgabeordner / "konfidenzintervalle.csv",
    sep=";",
    encoding="utf-8-sig",
    index=False
)

intervallvergleich.to_csv(
    ausgabeordner / "konfidenzintervalle_vergleich.csv",
    sep=";",
    encoding="utf-8-sig",
    index=False
)

print("\nKonfidenzintervalle erfolgreich gespeichert.")

print("Intervallvergleich erfolgreich gespeichert.")

print("\n=== KONFIDENZINTERVALLE ABGESCHLOSSEN ===")