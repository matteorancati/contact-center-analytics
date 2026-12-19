# Contact center analytics: quanti operatori servono, ora per ora?

> Progetto in costruzione. Tutti i dati sono **sintetici**, generati da `genera_dati.py`: nessun dato reale di alcuna azienda.

## Il problema
Un contact center deve decidere ogni giorno quanti operatori mettere in turno. Troppo pochi: i clienti aspettano e riattaccano. Troppi: costi inutili. Questo progetto mostra come passare dai dati storici delle chiamate a una pianificazione dei turni motivata dai numeri.

## Il metodo, in quattro passi
1. **Dati e KPI** (SQL): tasso di abbandono, occupazione degli operatori, fasce critiche. ✅
2. **Esplorazione** (Python): stagionalità per ora, giorno e mese. ⏳
3. **Previsione** (modello di Poisson): quante chiamate arriveranno in ogni fascia. ⏳
4. **Dimensionamento** (Erlang C): quanti operatori servono per rispondere all'80% delle chiamate entro 20 secondi. ⏳

## Primi risultati
- Abbandono medio del 5,3% su un anno simulato (≈414.000 chiamate).
- Sabato e fasce di bordo (ore 8 e 19) arrivano al 6-6,3% pur con la stessa occupazione media: con team piccoli basta un picco casuale per creare coda. È l'effetto scala che l'Erlang C quantifica.

## Come riprodurlo
```bash
pip install -r requirements.txt
python genera_dati.py          # crea data/chiamate_orarie.csv (seme fisso: risultati identici)
```
Le query in `sql/kpi.sql` girano su qualunque database SQL (testate con SQLite).
