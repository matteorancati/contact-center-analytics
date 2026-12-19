"""Tappa 2: quando arrivano le chiamate? Profilo ora x giorno e andamento mensile."""
import matplotlib.pyplot as plt

from comune import FIGURE, BLU, BLU_SEQ, GIORNI, TESTO, carica_dati, nota_sintetici

df = carica_dati()

# 1) Mappa di calore: chiamate medie per ora e giorno della settimana
tab = df.pivot_table(index="giorno_sett", columns="ora", values="chiamate_offerte", aggfunc="mean")
fig, ax = plt.subplots(figsize=(9, 3.4))
im = ax.imshow(tab, cmap=BLU_SEQ, aspect="auto")
ax.set_xticks(range(tab.shape[1]), [f"{h}" for h in tab.columns])
ax.set_yticks(range(6), GIORNI)
ax.grid(False)
for (i, j), v in __import__("numpy").ndenumerate(tab.values):
    ax.text(j, i, f"{v:.0f}", ha="center", va="center", fontsize=8,
            color="white" if v > tab.values.max() * .45 else TESTO)
ax.set_xlabel("Ora di inizio fascia")
ax.set_title("Chiamate medie per fascia: picco lunedì mattina, sabato a metà")
nota_sintetici(fig)
fig.savefig(FIGURE / "01_heatmap_ora_giorno.png")

# 2) Andamento mensile del volume
mensile = df.groupby("mese")["chiamate_offerte"].sum() / 1000
fig, ax = plt.subplots(figsize=(9, 3))
ax.bar(mensile.index, mensile.values, color=BLU, width=.6)
ax.set_xticks(range(1, 13), ["Gen", "Feb", "Mar", "Apr", "Mag", "Giu",
                             "Lug", "Ago", "Set", "Ott", "Nov", "Dic"])
ax.set_ylabel("Migliaia di chiamate")
ax.grid(axis="x", visible=False)
ax.set_title("Volume mensile: calo ad agosto (-30%), picco a dicembre e gennaio")
nota_sintetici(fig)
fig.savefig(FIGURE / "02_volume_mensile.png")

# 3) Media e varianza per fascia: test grafico dell'ipotesi di Poisson
g = df.groupby(["mese", "giorno_sett", "ora"])["chiamate_offerte"].agg(["mean", "var"])
print("Rapporto varianza/media medio:", round((g["var"] / g["mean"]).mean(), 2),
      "(circa 1 = coerente con Poisson)")
