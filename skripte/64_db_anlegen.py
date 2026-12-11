import sqlite3

from laden import btc_voll_laden, etf_laden, fx_laden

DB = "daten/db/bitcoin.db"

verbindung = sqlite3.connect(DB)
with open("skripte/schema.sql", encoding="utf-8") as datei:
    verbindung.executescript(datei.read())

# --- Wechselkurs laden ---
fx = fx_laden()
zeilen = [(d.strftime("%Y-%m-%d"), float(k))
          for d, k in zip(fx["datum"], fx["usd_je_eur"])]
verbindung.executemany(
    "INSERT INTO wechselkurs (datum, usd_je_eur) VALUES (?, ?)", zeilen)
verbindung.commit()

# --- ETF-NAV laden ---
etf = etf_laden()
zeilen = [(d.strftime("%Y-%m-%d"), float(n))
          for d, n in zip(etf["datum"], etf["nav_usd"])]
verbindung.executemany(
    "INSERT INTO etf_nav (datum, nav_usd) VALUES (?, ?)", zeilen)
verbindung.commit()

# --- Bitcoin laden ---
btc = btc_voll_laden()
btc["datum"] = btc["datum"].dt.strftime("%Y-%m-%d")
zeilen = btc.astype(object).values.tolist()
verbindung.executemany(
    "INSERT INTO bitcoin_kurs (datum, open, high, low, close, volume, "
    "quote_volume, trades, taker_buy_base, taker_buy_quote) "
    "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)", zeilen)
verbindung.commit()

for tabelle in ["bitcoin_kurs", "wechselkurs", "etf_nav"]:
    anzahl = verbindung.execute(f"SELECT COUNT(*) FROM {tabelle}").fetchone()[0]
    print(tabelle, ":", anzahl, "Zeilen")
print(verbindung.execute(
    "SELECT datum, close, typeof(close), trades, typeof(trades) "
    "FROM bitcoin_kurs ORDER BY datum LIMIT 2").fetchall())

tabellen = verbindung.execute(
    "SELECT name FROM sqlite_master WHERE type = 'table'").fetchall()
print(tabellen)
verbindung.close()