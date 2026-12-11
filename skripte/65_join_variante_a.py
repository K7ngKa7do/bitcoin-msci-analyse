import sqlite3

verbindung = sqlite3.connect("daten/db/bitcoin.db")
abfrage = """
SELECT COUNT(*)
FROM bitcoin_kurs b
  INNER JOIN etf_nav n ON b.datum = n.datum
  INNER JOIN wechselkurs w ON b.datum = w.datum;
"""
print("Gemeinsame Tage:", verbindung.execute(abfrage).fetchone()[0])
verbindung.close()
