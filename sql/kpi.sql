-- KPI base del contact center (dati sintetici). Tabella: chiamate_orarie

-- 1) Tasso di abbandono per giorno della settimana (0 = lunedì)
SELECT giorno_sett,
       SUM(chiamate_offerte)                                         AS offerte,
       SUM(chiamate_abbandonate)                                     AS abbandonate,
       ROUND(100.0 * SUM(chiamate_abbandonate) / SUM(chiamate_offerte), 1) AS pct_abbandono
FROM chiamate_orarie
GROUP BY giorno_sett
ORDER BY giorno_sett;

-- 2) Occupazione media per fascia oraria: quanto sono "pieni" gli operatori
SELECT ora,
       ROUND(AVG(chiamate_offerte), 0)                                       AS media_chiamate,
       ROUND(AVG(1.0 * chiamate_offerte * aht_sec / (operatori * 3600)), 2)  AS occupazione_media,
       ROUND(100.0 * SUM(chiamate_abbandonate) / SUM(chiamate_offerte), 1)   AS pct_abbandono
FROM chiamate_orarie
GROUP BY ora
ORDER BY ora;

-- 3) Le 10 ore peggiori dell'anno per abbandono
SELECT data, ora, chiamate_offerte, operatori, chiamate_abbandonate
FROM chiamate_orarie
ORDER BY 1.0 * chiamate_abbandonate / chiamate_offerte DESC
LIMIT 10;
