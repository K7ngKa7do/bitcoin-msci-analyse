import matplotlib.pyplot as plt
from scipy import stats
from portfolio import eur_tabelle, zufallstage, fenster_ab, ANTEILE, DAUERN

t = eur_tabelle()
f = fenster_ab(t, zufallstage(t), DAUERN["1 Jahr"])
d = f["btc"] - f["etf"]                      # Differenz BTC - ETF je Starttag
n = len(d)
print("n =", n, "| Mittel Differenz:", round(d.mean() * 100, 2), "% | Median:", round(d.median() * 100, 2), "%")

# Schritt 1: Normalverteilung pruefen (QQ-Plot + KS-Test, Vorlesung 07, F. 10)
z = (d - d.mean()) / d.std()
ks = stats.kstest(z, "norm")
print("KS-Test: D =", round(float(ks.statistic), 4), "p =", round(float(ks.pvalue), 4))
stats.probplot(d * 100, dist="norm", plot=plt)
plt.title("QQ-Plot: 1-Jahres-Differenz BTC - ETF (Zufallstage)")
plt.savefig("abbildungen/z_qq_haupttest.png", dpi=150, bbox_inches="tight")
plt.close()

# Schritt 2: Testwahl nach Regel D19
normal = ks.pvalue >= 0.05
if normal or n >= 30:
    test = stats.ttest_rel(f["btc"], f["etf"])
    print("Regel: t-Test | t =", round(float(test.statistic), 3), "p =", round(float(test.pvalue), 4))
else:
    test = stats.wilcoxon(f["btc"], f["etf"])
    print("Regel: Wilcoxon | W =", round(float(test.statistic), 1), "p =", round(float(test.pvalue), 4))
print("H0 verworfen" if test.pvalue < 0.05 else "H0 nicht verworfen")

# Gegenpruefung: Mischung gegen ETF ergibt denselben p-Wert (Datei 91, Vorab)
for w in ANTEILE[1:]:
    mix = w * f["btc"] + (1 - w) * f["etf"]
    p1 = stats.ttest_rel(mix, f["etf"]).pvalue
    p2 = stats.wilcoxon(mix, f["etf"]).pvalue
    print(f"{int(w*100)} %: p t-Test = {p1:.4f}, p Wilcoxon = {p2:.4f}")