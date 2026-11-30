# 57: Varianten A, B, C im Bild: Wertverlauf (50 % BTC) und Jahres-Schwankung je Mischung
import numpy as np
import matplotlib.pyplot as plt
from portfolio import eur_tabelle, kalender_tabelle, wochen_tabelle, pfad, ANTEILE

varianten = [("A gemeinsame Tage", eur_tabelle(), "#2a6fb0", "-"),
             ("B Vortageswert", kalender_tabelle(), "#f28e2b", "--"),
             ("C Wochenmittel", wochen_tabelle(), "#59a14f", "-")]

fig, (links, rechts) = plt.subplots(1, 2, figsize=(14, 5))
x = np.arange(len(ANTEILE))
for k, (name, t, farbe, linie) in enumerate(varianten):
    jahre = (t["datum"].iloc[-1] - t["datum"].iloc[0]).days / 365
    n_jahr = len(t) / jahre
    links.plot(t["datum"], pfad(t, 0.5) * 10000, color=farbe, linestyle=linie, linewidth=1.3, label=name)
    vola = [pfad(t, w).pct_change().std() * np.sqrt(n_jahr) * 100 for w in ANTEILE]
    rechts.bar(x + (k - 1) * 0.27, vola, width=0.27, color=farbe, label=name)
    print(name, "| Zeilen:", len(t), "| Endwert 50 %:", int(round(pfad(t, 0.5).iloc[-1] * 10000)),
          "EUR | Vola p.a. %:", [float(round(v, 2)) for v in vola])

links.set_title("Wertverlauf von 10.000 EUR mit 50 % Bitcoin")
links.set_ylabel("Wert in EUR")
links.set_xlabel("Datum")
links.legend()
links.grid(color="#e5e5e5")
rechts.set_title("Schwankung (Volatilitaet) pro Jahr")
rechts.set_ylabel("Volatilitaet in %")
rechts.set_xlabel("Bitcoin-Anteil beim Kauf")
rechts.set_xticks(x)
rechts.set_xticklabels([str(int(w * 100)) + " %" for w in ANTEILE])
rechts.legend()
rechts.grid(axis="y", color="#e5e5e5")
fig.suptitle("A und B liegen fast genau uebereinander; C (Wochenmittel) glaettet und zeigt weniger Schwankung")
plt.tight_layout()
plt.savefig("abbildungen/z_varianten_abc.png", dpi=150)
plt.show()