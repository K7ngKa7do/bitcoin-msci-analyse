from portfolio import eur_tabelle, zufallstage

t = eur_tabelle()
tage = zufallstage(t)
print("Anzahl Zufallstage:", len(tage))
for tag in tage:
    print(tag.date(), "Quartal", tag.quarter)