import matplotlib.pyplot as plt
from portfolio import eur_tabelle, pfad, ANTEILE

m = eur_tabelle()
farben = ["#86b6ef", "#5598e7", "#2a78d6", "#1c5cab", "#184f95", "#0d366b"]   # hell = wenig BTC
start_betrag = 10000

plt.figure(figsize=(10, 6))
for w, farbe in zip(ANTEILE, farben):
    v = pfad(m, w) * start_betrag
    btc_ende = w * m["btc_eur"].iloc[-1] / m["btc_eur"].iloc[0] / (v.iloc[-1] / start_betrag)
    print(f"{w:.0%} Bitcoin: Endwert {v.iloc[-1]:,.0f} EUR, Gesamtrendite {v.iloc[-1] / start_betrag - 1:.2%},"
          f" Bitcoin-Anteil am Ende {btc_ende:.1%}")
    plt.plot(m["datum"], v, color=farbe, linewidth=2, label=f"{w:.0%} Bitcoin")
    plt.text(m["datum"].iloc[-1], v.iloc[-1], f" {w:.0%}", color="#1a1a19", va="center")

plt.title("Wert von 10.000 EUR, Kauf am 17.08.2017, Buy-and-Hold (gemeinsame Handelstage)")
plt.ylabel("Wert in EUR")
plt.legend()
plt.grid(alpha=0.3)
plt.savefig("abbildungen/p_wertverlauf_portfolios.png", dpi=150, bbox_inches="tight")
plt.close()