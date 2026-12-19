"""
Genera un anno di dati SINTETICI di un contact center immaginario.
Nessun dato reale: tutti i numeri escono da formule scritte qui sotto.

Output: data/chiamate_orarie.csv, una riga per ogni ora di apertura (lun-sab, 8-20).
Colonne:
  data, ora, giorno_sett       quando
  chiamate_offerte             chiamate arrivate in quell'ora
  operatori                    operatori in turno
  aht_sec                      durata media di gestione (Average Handle Time) in secondi
  chiamate_abbandonate         chiamate chiuse dal cliente prima della risposta
"""
from pathlib import Path

import numpy as np
import pandas as pd

rng = np.random.default_rng(42)  # seme fisso: chiunque rilanci ottiene gli stessi dati

# 1) Calendario: tutto il 2025, lunedì-sabato, dalle 8 alle 19 (ultima fascia 19-20)
giorni = pd.date_range("2025-01-01", "2025-12-31", freq="D")
giorni = giorni[giorni.dayofweek < 6]
ore = range(8, 20)
righe = [(g, h) for g in giorni for h in ore]
df = pd.DataFrame(righe, columns=["data", "ora"])
df["giorno_sett"] = df["data"].dt.dayofweek  # 0 = lunedì

# 2) Volume atteso (lambda) = base x profilo orario x profilo settimanale x stagione
profilo_orario = {8: .55, 9: 1.15, 10: 1.35, 11: 1.30, 12: 1.00, 13: .80,
                  14: 1.05, 15: 1.15, 16: 1.10, 17: .95, 18: .70, 19: .45}
profilo_sett = {0: 1.25, 1: 1.05, 2: 1.00, 3: .98, 4: .95, 5: .55}
mese = df["data"].dt.month
stagione = np.where(mese == 8, .70, np.where(mese.isin([1, 12]), 1.10, 1.0))
BASE = 120  # chiamate/ora in una fascia "media"

df["lambda"] = (BASE * df["ora"].map(profilo_orario)
                * df["giorno_sett"].map(profilo_sett) * stagione)

# 3) Chiamate offerte: estrazione da una Poisson con quella media
df["chiamate_offerte"] = rng.poisson(df["lambda"])

# 4) Operatori pianificati: seguono il volume medio, con errori di pianificazione
aht_medio = 300  # 5 minuti
carico_previsto = df["lambda"] * aht_medio / 3600  # operatori "pieni" necessari (Erlang)
df["operatori"] = np.maximum(2, np.round(carico_previsto * rng.normal(1.12, .08, len(df)))).astype(int)

# 5) AHT dell'ora: intorno ai 300 s con un po' di rumore
df["aht_sec"] = np.round(rng.normal(aht_medio, 20, len(df))).astype(int)

# 6) Abbandoni: più l'occupazione degli operatori si avvicina a 1, più i clienti riattaccano
occupazione = df["chiamate_offerte"] * df["aht_sec"] / (df["operatori"] * 3600)
p_abbandono = np.clip(0.02 + 0.6 * np.maximum(0, occupazione - 0.80) ** 1.5, 0, 0.6)
df["chiamate_abbandonate"] = rng.binomial(df["chiamate_offerte"], p_abbandono)

df = df.drop(columns="lambda")  # il "vero" lambda resta nascosto: va stimato nell'analisi
df.to_csv(Path(__file__).parent / "data" / "chiamate_orarie.csv", index=False)
print(df.shape)
print(df.describe().round(1))
