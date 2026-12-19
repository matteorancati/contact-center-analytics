"""Funzioni e stile grafico condivisi dagli script di analisi."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
import pandas as pd

RADICE = Path(__file__).resolve().parent.parent
FIGURE = RADICE / "figure"
FIGURE.mkdir(exist_ok=True)

BLU, ARANCIO = "#257de0", "#f47230"
TESTO, TESTO_2, GRIGLIA = "#191919", "#666666", "#e6e6e6"
BLU_SEQ = LinearSegmentedColormap.from_list(
    "blu", ["#cce3fd", "#84b9f3", "#338ced", "#2370cd", "#1757ac", "#0e3d7e"])
GIORNI = ["Lun", "Mar", "Mer", "Gio", "Ven", "Sab"]

plt.rcParams.update({
    "font.size": 10, "axes.edgecolor": GRIGLIA, "axes.labelcolor": TESTO_2,
    "xtick.color": TESTO_2, "ytick.color": TESTO_2, "axes.titlecolor": TESTO,
    "axes.titlesize": 12, "axes.titleweight": "bold", "axes.titlelocation": "left",
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "axes.axisbelow": True, "grid.color": GRIGLIA, "grid.linewidth": .8,
    "figure.dpi": 110, "savefig.dpi": 150, "savefig.bbox": "tight",
})


def carica_dati() -> pd.DataFrame:
    df = pd.read_csv(RADICE / "data" / "chiamate_orarie.csv", parse_dates=["data"])
    df["mese"] = df["data"].dt.month
    return df


def nota_sintetici(fig):
    fig.text(0.01, -0.02, "Dati sintetici generati da genera_dati.py", color=TESTO_2, fontsize=8)
