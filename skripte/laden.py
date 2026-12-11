import glob
import re
import xml.etree.ElementTree as ET

import pandas as pd

BTC_SPALTEN = ["open_time", "open", "high", "low", "close", "volume",
               "close_time", "quote_volume", "trades",
               "taker_buy_base", "taker_buy_quote", "ignore"]
MONAT = {"Jan": 1, "Feb": 2, "März": 3, "Apr": 4, "Mai": 5, "Juni": 6,
         "Juli": 7, "Aug": 8, "Sept": 9, "Okt": 10, "Nov": 11, "Dez": 12}
URI = "urn:schemas-microsoft-com:office:spreadsheet"
NS = {"ss": URI}


def btc_laden():
    dateien = sorted(glob.glob("daten/roh/binance_btcusdt/*.csv"))
    teile = [pd.read_csv(d, header=None, names=BTC_SPALTEN) for d in dateien]
    df = pd.concat(teile, ignore_index=True)
    ms = df["open_time"].where(df["open_time"] < 10**15, df["open_time"] // 1000)
    df["datum"] = pd.to_datetime(ms, unit="ms")
    return df[["datum", "close"]].rename(columns={"close": "btc_usd"})


def btc_voll_laden():
    dateien = sorted(glob.glob("daten/roh/binance_btcusdt/*.csv"))
    teile = [pd.read_csv(d, header=None, names=BTC_SPALTEN) for d in dateien]
    df = pd.concat(teile, ignore_index=True)
    ms = df["open_time"].where(df["open_time"] < 10**15, df["open_time"] // 1000)
    df["datum"] = pd.to_datetime(ms, unit="ms")
    return df[["datum", "open", "high", "low", "close", "volume", "quote_volume",
               "trades", "taker_buy_base", "taker_buy_quote"]]


def fx_laden_bundesbank():
    fx = pd.read_csv("daten/gegenprobe/Bundesbank.csv", sep=";", encoding="utf-8-sig",
                     usecols=["TIME_PERIOD", "OBS_VALUE"], na_values=".")
    fx = fx.rename(columns={"TIME_PERIOD": "datum", "OBS_VALUE": "usd_je_eur"})
    fx["datum"] = pd.to_datetime(fx["datum"])
    return fx


def fx_laden():
    fx = pd.read_csv("daten/roh/eurofxref-hist.csv",
                     usecols=["Date", "USD"], na_values="N/A")
    fx = fx.rename(columns={"Date": "datum", "USD": "usd_je_eur"})
    fx["datum"] = pd.to_datetime(fx["datum"])
    return fx.sort_values("datum").reset_index(drop=True)


def _datum_lesen(text):
    tag, rest = text.split(".", 1)
    monat = re.sub(r"[\d.]", "", rest)
    jahr = re.sub(r"\D", "", rest)
    return pd.Timestamp(int(jahr), MONAT[monat], int(tag))


def etf_laden():
    baum = ET.parse("daten/roh/iShares-Core-MSCI-World-UCITS-ETF_fund.xls")
    blaetter = baum.getroot().findall("ss:Worksheet", NS)
    nav = [b for b in blaetter if b.get("{" + URI + "}Name") == "Historical NAVs"][0]
    zeilen = [[d.text for d in z.findall(".//ss:Data", NS)]
              for z in nav.findall(".//ss:Row", NS)]
    daten = [z for z in zeilen if len(z) == 2]
    etf = pd.DataFrame({"datum": [_datum_lesen(z[0]) for z in daten],
                        "nav_usd": [float(z[1].replace(",", ".")) for z in daten]})
    return etf.sort_values("datum").reset_index(drop=True)


if __name__ == "__main__":
    for name, tabelle in [("BTC", btc_laden()), ("FX", fx_laden()), ("ETF", etf_laden())]:
        print(name, tabelle.shape)