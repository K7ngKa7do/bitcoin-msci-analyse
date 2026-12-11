import sqlite3
from pymongo import MongoClient

# 1. Join aus SQLite lesen (wie Skript 65)
verbindung = sqlite3.connect("daten/db/bitcoin.db")
verbindung.row_factory = sqlite3.Row
zeilen = verbindung.execute("""
SELECT b.datum, b.open, b.high, b.low, b.close, b.volume, b.quote_volume,
       b.trades, b.taker_buy_base, b.taker_buy_quote, n.nav_usd, w.usd_je_eur
FROM bitcoin_kurs b
  INNER JOIN etf_nav n ON b.datum = n.datum
  INNER JOIN wechselkurs w ON b.datum = w.datum
ORDER BY b.datum
""").fetchall()
verbindung.close()

# 2. Pro Tag ein Dokument bauen
dokumente = []
for z in zeilen:
    dokumente.append({
        "datum": z["datum"],
        "bitcoin": {
            "open": z["open"], "high": z["high"], "low": z["low"], "close": z["close"],
            "volume": z["volume"], "quote_volume": z["quote_volume"], "trades": z["trades"],
            "taker_buy_base": z["taker_buy_base"], "taker_buy_quote": z["taker_buy_quote"],
        },
        "etf_nav_usd": z["nav_usd"],
        "usd_je_eur": z["usd_je_eur"],
    })

# 3. In MongoDB speichern
client = MongoClient()
sammlung = client["bitcoin"]["tage"]
sammlung.drop()
sammlung.create_index("datum", unique=True)
sammlung.insert_many(dokumente)
print("Dokumente in MongoDB:", sammlung.count_documents({}))
print(sammlung.find_one({}, {"_id": 0}, sort=[("datum", 1)]))
client.close()