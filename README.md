# Contact center analytics: quanti operatori servono, ora per ora?

> Tutti i dati sono **sintetici**, generati da `genera_dati.py`: nessun dato reale di alcuna azienda.
> Il caso si ispira alla mia esperienza in un contact center di digital banking.

## In breve
Un contact center deve decidere ogni giorno quanti operatori mettere in turno. Troppo pochi: i clienti aspettano e riattaccano. Troppi: costi inutili.
Partendo da un anno di dati orari (≈414.000 chiamate simulate) il progetto **prevede i volumi** con un modello di Poisson e **calcola gli operatori necessari** con la formula di Erlang C.

**Risultato principale:** con i turni attuali solo il **40%** delle chiamate riceve risposta entro 20 secondi e il **5,3%** viene abbandonato. Per arrivare allo standard di settore 80/20 servono il **24% di ore-operatore in più**; un obiettivo intermedio 70/20 costa il 17,5%. Il progetto mette i numeri sul tavolo per scegliere.

## 1. KPI di partenza (SQL)
`sql/kpi.sql`: tasso di abbandono per giorno, occupazione per fascia, ore peggiori.
- Abbandono medio 5,3%, più alto il **sabato (6,2%)** e nelle fasce di **apertura e chiusura** (5,9% e 6,3%).
- L'occupazione degli operatori è ~90% in tutte le fasce: troppo alta per garantire un buon servizio.

## 2. Quando arrivano le chiamate
`analisi/02_esplorazione.py`

![Chiamate medie per ora e giorno](figure/01_heatmap_ora_giorno.png)
![Volume mensile](figure/02_volume_mensile.png)

Il lunedì mattina è il picco della settimana, il sabato vale circa la metà di un giorno feriale, agosto cala del 30%.

## 3. Previsione dei volumi (Poisson)
`analisi/03_previsione_poisson.py`. Il modello (GLM di Poisson con ora, giorno e stagione) è stimato su gennaio-ottobre e verificato su **novembre-dicembre, mai visti dal modello**.

| Metodo | Errore medio (nov-dic) |
|---|---|
| Media delle stesse fasce nelle 4 settimane precedenti | 8,9% |
| **Modello di Poisson** | **7,1%** |
| Rumore casuale irriducibile | ~7,2% |

Il modello arriva al limite teorico: l'errore che resta è casualità pura, non prevedibile con questi dati.

![Previsione prima settimana di dicembre](figure/03_previsione_dicembre.png)

Un secondo modello di Poisson sugli abbandoni stima che **ogni punto di occupazione sopra l'80% aumenta il tasso di abbandono del 5%**.

## 4. Quanti operatori servono (Erlang C)
`analisi/04_erlang_c.py`. Erlang C calcola la probabilità di attesa dati volume, durata media (5 minuti) e numero di operatori; da lì il minimo di operatori per ogni livello di servizio.

![Lunedì tipo, pianificati contro necessari](figure/04_lunedi_pianificati_vs_necessari.png)

| Obiettivo | Ore-operatore a settimana | Rispetto a oggi |
|---|---|---|
| 60% entro 20 s | 838 | +12,4% |
| 70% entro 20 s | 876 | +17,5% |
| **80% entro 20 s** | **926** | **+24,2%** |
| 90% entro 20 s | 1.010 | +35,5% |

![Effetto scala](figure/05_effetto_scala.png)

**Effetto scala:** a parità di servizio un team da 4 operatori lavora al 52%, uno da 39 all'85%. Per questo le fasce piccole (sabato, apertura, chiusura) soffrono di più e conviene accorparle o servirle con operatori condivisi tra code.

## Limiti (onestamente)
- I dati sono generati con ipotesi di Poisson: che il modello di Poisson funzioni bene è in parte atteso. Su dati reali va verificato (sovradispersione, festività, campagne).
- Erlang C ignora gli abbandoni (chi riattacca libera la coda), quindi tende a sovrastimare gli operatori necessari. Un passo successivo è il modello Erlang A.
- Durata media fissa a 5 minuti: nella realtà varia per fascia e tipo di richiesta.

## Come riprodurlo
```bash
pip install -r requirements.txt
python genera_dati.py                 # crea data/chiamate_orarie.csv (seme fisso)
cd analisi
python 02_esplorazione.py
python 03_previsione_poisson.py
python 04_erlang_c.py
```
Le query in `sql/kpi.sql` girano su qualunque database SQL (testate con SQLite).

## Strumenti
Python (pandas, statsmodels, matplotlib), SQL.
