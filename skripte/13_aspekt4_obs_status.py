import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

bbk = pd.read_csv("daten/gegenprobe/Bundesbank.csv", sep=";",
                  encoding="utf-8-sig", usecols=["OBS_STATUS"])
print(bbk["OBS_STATUS"].value_counts(dropna=False))

plt.figure(figsize=(8, 4))
sns.countplot(data=bbk, x="OBS_STATUS")
plt.title("Häufigkeit der Status-Werte (Bundesbank)")
plt.xlabel("OBS_STATUS")
plt.ylabel("Anzahl Tage")
plt.savefig("abbildungen/a4_count_bbk_obs_status.png", dpi=150, bbox_inches="tight")
plt.show()