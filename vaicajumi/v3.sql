-- V3: trīs visvairāk pārdotie ēdieni.

-- Rāda ēdiena nosaukumu un kopā pārdoto daudzumu (visu pasūtījumu daudzumu summu).
SELECT e.nosaukums, SUM(r.daudzums) AS pardots
-- Ņem pasūtījumu rindas (saīsinājums r).
FROM pasutijuma_rindas AS r
-- Pievieno ēdienu tabulu (saīsinājums e), lai uzzinātu ēdiena nosaukumu.
JOIN edieni AS e ON e.id = r.ediena_id
-- Sagrupē rindas pa ēdieniem, lai SUM skaitītu katram ēdienam atsevišķi.
GROUP BY e.id, e.nosaukums
-- Vispirms visvairāk pārdotie; ja pārdots vienādi, kārto pēc nosaukuma alfabētiski.
ORDER BY pardots DESC, e.nosaukums ASC
-- Atstāj tikai pirmos trīs.
LIMIT 3;
