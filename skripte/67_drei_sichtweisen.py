import pandas as pd
from portfolio import eur_tabelle, zufallstage, fenster_ab, DAUERN

def luckenlos(t, dauer):
    d = t["datum"].reset_index(drop=True)
    starts, s = [], d.iloc[0]
    while True:
        e = d.searchsorted(d[d.searchsorted(s)] + dauer)
        if e >= len(d):
            break
        starts.append(s)
        s = d[e]
    return starts


t = eur_tabelle()
zufall = zufallstage(t)
alle = list(t["datum"])
SICHTEN = ["Zufall", "Alle", "Lueckenlos"]
zeilen = []
for name, dauer in list(DAUERN.items())[:7]:  # 1 Monat bis 5 Jahre (D18)
    for sicht, starts in [("Zufall", zufall), ("Alle", alle), ("Lueckenlos", luckenlos(t, dauer))]:
        f = fenster_ab(t, starts, dauer)
        for w in (0.0, 0.05):
            r = (w * f["btc"] + (1 - w) * f["etf"]) * 100
            zeilen.append({"dauer": name, "sicht": sicht, "anteil": int(w * 100), "n": len(r),
                           "median": r.median(), "verlust": (r < 0).mean() * 100})
g = pd.DataFrame(zeilen)
g.to_csv("ausgaben/67_drei_sichtweisen.csv", index=False)
reihenfolge = list(DAUERN)[:7]
for kennzahl in ["median", "verlust", "n"]:
    p = g.pivot_table(index="dauer", columns=["sicht", "anteil"], values=kennzahl, sort=False)
    print(f"\n=== {kennzahl} (Spalten: Sicht, Bitcoin-Anteil in %) ===")
    print(p.reindex(reihenfolge).round(1).to_string())

# Urteil je Dauer
print("\n=== Urteil (stabil nur, wenn alle drei Sichten gleich) ===")
for dauer in reihenfolge:
    teil = g[g["dauer"] == dauer]
    m = [teil[(teil.sicht == s) & (teil.anteil == 5)]["median"].iloc[0] > teil[(teil.sicht == s) & (teil.anteil == 0)]["median"].iloc[0] for s in SICHTEN]
    v5 = [teil[(teil.sicht == s) & (teil.anteil == 5)]["verlust"].iloc[0] for s in SICHTEN]
    v0 = [teil[(teil.sicht == s) & (teil.anteil == 0)]["verlust"].iloc[0] for s in SICHTEN]
    vk = [a < b for a, b in zip(v5, v0)]
    print(f"{dauer:9s} | Median mit 5 % hoeher: {'stabil' if all(m) else 'unsicher'}"
          f" | weniger Verluste mit 5 %: {'beide 0' if max(v5 + v0) == 0 else ('stabil' if all(vk) else 'unsicher')}"
          f" | kein Verlust (0 und 5 %): {'stabil' if max(v5 + v0) == 0 else 'unsicher'}")