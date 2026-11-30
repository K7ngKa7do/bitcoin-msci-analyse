# Bitcoin im Weltaktienportfolio

Projekt im Modul **Datenkompetenz in Unternehmen** (Prof. Dr. Johann Schaible), TH Köln, Wintersemester 2026/27.
Team: Kadan Sheikho, Aissatou Bobo Diallo.

**Frage:** Sollte ein europäischer Privatanleger Bitcoin einem Weltaktien-ETF (iShares Core MSCI World) beimischen – und wenn ja, wie viel?
Verglichen werden Mischungen mit 0, 5, 10, 15, 20 und 50 % Bitcoin (Buy-and-Hold, in Euro, 17.08.2017–30.09.2026).

---

## Ordner

| Ordner | Inhalt |
|---|---|
| `skripte/` | Alle Python-Skripte, nummeriert in der Reihenfolge der Arbeit (Tabelle unten) |
| `skripte/laden.py` | Lädt die drei Rohdaten (Bitcoin, ETF, EZB-Wechselkurs) |
| `skripte/portfolio.py` | Gemeinsame Funktionen: Tabelle in Euro, Mischungen, Zufallstage, Haltedauern, Drawdown |
| `ausgaben/` | Text-Ausgabe jedes Skripts (`NN.txt`) und Ergebnistabellen (`.csv`) |
| `abbildungen/` | Alle Bilder (`.png`) |
| `daten/` | Rohdaten – **nicht im Git** (Nutzungsbedingungen der Anbieter), liegen nur lokal |

---

## Skripte nach Arbeitsschritt

Die Schritte folgen der Roadmap aus der Vorlesung: Daten sammeln → explorieren → bereinigen → analysieren → Signifikanz prüfen → darstellen.

| Nr. | Schritt | Was passiert |
|---|---|---|
| 01–10 | Daten prüfen | Rohdaten laden, Aufbau prüfen, Überschneidung der Zeiträume, Gegenproben mit zweiten Quellen (Bundesbank, MSCI-Index, EURUSDT) |
| 11–28 | Exploration (in USD) | Aspekte 4–9 der Vorlesung: Verteilung, Zeitverlauf, Ausreißer, Korrelation, Renditen, Normalverteilung, Duplikate, Feiertage, Plausibilität, erste Euro-Umrechnung |
| 29–34 | Exploration (in Euro) | Korrelation mit p-Wert, Renditen und Boxplots, Normalverteilung (QQ-Plot), Zeitabstände und Autokorrelation, Zeitversatz EZB/NAV, Heatmap |
| 35–36, 40 | Portfolios | Wertverlauf der Mischungen, Rendite, Schwankung, maximaler Drawdown und Erholung, Korrelation in Krisen |
| 41–49 | Analyse und Tests | 20 Zufallstage, Gewinn je Haltedauer, **Haupttest nach 1 Jahr**, Konfidenzintervalle, Bewertung, Sparplan 125 €/Monat, Datenvarianten A/B/C, Gegenprobe mit allen Starttagen, Bilder |
| 50–51 | Alle Haltedauern | Gewinn für jeden einzelnen Zeitraum (Zufallstage und lückenlos), ein Test je Haltedauer mit Bonferroni-Grenze |
| 52–63 | Grafiken | Zu jeder Ergebnis-Aussage ein Bild: Überschneidung der Zeiträume, Konfidenzintervalle, Gewinn und Verlust je Haltedauer, Einstiegszeitpunkt, Zufallstage gegen alle Starttage, Varianten A/B/C, p-Werte mit Bonferroni-Grenze, Sparplan, Krisen-Korrelation, Kalenderjahre, Zufallstage, Bewertung |

Nummern 37–39 gibt es nicht mehr (ersetzt durch 42–45 und 48).

---

## So startet man ein Skript

Im Terminal im Projektordner (`bitcoin-msci-analyse`), virtuelle Umgebung aktiv:

```
pip install -r requirements.txt
python skripte/41_zufallstage.py | tee ausgaben/41.txt
```

Skript 51 braucht vorher die Ausgabe von Skript 50 (`ausgaben/50_gewinn_je_zeitraum.csv`).

---

## Stand

- Rechnung abgeschlossen (27.11.2026); alle Zahlen mit einer unabhängigen Gegenrechnung geprüft.
- Grafiken zu allen Ergebnissen ergänzt (30.11.2026, Skripte 52–63).
- Es folgen: Streamlit-Dashboard, SQLite-Datenbank, Bericht (Abgabe 21.01.2027), Präsentation (28.01.2027).

## Hinweis zur KI-Nutzung

Bei der Planung der Analyse, beim Code und bei der Prüfung der Ergebnisse wurde das KI-Modell Claude (Anthropic) als Hilfe genutzt (genaue Angabe im Bericht).
