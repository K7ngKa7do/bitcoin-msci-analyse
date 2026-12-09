import pandas as pd

print("=== VARIANTENVERGLEICH ===")

# 1. Aufbereitete Daten laden

variante_a = pd.read_csv(
    "daten/aufbereitet/variante_a.csv",
    sep=";",
    parse_dates=["datum"]
)

variante_b = pd.read_csv(
    "daten/aufbereitet/variante_b.csv",
    sep=";",
    parse_dates=["datum"]
)

variante_c = pd.read_csv(
    "daten/aufbereitet/variante_c.csv",
    sep=";",
    parse_dates=["datum"]
)

# 2. Daten kontrollieren

print("Variante A:", len(variante_a))
print("Variante B:", len(variante_b))
print("Variante C:", len(variante_c))

# 3. Renditeberechnung - Variante A

print("\n=== RENDITEBERECHNUNG - VARIANTE A ===")

# Daten chronologisch sortieren
variante_a = variante_a.sort_values("datum")

# Bitcoin-Rendite berechnen
variante_a["btc_rendite"] = variante_a["btc_eur"].pct_change(fill_method=None) * 100

# ETF-Rendite berechnen
variante_a["etf_rendite"] = variante_a["etf_eur"].pct_change(fill_method=None) * 100

# Ergebnisse anzeigen
print(variante_a[
    ["datum", "btc_eur", "etf_eur",
     "btc_rendite", "etf_rendite"]
].head(10).to_string(index=False))

# 4. Renditeberechnung - Variante B

print("\n=== RENDITEBERECHNUNG - VARIANTE B ===")

# Daten chronologisch sortieren
variante_b = variante_b.sort_values("datum")

# Bitcoin-Rendite berechnen
variante_b["btc_rendite"] = variante_b["btc_eur"].pct_change(fill_method=None) * 100

# ETF-Rendite berechnen
variante_b["etf_rendite"] = variante_b["etf_eur"].pct_change(fill_method=None) * 100

# Ergebnisse anzeigen
print(variante_b[
    ["datum", "btc_eur", "etf_eur",
     "btc_rendite", "etf_rendite"]
].head(10).to_string(index=False))

# 5. Renditeberechnung - Variante C

print("\n=== RENDITEBERECHNUNG - VARIANTE C ===")

# Daten chronologisch sortieren
variante_c = variante_c.sort_values("datum")

# Wöchentliche Bitcoin-Rendite berechnen
variante_c["btc_rendite"] = variante_c["btc_eur"].pct_change(fill_method=None) * 100

# Wöchentliche ETF-Rendite berechnen
variante_c["etf_rendite"] = variante_c["etf_eur"].pct_change(fill_method=None) * 100

# Ergebnisse anzeigen
print(variante_c[
    ["datum", "btc_eur", "etf_eur",
     "btc_rendite", "etf_rendite"]
].head(10).to_string(index=False))


# 6. Renditen speichern

from pathlib import Path

print("\n=== RENDITEN SPEICHERN ===")

# Ausgabeordner festlegen
ausgabeordner = Path("daten/aufbereitet")

# Anzahl gültiger Renditen kontrollieren
print("\nGültige Renditen:")

for name, tabelle in [
    ("Variante A", variante_a),
    ("Variante B", variante_b),
    ("Variante C", variante_c)
]:
    print(name)
    print("Bitcoin:", tabelle["btc_rendite"].count())
    print("ETF:", tabelle["etf_rendite"].count())

# Renditen der Variante A speichern
variante_a.to_csv(
    ausgabeordner / "variante_a_renditen.csv",
    index=False,
    sep=";",
    encoding="utf-8-sig"
)

print("\nRenditen der Variante A erfolgreich gespeichert.")

# Renditen der Variante B speichern
variante_b.to_csv(
    ausgabeordner / "variante_b_renditen.csv",
    index=False,
    sep=";",
    encoding="utf-8-sig"
)

print("Renditen der Variante B erfolgreich gespeichert.")

# Renditen der Variante C speichern
variante_c.to_csv(
    ausgabeordner / "variante_c_renditen.csv",
    index=False,
    sep=";",
    encoding="utf-8-sig"
)

print("Renditen der Variante C erfolgreich gespeichert.")

print("\n=== SPEICHERUNG ABGESCHLOSSEN ===")



# 7. Volatilität berechnen

print("\n=== VOLATILITÄTSBERECHNUNG ===")

# Variante A
btc_volatilitaet_a = variante_a["btc_rendite"].std()
etf_volatilitaet_a = variante_a["etf_rendite"].std()

print("\n--- Variante A ---")
print("Bitcoin-Volatilität:", round(btc_volatilitaet_a, 2), "%")
print("ETF-Volatilität:", round(etf_volatilitaet_a, 2), "%")


# Variante B
btc_volatilitaet_b = variante_b["btc_rendite"].std()
etf_volatilitaet_b = variante_b["etf_rendite"].std()

print("\n--- Variante B ---")
print("Bitcoin-Volatilität:", round(btc_volatilitaet_b, 2), "%")
print("ETF-Volatilität:", round(etf_volatilitaet_b, 2), "%")


# Variante C
btc_volatilitaet_c = variante_c["btc_rendite"].std()
etf_volatilitaet_c = variante_c["etf_rendite"].std()

print("\n--- Variante C ---")
print("Bitcoin-Volatilität:", round(btc_volatilitaet_c, 2), "%")
print("ETF-Volatilität:", round(etf_volatilitaet_c, 2), "%")

print("\n=== VOLATILITÄTSBERECHNUNG ABGESCHLOSSEN ===")


# 8. Annualisierte Volatilität berechnen

import math

print("\n=== ANNUALISIERTE VOLATILITÄT ===")

# Anzahl der Perioden pro Jahr
HANDELSTAGE = 252
KALENDERTAGE = 365
KALENDERWOCHEN = 52


# Variante A - Gemeinsame Handelstage

btc_volatilitaet_jahr_a = btc_volatilitaet_a * math.sqrt(HANDELSTAGE)
etf_volatilitaet_jahr_a = etf_volatilitaet_a * math.sqrt(HANDELSTAGE)

print("\n--- Variante A ---")
print("Bitcoin:", round(btc_volatilitaet_jahr_a, 2), "%")
print("ETF:", round(etf_volatilitaet_jahr_a, 2), "%")


# Variante B - Vortageskurs auffüllen

btc_volatilitaet_jahr_b = btc_volatilitaet_b * math.sqrt(KALENDERTAGE)
etf_volatilitaet_jahr_b = etf_volatilitaet_b * math.sqrt(KALENDERTAGE)

print("\n--- Variante B ---")
print("Bitcoin:", round(btc_volatilitaet_jahr_b, 2), "%")
print("ETF:", round(etf_volatilitaet_jahr_b, 2), "%")


# Variante C - Wochendurchschnitt

btc_volatilitaet_jahr_c = btc_volatilitaet_c * math.sqrt(KALENDERWOCHEN)
etf_volatilitaet_jahr_c = etf_volatilitaet_c * math.sqrt(KALENDERWOCHEN)

print("\n--- Variante C ---")
print("Bitcoin:", round(btc_volatilitaet_jahr_c, 2), "%")
print("ETF:", round(etf_volatilitaet_jahr_c, 2), "%")


print("\n=== ANNUALISIERUNG ABGESCHLOSSEN ===")

# 9. Korrelation berechnen

print("\n=== KORRELATIONSBERECHNUNG ===")

# Variante A - Gemeinsame Handelstage

korrelation_a = variante_a["btc_rendite"].corr(
    variante_a["etf_rendite"],
    method="pearson"
)

print("\n--- Variante A ---")
print("Pearson-Korrelation:", round(korrelation_a, 4))


# Variante B - Vortageskurs auffüllen

korrelation_b = variante_b["btc_rendite"].corr(
    variante_b["etf_rendite"],
    method="pearson"
)

print("\n--- Variante B ---")
print("Pearson-Korrelation:", round(korrelation_b, 4))


# Variante C - Wochendurchschnitt

korrelation_c = variante_c["btc_rendite"].corr(
    variante_c["etf_rendite"],
    method="pearson"
)

print("\n--- Variante C ---")
print("Pearson-Korrelation:", round(korrelation_c, 4))


print("\n=== KORRELATIONSBERECHNUNG ABGESCHLOSSEN ===")

# 10. Maximum Drawdown berechnen

print("\n=== MAXIMUM DRAWDOWN ===")

# Variante A - Gemeinsame Handelstage

btc_hoechststand_a = variante_a["btc_eur"].cummax()
etf_hoechststand_a = variante_a["etf_eur"].cummax()

variante_a["btc_drawdown"] = (
    variante_a["btc_eur"] / btc_hoechststand_a - 1
) * 100

variante_a["etf_drawdown"] = (
    variante_a["etf_eur"] / etf_hoechststand_a - 1
) * 100

btc_mdd_a = variante_a["btc_drawdown"].min()
etf_mdd_a = variante_a["etf_drawdown"].min()

print("\n--- Variante A ---")
print("Bitcoin Maximum Drawdown:", round(btc_mdd_a, 2), "%")
print("ETF Maximum Drawdown:", round(etf_mdd_a, 2), "%")


# Variante B - Vortageskurs auffüllen

btc_hoechststand_b = variante_b["btc_eur"].cummax()
etf_hoechststand_b = variante_b["etf_eur"].cummax()

variante_b["btc_drawdown"] = (
    variante_b["btc_eur"] / btc_hoechststand_b - 1
) * 100

variante_b["etf_drawdown"] = (
    variante_b["etf_eur"] / etf_hoechststand_b - 1
) * 100

btc_mdd_b = variante_b["btc_drawdown"].min()
etf_mdd_b = variante_b["etf_drawdown"].min()

print("\n--- Variante B ---")
print("Bitcoin Maximum Drawdown:", round(btc_mdd_b, 2), "%")
print("ETF Maximum Drawdown:", round(etf_mdd_b, 2), "%")


# Variante C - Wochendurchschnitt

btc_hoechststand_c = variante_c["btc_eur"].cummax()
etf_hoechststand_c = variante_c["etf_eur"].cummax()

variante_c["btc_drawdown"] = (
    variante_c["btc_eur"] / btc_hoechststand_c - 1
) * 100

variante_c["etf_drawdown"] = (
    variante_c["etf_eur"] / etf_hoechststand_c - 1
) * 100

btc_mdd_c = variante_c["btc_drawdown"].min()
etf_mdd_c = variante_c["etf_drawdown"].min()

print("\n--- Variante C ---")
print("Bitcoin Maximum Drawdown:", round(btc_mdd_c, 2), "%")
print("ETF Maximum Drawdown:", round(etf_mdd_c, 2), "%")

print("\n=== MAXIMUM DRAWDOWN ABGESCHLOSSEN ===")


# 11. Gesamtrendite berechnen

print("\n=== GESAMTRENDITE ===")

# Variante A

btc_gesamtrendite_a = (
    variante_a["btc_eur"].iloc[-1] /
    variante_a["btc_eur"].iloc[0] - 1
) * 100

etf_gesamtrendite_a = (
    variante_a["etf_eur"].iloc[-1] /
    variante_a["etf_eur"].iloc[0] - 1
) * 100

print("\n--- Variante A ---")
print("Bitcoin:", round(btc_gesamtrendite_a, 2), "%")
print("ETF:", round(etf_gesamtrendite_a, 2), "%")


# Variante B

btc_gesamtrendite_b = (
    variante_b["btc_eur"].iloc[-1] /
    variante_b["btc_eur"].iloc[0] - 1
) * 100

etf_gesamtrendite_b = (
    variante_b["etf_eur"].iloc[-1] /
    variante_b["etf_eur"].iloc[0] - 1
) * 100

print("\n--- Variante B ---")
print("Bitcoin:", round(btc_gesamtrendite_b, 2), "%")
print("ETF:", round(etf_gesamtrendite_b, 2), "%")


# Variante C

btc_gesamtrendite_c = (
    variante_c["btc_eur"].iloc[-1] /
    variante_c["btc_eur"].iloc[0] - 1
) * 100

etf_gesamtrendite_c = (
    variante_c["etf_eur"].iloc[-1] /
    variante_c["etf_eur"].iloc[0] - 1
) * 100

print("\n--- Variante C ---")
print("Bitcoin:", round(btc_gesamtrendite_c, 2), "%")
print("ETF:", round(etf_gesamtrendite_c, 2), "%")

print("\n=== GESAMTRENDITE ABGESCHLOSSEN ===")


# 12. Annualisierte Rendite berechnen

print("\n=== ANNUALISIERTE RENDITE ===")

# Anlagedauer in Jahren berechnen

jahre_a = (
    variante_a["datum"].iloc[-1] -
    variante_a["datum"].iloc[0]
).days / 365.25

jahre_b = (
    variante_b["datum"].iloc[-1] -
    variante_b["datum"].iloc[0]
).days / 365.25

jahre_c = (
    variante_c["datum"].iloc[-1] -
    variante_c["datum"].iloc[0]
).days / 365.25


# Variante A

btc_rendite_jahr_a = (
    (1 + btc_gesamtrendite_a / 100) ** (1 / jahre_a) - 1
) * 100

etf_rendite_jahr_a = (
    (1 + etf_gesamtrendite_a / 100) ** (1 / jahre_a) - 1
) * 100

print("\n--- Variante A ---")
print("Anlagedauer:", round(jahre_a, 2), "Jahre")
print("Bitcoin:", round(btc_rendite_jahr_a, 2), "%")
print("ETF:", round(etf_rendite_jahr_a, 2), "%")


# Variante B

btc_rendite_jahr_b = (
    (1 + btc_gesamtrendite_b / 100) ** (1 / jahre_b) - 1
) * 100

etf_rendite_jahr_b = (
    (1 + etf_gesamtrendite_b / 100) ** (1 / jahre_b) - 1
) * 100

print("\n--- Variante B ---")
print("Anlagedauer:", round(jahre_b, 2), "Jahre")
print("Bitcoin:", round(btc_rendite_jahr_b, 2), "%")
print("ETF:", round(etf_rendite_jahr_b, 2), "%")


# Variante C

btc_rendite_jahr_c = (
    (1 + btc_gesamtrendite_c / 100) ** (1 / jahre_c) - 1
) * 100

etf_rendite_jahr_c = (
    (1 + etf_gesamtrendite_c / 100) ** (1 / jahre_c) - 1
) * 100

print("\n--- Variante C ---")
print("Anlagedauer:", round(jahre_c, 2), "Jahre")
print("Bitcoin:", round(btc_rendite_jahr_c, 2), "%")
print("ETF:", round(etf_rendite_jahr_c, 2), "%")

print("\n=== ANNUALISIERTE RENDITE ABGESCHLOSSEN ===")

# 13. Vergleichstabelle erstellen

print("\n=== VERGLEICHSTABELLE ===")

vergleichstabelle = pd.DataFrame({

    "variante": [
        "A - Gemeinsame Handelstage",
        "B - Vortageskurs auffüllen",
        "C - Wochendurchschnitt"
    ],

    "beobachtungen": [
        len(variante_a),
        len(variante_b),
        len(variante_c)
    ],

    "gueltige_renditen": [
        variante_a["btc_rendite"].count(),
        variante_b["btc_rendite"].count(),
        variante_c["btc_rendite"].count()
    ],

    "startdatum": [
        variante_a["datum"].iloc[0].date(),
        variante_b["datum"].iloc[0].date(),
        variante_c["datum"].iloc[0].date()
    ],

    "enddatum": [
        variante_a["datum"].iloc[-1].date(),
        variante_b["datum"].iloc[-1].date(),
        variante_c["datum"].iloc[-1].date()
    ],

    "anlagedauer_jahre": [
        jahre_a,
        jahre_b,
        jahre_c
    ],

    "btc_gesamtrendite_prozent": [
        btc_gesamtrendite_a,
        btc_gesamtrendite_b,
        btc_gesamtrendite_c
    ],

    "etf_gesamtrendite_prozent": [
        etf_gesamtrendite_a,
        etf_gesamtrendite_b,
        etf_gesamtrendite_c
    ],

    "btc_rendite_jahr_prozent": [
        btc_rendite_jahr_a,
        btc_rendite_jahr_b,
        btc_rendite_jahr_c
    ],

    "etf_rendite_jahr_prozent": [
        etf_rendite_jahr_a,
        etf_rendite_jahr_b,
        etf_rendite_jahr_c
    ],

    "btc_volatilitaet_jahr_prozent": [
        btc_volatilitaet_jahr_a,
        btc_volatilitaet_jahr_b,
        btc_volatilitaet_jahr_c
    ],

    "etf_volatilitaet_jahr_prozent": [
        etf_volatilitaet_jahr_a,
        etf_volatilitaet_jahr_b,
        etf_volatilitaet_jahr_c
    ],

    "pearson_korrelation": [
        korrelation_a,
        korrelation_b,
        korrelation_c
    ],

    "btc_maximum_drawdown_prozent": [
        btc_mdd_a,
        btc_mdd_b,
        btc_mdd_c
    ],

    "etf_maximum_drawdown_prozent": [
        etf_mdd_a,
        etf_mdd_b,
        etf_mdd_c
    ]
})

# Ergebnisse übersichtlich anzeigen

print(
    vergleichstabelle.round(4)
    .set_index("variante")
    .T.to_string()
)


# 14. Vergleichstabelle speichern

vergleichstabelle.to_csv(
    ausgabeordner / "variantenvergleich.csv",
    index=False,
    sep=";",
    encoding="utf-8-sig"
)

print("\nVergleichstabelle erfolgreich gespeichert.")

print("\n=== VARIANTENVERGLEICH ABGESCHLOSSEN ===")


# 15. Vergleich auf einheitlichem Untersuchungszeitraum

print("\n=== VERGLEICH AUF EINHEITLICHEM ZEITRAUM ===")

# Gemeinsamen Zeitraum festlegen

gemeinsamer_start = pd.Timestamp("2017-08-21")
gemeinsames_ende = pd.Timestamp("2026-09-27")

print("Beginn:", gemeinsamer_start.date())
print("Ende:", gemeinsames_ende.date())


# Varianten auf den gemeinsamen Zeitraum begrenzen

variante_a_gemeinsam = variante_a[
    variante_a["datum"].between(
        gemeinsamer_start, gemeinsames_ende
    )
].copy()

variante_b_gemeinsam = variante_b[
    variante_b["datum"].between(
        gemeinsamer_start, gemeinsames_ende
    )
].copy()

variante_c_gemeinsam = variante_c[
    variante_c["datum"].between(
        gemeinsamer_start, gemeinsames_ende
    )
].copy()


# Ergebnisse kontrollieren

for name, tabelle in [
    ("Variante A", variante_a_gemeinsam),
    ("Variante B", variante_b_gemeinsam),
    ("Variante C", variante_c_gemeinsam)
]:

    print("\n---", name, "---")

    print("Anzahl der Beobachtungen:", len(tabelle))
    print("Erste Beobachtung:", tabelle["datum"].min().date())
    print("Letzte Beobachtung:", tabelle["datum"].max().date())


print("\n=== GEMEINSAMER ZEITRAUM FESTGELEGT ===")




# 16. Kennzahlen für den gemeinsamen Zeitraum berechnen

print("\n=== KENNZAHLEN IM GEMEINSAMEN ZEITRAUM ===")

# Ergebnisliste erstellen
ergebnisse = []

# Varianten und Annualisierungsfaktoren festlegen
for name, tabelle, perioden in [
    ("Variante A", variante_a_gemeinsam, 252),
    ("Variante B", variante_b_gemeinsam, 365),
    ("Variante C", variante_c_gemeinsam, 52)
]:

    # Daten chronologisch sortieren
    tabelle = tabelle.sort_values("datum").copy()

    # Renditen neu berechnen
    btc_rendite = tabelle["btc_eur"].pct_change(fill_method=None) * 100
    etf_rendite = tabelle["etf_eur"].pct_change(fill_method=None) * 100

    # Anlagedauer berechnen
    jahre = (
        tabelle["datum"].iloc[-1] -
        tabelle["datum"].iloc[0]
    ).days / 365.25

    # Gesamtrenditen berechnen
    btc_gesamt = (
        tabelle["btc_eur"].iloc[-1] /
        tabelle["btc_eur"].iloc[0] - 1
    ) * 100

    etf_gesamt = (
        tabelle["etf_eur"].iloc[-1] /
        tabelle["etf_eur"].iloc[0] - 1
    ) * 100

    # Annualisierte Renditen berechnen
    btc_jahr = (
        (1 + btc_gesamt / 100) ** (1 / jahre) - 1
    ) * 100

    etf_jahr = (
        (1 + etf_gesamt / 100) ** (1 / jahre) - 1
    ) * 100

    # Annualisierte Volatilitäten berechnen
    btc_vola = btc_rendite.std() * math.sqrt(perioden)
    etf_vola = etf_rendite.std() * math.sqrt(perioden)

    # Pearson-Korrelation berechnen
    korrelation = btc_rendite.corr(
        etf_rendite, method="pearson"
    )

    # Maximum Drawdown berechnen
    btc_mdd = (
        tabelle["btc_eur"] /
        tabelle["btc_eur"].cummax() - 1
    ).min() * 100

    etf_mdd = (
        tabelle["etf_eur"] /
        tabelle["etf_eur"].cummax() - 1
    ).min() * 100

    # Ergebnisse sammeln
    ergebnisse.append({
        "variante": name,
        "beobachtungen": len(tabelle),
        "gueltige_renditen": btc_rendite.count(),
        "startdatum": tabelle["datum"].iloc[0].date(),
        "enddatum": tabelle["datum"].iloc[-1].date(),
        "anlagedauer_jahre": jahre,
        "btc_gesamtrendite_prozent": btc_gesamt,
        "etf_gesamtrendite_prozent": etf_gesamt,
        "btc_rendite_jahr_prozent": btc_jahr,
        "etf_rendite_jahr_prozent": etf_jahr,
        "btc_volatilitaet_jahr_prozent": btc_vola,
        "etf_volatilitaet_jahr_prozent": etf_vola,
        "pearson_korrelation": korrelation,
        "btc_maximum_drawdown_prozent": btc_mdd,
        "etf_maximum_drawdown_prozent": etf_mdd
    })


# 17. Neue Vergleichstabelle erstellen

vergleich_gemeinsam = pd.DataFrame(ergebnisse)

print("\n=== VERGLEICHSTABELLE GEMEINSAMER ZEITRAUM ===")

print(
    vergleich_gemeinsam.round(4)
    .set_index("variante")
    .T.to_string()
)


# 18. Neue Vergleichstabelle speichern

vergleich_gemeinsam.to_csv(
    ausgabeordner / "variantenvergleich_gemeinsam.csv",
    index=False,
    sep=";",
    encoding="utf-8-sig"
)

print("\nNeue Vergleichstabelle erfolgreich gespeichert.")

print("\n=== GEMEINSAMER VARIANTENVERGLEICH ABGESCHLOSSEN ===")