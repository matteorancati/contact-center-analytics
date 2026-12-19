"""Tappa 4: dimensionamento con Erlang C.
Dalla previsione delle chiamate al numero minimo di operatori che garantisce
il livello di servizio 80/20: l'80% delle chiamate risposte entro 20 secondi.
"""
import math

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from comune import FIGURE, BLU, ARANCIO, TESTO_2, GIORNI, carica_dati, nota_sintetici

AHT = 300          # secondi, durata media di gestione
OBIETTIVO = 0.80   # quota di chiamate da rispondere...
SOGLIA = 20        # ...entro questi secondi


def erlang_c(n: int, carico: float) -> float:
    """Probabilità che una chiamata debba attendere, con n operatori e carico in Erlang."""
    if n <= carico:
        return 1.0
    somma = sum(carico**k / math.factorial(k) for k in range(n))
    ultimo = carico**n / math.factorial(n) * n / (n - carico)
    return ultimo / (somma + ultimo)


def livello_servizio(n: int, chiamate_ora: float, aht: float = AHT, soglia: float = SOGLIA) -> float:
    carico = chiamate_ora * aht / 3600
    if n <= carico:
        return 0.0
    return 1 - erlang_c(n, carico) * math.exp(-(n - carico) * soglia / aht)


def operatori_necessari(chiamate_ora: float, obiettivo: float = OBIETTIVO) -> int:
    n = max(1, math.ceil(chiamate_ora * AHT / 3600))
    while livello_servizio(n, chiamate_ora) < obiettivo:
        n += 1
    return n


if __name__ == "__main__":
    df = carica_dati()
    # Mesi "normali" (né agosto né dicembre-gennaio): profilo di una settimana tipo
    normale = df[~df["mese"].isin([1, 8, 12])]
    tipo = normale.groupby(["giorno_sett", "ora"]).agg(
        chiamate=("chiamate_offerte", "mean"), pianificati=("operatori", "mean")).reset_index()
    tipo["necessari"] = tipo["chiamate"].apply(operatori_necessari)
    tipo["sl_pianificato"] = [livello_servizio(int(round(p)), c)
                              for p, c in zip(tipo["pianificati"], tipo["chiamate"])]

    ore_pian, ore_nec = tipo["pianificati"].sum(), tipo["necessari"].sum()
    print(f"Ore-operatore a settimana: pianificate {ore_pian:.0f}, necessarie per 80/20 {ore_nec:.0f}"
          f" ({100 * (ore_nec / ore_pian - 1):+.1f}%)")
    sl_medio = np.average(tipo["sl_pianificato"], weights=tipo["chiamate"])
    print(f"Livello di servizio stimato con i turni attuali: {100 * sl_medio:.0f}% entro {SOGLIA}s")

    # Quanto costa ogni obiettivo? Ore-operatore settimanali per livelli di servizio diversi
    print("\nObiettivo  ore/settimana  vs attuale")
    for ob in (0.60, 0.70, 0.80, 0.90):
        ore = sum(operatori_necessari(c, ob) for c in tipo["chiamate"])
        print(f"  {int(ob * 100)}/{SOGLIA}     {ore:6.0f}       {100 * (ore / ore_pian - 1):+5.1f}%")

    # Grafico 1: lunedì tipo, operatori pianificati vs necessari
    lun = tipo[tipo["giorno_sett"] == 0]
    fig, ax = plt.subplots(figsize=(9, 3.4))
    x = np.arange(len(lun))
    ax.bar(x - .2, lun["pianificati"], width=.38, color=BLU, label="Pianificati (media storica)")
    ax.bar(x + .2, lun["necessari"], width=.38, color=ARANCIO, label="Necessari per 80/20 (Erlang C)")
    ax.set_xticks(x, lun["ora"])
    ax.set_xlabel("Ora di inizio fascia")
    ax.set_ylabel("Operatori")
    ax.grid(axis="x", visible=False)
    ax.legend(frameon=False, labelcolor=TESTO_2, loc="lower center", ncol=2,
              bbox_to_anchor=(.5, 1.0))
    ax.set_ylim(0, 24)
    ax.set_title("Lunedì tipo: operatori in turno contro operatori necessari", pad=28)
    nota_sintetici(fig)
    fig.savefig(FIGURE / "04_lunedi_pianificati_vs_necessari.png")

    # Grafico 2: effetto scala, occupazione sostenibile a 80/20 per volumi diversi
    volumi = [25, 50, 100, 150, 200, 400]
    nec = [operatori_necessari(v) for v in volumi]
    occ = [100 * v * AHT / 3600 / n for v, n in zip(volumi, nec)]
    fig, ax = plt.subplots(figsize=(9, 3.2))
    x = np.arange(len(volumi))
    ax.bar(x, occ, color=BLU, width=.55)
    for xi, o, n in zip(x, occ, nec):
        ax.text(xi, o + 2, f"{o:.0f}%  ({n} op.)", ha="center", color=TESTO_2, fontsize=9)
    ax.set_xticks(x, [f"{v}" for v in volumi])
    ax.set_xlabel("Chiamate per ora")
    ax.set_ylabel("Occupazione (%)")
    ax.set_ylim(0, 100)
    ax.grid(axis="x", visible=False)
    ax.set_title("Effetto scala: a parità di servizio 80/20, i team grandi lavorano più pieni")
    nota_sintetici(fig)
    fig.savefig(FIGURE / "05_effetto_scala.png")
