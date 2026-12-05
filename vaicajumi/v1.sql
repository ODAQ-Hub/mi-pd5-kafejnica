-- V1: visi pieejamie ēdieni (ēdienkarte).

-- Kuras kolonnas rādīt rezultātā.
SELECT nosaukums, kategorija, cena_centi
-- No kuras tabulas ņemt datus.
FROM edieni
-- Tikai ēdieni, kurus šobrīd var pasūtīt (1 = pieejams).
WHERE pieejams = 1
-- Vispirms kārto pēc kategorijas, tās iekšienē pēc cenas no lētākā uz dārgāko.
ORDER BY kategorija, cena_centi ASC;
