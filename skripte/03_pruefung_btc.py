import glob
import pandas as pd

spalten = ["open_time", "open", "high", "low", "close", "volume",
           "close_time", "quote_volume", "trades",
           "taker_buy_base", "taker_buy_quote", "ignore"]

dateien = sorted(glob.glob("daten/roh/binance_btcusdt/*.csv"))
teile = [pd.read_csv(d, header=None, names=spalten) for d in dateien]
df = pd.concat(teile, ignore_index=True)

ms = df["open_time"].where(df["open_time"] < 10**15, df["open_time"] // 1000)
df["datum"] = pd.to_datetime(ms, unit="ms")

print(df["datum"].min(), df["datum"].max())
print("Doppelte Tage:", df["datum"].duplicated().sum())
print("Abstände:")
print(df["datum"].diff().value_counts())
print("Fehlende Werte:", df[["open", "high", "low", "close"]].isna().sum().sum())
print("high < low:", (df["high"] < df["low"]).sum())
print("kleinster Schlusskurs:", df["close"].min())