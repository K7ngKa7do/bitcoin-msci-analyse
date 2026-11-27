from laden import fx_laden

fx = fx_laden()
fx = fx[(fx["datum"] >= "2017-08-17") & (fx["datum"] <= "2026-09-30")]
fx["aenderung"] = fx["usd_je_eur"].pct_change()

print(fx["aenderung"].describe())
print("größte Änderungen (Betrag):")
print(fx.loc[fx["aenderung"].abs().nlargest(5).index, ["datum", "usd_je_eur", "aenderung"]])