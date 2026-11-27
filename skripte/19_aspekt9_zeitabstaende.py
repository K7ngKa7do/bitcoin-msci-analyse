from laden import btc_laden, etf_laden

m = btc_laden().merge(etf_laden(), on="datum", how="inner")
m = m[(m["datum"] >= "2017-08-17") & (m["datum"] <= "2026-09-30")].reset_index(drop=True)

tage = m["datum"].diff().dt.days
print("Abstand in Kalendertagen (Anzahl Zeilen):")
print(tage.value_counts().sort_index())
print("mittlerer Abstand:", round(tage.mean(), 3), "Tage")

jahre = (m["datum"].iloc[-1] - m["datum"].iloc[0]).days / 365
print("Zeitraum:", round(jahre, 2), "Jahre")
print("Zeilen je Jahr:", round(len(m) / jahre, 1))
print("Zeilen je Kalenderjahr:")
print(m["datum"].dt.year.value_counts().sort_index())