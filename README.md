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
| `skripte/schema.sql` | Tabellen der SQLite-Datenbank (3 Tabellen: Bitcoin, ETF, Wechselkurs) |
| `ausgaben/` | Text-Ausgabe jedes Skripts (`NN.txt`) und Ergebnistabellen (`.csv`) |
| `abbildungen/` | Alle Bilder (`.png`) |

---

## Skripte nach Arbeitsschritt

| Nr. | Schritt | Was passiert |
|---|---|---|
| 01–10 | Daten prüfen | Rohdaten laden, Aufbau prüfen, Überschneidung der Zeiträume, Gegenproben mit zweiten Quellen (Bundesbank, MSCI-Index, EURUSDT) |
| 11–28 | Exploration (in USD) | Verteilung, Zeitverlauf, Ausreißer, Korrelation, Renditen, Normalverteilung, Duplikate, Feiertage, Plausibilität, erste Euro-Umrechnung |
| 29–34 | Exploration (in Euro) | Korrelation mit p-Wert, Renditen und Boxplots, Normalverteilung (QQ-Plot), Zeitabstände und Autokorrelation, Zeitversatz EZB/NAV, Heatmap |
| 35–36, 40 | Portfolios | Wertverlauf der Mischungen, Rendite, Schwankung, maximaler Drawdown und Erholung, Korrelation in Krisen |
| 41–49 | Analyse und Tests | 20 Zufallstage, Gewinn je Haltedauer, **Haupttest nach 1 Jahr**, Konfidenzintervalle, Bewertung, Sparplan 125 €/Monat, Datenvarianten A/B/C, Gegenprobe mit allen Starttagen, Bilder |
| 50–51 | Alle Haltedauern | Gewinn für jeden einzelnen Zeitraum (Zufallstage und lückenlos), ein Test je Haltedauer mit Bonferroni-Grenze |
| 52–63 | Grafiken | Zu jeder Ergebnis-Aussage ein Bild: Überschneidung der Zeiträume, Konfidenzintervalle, Gewinn und Verlust je Haltedauer, Einstiegszeitpunkt, Zufallstage gegen alle Starttage, Varianten A/B/C, p-Werte mit Bonferroni-Grenze, Sparplan, Krisen-Korrelation, Kalenderjahre, Zufallstage, Bewertung |
| 64–66 | Datenbank | SQLite-Datenbank anlegen und laden (64), Abfrage der gemeinsamen Tage = Variante A, 2301 Tage (65), dieselben 2301 Tage als Dokumente in MongoDB laden (66) |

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
- Datenbank ergänzt (11.12.2026, Skripte 64–66): SQLite und MongoDB liefern beide dieselben 2301 Tage. 
- Es folgen: Streamlit-Dashboard, Bericht (Abgabe 21.01.2027), Präsentation (28.01.2027).
