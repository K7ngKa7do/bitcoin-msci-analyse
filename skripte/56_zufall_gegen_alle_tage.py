# 56: Treffen die 20 Zufallstage das Bild aller Starttage? (Haltedauer 1 Jahr)
import numpy as np
import matplotlib.pyplot as plt
from portfolio import eur_tabelle, fenster_ab, zufallstage, ANTEILE, DAUERN

t = eur_tabelle()
dauer = DAUERN["1 Jahr"]
f_zufall = fenster_ab(t, zufallstage(t), dauer)
f_alle = fenster_ab(t, t["datum"], dauer)
print("Fenster Zufallstage:", len(f_zufall), "| Fenster alle Starttage:", len(f_alle))

namen, med_z, med_a, ver_z, ver_a = [], [], [], [], []
for w in ANTEILE:
    rz = (w * f_zufall["btc"] + (1 - w) * f_zufall["etf"]) * 100
    ra = (w * f_alle["btc"] + (1 - w) * f_alle["etf"]) * 100
    namen.append(str(int(w * 100)) + " %")
    med_z.append(rz.median()); med_a.append(ra.median())
    ver_z.append((rz < 0).mean() * 100); ver_a.append((ra < 0).mean() * 100)
    print(namen[-1], "BTC | Median Zufall/alle:", round(med_z[-1], 1), "/", round(med_a[-1], 1),
          "| Verlust % Zufall/alle:", round(ver_z[-1], 1), "/", round(ver_a[-1], 1))

x = np.arange(len(namen))
fig, (links, rechts) = plt.subplots(1, 2, figsize=(13, 5))
for ax, z, a, titel in [(links, med_z, med_a, "Typischer Gewinn nach 1 Jahr (Median) in %"),
                        (rechts, ver_z, ver_a, "Anteil Verlust nach 1 Jahr in %")]:
    ax.bar(x - 0.2, z, width=0.4, color="#2a6fb0", label="20 Zufallstage (17 Zeitraeume)")
    ax.bar(x + 0.2, a, width=0.4, color="#b8b8b8", label="alle Starttage (" + str(len(f_alle)) + " Zeitraeume)")
    for i in x:
        ax.text(i - 0.2, z[i], f"{z[i]:.1f}", ha="center", va="bottom", fontsize=8)
        ax.text(i + 0.2, a[i], f"{a[i]:.1f}", ha="center", va="bottom", fontsize=8)
    ax.set_xticks(x)
    ax.set_xticklabels(namen)
    ax.set_xlabel("Bitcoin-Anteil beim Kauf")
    ax.set_title(titel)
    ax.grid(axis="y", color="#e5e5e5")
links.legend(loc="upper left")
fig.suptitle("Gegenprobe 1 Jahr: Bei viel Bitcoin zeigen die Zufallstage einen hoeheren Gewinn und weniger Verluste als alle Starttage")
plt.tight_layout()
plt.savefig("abbildungen/z_zufall_gegen_alle_tage.png", dpi=150)
plt.show()