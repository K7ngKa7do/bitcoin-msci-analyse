# 52: Zeigt, wie sich die 17 Ein-Jahres-Zeitraeume (Zufallstage) ueberschneiden
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
from scipy import stats

d = pd.read_csv("ausgaben/50_gewinn_je_zeitraum.csv")
w = d[d["zaehlweise"].str.startswith("M1") & (d["dauer"] == "1 Jahr")].copy()
w["start"] = pd.to_datetime(w["start"])
w["ende"] = pd.to_datetime(w["ende"])
w = w.sort_values("start").reset_index(drop=True)
n = len(w)

# Paare zaehlen, die sich ueberschneiden
paare = 0
for i in range(n):
    for j in range(i + 1, n):
        if w.loc[j, "start"] < w.loc[i, "ende"]:
            paare += 1
print("Zeitraeume:", n)
print("Paare gesamt:", n * (n - 1) // 2, "| davon ueberschneiden sich:", paare)

# Zeitraeume ohne Ueberschneidung: immer den naechsten nehmen, der nach dem Ende des vorigen startet
ohne = [0]
for i in range(1, n):
    if w.loc[i, "start"] >= w.loc[ohne[-1], "ende"]:
        ohne.append(i)
print("ohne Ueberschneidung:", len(ohne))

# Test BTC gegen ETF: alle 17 und nur die 7
diff = w["100 %"] - w["0 %"]
print("t-Test alle", n, ": p =", round(stats.ttest_1samp(diff, 0).pvalue, 4))
print("t-Test nur", len(ohne), ": p =", round(stats.ttest_1samp(diff[ohne], 0).pvalue, 4))

# Bild: jeder Zeitraum ein Balken
fig, ax = plt.subplots(figsize=(11, 6))
for i in range(n):
    farbe = "#2a6fb0" if i in ohne else "#b8b8b8"
    ax.barh(i, (w.loc[i, "ende"] - w.loc[i, "start"]).days, left=w.loc[i, "start"],
            height=0.6, color=farbe)
    ax.text(w.loc[i, "ende"], i, "  " + w.loc[i, "start"].strftime("%d.%m.%Y"), va="center", fontsize=8)
ax.set_yticks(range(n))
ax.set_yticklabels([str(i + 1) for i in range(n)])
ax.invert_yaxis()
ax.set_xlim(w["start"].min() - pd.Timedelta(days=30), w["ende"].max() + pd.Timedelta(days=200))
ax.set_xlabel("Datum")
ax.set_ylabel("Zeitraum Nr. (Start am Zufallstag, Dauer 1 Jahr)")
ax.set_title("17 Ein-Jahres-Zeitraeume: " + str(paare) + " von " + str(n * (n - 1) // 2)
             + " Paaren ueberschneiden sich")
ax.legend(handles=[Patch(color="#2a6fb0", label=str(len(ohne)) + " Zeitraeume ohne Ueberschneidung"),
                   Patch(color="#b8b8b8", label="ueberschneidet sich mit einem blauen")], loc="lower left")
ax.grid(axis="x", color="#e5e5e5")
plt.tight_layout()
plt.savefig("abbildungen/z_ueberschneidung_1jahr.png", dpi=150)
plt.show()