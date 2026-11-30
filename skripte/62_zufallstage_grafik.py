# 62: Wo liegen die 20 Zufallstage? Zeitstrahl mit Bitcoin- und ETF-Verlauf
import matplotlib.pyplot as plt
from portfolio import eur_tabelle, zufallstage

t = eur_tabelle()
tage = zufallstage(t)
print("Zufallstage:", [d.strftime("%d.%m.%Y") for d in tage])

fig, (oben, unten) = plt.subplots(2, 1, figsize=(13, 6.5), sharex=True)
for ax, spalte, name, farbe in [(oben, "btc_eur", "Bitcoin in EUR", "#f28e2b"),
                                (unten, "etf_eur", "MSCI-World-ETF (NAV) in EUR", "#2a6fb0")]:
    ax.plot(t["datum"], t[spalte], color=farbe, linewidth=1)
    werte = t.set_index("datum").loc[tage, spalte]
    ax.scatter(tage, werte, color="black", zorder=3, s=25)
    for d in tage:
        ax.axvline(d, color="#999999", linewidth=0.6, linestyle=":")
    ax.set_ylabel(name)
    ax.grid(axis="y", color="#e5e5e5")
for i, d in enumerate(tage):
    unten.text(d, unten.get_ylim()[0], str(i + 1), ha="center", va="bottom", fontsize=7)
unten.set_xlabel("Datum (Punkte = Kauftage; je Jahr 2 Tage in 2 verschiedenen Quartalen, Seed 20261125)")
oben.set_title("Wo liegen die 20 Zufallstage? Je 2 pro Jahr, verteilt ueber den ganzen Zeitraum")
plt.tight_layout()
plt.savefig("abbildungen/z_zufallstage_zeitstrahl.png", dpi=150)
plt.show()