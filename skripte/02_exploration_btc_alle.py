import glob
import pandas as pd

spalten = ["open_time", "open", "high", "low", "close", "volume",
           "close_time", "quote_volume", "trades",
           "taker_buy_base", "taker_buy_quote", "ignore"]

dateien = sorted(glob.glob("daten/roh/binance_btcusdt/*.csv"))
teile = [pd.read_csv(d, header=None, names=spalten) for d in dateien]
df = pd.concat(teile, ignore_index=True)

print(len(dateien))
print(df.shape)
print(df["open_time"].astype("str").str.len().value_counts())