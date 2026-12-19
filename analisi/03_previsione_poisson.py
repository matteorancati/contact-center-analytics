"""Tappa 3: modelli di Poisson.
A) Quante chiamate arriveranno? GLM di Poisson su ora, giorno, mese.
   Stimato su gen-ott 2025, verificato su nov-dic 2025 (dati mai visti dal modello).
B) Cosa fa crescere gli abbandoni? GLM di Poisson sui conteggi di abbandono,
   con le chiamate offerte come esposizione (offset).
"""
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
import statsmodels.api as sm
import matplotlib.pyplot as plt

from comune import FIGURE, BLU, ARANCIO, TESTO_2, carica_dati, nota_sintetici

df = carica_dati()
train, test = df[df["mese"] <= 10].copy(), df[df["mese"] >= 11].copy()

# ---------- A) Previsione dei volumi ----------
# Il mese entra come "stagione" (agosto, dicembre-gennaio, resto): con un mese
# per volta il modello non saprebbe stimare novembre e dicembre, mai visti.
def stagione(m):
    return np.where(m == 8, "agosto", np.where(np.isin(m, [1, 12]), "picco", "normale"))

for d in (train, test):
    d["stagione"] = stagione(d["mese"])

modello = smf.glm("chiamate_offerte ~ C(ora) + C(giorno_sett) + C(stagione)",
                  data=train, family=sm.families.Poisson()).fit()
dispersione = modello.pearson_chi2 / modello.df_resid
test["previsione"] = modello.predict(test)

# Confronto con un metodo "ingenuo": media della stessa ora e giorno nelle 4 settimane prima
storico = df.set_index(["data", "ora"])["chiamate_offerte"]
def media_4_settimane(r):
    giorni = [r["data"] - pd.Timedelta(weeks=k) for k in range(1, 5)]
    return np.mean([storico.get((g, r["ora"]), np.nan) for g in giorni])
test["ingenuo"] = test.apply(media_4_settimane, axis=1)

def errore_pct(prev):  # MAPE pesato: errore assoluto totale / chiamate totali
    return 100 * (test["chiamate_offerte"] - prev).abs().sum() / test["chiamate_offerte"].sum()

print(f"Dispersione (chi2 di Pearson / gdl): {dispersione:.2f}  (~1 = Poisson adeguata)")
print(f"Errore Poisson nov-dic:  {errore_pct(test['previsione']):.1f}%")
print(f"Errore metodo ingenuo:   {errore_pct(test['ingenuo']):.1f}%")
# Limite teorico: anche conoscendo la media vera, la Poisson ha un rumore di sqrt(lambda)
rumore = 100 * np.sqrt(2 / np.pi) * np.sqrt(test["previsione"]).sum() / test["chiamate_offerte"].sum()
print(f"Rumore irriducibile atteso: {rumore:.1f}%")

# Grafico: una settimana di dicembre, osservato vs previsto
sett = test[(test["data"] >= "2025-12-01") & (test["data"] <= "2025-12-06")].reset_index(drop=True)
fig, ax = plt.subplots(figsize=(10, 3.4))
ax.plot(sett.index, sett["chiamate_offerte"], color=BLU, lw=2, label="Osservate")
ax.plot(sett.index, sett["previsione"], color=ARANCIO, lw=2, ls="--", label="Previste (Poisson)")
inizio_giorni = sett.index[sett["ora"] == 8]
ax.set_xticks(inizio_giorni + 5.5, ["Lun 1", "Mar 2", "Mer 3", "Gio 4", "Ven 5", "Sab 6"])
for x in inizio_giorni[1:]:
    ax.axvline(x - .5, color="#e6e6e6", lw=1)
ax.grid(axis="x", visible=False)
ax.set_ylabel("Chiamate per ora")
ax.legend(frameon=False, loc="upper right", labelcolor=TESTO_2)
ax.set_title("Previsione su dati mai visti: prima settimana di dicembre")
nota_sintetici(fig)
fig.savefig(FIGURE / "03_previsione_dicembre.png")

# ---------- B) Cosa spiega gli abbandoni ----------
df["occupazione"] = df["chiamate_offerte"] * df["aht_sec"] / (df["operatori"] * 3600)
df["occ_sopra_80"] = np.maximum(0, df["occupazione"] - .80) * 100  # punti % sopra l'80%
ab = smf.glm("chiamate_abbandonate ~ occ_sopra_80", data=df,
             family=sm.families.Poisson(), offset=np.log(df["chiamate_offerte"])).fit()
rr = np.exp(ab.params)
print("\nModello abbandoni (rate ratio):")
print(f"  ogni punto di occupazione sopra l'80%: x{rr['occ_sopra_80']:.3f} il tasso di abbandono")
print(f"  tasso base (occupazione <=80%): {100 * rr['Intercept']:.1f}%")
