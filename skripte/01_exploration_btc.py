import pandas as pd

spalten = ["open_time", "open", "high", "low", "close", "volume",
           "close_time", "quote_volume", "trades",
           "taker_buy_base", "taker_buy_quote", "ignore"]

df = pd.read_csv("daten/roh/binance_btcusdt/BTCUSDT-1d-2017-08.csv",
                 header=None, names=spalten)

print(df.shape)
print(df.dtypes)
print(df.head())