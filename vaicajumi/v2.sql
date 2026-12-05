-- V2: katra pasūtījuma kopsumma centos.

-- Rāda pasūtījuma numuru, klientu un aprēķināto kopsummu.
-- SUM saskaita visu rindu (daudzums × cena) vērtības; AS dod kolonnai nosaukumu.
SELECT p.id, p.klients, SUM(r.daudzums * r.cena_centi) AS kopsumma_centi
-- Ņem pasūtījumus (saīsinājums p).
FROM pasutijumi AS p
-- Pievieno katra pasūtījuma rindas (saīsinājums r), saistot tās pēc pasūtījuma numura.
JOIN pasutijuma_rindas AS r ON r.pasutijuma_id = p.id
-- Sagrupē rindas pa pasūtījumiem, lai SUM skaitītu katram pasūtījumam atsevišķi.
GROUP BY p.id, p.klients
-- Kārto pēc pasūtījuma numura augošā secībā.
ORDER BY p.id;
