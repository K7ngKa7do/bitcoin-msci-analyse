import matplotlib.pyplot as plt
import pandas as pd
from portfolio import eur_tabelle, zufallstage, fenster_ab, ANTEILE, DAUERN

BLAU = ["#86b6ef", "#5598e7", "#2a78d6", "#1c5cab", "#184f95", "#0d366b"]   # hell = wenig BTC
t = eur_tabelle()

# Bild 1: 1-Jahres-Gewinn je Mischung an den Zufallstagen (Boxplot)
f = fenster_ab(t, zufallstage(t), DAUERN["1 Jahr"])
werte = [(w * f["btc"] + (1 - w) * f["etf"]) * 100 for w in ANTEILE]
fig, ax = plt.subplots(figsize=(8, 4.5))
box = ax.boxplot(werte, patch_artist=True, widths=0.6, medianprops={"color": "#1a1a19"})
for teil, farbe in zip(box["boxes"], BLAU):
    teil.set_facecolor(farbe)
ax.set_xticks(range(1, 7), [f"{int(w*100)} %" for w in ANTEILE])
ax.axhline(0, color="#999999", linewidth=1)
ax.set_xlabel("Bitcoin-Anteil beim Kauf")
ax.set_ylabel("Gewinn nach 1 Jahr in %")
ax.set_title(f"Gewinn nach 1 Jahr, Einstieg an {len(f)} Zufallstagen (EUR)")
ax.grid(axis="y", color="#e5e5e5")
fig.savefig("abbildungen/z_box_1jahr_mischungen.png", dpi=150, bbox_inches="tight")
plt.close(fig)

# Bild 2: Sparplan 125 EUR/Monat, ganzer Zeitraum - Depotwert und Einzahlungen
kauftage = t.groupby(t["datum"].dt.to_period("M"))["datum"].min()
k = t.set_index("datum")
fig, ax = plt.subplots(figsize=(8, 4.5))
for w, farbe in zip(ANTEILE, BLAU):
    stueck_b = (w * 125 / k.loc[kauftage, "btc_eur"]).reindex(k.index, fill_value=0).cumsum()
    stueck_e = ((1 - w) * 125 / k.loc[kauftage, "etf_eur"]).reindex(k.index, fill_value=0).cumsum()
    wert = stueck_b * k["btc_eur"] + stueck_e * k["etf_eur"]
    ax.plot(wert.index, wert, color=farbe, linewidth=2)
    ax.text(wert.index[-1], wert.iloc[-1], f" {int(w*100)} %", color="#1a1a19", va="center", fontsize=8)
eingezahlt = pd.Series(125.0, index=kauftage).reindex(k.index, fill_value=0).cumsum()
ax.plot(eingezahlt.index, eingezahlt, color="#1a1a19", linewidth=1.5, linestyle="--", label="eingezahlt")
ax.set_ylabel("Depotwert in EUR")
ax.set_title("Sparplan 125 EUR pro Monat ab 17.08.2017 (Bitcoin-Anteil je Rate)")
ax.legend(loc="upper left", frameon=False)
ax.grid(axis="y", color="#e5e5e5")
fig.savefig("abbildungen/z_sparplan_ganz.png", dpi=150, bbox_inches="tight")
plt.close(fig)
print("2 Bilder gespeichert")